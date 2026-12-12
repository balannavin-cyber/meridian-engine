#!/usr/bin/env python3
"""Cells and mutants for replay_situations.py (S110 build 1, stage 3). No database: the reader is a fake.

    python3 tests/test_replay_situations.py
"""

from __future__ import annotations

import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
SRC = (REPO / "replay_situations.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))
DAY = date(2026, 11, 19)                       # constructed data; not market data


def load(src=SRC):
    m = types.ModuleType("rs_under_test")
    m.__file__ = str(REPO / "replay_situations.py")
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def fake(day=DAY, front=None, skip=("10:05",), dup=("10:10",), spot_at=None, strikes=(24000, 24050, 24250, 24300, 24350), bad=None):
    """A day of runs every 5 min 09:15..15:25 at :06 past, minus `skip`; a second run in `dup` grid points."""
    front = front or (day + timedelta(days=5)).isoformat()
    runs, quotes, t, n = [], [], datetime.combine(day, time(9, 15, 6), IST), 0
    while t.time() < time(15, 30):
        hm = t.strftime("%H:%M")
        for extra in ([0, 120] if hm in dup else [0]):
            if hm in skip:
                continue
            n += 1
            rid, tt = f"run{n}", t + timedelta(seconds=extra)
            spot = (spot_at or {}).get(hm, 24020.0)
            for exp in (front, "2099-01-01"):
                runs.append({"expiry": exp, "run_id": rid + exp[:4], "ts": tt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.19349+00:00"),
                             "written_at": (tt + timedelta(seconds=14)).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.5+00:00"),
                             "spot": spot, "n": 10})
                for k in strikes:
                    b = 60.0 - (k - 24000) / 10 + (n % 3) * 0.5
                    if bad and bad == (hm, k):
                        b = 0
                    quotes.append({"run_id": rid + exp[:4], "expiry": exp, "strike": float(k), "bid": b, "ask": b + 0.1 if b else 1.0,
                                   "ltp": b, "oi": 100, "iv": 12.0, "hm": hm})
        t += timedelta(minutes=5)
    calls = []

    def read(sql):
        calls.append(sql)
        if "expiry_contract_stop" in sql:
            return [{"stop": "15:30:00", "close": "15:40:00"}]
        if "group by" in sql:
            return [dict(r) for r in runs]
        if "select distinct strike" in sql:
            rid = sql.split("run_id = '")[1].split("'")[0]
            return [{"strike": q["strike"]} for q in quotes if q["run_id"] == rid]
        want = {float(x) for x in sql.split("strike in (")[1].split(")")[0].split(",")}
        fr = sql.split("expiry_date = '")[1].split("'")[0]
        return [dict(q) for q in quotes if q["strike"] in want and q["expiry"] == fr]
    read.calls = calls
    return read


def cells(M) -> dict:
    c, P = {}, M.P
    b = M.build("NIFTY", DAY, time(9, 20), read=fake())
    cyc = {x["cycle_ts"].strftime("%H:%M"): x for x in b["cycles"]}
    # R1 grid: 09:15..15:40 every 5 min = 78 points; a run at 10:00:06 belongs to 10:00; a missing point has run None
    c["R1"] = (b["grid_points"] == 78 and list(cyc)[0] == "09:15" and list(cyc)[-1] == "15:40"
               and cyc["10:00"]["run"]["run_ts"].strftime("%H:%M:%S.%f") == "10:00:06.193490" and cyc["10:05"]["run"] is None
               and cyc["15:30"]["run"] is None and b["grid_points_with_run"] == 74)
    # R2 two runs in one grid point: the earliest is used and the extra is counted
    c["R2"] = b["extra_runs_in_a_grid_point"] == 1 and cyc["10:10"]["run"]["run_ts"].strftime("%M:%S") == "10:06"
    # R3 front expiry only; rows of the far expiry never enter
    c["R3"] = b["front"] == "2026-11-24" and all(x["run"] is None or x["run"]["expiry"] == "2026-11-24" for x in b["cycles"]) \
        and all(i["legs"][0]["expiry"] == "2026-11-24" for i in b["instruments"])
    # R4 selection rule G-3 from the selection run only: spot 24020 -> ATM 24000 (nearest; 24050 is farther); 1 % out = 24260.2 -> 24300 / 24350
    one, two = b["instruments"]
    c["R4"] = (one["selected_at"].strftime("%H:%M") == "09:20" and [str(x["strike"]) for x in one["legs"]] == ["24000.0"]
               and [(str(x["strike"]), x["side"]) for x in two["legs"]] == [("24300.0", "SHORT"), ("24350.0", "LONG")])
    # R5 selection does not read later runs: a different spot after selection changes nothing chosen
    later = M.build("NIFTY", DAY, time(9, 20), read=fake(spot_at={"09:25": 24290.0, "15:25": 23000.0}))
    c["R5"] = [i["legs"] for i in later["instruments"]] == [i["legs"] for i in b["instruments"]]
    tie = M.build("NIFTY", DAY, time(9, 20), read=fake(spot_at={"09:20": 24025.0}))
    c["R4"] = c["R4"] and str(tie["instruments"][0]["legs"][0]["strike"]) == "24000.0"       # tie -> lower strike
    # expected by reasoning: cycles 09:20..15:35 = 76; no run at 10:05, 15:30, 15:35 (runs end 15:25) = 3; 3 / 76 = 3.95 %
    # R6 the fold: Detected at 09:20, one run-missing cycle at 10:05, none before selection, Resolved at the session end
    rows = P.run_session(one, DAY, b["cycles"])
    s = M.summarise(rows)
    c["R6"] = (rows[0]["kind"] == "DETECTED" and rows[0]["cycle_ts"].strftime("%H:%M") == "09:20" and rows[-1]["kind"] == "RESOLVED"
               and rows[-1]["cycle_ts"].strftime("%H:%M") == "15:40" and s["no_price_reasons"] == {"RUN_MISSING": 3}
               and s["cycles_before_resolution"] == 76 and s["no_price_share_pct"] == "3.95" and s["runs_written_before_their_grid_point"] == 0
               and s["quote_unusable_share_of_cycles_with_run_pct"] == "0.00")
    # R7 a leg with no bid suspends that cycle with its own reason
    bq = M.build("NIFTY", DAY, time(9, 20), read=fake(bad=("11:00", 24000)))
    s2 = M.summarise(P.run_session(bq["instruments"][0], DAY, bq["cycles"]))
    c["R7"] = s2["no_price_reasons"] == {"RUN_MISSING": 3, "QUOTE_UNUSABLE": 1} \
        and s2["quote_unusable_share_of_cycles_with_run_pct"] == "1.37"          # 1 of 73 cycles that had a run (76 - 3)
    # R8 expiry day: the stop is 15:30 and the situation resolves there
    ex = M.build("NIFTY", DAY, time(9, 20), read=fake(front=DAY.isoformat()))
    r8 = P.run_session(ex["instruments"][0], DAY, ex["cycles"])
    c["R8"] = r8[-1]["cycle_ts"].strftime("%H:%M") == "15:30" and r8[-1]["facts"] == {"reason": "CONTRACT_STOPPED"} \
        and b["cycles"][0]["stop_ts"] is None
    # R9 reserved days are refused before any read; a listed free day and an earlier day are not
    def refused(sym, d):
        rd = fake(day=d)
        try:
            M.build(sym, d, time(9, 20), read=rd)
        except SystemExit as e:
            return "REFUSED" in str(e) and rd.calls == []
        return False
    c["R9"] = (refused("NIFTY", date(2026, 12, 14)) and refused("NIFTY", date(2026, 11, 27)) and refused("SENSEX", date(2026, 12, 9))
               and refused("NIFTY", date(2027, 1, 5)) and not refused("NIFTY", date(2026, 12, 9))
               and not refused("SENSEX", date(2026, 11, 27)) and not refused("NIFTY", date(2026, 11, 26)))
    # R10 read-only: every statement is a select through the given reader; the file never names a write verb or another client
    low = SRC.lower()
    c["R10"] = all(q.lstrip().lower().startswith("select") for q in _calls(M)) \
        and not any(w in low for w in ("insert into", "update public", "delete from", "supabase", "requests", "dotenv"))
    # R11 timestamps as the database prints them: 1 to 6 fraction digits, Z, +00, +00:00, +05:30, a space for T
    u = lambda h, mi, sec, us: datetime(2026, 11, 19, h, mi, sec, us, tzinfo=IST)  # noqa: E731
    try:
        naive_refused = M.ts("2026-11-19T04:10:07") is None
    except ValueError:
        naive_refused = True
    c["R11"] = (M.ts("2026-11-19T04:10:07.19349+00:00") == u(9, 40, 7, 193490) and M.ts("2026-11-19T04:10:07.1+00:00") == u(9, 40, 7, 100000)
                and M.ts("2026-11-19T04:10:07Z") == u(9, 40, 7, 0) and M.ts("2026-11-19 04:10:07.123456+00") == u(9, 40, 7, 123456)
                and M.ts("2026-11-19T09:40:07.5+05:30") == u(9, 40, 7, 500000) and M.ts("2026-11-18T23:10:07-05:00") == u(9, 40, 7, 0)
                and naive_refused)
    return c


def _calls(M):
    rd = fake()
    M.build("NIFTY", DAY, time(9, 20), read=rd)
    return rd.calls


MUTANTS = {
    "M1 a run is assigned to the next grid point": (("    return t.replace(minute=t.minute - t.minute % 5, second=0, microsecond=0)",
                                                     "    return t.replace(minute=t.minute - t.minute % 5, second=0, microsecond=0) + timedelta(minutes=5)"), ["R1"]),
    "M2 the latest run in a grid point is used": (("        if g in by_point:\n            extra += 1\n        else:\n            by_point[g] = r",
                                                   "        if g in by_point:\n            extra += 1\n        by_point[g] = r"), ["R2"]),
    "M3 the far expiry is taken as front": (("    front = min(r[\"expiry\"] for r in runs)", "    front = max(r[\"expiry\"] for r in runs)"), ["R3"]),
    "M4 a tie goes to the higher strike": (("    atm = min(listed, key=lambda k: (abs(k - spot), k))", "    atm = min(listed, key=lambda k: (abs(k - spot), -k))"), ["R4"]),
    "M5 selection uses the day's last run": (("    sel = by_point[sel_point]", "    sel = by_point[max(by_point)]"), ["R5"]),
    "M6 selection time ignored": (("    sel_point = next((g for g in points if g.time() >= select_at and g in by_point), None)",
                                   "    sel_point = next((g for g in points if g in by_point), None)"), ["R4", "R6"]),
    "M7 the stop applied on a non-expiry day": (("IST) if front == day.isoformat() else None", "IST) if True else None"), ["R6", "R8"]),
    "M11 the quote share is taken over all cycles": (("reasons[\"QUOTE_UNUSABLE\"] / (priced_or_not - reasons[\"RUN_MISSING\"]), 2))", "reasons[\"QUOTE_UNUSABLE\"] / priced_or_not, 2))"), ["R7"]),
    "M12 fraction digits read as a whole number of microseconds": (("microsecond=int((frac or \"\").ljust(6, \"0\") or 0))", "microsecond=int(frac or 0))"), ["R11"]),
    "M13 a negative zone read as positive": (("* (-1 if zone[0] == \"-\" else 1)", "* 1"), ["R11"]),
    "M8 reserved days not refused": (("    if day >= Q1R_FROM and day not in FREE_SINCE[symbol]:", "    if False:"), ["R9"]),
    "M9 an unlisted later day treated as free": (("    if day >= Q1R_FROM and day not in FREE_SINCE[symbol]:",
                                                  "    if date(2026, 12, 15) > day >= Q1R_FROM and day not in FREE_SINCE[symbol]:"), ["R9"]),
    "M10 the read happens before the refusal": (("    refuse_reserved(symbol, day)\n    lo = ", "    read('select 1')\n    refuse_reserved(symbol, day)\n    lo = "), ["R9"]),
}


def main() -> int:
    res = cells(load())
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC.count(old) == 1, f"{name}: anchor count {SRC.count(old)}"
        try:
            r = cells(load(SRC.replace(old, new)))
            hit = [c for c in named if not r[c]]
        except (Exception, SystemExit) as e:
            hit = [type(e).__name__]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != len(MUTANTS):
        print(f"REPLAY SITUATIONS FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"REPLAY SITUATIONS PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
