#!/usr/bin/env python3
"""READ-2 stage 1: the table of what was known at every 5-minute moment (the thirteen weeks).

Rule 0 -- what each cell would catch:
  K  a reading stamped after its moment, stored after its moment, older than 15 minutes or with no stored-at time is
     used; LATE and MISSING are confused; an older known row is not preferred over a newer late one
  S  an index price after the moment is used; the day's high and low see the whole day; the first-45-minute candle is
     read before 10:00 or on too few points; the grid is not 09:20 to 15:10; sessions left counts today or a closed day
  C  a change is taken against a later row, the wrong row or the same day's close; a per cent change is a difference;
     open interest at a strike is compared across two strikes; the four futures cases are mislabelled
  T  the whole table on a planted database: each family's reading and age; another expiry's rows; the wall's open
     interest on the wrong leg; an expired contract read as the near one; the unit from the wrong day; a bar known
     at its own start; nothing after a moment changes an earlier row; reserved days and the window end are refused;
     a column aliased t; a query that asks for a day on or after the window's end
"""
from __future__ import annotations

import math
import re
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_read2_stage1 as S  # noqa: E402

SRC = (REPO / "run_read2_stage1.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))
D1, D2 = date(2026, 9, 7), date(2026, 9, 8)
WK, WK2 = "2026-09-08", "2026-09-15"
PRIOR = [date(2026, 8, 24) + timedelta(days=i) for i in range(12) if (date(2026, 8, 24) + timedelta(days=i)).weekday() < 5]
NEAR, NEXT, FAR, DEAD = "2026-09-29", "2026-10-27", "2026-11-24", "2026-09-01"
POISON = 777.0


def at(d: date, hm: str, sec: int = 0) -> datetime:
    return datetime.combine(d, time.fromisoformat(hm), IST) + timedelta(seconds=sec)


def mins(t: datetime) -> int:
    return t.hour * 60 + t.minute


def spot_fn(t: datetime) -> float:
    return 25000.0 + 7.0 * (t.date() - date(2026, 8, 24)).days + 0.3 * (mins(t) - 555) + 20.0 * math.sin(mins(t) / 17.0)


def net_fn(t):
    return 100.0 * math.sin(mins(t) / 40.0) + 3.0 * (t.date() == D2)


def peak_fn(t):
    return 25000.0 + 50.0 * ((mins(t) // 30) % 3)


def call_peak_fn(t):
    return 25300.0 if mins(t) < 720 else 25350.0


def oi_fn(t, strike):
    return strike / 10.0 + mins(t), strike / 20.0 + 2.0 * mins(t)            # (call, put)


def bar_fn(t, e):
    return {NEAR: (spot_fn(t) + 15.0, 200000.0 - 4.0 * mins(t)), NEXT: (spot_fn(t) + 40.0, 50000.0 + 6.0 * mins(t)),
            FAR: (spot_fn(t) + 70.0, 900.0), DEAD: (1.0, 5.0)}[e]


def five(d: date, a: str = "09:15", b: str = "15:25") -> list:
    out, t = [], at(d, a)
    while t <= at(d, b):
        out.append(t)
        t += timedelta(minutes=5)
    return out


def one(d: date) -> list:
    return [at(d, "09:15") + timedelta(minutes=i) for i in range(375)]


class DB:
    """A planted database. Every value stamped or stored after `cut` is shifted, so a row at or before `cut` that
    changes has read something it could not have known."""

    def __init__(self, cut: datetime = None, board_days=(D2,), bars: bool = True, late_board: bool = False):
        self.cut, self.board_days, self.bars, self.late_board, self.seen = cut, board_days, bars, late_board, []

    def p(self, v, *stamps):
        return v + POISON if self.cut is not None and any(s is not None and s > self.cut for s in stamps) else v

    def stored_of(self, t: datetime):
        if t == at(D1, "11:00"):
            return t + timedelta(minutes=40)
        if t == at(D1, "13:00"):
            return None
        return t + timedelta(minutes=5, seconds=10)

    def read(self, q: str) -> list:
        self.seen.append(q)
        m = re.search(r"ts >= timestamptz '(\d{4}-\d{2}-\d{2}) 00:00\+05:30' and ts < timestamptz '(\d{4}-\d{2}-\d{2}) 00:00\+05:30'", q)
        lo, hi = (date.fromisoformat(m.group(1)), date.fromisoformat(m.group(2))) if m else (date(2000, 1, 1), date(2100, 1, 1))
        days = [d for d in PRIOR + [D1, D2] if lo <= d < hi]
        ids = set(re.findall(r"'(\d{4}-\d{2}-\d{2}\|\d{2}:\d{2}\|\d{4}-\d{2}-\d{2})'", q))
        iso = lambda t: None if t is None else t.isoformat()                                    # noqa: E731
        if "trading_calendar" in q:
            return [{"d": "2026-09-09"}]
        if "data_contamination_ranges" in q:
            return [{"id": 41, "a": iso(at(D2, "09:00")), "b": iso(at(D2, "16:00")), "tables": ["option_chain_snapshots"], "symbols": ["NIFTY"]},
                    {"id": 42, "a": iso(at(D1, "09:00")), "b": iso(at(D1, "16:00")), "tables": ["option_chain_snapshots"], "symbols": ["SENSEX"]}]
        if "market_spot_snapshots" in q:
            out = []
            for d in days:
                for t in (one(d) if d in (D1, D2) else five(d, "09:15", "15:15")):
                    out.append({"ts": iso(t), "spot": self.p(spot_fn(t), t)})
                out.append({"ts": iso(at(d, "08:50")), "spot": 1.0})                            # an off-hours point
            return out
        if "india_vix_history" in q:
            return [{"d": d.isoformat(), "v": 11.0 + 0.1 * i} for i, d in enumerate(PRIOR + [D1])]
        if "gex_run_v2" in q:
            return [{"run_id": f"{d}|{t:%H:%M}|{e}", "ts": iso(t), "expiry": e, "spot": spot_fn(t), "run_net": net_fn(t), "top": 0.14, "hhi": 0.05}
                    for d in days if d in (D1, D2) for t in five(d) for e in (WK, WK2)]
        if "gex_strike_v2" in q and "array_agg" in q:
            out = []
            for rid in sorted(ids):
                d, hm, e = rid.split("|")
                t = at(date.fromisoformat(d), hm)
                st = self.stored_of(t)
                z = lambda v: self.p(v, t, st)                                                  # noqa: E731
                if e != WK:
                    out.append({"run_id": rid, "net": 9e9, "absnet": 9e9, "oi_put": 9e9, "oi_call": 9e9, "peak": 9e9, "put_peak": 9e9,
                                "put_peak_oi": 9e9, "call_peak": 9e9, "call_peak_oi": 9e9})
                elif t != at(D2, "14:00"):                                                      # one run with no in-band rows
                    out.append({"run_id": rid, "net": z(net_fn(t)), "absnet": 400.0, "oi_put": z(50000.0 + 3 * mins(t)), "oi_call": z(60000.0 - mins(t)),
                                "peak": z(peak_fn(t)), "put_peak": 24800.0, "put_peak_oi": z(1000.0 + mins(t)), "call_peak": call_peak_fn(t),
                                "call_peak_oi": z(2000.0 + 2 * mins(t))})
            return out
        if "gex_strike_v2" in q:
            strikes = [float(x) for x in re.search(r"strike in \(([^)]*)\)", q).group(1).split(",")]
            out = []
            for rid in sorted(ids):
                d, hm, e = rid.split("|")
                t = at(date.fromisoformat(d), hm)
                for k in strikes:
                    c, pu = oi_fn(t, k)
                    out.append({"run_id": rid, "strike": k, "oi_call": self.p(c, t, self.stored_of(t)), "oi_put": self.p(pu, t, self.stored_of(t))})
            return out
        if "gex_strike_snapshots" in q:
            return [{"run_id": rid, "stored": iso(self.stored_of(at(date.fromisoformat(rid.split("|")[0]), rid.split("|")[1])))} for rid in sorted(ids)]
        if "gex_cycle_history" in q:
            out = []
            for d in days:
                if d not in self.board_days:
                    continue
                for t in five(d):
                    c = t + (timedelta(minutes=30) if self.late_board else timedelta(seconds=20))
                    out.append({"ts": iso(t), "created_at": iso(c), "e": WK, "flip": self.p(24950.0, t, c), "pin": self.p(25000.0 if mins(t) < 660 else 25050.0, t, c),
                                "conc": 0.2, "pw": self.p(24800.0, t, c), "cw": self.p(call_peak_fn(t), t, c)})
                    out.append({"ts": iso(t), "created_at": iso(t), "e": WK2, "flip": 1.0, "pin": 99999.0, "conc": 0.9, "pw": 1.0, "cw": 99999.0})
            return out
        if "expiry_contract_stop" in q:
            return [{"stop": "15:30:00"}]
        if "option_chain_snapshots" in q:
            out = []
            for rid in sorted(ids):
                d, hm, e = rid.split("|")
                t = at(date.fromisoformat(d), hm)
                if e != WK or (t.date() == D1 and t < at(D1, "09:30")):
                    continue
                c = t + timedelta(seconds=30)
                sp, F = spot_fn(t), spot_fn(t) + 12.0
                for k in range(int(sp * 0.99 // 50 + 1) * 50, int(sp * 1.01) + 1, 50):
                    tv = max(5.0, 80.0 - 0.1 * abs(k - F))
                    for typ, mid in (("CE", max(F - k, 0.0) + tv), ("PE", max(k - F, 0.0) + tv)):
                        mid = self.p(mid, t, c)
                        out.append({"run_id": rid, "strike": k, "option_type": typ, "bid": round(mid - 0.05, 4), "ask": round(mid + 0.05, 4), "created_at": iso(c)})
            return out
        if "gamma_metrics" in q:
            return [{"ts": iso(t), "vix": self.p(12.0 + 0.01 * mins(t), t, t + timedelta(minutes=5)), "created_at": iso(t + timedelta(minutes=5))}
                    for d in days if d in (D1, D2) for t in five(d)]
        if "futures_oi_eod" in q:
            out = []
            for i, d in enumerate(PRIOR + [D1]):
                px = 25100.0 + 5 * i if d != D1 else 24000.0
                out += [{"d": d.isoformat(), "e": NEAR, "px": px, "oi": 1000000 + 1000 * i}, {"d": d.isoformat(), "e": NEXT, "px": px + 30, "oi": 5}]
            return out
        if "index_futures_snapshots" in q:
            return [{"ts": iso(t), "created_at": iso(t), "e": e, "b": self.p(b0 + 0.0001 * mins(t), t)}
                    for d in days if d in (D1, D2) for t in five(d) for e, b0 in ((NEAR, 0.10), (NEXT, 0.50), (DEAD, 9.9))]
        if "fyers_futures_bars_1m" in q:
            if not self.bars:
                return []
            return [{"ts": iso(t), "e": e, "px": self.p(bar_fn(t, e)[0], t + timedelta(minutes=1)), "oi": self.p(bar_fn(t, e)[1], t + timedelta(minutes=1))}
                    for d in days if d in (D1, D2) for t in one(d) for e in (NEAR, NEXT, FAR, DEAD) if not (e == FAR and mins(t) < 700)]
        if "market_breadth_intraday" in q:
            return [{"ts": iso(t), "adv": self.p(700.0 + mins(t) % 37, t), "dec": 600.0, "score": 55.0, "regime": "BULLISH"} for d in days if d in (D1, D2) for t in five(d)]
        raise AssertionError("unexpected query: " + q[:90])


def near(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


def cells(M=S, only=None):
    res = []

    def cell(name, fn):
        if only is not None and name != only:
            return
        try:
            ok, note = fn()
        except SystemExit as ex:
            ok, note = False, f"exited: {ex}"
        except Exception as ex:  # a mutant may raise
            ok, note = False, f"raised {type(ex).__name__}: {ex}"
        res.append((name, bool(ok), note))

    def k():
        T = at(D1, "10:00")
        row = lambda hm, st, v=1: {"ts": at(D1, hm), "stored": None if st is None else at(D1, st), "v": v}     # noqa: E731
        nk = M.newest_known
        a, b, c = row("09:50", "09:55", 1), row("09:55", "10:00", 2), row("10:00", "10:00", 3)
        ok = nk([a, b, c], T) == (c, 0) and nk([c, a, b], T) == (c, 0)
        ok = ok and nk([a, b, row("10:00", "10:01", 3)], T) == (b, 5)                       # the newest is late: the older known one
        ok = ok and nk([a, row("10:05", "09:00", 9)], T) == (a, 10)                          # stamped after the moment
        ok = ok and nk([row("09:45", "09:46")], T)[1] == 15 and nk([row("09:44", "09:45")], T) == (None, "MISSING")
        ok = ok and nk([row("09:55", "10:01"), row("09:50", "10:02")], T) == (None, "LATE") and nk([], T) == (None, "MISSING")
        ok = ok and nk([row("09:55", None)], T) == (None, "LATE") and nk([row("09:55", "09:59"), row("09:58", None)], T)[0]["ts"] == at(D1, "09:55")
        ok = ok and nk([row("09:00", "09:01")], T, timedelta(hours=7))[1] == 60 and nk([row("10:00", "10:00")], T)[1] == 0
        ok = ok and M.MAX_AGE == timedelta(minutes=15) and M.BAR_KNOWN_AFTER == timedelta(minutes=1)
        calls = []

        def flaky(sql):
            calls.append(sql)
            if len(calls) < 3:
                raise RuntimeError("dropped")
            return [1]
        ok = ok and M.patient(flaky, 3, 0.0)("q") == [1] and len(calls) == 3
        calls.clear()
        try:
            M.patient(lambda q: (_ for _ in ()).throw(RuntimeError("down")), 2, 0.0)("q")
            ok = False
        except RuntimeError:
            pass
        return ok, "at or before the moment, stored by the moment, at most 15 minutes old; LATE against MISSING"
    cell("K", k)

    def s():
        times = [at(D1, "09:15") + timedelta(minutes=i) for i in range(60)]
        vals = [100.0 + i for i in range(60)]
        vals[5], vals[50] = 500.0, 1.0
        path = (times, vals)
        sa = M.spot_at
        ok = sa(path, at(D1, "09:20", 30)) == 500.0 and sa(path, at(D1, "09:19", 59)) == 104.0 and sa(path, at(D1, "09:14")) is None
        ok = ok and sa(path, at(D1, "10:16")) == 159.0 and sa(path, at(D1, "10:16", 1)) is None and sa(None, at(D1, "10:00")) is None
        ok = ok and M.so_far(path, at(D1, "09:18")) == (100.0, 103.0, 100.0) and M.so_far(path, at(D1, "09:30")) == (100.0, 500.0, 100.0)
        ok = ok and M.so_far(path, at(D1, "10:10")) == (100.0, 500.0, 1.0) and M.so_far(path, at(D1, "09:00")) == (None, None, None)
        f = lambda T, p=path: M.f45_of(p, at(D1, "09:15"), at(D1, "10:00"), T)                # noqa: E731
        ok = ok and f(at(D1, "09:55")) == "NOT_FORMED" and f(at(D1, "10:00")) == "GREEN" and f(at(D1, "15:10")) == "GREEN"
        down = (times, [200.0 - i for i in range(60)])
        ok = ok and f(at(D1, "10:00"), down) == "RED" and f(at(D1, "10:00"), (times[:29], vals[:29])) == "NONE" and f(at(D1, "10:00"), None) == "NONE"
        ok = ok and f(at(D1, "10:30"), (times, [7.0] * 60)) == "NONE"
        late = (times[:44] + [at(D1, "10:20")], [100.0 + i for i in range(44)] + [1.0])        # a point after 10:00 is not the candle's close
        ok = ok and f(at(D1, "10:30"), late) == "GREEN"
        g = M.grid(D1, IST)
        ok = ok and len(g) == 71 and g[0] == at(D1, "09:20") and g[-1] == at(D1, "15:10") and g[1] - g[0] == timedelta(minutes=5)
        sl = M.sessions_left
        ok = ok and sl(D1, D2, set()) == 1 and sl(D2, D2, set()) == 0 and sl(date(2026, 9, 4), D2, set()) == 2 and sl(date(2026, 9, 3), D2, {D1}) == 2
        ok = ok and sl(date(2026, 9, 3), date(2026, 9, 10), {date(2026, 9, 9)}) == 4
        return ok, "the index at or before the moment; high and low so far; the 45-minute candle; 71 points; sessions left"
    cell("S", s)

    def c():
        d = M.delta
        ok = d(5.0, 3.0, "abs") == 2.0 and near(d(110.0, 100.0, "pct"), 10.0) and d(1.0, None, "abs") is None and d(None, 1.0, "pct") is None
        ok = ok and d(5.0, 0.0, "pct") is None and d(5.0, -1.0, "pct") is None and d(-2.0, 3.0, "abs") == -5.0
        rows = [{"x": float(i * i) if i != 2 else None, "k": 1 if i < 10 else 2, "oi": 100.0 + i} for i in range(14)]
        prev = {"x": 1000.0, "k": 1, "oi": 50.0}
        M.add_changes(rows, prev, "x", "abs")
        M.add_changes(rows, prev, "oi", "pct", "k")
        r = rows[13]
        ok = ok and r["x_d15"] == 169.0 - 100.0 and r["x_d30"] == 169.0 - 49.0 and r["x_d60"] == 169.0 - 1.0 and r["x_dopen"] == 169.0 and r["x_dprev"] == 169.0 - 1000.0
        ok = ok and rows[0]["x_d15"] is None and rows[0]["x_dopen"] == 0.0 and rows[2]["x_dopen"] is None and rows[5]["x_d15"] is None and rows[3]["x_d15"] == 9.0
        ok = ok and rows[11]["x_d60"] is None and rows[12]["x_d60"] == 144.0
        ok = ok and near(rows[9]["oi_d15"], (109.0 / 106.0 - 1) * 100) and rows[10]["oi_d15"] is None and rows[13]["oi_d15"] is not None
        ok = ok and rows[13]["oi_dopen"] is None and near(rows[9]["oi_dopen"], 9.0) and near(rows[9]["oi_dprev"], 118.0) and rows[10]["oi_dprev"] is None
        slow = [{"x": None}, {"x": 5.0}, {"x": 8.0}]                                         # the day's first reading is the first KNOWN one
        M.add_changes(slow, None, "x")
        ok = ok and slow[0]["x_dopen"] is None and slow[1]["x_dopen"] == 0.0 and slow[2]["x_dopen"] == 3.0
        blank = [{"x": None} for _ in range(4)]
        M.add_changes(blank, None, "x")
        ok = ok and all(v is None for b in blank for k, v in b.items() if k != "x") and len(blank[0]) == 6
        h = [{"p": v} for v in (None, 7, 7, 8, 8, 8, None, 8)]
        M.add_held(h, "p", "n")
        ok = ok and [x["n"] for x in h] == [0, 1, 2, 1, 2, 3, 0, 1]
        q = M.quadrant
        ok = ok and (q(1.0, 2.0), q(-1.0, 2.0), q(1.0, -2.0), q(-1.0, -2.0)) == ("LONG_BUILD", "SHORT_BUILD", "SHORT_COVER", "LONG_UNWIND")
        ok = ok and q(0.0, 1.0) == "FLAT" and q(1.0, 0.0) == "FLAT" and q(None, 1.0) is None and q(1.0, None) is None
        ok = ok and M.in_units(10.0, 4.0) == 2.5 and M.in_units(None, 4.0) is None and M.in_units(1.0, None) is None and M.in_units(1.0, 0.0) is None
        return ok, "changes over 15, 30, 60 minutes, since the first reading and the previous session; one strike; the four cases"
    cell("C", c)

    def t():
        import replay_situations as RS
        import run_x1_put_wall as X1
        from merdian_compute.situations import readsheet as R
        quiet = lambda m: None                                                                # noqa: E731
        span = (D1, date(2026, 9, 9))
        db = DB()
        res = M.build("NIFTY", db.read, span, quiet)
        rows = res["rows"]
        by = {(r["day"], r["hm"]): r for r in rows}
        g = lambda d, hm: by[(d.isoformat(), hm)]                                             # noqa: E731
        ok = len(rows) == 142 and all(good for _, good in M.checks(res)) and len(M.checks(res)) == 5
        ok = ok and [r["hm"] for r in rows[:71]] == [x.strftime("%H:%M") for x in M.grid(D1, IST)]
        # the index, the unit and the day's context
        r = g(D1, "10:00")
        u1 = R.unit(spot_fn(at(D1, "10:00")), 11.0 + 0.1 * 9)                                   # the close of 4 Sep, the last completed session
        ok = ok and near(r["spot"], spot_fn(at(D1, "10:00"))) and near(r["unit"], u1) and r["week"] == WK and r["left"] == 1 and not r["expiry_day"]
        ok = ok and g(D2, "10:00")["left"] == 0 and g(D2, "10:00")["expiry_day"] and near(g(D2, "10:00")["unit"], R.unit(spot_fn(at(D2, "10:00")), 11.0 + 0.1 * 10))
        ok = ok and near(r["ret_open_u"], (spot_fn(at(D1, "10:00")) - spot_fn(at(D1, "09:15"))) / u1)
        ok = ok and near(r["ret_30_u"], (spot_fn(at(D1, "10:00")) - spot_fn(at(D1, "09:30"))) / u1) and g(D1, "09:20")["ret_15_u"] is None
        day_pts = [spot_fn(x) for x in one(D1) if x <= at(D1, "10:00")]
        ok = ok and near(r["range_u"], (max(day_pts) - min(day_pts)) / u1) and near(r["from_high_u"], (max(day_pts) - day_pts[-1]) / u1)
        ok = ok and near(g(D2, "09:20")["ret_prev_u"], (spot_fn(at(D2, "09:20")) - spot_fn(at(D1, "15:10"))) / g(D2, "09:20")["unit"])
        ok = ok and near(g(D2, "09:20")["gap_u"], (spot_fn(at(D2, "09:15")) - spot_fn(at(D1, "15:10"))) / g(D2, "09:20")["unit"])
        ok = ok and g(D1, "09:55")["f45"] == "NOT_FORMED" and r["f45"] == ("GREEN" if spot_fn(at(D1, "09:59")) > spot_fn(at(D1, "09:15")) else "RED")
        ok = ok and r["ret_5d_pct"] is not None and r["range_pos_10d"] is not None and r["rv"] is not None and r["defect"] == [] and g(D2, "10:00")["defect"] == [41]
        # gamma: the run stamped ten minutes back is the newest stored one
        ok = ok and g(D1, "09:20")["g_st"] == "LATE" and g(D1, "09:20").get("g_rs") is None and r["g_st"] == "OK" and r["g_age"] == 10
        ok = ok and near(r["g_rs"], net_fn(at(D1, "09:50")) / 400.0) and r["g_sign"] == R.gamma_sign(net_fn(at(D1, "09:50")), 400.0) and r["g_top"] == 0.14
        ok = ok and r["g_peak"] == peak_fn(at(D1, "09:50")) and near(r["g_peak_dist_u"], (r["spot"] - r["g_peak"]) / u1)
        ok = ok and g(D1, "11:10")["g_age"] == 15 and g(D1, "11:15")["g_age"] == 10 and g(D1, "13:10")["g_age"] == 15 and g(D1, "11:40")["g_age"] == 10
        ok = ok and g(D2, "14:10")["g_age"] == 15 and db.read and res["raw"]["counts"]["V2 runs with no in-band strike rows"] == 1
        ok = ok and near(r["g_rs_d15"], (net_fn(at(D1, "09:50")) - net_fn(at(D1, "09:35"))) / 400.0) and g(D1, "09:25")["g_rs_dopen"] == 0.0
        ok = ok and near(r["g_rs_dopen"], (net_fn(at(D1, "09:50")) - net_fn(at(D1, "09:15"))) / 400.0) and r["g_rs_dprev"] is None
        ok = ok and near(g(D2, "10:00")["g_rs_dprev"], (net_fn(at(D2, "09:50")) - net_fn(at(D1, "15:00"))) / 400.0)
        # the largest open-interest strikes: the same strike is compared with itself only
        ok = ok and r["op_put"] == 24800.0 and near(r["op_put_dist_u"], (r["spot"] - 24800.0) / u1) and near(r["op_call_dist_u"], (25300.0 - r["spot"]) / u1)
        ok = ok and near(r["op_put_oi_d30"], ((1000.0 + 590) / (1000.0 + 560) - 1) * 100) and near(r["pcr_band"], (50000.0 + 3 * 590) / (60000.0 - 590))
        ok = ok and g(D1, "12:10")["op_call"] == 25350.0 and g(D1, "12:10")["op_call_oi_d15"] is None and g(D1, "12:30")["op_call_oi_d15"] is not None
        ok = ok and g(D1, "12:10")["op_call_d15"] == 50.0
        # the Board: not begun on the first day; five minutes old; its own expiry; wall open interest on the wall's own leg
        b = g(D2, "12:30")
        ok = ok and r["b_st"] == "BEFORE" and r.get("pw") is None and b["b_st"] == "OK" and b["b_age"] == 5 and b["pin"] == 25050.0 and b["cw"] == 25350.0
        ok = ok and near(b["pw_dist_u"], (b["spot"] - 24800.0) / b["unit"]) and near(b["cw_dist_u"], (25350.0 - b["spot"]) / b["unit"])
        ok = ok and near(b["corr_pos"], (b["spot"] - 24800.0) / 550.0) and near(b["corr_w_u"], 550.0 / b["unit"]) and near(b["flip_dist_u"], (b["spot"] - 24950.0) / b["unit"])
        ok = ok and near(b["pw_oi"], oi_fn(at(D2, "12:20"), 24800.0)[1]) and near(b["cw_oi"], oi_fn(at(D2, "12:20"), 25350.0)[0])
        ok = ok and g(D2, "12:10")["cw_d15"] == 50.0 and g(D2, "12:10")["cw_oi_d15"] is None and g(D2, "12:10")["pw_oi_d15"] is not None
        ok = ok and g(D2, "10:55")["pin_held"] == 20 and g(D2, "11:05")["pin_held"] == 1 and g(D2, "09:20")["pin_held"] == 1 and g(D2, "09:20")["b_age"] == 5
        ok = ok and all(x.get("pin") != 99999.0 for x in rows)
        # premium, VIX, basis
        tr = at(D1, "09:55")
        F = spot_fn(tr) + 12.0
        katm = min(range(int(spot_fn(tr) * 0.99 // 50 + 1) * 50, int(spot_fn(tr) * 1.01) + 1, 50), key=lambda kk: (abs(kk - F), kk))
        ok = ok and g(D1, "09:25")["p_st"] == "MISSING" and g(D1, "09:30")["p_st"] == "LATE" and r["p_st"] == "OK" and r["p_age"] == 5
        ok = ok and near(r["em_pts"], (2 * max(5.0, 80.0 - 0.1 * abs(katm - F)) + abs(katm - F)) / 0.798, 1e-3) and r["atm_iv"] > 0 and near(r["iv_less_rv"], r["atm_iv"] - r["rv"])
        ok = ok and r["v_st"] == "OK" and near(r["vix"], 12.0 + 0.01 * 595) and near(r["vix_prev_pct"], ((12.0 + 5.95) / 11.9 - 1) * 100)
        ok = ok and r["ba_st"] == "OK" and near(r["basis"], 0.10 + 0.0001 * 600) and near(r["basis_d30"], 0.0001 * 30) and r["basis_d60"] is None and near(g(D1, "10:20")["basis_d60"], 0.0001 * 60)
        # futures: the official class from completed sessions only; one-minute bars a minute after their start; the near contract
        ok = ok and r["fut_state"] == "LONG_BUILD" and g(D2, "10:00")["fut_state"] == "SHORT_BUILD"
        px = lambda x: bar_fn(x, NEAR)[0]                                                      # noqa: E731
        oi = lambda x: bar_fn(x, NEAR)[1] + bar_fn(x, NEXT)[1]                                 # noqa: E731
        ok = ok and r["fm_st"] == "OK" and near(r["fm_px"], px(at(D1, "09:59"))) and near(r["fm_oi"], oi(at(D1, "09:59")))
        ok = ok and near(r["fm_px_d30"], (px(at(D1, "09:59")) / px(at(D1, "09:29")) - 1) * 100) and r["fm_class_30"] == M.quadrant(r["fm_px_d30"], r["fm_oi_d30"])
        ok = ok and r["fm_class_30"] in ("LONG_BUILD", "SHORT_BUILD") and g(D1, "09:20")["fm_class_15"] is None
        # breadth
        ok = ok and r["br_st"] == "OK" and near(r["br_net"], 100.0 + 600 % 37) and r["br_regime"] == "BULLISH" and near(r["br_net_d15"], float(600 % 37 - 585 % 37))
        # nothing stamped or stored after a moment changes an earlier row
        cut = at(D1, "12:00")
        res2 = M.build("NIFTY", DB(cut).read, span, quiet)
        early = [(x, y) for x, y in zip(rows, res2["rows"]) if at(date.fromisoformat(x["day"]), x["hm"]) <= cut]
        ok = ok and len(early) == 33 and all(x == y for x, y in early) and sum(x != y for x, y in zip(rows, res2["rows"])) > 100
        cut = at(D2, "09:20")
        res3 = M.build("NIFTY", DB(cut).read, span, quiet)
        ok = ok and all(x == y for x, y in zip(rows[:72], res3["rows"][:72])) and rows[72:] != res3["rows"][72:]
        # a Board stored half an hour late is LATE, never read; bars not visible are named
        res4 = M.build("NIFTY", DB(late_board=True, bars=False).read, span, quiet)
        ok = ok and all(x["b_st"] in ("BEFORE", "LATE") and x.get("pw") is None for x in res4["rows"]) and all(x["fm_st"] == "NOT READABLE" for x in res4["rows"])
        ok = ok and "not visible" in res4["raw"]["bars_note"] and all(good for _, good in M.checks(res4))
        # the queries: no column aliased t; no market table asked for a day on or after the window's end
        ok = ok and all(not re.search(r"\bas\s+t\b", q, re.I) for q in db.seen)
        tops = [date.fromisoformat(x) for q in db.seen if "trading_calendar" not in q for x in re.findall(r"ts < timestamptz '(\d{4}-\d{2}-\d{2}) ", q)]
        ok = ok and tops and max(tops) == span[1] and all("trade_date < date '2026-09-09'" in q for q in db.seen if "futures_oi_eod" in q or "india_vix_history" in q)
        chain = [q for q in db.seen if "option_chain_snapshots" in q]
        ok = ok and len(chain) == 2 and all(f"expiry_date = '{WK}'" in q and "abs(strike - spot) <= spot * 0.01" in q and WK2 not in q for q in chain)
        # refusals: a reserved day, and any day on or after the window end even if it is listed as free
        for sym, sp in (("NIFTY", (date(2026, 11, 26), date(2026, 11, 28))), ("NIFTY", (date(2026, 12, 2), date(2026, 12, 3))),
                        ("SENSEX", (date(2026, 11, 30), date(2026, 12, 2)))):
            try:
                M.build(sym, DB().read, sp, quiet)
                ok = False
            except SystemExit:
                pass
        free = M.build("SENSEX", DB().read, (date(2026, 11, 27), date(2026, 12, 1)), quiet)      # two free days either side of a weekend
        ok = ok and free["rows"] == []
        keep = dict(X1.WINDOW_END)
        try:
            X1.WINDOW_END["NIFTY"] = "2026-12-05"
            try:
                M.build("NIFTY", DB().read, (date(2026, 11, 26), date(2026, 11, 28)), quiet)
                ok = False
            except SystemExit:
                pass
        finally:
            X1.WINDOW_END.clear()
            X1.WINDOW_END.update(keep)
        ok = ok and RS.IST == IST and M.FROM == date(2026, 8, 24) and M.LOOKBACKS == (15, 30, 60)
        return ok, "each family's reading and age on a planted database; nothing later changes an earlier row; refusals; the queries"
    cell("T", t)
    return res


MUTANTS = [
    ("a row stored after the moment is used", '        if r["stored"] is None or r["stored"] > T:', '        if r["stored"] is None:', "K"),
    ("a row with no stored-at time is used", '        if r["stored"] is None or r["stored"] > T:', '        if r["stored"] is not None and r["stored"] > T:', "K"),
    ("a row stamped after the moment is used", '        if r["ts"] > T or T - r["ts"] > max_age:', '        if T - r["ts"] > max_age:', "K"),
    ("a reading of any age is used", '        if r["ts"] > T or T - r["ts"] > max_age:', '        if r["ts"] > T:', "K"),
    ("the oldest known row is taken", '        if best is None or r["ts"] > best["ts"]:', '        if best is None or r["ts"] < best["ts"]:', "K"),
    ("late is reported as missing", '        return None, ("LATE" if seen else "MISSING")', '        return None, "MISSING"', "K"),
    ("a reading may be 20 minutes old", "MAX_AGE = timedelta(minutes=15)", "MAX_AGE = timedelta(minutes=20)", "K"),
    ("a bar is known at its own start", "BAR_KNOWN_AFTER = timedelta(minutes=1)", "BAR_KNOWN_AFTER = timedelta(minutes=0)", "K"),
    ("a failed read is not tried again", "                if k == tries - 1:\n                    raise", "                raise", "K"),
    ("the index price after the moment is used", "    i = bisect.bisect_right(path[0], T) - 1\n    if i < 0 or T - path[0][i] > max_age:", "    i = bisect.bisect_right(path[0], T)\n    if i >= len(path[0]) or i < 0 or abs(T - path[0][i]) > max_age:", "S"),
    ("a stale index price is used", "    if i < 0 or T - path[0][i] > max_age:", "    if i < 0:", "S"),
    ("the day's high and low see the whole day", "    seen = path[1][:n]", "    seen = path[1]", "S"),
    ("the candle is read before 10:00", '    if T < f45_end:\n        return "NOT_FORMED"', '    if False:\n        return "NOT_FORMED"', "S"),
    ("the candle closes at the last point of the day", "    o, c = path[1][a], path[1][b - 1]", "    o, c = path[1][a], path[1][-1]", "S"),
    ("the candle forms on any number of points", "    if b - a < F45_MIN:", "    if b - a < 1:", "S"),
    ("the grid starts at 09:15", "GRID_FROM, GRID_TO, STEP = time(9, 20), time(15, 10), timedelta(minutes=5)", "GRID_FROM, GRID_TO, STEP = time(9, 15), time(15, 10), timedelta(minutes=5)", "S"),
    ("the grid runs to 15:15", "GRID_FROM, GRID_TO, STEP = time(9, 20), time(15, 10), timedelta(minutes=5)", "GRID_FROM, GRID_TO, STEP = time(9, 20), time(15, 15), timedelta(minutes=5)", "S"),
    ("sessions left counts today", "    n, d = 0, day\n", "    n, d = 0, day - timedelta(days=1)\n", "S"),
    ("a closed day is a session", "        n += d.weekday() < 5 and d not in closed", "        n += d.weekday() < 5", "S"),
    ("a change is taken against a later row", "        refs = {f\"d{k}\": (day_rows[i - k // 5] if i - k // 5 >= 0 else None) for k in LOOKBACKS}",
     "        refs = {f\"d{k}\": (day_rows[i + k // 5] if i + k // 5 < len(day_rows) else None) for k in LOOKBACKS}", "C"),
    ("fifteen minutes is one row back", "        refs = {f\"d{k}\": (day_rows[i - k // 5] if i - k // 5 >= 0 else None) for k in LOOKBACKS}",
     "        refs = {f\"d{k}\": (day_rows[i - k // 15] if i - k // 15 >= 0 else None) for k in LOOKBACKS}", "C"),
    ("since the open is against the last row of the day", '        refs["dopen"], refs["dprev"] = first, prev_last', '        refs["dopen"], refs["dprev"] = day_rows[-1], prev_last', "C"),
    ("since the previous session is against today's first", '        refs["dopen"], refs["dprev"] = first, prev_last', '        refs["dopen"], refs["dprev"] = first, first', "C"),
    ("the first reading is taken even when unknown", "        if first is None and r.get(key) is not None:", "        if first is None:", "C"),
    ("open interest is compared across two strikes", "            ok = ref is not None and (same is None or (r.get(same) is not None and r.get(same) == ref.get(same)))", "            ok = ref is not None", "C"),
    ("a per cent change is a difference", '    if kind == "pct":\n        return (now / then - 1) * 100 if then > 0 else None', '    if kind == "pct":\n        return now - then', "C"),
    ("a per cent change from zero is formed", "        return (now / then - 1) * 100 if then > 0 else None", "        return (now / then - 1) * 100 if then != 0 else None", "C"),
    ("short covering is read as a short build", 'QUADRANT = {(1, 1): "LONG_BUILD", (-1, 1): "SHORT_BUILD", (1, -1): "SHORT_COVER", (-1, -1): "LONG_UNWIND"}',
     'QUADRANT = {(1, 1): "LONG_BUILD", (-1, 1): "SHORT_COVER", (1, -1): "SHORT_BUILD", (-1, -1): "LONG_UNWIND"}', "C"),
    ("held counts across a change", "        n = 0 if v is None else (n + 1 if v == last else 1)", "        n = 0 if v is None else n + 1", "C"),
    ("another expiry's Board rows are used", '            if raw["front"].get(t.date()) == r["e"]:', "            if True:", "T"),
    ("the front expiry is the latest listed", '        if date.fromisoformat(e) >= d and (d not in raw["front"] or e < raw["front"][d]):', '        if date.fromisoformat(e) >= d and (d not in raw["front"] or e > raw["front"][d]):', "T"),
    ("the unit is from today's own VIX close", '            "vix_prev": raw["vix_close"].get(prev) if prev else None,', '            "vix_prev": raw["vix_close"].get(day) if prev else None,', "T"),
    ("the previous session's reference is today's", '            "prev_ref": spot_at(raw["paths"].get(prev), datetime.combine(prev, GRID_TO, IST)) if prev else None,',
     '            "prev_ref": spot_at(raw["paths"].get(day), datetime.combine(day, GRID_TO, IST)) if prev else None,', "T"),
    ("the official futures class reads today's session", '    done = sorted(d for d in raw["fut"] if d < day)', '    done = sorted(d for d in raw["fut"] if d <= day)', "T"),
    ("an expired contract is the near one", '            "contracts": sorted({e for (d, e) in (raw["bars"] or {}) if d == day and date.fromisoformat(e) >= day}),',
     '            "contracts": sorted({e for (d, e) in (raw["bars"] or {}) if d == day}),', "T"),
    ("an expired contract's basis is read", '            "basis_near": min((e for (d, e) in raw["basis"] if d == day and date.fromisoformat(e) >= day), default=None)}',
     '            "basis_near": min((e for (d, e) in raw["basis"] if d == day), default=None)}', "T"),
    ("the put wall's open interest is read on the call leg", '                row["pw_oi"] = raw["oi_at"].get((g["run_id"], pw), (None, None))[1] if pw is not None else None',
     '                row["pw_oi"] = raw["oi_at"].get((g["run_id"], pw), (None, None))[0] if pw is not None else None', "T"),
    ("the call wall's distance is signed like the put wall's", '                        "cw_dist_u": None if dist(cw) is None else -dist(cw), "pin_dist_u": dist(b["pin"]), "flip_dist_u": dist(b["flip"]),',
     '                        "cw_dist_u": dist(cw), "pin_dist_u": dist(b["pin"]), "flip_dist_u": dist(b["flip"]),', "T"),
    ("the corridor is measured from the call wall", '                        "corr_pos": (spot - pw) / (cw - pw) if None not in (pw, cw, spot) and cw > pw else None})',
     '                        "corr_pos": (cw - spot) / (cw - pw) if None not in (pw, cw, spot) and cw > pw else None})', "T"),
    ("the Board is read before it began", '    if raw["board_from"] is None or day < raw["board_from"]:\n        row["b_st"] = "BEFORE"', '    if raw["board_from"] is None:\n        row["b_st"] = "BEFORE"', "T"),
    ("net against gross loses its sign", '"g_rs": g["net"] / g["absnet"] if g["absnet"] else None,', '"g_rs": abs(g["net"]) / g["absnet"] if g["absnet"] else None,', "T"),
    ("a run with no in-band rows is a reading", '    g, age = take([r for r in raw["runs"].get(day, []) if r.get("net") is not None])', '    g, age = take([r for r in raw["runs"].get(day, [])])', "T"),
    ("the two contracts' open interest is the near one's alone", '            row.update({"fm_px": near["px"], "fm_oi": sum(x["oi"] for x in legs)})', '            row.update({"fm_px": near["px"], "fm_oi": near["oi"]})', "T"),
    ("off-hours index points are kept", "    pts = sorted((t, v) for t, v in pts if SESSION[0] <= t.time() <= SESSION[1] and t.date() < hi)", "    pts = sorted((t, v) for t, v in pts if t.date() < hi)", "T"),
    ("the move since the open is from the previous close", '        row.update({"ret_open_u": in_units(spot - o, u),', '        row.update({"ret_open_u": in_units(delta(spot, cx["prev_ref"], "abs"), u),', "T"),
    ("the window end is not enforced", "    if hi > end:\n        raise SystemExit(f\"REFUSED: {symbol} window to {hi} passes the window end {end}\")\n", "", "T"),
    ("a reserved day is read", "        if d.weekday() < 5:\n            RS.refuse_reserved(symbol, d)\n", "", "T"),
    ("a free window is refused over its weekend", "        if d.weekday() < 5:\n            RS.refuse_reserved(symbol, d)\n", "        RS.refuse_reserved(symbol, d)\n", "T"),
    ("a column is named t, which the reader's own wrapper uses", 'f"select ts, spot from public.market_spot_snapshots', 'f"select ts as t, spot from public.market_spot_snapshots', "T"),
    ("the chain is read for every strike", 'f"and abs(strike - spot) <= spot * {ATM_BAND}"):', 'f"and strike > 0"):', "T"),
    ("previous-session changes carry across from two sessions back", "        prev_last = rows[-1]\n", "", "T"),
]


def main() -> int:
    base = cells()
    for name, ok, note in base:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for label, old, new, cell_name in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  BAD MUTANT (anchor count {SRC.count(old)}): {label}")
            continue
        mod = types.ModuleType("mutant")
        mod.__file__ = str(REPO / "run_read2_stage1.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"READ2 STAGE1 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
