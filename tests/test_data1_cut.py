"""Tests for docs/research/data/data1_cut.py. No network, no database. Run: python tests/test_data1_cut.py
Each cell is also run against a broken copy of the script, and must fail there."""
import contextlib, csv, gzip, importlib.util, io, json, os, pathlib, sys, tempfile

SRC = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data/data1_cut.py"
HEAD = ["underlying", "expiry", "strike", "opt", "ts_utc", "open", "high", "low", "close", "volume", "oi"]


def bar(ist, close, oi, leg=("25000", "CE"), day="2026-10-05", vol=1):
    h, m = map(int, ist.split(":")); u = h * 60 + m - 330
    return ["NIFTY", "2026-10-06", leg[0], leg[1], "%sT%02d:%02d:00+00:00" % (day, u // 60, u % 60), 1, 1, 1, close, vol, oi]


BARS = [bar("09:15", 10, 100), bar("09:19", 11, 110), bar("09:20", 12, 120), bar("09:31", 13, 130), bar("15:29", 20, 200),
        bar("10:02", 5, 50, ("25100", "PE")), bar("09:15", 30, 300, day="2026-10-06")]


def plant(tmp, bars=BARS, recorded=None):
    for part in ("A", "B1", "B2", "B3", "B4", "C"):
        for name in ("NIFTY", "SENSEX"):
            d = tmp / "data1_pull_out" / part / name; d.mkdir(parents=True)
            with gzip.open(d / "2026-10-06.csv.gz", "wt", newline="") as f:
                csv.writer(f).writerows([HEAD] + bars)
            (d / "2026-10-06.json").write_text(json.dumps({"rows": len(bars) if recorded is None else recorded, "d0": "2026-10-05", "d1": "2026-10-06"}))
    (tmp / "data1_pull_out" / "MANIFEST.txt").write_text("x")


def go(d):
    with contextlib.redirect_stdout(io.StringIO()) as o:
        rc = d.main()
    return rc, o.getvalue()


def rows(tmp, part):
    with gzip.open(tmp / "data1_cut2_out" / (part + "_NIFTY.csv.gz"), "rt") as f:
        return {(r["strike"], r["asof_ts"]): r for r in csv.DictReader(f)}


def finished_bar_only(d, tmp):
    plant(tmp); go(d); r = rows(tmp, "A")
    a = r[("25000", "2026-10-05 03:50:00+00")]            # 09:20 IST: the 09:19 bar, not the 09:20 bar
    assert (a["close"], a["oi"], a["bar_ts"]) == ("11", "110", "2026-10-05 03:49:00+00"), a
    assert r[("25000", "2026-10-05 03:55:00+00")]["close"] == "12"

def one_day_only(d, tmp):
    plant(tmp); go(d); r = rows(tmp, "A")
    assert r[("25000", "2026-10-06 03:50:00+00")]["close"] == "30"
    assert ("25100", "2026-10-06 03:50:00+00") not in r          # did not trade on the 6th
    assert ("25100", "2026-10-05 04:30:00+00") not in r          # 10:00 IST, before its first trade
    assert ("25100", "2026-10-05 04:35:00+00") in r

def grid(d, tmp):
    plant(tmp); go(d); a, c = rows(tmp, "A"), rows(tmp, "C")
    n = lambda r: sum(1 for k in r if k[0] == "25000" and k[1].startswith("2026-10-05"))
    assert n(c) == 72 and n(a) == 72 + 36, (n(a), n(c))
    assert ("25000", "2026-10-05 03:57:00+00") in a and ("25000", "2026-10-05 03:57:00+00") not in c
    assert a[("25000", "2026-10-05 10:00:00+00")]["close"] == "20"   # 15:30 IST

def count_mismatch(d, tmp):
    plant(tmp, recorded=99)
    try: go(d)
    except SystemExit as e: assert "recorded 99" in str(e); return
    assert False

def conflict(d, tmp):
    plant(tmp, BARS + [bar("09:19", 99, 110)])
    try: go(d)
    except SystemExit as e: assert "two different bars" in str(e); return
    assert False

def empty_oi(d, tmp):
    plant(tmp, BARS + [bar("11:00", 9, "")])
    try: go(d)
    except SystemExit as e: assert "empty close or OI" in str(e); return
    assert False

COPIES = [bar("09:15", 10, 100, vol=0), bar("09:16", 11, 110, vol=5), bar("09:17", 11, 110, vol=0), bar("09:18", 11, 110, vol=0),
          bar("09:22", 11, 115, vol=0), bar("09:23", 12, 120, vol=2), bar("09:15", 9, 90, day="2026-10-06", vol=0)]

def last_trade(d, tmp):
    plant(tmp, COPIES); go(d); r = rows(tmp, "A")
    a, b, c = (r[("25000", "2026-10-0" + x)] for x in ("5 03:50:00+00", "5 03:55:00+00", "6 03:50:00+00"))
    assert (a["bar_ts"], a["trade_ts"]) == ("2026-10-05 03:48:00+00", "2026-10-05 03:46:00+00"), a
    assert b["trade_ts"] == "2026-10-05 03:53:00+00" and c["trade_ts"] == "", c

def copies_counted(d, tmp):
    plant(tmp, COPIES); rc, o = go(d)
    assert "A NIFTY  front             7   71.4 %   price 0 of 3   OI 1 of 3" in o, o

def first_cut_differs(d, tmp):
    plant(tmp); go(d)
    (tmp / "data1_cut_out").mkdir()
    for p in (tmp / "data1_cut2_out").glob("*.gz"):
        t = gzip.decompress(p.read_bytes()).decode().splitlines()
        (tmp / "data1_cut_out" / p.name).write_bytes(gzip.compress(("\n".join(x.rpartition(",")[0] for x in t) + "\n").encode()))
    assert "every row the same" in go(d)[1]
    p = tmp / "data1_cut_out" / "C_SENSEX.csv.gz"; p.write_bytes(gzip.compress(gzip.decompress(p.read_bytes()).replace(b",11,110,", b",11,111,", 1)))
    try: go(d)
    except SystemExit as e: assert "differs from the first cut" in str(e); return
    assert False

def ranks_by_day(d, tmp):
    plant(tmp)
    for e, a, b in (("2026-10-13", "2026-10-05", "2026-10-06"), ("2026-10-27", "2026-10-05", "2026-10-06")):
        (tmp / (e + ".json")).write_text(json.dumps({"d0": a, "d1": b}))
    (tmp / "2026-10-06.json").write_text(json.dumps({"d0": "2026-10-05", "d1": "2026-10-06"}))
    f = d.ranks([str(tmp / (e + ".csv.gz")) for e in ("2026-10-06", "2026-10-13", "2026-10-27")])
    day = (1791171900 + 19800) // 86400            # 5 Oct 2026
    assert [f(e)(day) for e in ("2026-10-06", "2026-10-13", "2026-10-27")] == ["front", "next", "month-end"]

def clocks(d, tmp):
    e = d.epoch
    assert e("2026-10-05T03:45:00+00:00") == e("2026-10-05T03:45:00Z") == e("2026-10-05 03:45:00") == e("2026-10-05T09:15:00+05:30") == e("1791171900")


CELLS = [(finished_bar_only, "ts, asof - 60)", "ts, asof)"), (one_day_only, "(t + 19800) // 86400, [])", "0 * t + (min(bars) + 19800) // 86400, [])"),
         (grid, 'MARKS if part == "C" else ', ""), (count_mismatch, "if n != want:", "if False:"), (conflict, "if leg[t] != v:", "if False:"),
         (empty_oi, 'if x["oi"] == "" or x["close"] == "":\n                raise', 'if x["oi"] == "" or x["close"] == "":\n                continue\n                raise'),
         (last_trade, "if bars[t][2] > 0]", "]"), (copies_counted, "if v <= 0:", "if v < 0:"), (first_cut_differs, "if first is False:", "if False:"),
         (ranks_by_day, "x for x, (a, b, end)", "x[::-1] for x, (a, b, end)"),
         (clocks, "tzinfo=timezone.utc)", "tzinfo=IST)")]


def main():
    text, here, bad = SRC.read_text(encoding="utf-8"), os.getcwd(), 0
    for cell, old, new in CELLS:
        res = []
        assert text.count(old) == 1, (cell.__name__, text.count(old))
        for src in (text, text.replace(old, new)):
            with tempfile.TemporaryDirectory() as t:
                t = pathlib.Path(t); (t / "d.py").write_text(src, encoding="utf-8")
                sp = importlib.util.spec_from_file_location("d", t / "d.py"); d = importlib.util.module_from_spec(sp); sp.loader.exec_module(d)
                os.chdir(t)
                try: cell(d, t); res.append(True)
                except (AssertionError, KeyError): res.append(False)
                finally: os.chdir(here)
        good = res == [True, False]; bad += not good
        print("%-18s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-CUT", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
