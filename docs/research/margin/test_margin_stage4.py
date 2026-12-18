# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/test_margin_stage4.py -->
"""Tests for margin_stage4 on synthetic parsed files (the Stage 2 test day).
Run:  python -I test_margin_stage4.py      (from the folder holding the margin scripts)
"""
import copy, csv, gzip, json, os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import margin_stage4 as s4
import test_margin_calc as t

E1 = t.E1   # 20260901, a Tuesday
DAYS = ["20260828", "20260831", "20260901"]          # Fri, Mon, Tue (E1's expiry day)

def day_rec(day):
    d = copy.deepcopy(t.DAY)
    d["date"] = day
    d["source_file"] = f"nsccl.{day}.i1.zip"
    d["product"]["series"][0]["opts"].append(t.opt("C", 1100, [x / 2 for x in t.C1050], 0.1))
    d["product"]["series"][1]["opts"].append(t.opt("P", 900, t.P900, -0.1))   # E2 P900
    return d

def write_root(root, skip=()):
    os.makedirs(os.path.join(root, "parsed", "nse"), exist_ok=True)
    for day in DAYS:
        for kind in ("bod", "eod"):
            if (day, kind) in skip:
                continue
            with gzip.open(os.path.join(root, "parsed", "nse", f"NIFTY_{day}_{kind}.json.gz"), "wt") as fh:
                json.dump(day_rec(day), fh)

def write_positions(path, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=s4.COLS)
        w.writeheader()
        w.writerows(rows)

def pos(side, short, long, opened="2026-08-28 10:00:00", sl="3", typ=None):
    return {"campaign": f"NIFTY-{E1}-{side}-{sl}", "index": "NIFTY", "expiry": "2026-09-01",
            "side": side, "opt_type": typ or ("PE" if side == "PUT" else "CE"),
            "short_strike": short, "long_strike": long, "lot_size": 10,
            "open_ts": opened, "close_ts": "2026-09-01 14:30:00"}


class TestStage4(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.csv = os.path.join(self.tmp, "p.csv")

    def go(self, rows, skip=()):
        write_root(self.tmp, skip)
        write_positions(self.csv, rows)
        return s4.run(self.csv, os.path.join(self.tmp, "out"), root=self.tmp, log=lambda *a: None)

    def test_put_spread_days_and_figures(self):
        # put spread 950/900: scan 30, NOV 0 -> requirement 30; ELM on the near future.
        # 28 and 31 Aug: near future E1 at 1010 -> ELM 2 % x 1010 x 10 = 202 -> total 232.
        # 1 Sep (E1's expiry day): ELM 4 % x 1010 x 10 = 404 -> total 434.
        r = self.go([pos("PUT", 950, 900)])
        days = r["l1"]
        self.assertEqual([d["date"] for d in days], DAYS)
        self.assertEqual([d["bod_total"] for d in days], [232.0, 232.0, 434.0])
        self.assertEqual([d["expiry_day"] for d in days], [0, 0, 1])
        s = r["l1s"][0]
        self.assertEqual((s["open_day_margin"], s["peak_margin"], s["peak_date"]), (232.0, 434.0, "20260901"))
        self.assertEqual(s["average_margin"], round((232 + 232 + 434) / 3, 2))
        self.assertEqual((s["rupee_days"], s["expiry_day_margin"]), (898.0, 434.0))

    def test_near_future_expiring_today_flagged(self):
        r = self.go([pos("PUT", 950, 900)])
        self.assertEqual([d["near_future_expires_today"] for d in r["l1"]], [0, 0, 1])

    def test_missing_file_is_a_row_not_a_gap(self):
        r = self.go([pos("PUT", 950, 900)], skip={("20260831", "eod")})
        d = r["l1"][1]
        self.assertEqual((d["bod_status"], d["eod_status"], d["eod_total"]), ("OK", "MISSING_FILE", ""))
        self.assertEqual(len(r["l1"]), 3)

    def test_unknown_strike_is_an_error_row(self):
        r = self.go([pos("PUT", 975, 900)])
        self.assertTrue(all(d["bod_status"].startswith("ERROR:") for d in r["l1"]))
        self.assertEqual(r["l1s"][0]["days_computed"], 0)

    def test_pair_netted_as_one_portfolio(self):
        # put 950/900 + call 1050/1100: losses -5 P950 + (-10 C1050 + 5 C1050) = -5P950 + 5P950 = 0
        # -> scan 0; ELM on two shorts 2 x 202 = 404 on 28 Aug
        r = self.go([pos("PUT", 950, 900), pos("CALL", 1050, 1100)])
        self.assertEqual(len(r["l2s"]), 1)
        self.assertEqual(r["l2"][0]["bod_scan"], 0.0)
        self.assertEqual(r["l2"][0]["bod_total"], 404.0)
        alone = sum(x["bod_total"] for x in r["l1"] if x["date"] == "20260828")
        self.assertGreater(alone, r["l2"][0]["bod_total"])   # pairing offsets risk

    def test_book_counts_positions_open(self):
        r = self.go([pos("PUT", 950, 900), pos("CALL", 1050, 1100),
                     pos("PUT", 950, 900, opened="2026-08-31 10:00:00", sl="2"),
                     pos("CALL", 1050, 1100, opened="2026-08-31 10:00:00", sl="2")])
        self.assertEqual([d["positions_open"] for d in r["l3"]], [2, 4, 4])
        # 31 Aug: two identical put+call pairs -> scan 0; ELM on four shorts 4 x 202 = 808
        self.assertEqual(r["l3"][1]["bod_total"], 808.0)
        self.assertEqual(len(r["l2s"]), 2)

    def test_q1r_guard_stops_the_run(self):
        p = pos("PUT", 950, 900)
        p["close_ts"] = "2026-11-24 14:30:00"
        with self.assertRaises(s4.Stage4Error):
            self.go([p])

    def test_expiry_day_not_carried_overnight(self):
        r = self.go([pos("PUT", 950, 900)])
        self.assertEqual(r["l1"][2]["eod_status"], "NOT_CARRIED_EXPIRED_TODAY")
        self.assertEqual(r["l1"][1]["eod_status"], "OK")

    def test_book_overnight_keeps_later_expiries(self):
        # on E1's expiry day the book also holds an E2 put spread; overnight it is margined alone
        later = pos("PUT", 950, 900, sl="5")
        later.update({"campaign": "NIFTY-20260908-PUT-5", "expiry": "2026-09-08", "close_ts": "2026-09-01 15:30:00"})
        r = self.go([pos("PUT", 950, 900), later])
        last = r["l3"][-1]
        self.assertEqual((last["date"], last["eod_status"]), ("20260901", "OK"))
        # E2 spread alone: loss -10 P950_E2 + 10 P900 = -5 P950 - 10 -> worst 30 - 10 = 20;
        # NOV 0; ELM 2 % x 1010 x 10 = 202 (near future still E1 on its own day) -> 222
        self.assertEqual(last["eod_total"], 222.0)

    def test_holiday_not_a_day(self):
        self.assertEqual(s4.trading_days("20260911", "20260915"), ["20260911", "20260915"])

    def test_bad_opt_type_rejected(self):
        with self.assertRaises(s4.Stage4Error):
            self.go([pos("PUT", 950, 900, typ="XX")])

    def test_no_price_columns(self):
        r = self.go([pos("PUT", 950, 900)])
        cols = set(r["l1"][0]) | set(r["l1s"][0])
        self.assertFalse({c for c in cols if "price" in c or "nov" in c or "premium" in c})


if __name__ == "__main__":
    unittest.main(verbosity=2)
