#!/usr/bin/env python3
"""SPOT-1: candles and what follows them, on hand-built five-minute bars.

Rule 0 -- what each cell would catch:
  C1  a session stored as true UTC is not moved to IST; a short or broken session is used
  C2  a 75-minute candle takes a bar of the next slot (rule 0a: the band uses the candle's own bars only)
  C3  the outcome reads a bar inside the candle; TAKEN OUT and CONTINUED are swapped for a red candle;
      a bar breaking both ends is assigned to one side
  C4  body bands or size groups cut at the wrong edge; size uses the candle itself or later candles
  C5  a look-ahead runs past held data or across a hole and is still counted
  C6  a week cut by the window, or holding a dropped session, is used; closed-through reads a candle that ended earlier
  C8  a column aliased "t" collides with the query wrapper's row alias and the read returns strings
  C7  the counts do not add up end to end on a built month; a day on or after the window end is read
"""
from __future__ import annotations

import sys
import types
from datetime import date, datetime, time, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_spot1 as S  # noqa: E402

SRC = (REPO / "run_spot1.py").read_text(encoding="utf-8")
MON = date(2026, 9, 7)


def day_rows(d, path=None, utc=False, skip=(), base=100.0):
    """75 bars for one session. path: {bar index: (o, h, l, c)}; other bars are flat at the last close."""
    rows, last = [], base
    for k in range(75):
        if k in skip:
            continue
        t = datetime.combine(d, time(9, 15)) + timedelta(minutes=5 * k)
        o, h, l, c = (path or {}).get(k, (last, last, last, last))
        last = c
        rows.append((t - S.SHIFT if utc else t, o, h, l, c))
    return rows


def setup(M, rows, end=date(2027, 1, 1)):
    good, dropped, eras = M.sessions_of(rows)
    stream, span, days = M.stream_of(good)
    by_kind, skipped = M.candles_of(stream, span, days, dropped, end)
    return good, dropped, eras, stream, span, days, by_kind, skipped


def cells(mod=None) -> list:
    M = mod or S
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def c1():
        rows = day_rows(MON) + day_rows(MON + timedelta(days=1), utc=True) + day_rows(MON + timedelta(days=2), skip=range(60, 75)) \
            + day_rows(MON + timedelta(days=3), skip=(5, 6, 7, 8)) + day_rows(MON + timedelta(days=4), skip=(5, 6, 7))
        good, dropped, eras = M.sessions_of(rows)
        tue = good.get(MON + timedelta(days=1), [])
        ok = (sorted(good) == [MON, MON + timedelta(days=1), MON + timedelta(days=4)] and eras == {"IST": 2, "UTC": 1}
              and tue and tue[0][0].time() == time(9, 15) and tue[-1][0].time() == time(15, 25) and len(dropped) == 2)
        return ok, "a UTC-stored session lands on 09:15 to 15:25; 71 bars and a missing 15:25 are dropped; 72 bars are kept"
    cell("C1", c1)

    def c2():
        path = {0: (100, 101, 100, 101), 14: (101, 104, 101, 104), 15: (104, 120, 104, 120), 8: (101, 101, 99, 99.5), 9: (99.5, 130, 99.5, 101)}
        *_, by_kind, _ = setup(M, day_rows(MON, path))
        first, f45 = by_kind["75m"][0], by_kind["F45"][0]
        ok = (first["h"] == 130 and first["c"] == 104 and first["b"] - first["a"] == 15 and by_kind["75m"][1]["o"] == 104
              and f45["b"] - f45["a"] == 9 and f45["c"] == 99.5 and f45["h"] == 101 and len(by_kind["75m"]) == 5 and by_kind["D"][0]["h"] == 130)
        return ok, "the first candle ends with its 15th bar; the first 45 minutes end with the 09:55 bar"
    cell("C2", c2)

    def c3():
        green = {0: (100, 110, 100, 110), 14: (110, 110, 99, 110), 16: (110, 111, 110, 110)}          # low broken inside the candle only
        red = {0: (110, 110, 100, 100), 16: (100, 111, 100, 100)}
        both = {0: (100, 110, 100, 110), 16: (110, 112, 90, 110)}
        late = {0: (100, 110, 100, 110), 20: (110, 110, 99.5, 110), 30: (110, 115, 110, 110)}
        out = []
        for p in (green, red, both, late, {0: (100, 110, 100, 110)}):
            *_, stream, span, days, by_kind, _ = setup(M, day_rows(MON, p))
            c = by_kind["75m"][0]
            out.append(M.first_break(c, stream, c["b"], span[MON][1]))
        try:
            M.first_break(c, stream, c["b"] - 1, span[MON][1])
            guard = False
        except AssertionError:
            guard = True
        return out == ["CONTINUED", "TAKEN_OUT", "SAME_BAR", "TAKEN_OUT", "NEITHER"] and guard, "which end goes first, read only after the candle"
    cell("C3", c3)

    def c4():
        mk = lambda o, h, l, c: {"o": o, "h": h, "l": l, "c": c}                       # noqa: E731
        bands = [M.band_of(M.body_share(mk(0, 100, 0, x))) for x in (24.9, 25, 74.9, 75, 85, 94.9, 95, 100)]
        cands = [{"slot": None, "h": 10.0, "l": 0.0} for _ in range(20)] + [{"slot": None, "h": 7.4, "l": 0.0}, {"slot": None, "h": 7.5, "l": 0.0},
                                                                             {"slot": None, "h": 12.5, "l": 0.0}, {"slot": None, "h": 1000.0, "l": 0.0}]
        M.add_sizes(cands)
        ok = (bands == ["<25", "25-50", "50-75", "75-85", "85-95", "85-95", ">=95", ">=95"] and M.body_share(mk(5, 5, 5, 5)) is None
              and [c["size"] for c in cands[18:]] == [None, None, "small", "usual", "large", "large"] and M.colour_of(mk(1, 2, 0, 1)) is None)
        return ok, "six bands at their edges; size against the 20 candles before, never itself"
    cell("C4", c4)

    def c5():
        ds = [MON + timedelta(days=k) for k in (0, 1, 2, 3, 4, 14, 15)]              # a hole after the first Friday
        rows = sum((day_rows(d, {0: (100, 110, 100, 110)}) for d in ds), [])
        *_, stream, span, days, by_kind, _ = setup(M, rows)
        pos = {d: i for i, d in enumerate(days)}
        o = lambda c: M.outcomes_of(c, stream, span, days, pos, by_kind)             # noqa: E731
        d0, d3, d4, d5, d6 = (by_kind["D"][k] for k in (0, 3, 4, 5, 6))
        ok = (set(o(d0)) == {"1 session", "2 sessions", "3 sessions"} and set(o(d3)) == {"1 session"} and o(d4) == {} and o(d6) == {}
              and set(o(d5)) == {"1 session"} and set(o(by_kind["75m"][4])) == {"to next session end"}
              and set(o(by_kind["75m"][20])) == {"same session"} and set(o(by_kind["F45"][0])) == {"same session", "to next session end"}
              and all(v == ("NEITHER", False) for v in o(d0).values()))
        return ok, "a look-ahead past the data or across a hole is left out, not counted as NEITHER"
    cell("C5", c5)

    def c6():
        ds = [MON + timedelta(days=k) for k in range(-3, 19) if (MON + timedelta(days=k)).weekday() < 5]      # Fri 4 Sep .. Fri 25 Sep
        rows = []
        for d in ds:
            rows += day_rows(d, skip=range(60, 75)) if d == MON + timedelta(days=9) else day_rows(d, {0: (100, 110, 100, 110)} if d == MON else None)
        *_, dropped, eras, stream, span, days, by_kind, skipped = (None,) + setup(M, rows, end=date(2026, 9, 25))
        weeks = [c["day"] for c in by_kind["W"]]
        w = by_kind["W"][0]
        a = {"kind": "W", "o": 100, "c": 110, "h": 110, "l": 100, "b": 10}
        ok = (weeks == [MON] and skipped == {"cut by the window": 1, "holds a dropped session": 1, "first week held": 1} and w["b"] - w["a"] == 375
              and M.closed_through(a, [99.0]) and not M.closed_through(a, [100.0, 111.0]) and M.closed_through(dict(a, o=110, c=100), [111.0]))
        return ok, "only whole weeks inside the window with every session held; closed through means beyond the other end"
    cell("C6", c6)

    def c7():
        ds = [MON + timedelta(days=k) for k in range(0, 60) if (MON + timedelta(days=k)).weekday() < 5]
        rows = []
        for n, d in enumerate(ds):
            up = n % 3 != 0
            p = {}
            for k in range(75):
                o = 100 + (k if up else -k) * 0.2 + (n % 5)
                c = o + (0.2 if up else -0.2)
                p[k] = (o, max(o, c) + (0.3 if k % 7 == 0 else 0), min(o, c) - (0.3 if k % 11 == 0 else 0), c)
            rows += day_rows(d, p)
        fake = types.SimpleNamespace(psql_json=None, refuse_reserved=lambda s, d: None, ts=None)
        x1 = types.SimpleNamespace(WINDOW_END={"NIFTY": str(ds[-1])})
        old = {k: sys.modules.get(k) for k in ("replay_situations", "run_x1_put_wall")}
        sys.modules.update({"replay_situations": fake, "run_x1_put_wall": x1})
        try:
            def read(sql):
                if "data_contamination_ranges" in sql:
                    return []
                return [{M.LABEL: t.strftime("%Y-%m-%d %H:%M"), "o": o, "h": h, "l": l, "c": c} for t, o, h, l, c in rows if f"'{t.date()} 00:00+00'" <= sql.split("bar_ts < timestamptz ")[1][:18] and sql.split("bar_ts >= timestamptz ")[1][:18] <= f"'{t.date()} 00:00+00'"]
            res = M.build("NIFTY", read)
        finally:
            for k, v in old.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
        text = "\n".join(M.report(res))
        ok = (all(g for _, g in M.checks(res)) and res["days"][-1] == ds[-2] and len(res["days"]) == len(ds) - 1 and "DEFECT CHECK" in text
              and sum(v["n"] for k, v in res["cells"].items() if k[0] == "D" and k[1] == "1 session" and k[2] == "all" and k[5] == "B") == len(ds) - 2)
        return ok, "a built two months: every check YES, the window end is not read, each day's candle is counted once"
    cell("C7", c7)

    def c8():
        seen = []

        def read(sql):
            seen.append(sql)
            return [{M.LABEL: "2026-09-07 09:15", "o": 1, "h": 2, "l": 1, "c": 2}] if len(seen) == 1 else []
        rows = M.read_rows("NIFTY", MON, MON + timedelta(days=40), read)
        wrapped = [f"SELECT jsonb_agg(t) FROM ({q}) t" for q in seen]
        ok = (len(rows) == 1 and rows[0][0] == datetime(2026, 9, 7, 9, 15) and len(seen) == 2
              and not any(" as t," in q or " as t " in q for q in seen) and all("jsonb_agg(t)" in w for w in wrapped))
        return ok, "no column is named t, so the wrapper returns rows and not one column (the box failure of 20 Dec)"
    cell("C8", c8)
    return res


MUTANTS = [
    ("the time column is named t again", 'LABEL = "label" ', 'LABEL = "t" ', "C8"),
    ("a UTC-stored session is left where it is", '            bars, era = [(b[0] + SHIFT,) + b[1:] for b in bars], "UTC"', '            bars, era = bars, "UTC"', "C1"),
    ("71 bars are enough", "MIN_BARS = 72 ", "MIN_BARS = 60 ", "C1"),
    ("a candle takes the next slot's first bar", '            out["75m"].append(candle(stream, cuts[k], cuts[k + 1], "75m", d, slot=k))', '            out["75m"].append(candle(stream, cuts[k], min(cuts[k + 1] + 1, b), "75m", d, slot=k))', "C2"),
    ("the first 45 minutes include the 10:00 bar", "F45_END = time(10, 0)", "F45_END = time(10, 5)", "C2"),
    ("the outcome reads the candle's last bar", '        put("same session", c["b"], end_today, same)', '        put("same session", c["b"] - 1, end_today, same)', "C5"),
    ("the look-ahead guard is gone and a bar inside counts", '    assert a >= c["b"], "a look-ahead may not start inside the candle"', "    pass", "C3"),
    ("red candles are scored as green", '            return "CONTINUED" if up == green else "TAKEN_OUT"', '            return "CONTINUED" if up else "TAKEN_OUT"', "C3"),
    ("a bar breaking both ends is called taken out", '            return "SAME_BAR"', '            return "TAKEN_OUT"', "C3"),
    ("a band edge belongs to the band below", "    return BANDS[sum(1 for e in BAND_EDGES if share >= e)]", "    return BANDS[sum(1 for e in BAND_EDGES if share > e)]", "C4"),
    ("size counts the candle itself", '        past.append(c["h"] - c["l"])', "        pass", "C4"),
    ("a hole is looked across", "all((days[k + 1] - days[k]).days <= MAX_GAP_DAYS for k in range(i, j))", "True", "C5"),
    ("a look-ahead may run past the data", "    return 0 <= i and j < len(days) and all(", "    return 0 <= i and all(", "C5"),
    ("a week cut by the window is used", "        if wk + timedelta(days=4) >= end_excl:", "        if False:", "C6"),
    ("touching the other end is closing through it", '    return any((x < c["l"]) if green else (x > c["h"]) for x in closes)', '    return any((x <= c["l"]) if green else (x >= c["h"]) for x in closes)', "C6"),
    ("the window end is read", '    rows = [r for r in read_rows(symbol, READ_FROM, end_excl, read) if r[0].date() < end_excl]', '    rows = [r for r in read_rows(symbol, READ_FROM, end_excl + timedelta(days=1), read)]', "C7"),
]


def main() -> int:
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, old, new, cell in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC.count(old)}")
            continue
        m = types.ModuleType("run_spot1_under_test")
        m.__file__ = str(REPO / "run_spot1.py")
        exec(compile(SRC.replace(old, new), "run_spot1.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"SPOT1 {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
