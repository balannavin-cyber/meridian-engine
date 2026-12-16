#!/usr/bin/env python3
"""READ-1 stage 0: the read sheet (pure) and the observation builder against a fake database. No network.

Rule 0 -- what each cell would catch:
  S1  a reading's direction is reversed, or a missing fact is given a state instead of UNKNOWN
  S2  the near-zero rule, the six-point wall rule or the pullback figure is not the frozen one
  S3  the tally counts a week as paired when it holds one state only, or with fewer than four valid observations
  T1  the base run is taken before the grid time, or later than 10 minutes after it
  T2  an input stored long after the grid time is used as if it had been known (V2 backfill, a late wall)
  T3  PREFIX PROPERTY (rule 0a): changing every stored value AFTER an observation changes that observation
  T4  H12 is counted outside 14:30, H3 outside a pullback, or an expiry-day observation enters the tallies
  T5  a query reaches past the end of the window
  T6  the unit is not built on the last completed session's VIX (stored, or official when asked), or the two sources
      are compared on days where only one exists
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
import run_x1_put_wall as X1  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
SRC = {"R": (REPO / "merdian_compute" / "situations" / "readsheet.py").read_text(encoding="utf-8"),
       "S": (REPO / "run_read1_stage0.py").read_text(encoding="utf-8")}


def load(r_src: str, s_src: str):
    r = types.ModuleType("readsheet_under_test")
    r.__dict__["__name__"] = "readsheet_under_test"
    sys.modules["readsheet_under_test"] = r
    exec(compile(r_src, "readsheet.py", "exec"), r.__dict__)
    s = types.ModuleType("stage0_under_test")
    s.__dict__.update({"__name__": "stage0_under_test", "__file__": str(REPO / "run_read1_stage0.py")})
    exec(compile(s_src.replace("from merdian_compute.situations import readsheet as R", "import readsheet_under_test as R"),
                 "run_read1_stage0.py", "exec"), s.__dict__)
    return r, s


LO, HI = date(2026, 9, 1), date(2026, 9, 12)
EXPIRIES = ("2026-09-08", "2026-09-15")
DAYS = [d for d in (date(2026, 8, 14) + timedelta(days=i) for i in range(29)) if d.weekday() < 5]
LATE_RUN = (date(2026, 9, 3), time(11, 30))            # its V2 inputs were stored two hours late
NEAR_ZERO_DAY = date(2026, 9, 4)


def iso(t: datetime) -> str:
    return t.astimezone(timezone.utc).isoformat()


class World:
    """A small deterministic market. `after`: every value stamped later than this moment is altered."""

    def __init__(self, after: datetime = None):
        self.after, self.asked = after, []

    def alt(self, t: datetime) -> bool:
        return self.after is not None and t > self.after

    def px(self, t: datetime) -> float:
        i = DAYS.index(t.date())
        m = (t.hour * 60 + t.minute) - 555
        base = 23000 + 120 * math.sin(i * 1.7) + 0.3 * m * math.cos(i)
        return round(base + (180 if self.alt(t) else 0), 2)

    def times(self, d: date):
        t = datetime.combine(d, time(9, 15), IST)
        while t.time() <= time(15, 30):
            yield t
            t += timedelta(minutes=5)

    def dates(self, sql: str) -> tuple:
        ds = re.findall(r"timestamptz '(\d{4}-\d{2}-\d{2}) 00:00\+05:30'", sql)
        return (date.fromisoformat(ds[0]), date.fromisoformat(ds[1])) if len(ds) >= 2 else (DAYS[0], HI)

    def read(self, sql: str) -> list:
        self.asked.append(sql)
        a, b = self.dates(sql)
        days = [d for d in DAYS if a <= d < b]
        ids = set(re.findall(r"'(R[^']+)'", sql))
        if "trading_calendar" in sql:
            return []
        if "data_contamination_ranges" in sql:
            return []
        if "expiry_contract_stop" in sql:
            return [{"stop": "15:30:00"}]
        if "india_vix_history" in sql:
            return [{"d": d.isoformat(), "v": 20.0} for d in DAYS if d < date(2026, 9, 3)]
        if "futures_oi_eod" in sql:
            return [{"d": d.isoformat(), "e": "2026-09-29", "px": 23000 + 20 * DAYS.index(d) * (-1) ** DAYS.index(d), "oi": 1000 + 10 * DAYS.index(d)}
                    for d in DAYS if d < HI]
        if "market_spot_snapshots" in sql:
            return [{"ts": iso(t + timedelta(seconds=3)), "spot": self.px(t)} for d in days for t in self.times(d)]
        if "index_futures_snapshots" in sql:
            return [{"ts": iso(t + timedelta(seconds=4)), "created_at": iso(t + timedelta(seconds=9)), "e": "2026-09-29",
                     "b": 0.30 + 0.01 * DAYS.index(d) - (0.5 if self.alt(t) else 0)} for d in days for t in self.times(d)]
        if "from public.gex_run_v2" in sql:
            return [{"run_id": f"R{d}-{t:%H%M}-{e}", "ts": iso(t + timedelta(seconds=6)), "expiry": e, "spot": self.px(t)}
                    for d in days for t in self.times(d) for e in EXPIRIES if date.fromisoformat(e) >= d]
        if "gex_cycle_history" in sql:
            return [{"ts": iso(t + timedelta(seconds=6)), "created_at": iso(t + timedelta(seconds=40)), "expiry": e,
                     "pw": 22500 if not self.alt(t) else 23600, "cw": 23500 if not self.alt(t) else 23700}
                    for d in days for t in self.times(d) for e in EXPIRIES if date.fromisoformat(e) >= d]
        if "from public.gamma_metrics" in sql:
            return [{"run_id": f"R{d}-{t:%H%M}-{e}", "ts": iso(t + timedelta(seconds=6)), "created_at": iso(t + timedelta(seconds=30)),
                     "vix": 15.0 + 0.01 * (t.hour * 60 + t.minute) + 0.1 * DAYS.index(d) + (3 if self.alt(t) else 0)}
                    for d in days for t in self.times(d) for e in EXPIRIES if date.fromisoformat(e) >= d] + [
                {"run_id": f"X{d}", "ts": iso(datetime.combine(d, time(15, 40), IST)), "created_at": iso(datetime.combine(d, time(15, 41), IST)), "vix": 99.0} for d in days]
        out = []
        for rid in sorted(ids):
            d, hm, e = date.fromisoformat(rid[1:11]), rid[12:16], rid[17:]
            t = datetime.combine(d, time(int(hm[:2]), int(hm[2:])), IST)
            if not (a <= d < b):
                continue
            if "gex_strike_v2" in sql:
                i = DAYS.index(d)
                net = 2.0 if d == NEAR_ZERO_DAY else (40.0 + i if i % 2 == 0 else -40.0 - i)
                if self.alt(t):
                    net = -net
                late = (d, t.time()) == LATE_RUN
                out.append({"run_id": rid, "net": net, "absnet": 100.0, "stored": iso(t + (timedelta(hours=2) if late else timedelta(seconds=20)))})
            elif "option_chain_snapshots" in sql:
                if f"expiry_date = '{e}'" not in sql:
                    continue
                s = self.px(t)
                for k in range(22000, 24001, 100):
                    tv = 90 * math.exp(-abs(k - s) / 350) + 0.5
                    for typ, intr in (("PE", max(k - s, 0)), ("CE", max(s - k, 0))):
                        if typ == "CE" and abs(k - s) > s * 0.01:
                            continue
                        p = intr + tv
                        out.append({"run_id": rid, "strike": k, "option_type": typ, "bid": round(p - 0.5, 2), "ask": round(p + 0.5, 2),
                                    "oi": 1000 + DAYS.index(d) * 50 + (k % 700) + (5000 if self.alt(t) else 0), "created_at": iso(t + timedelta(seconds=15))})
        return out


def run(r_src=None, s_src=None, after=None, vix="stored"):
    R, S = load(r_src or SRC["R"], s_src or SRC["S"])
    w = World(after)
    obs, meta = S.build("NIFTY", "explore", w.read, span=(LO, HI), vix=vix)
    return R, S, w, obs, meta


def cells(r_src=None, s_src=None) -> list:
    R, S, w, obs, meta = run(r_src, s_src)
    U = R.UNKNOWN
    out = []
    s1 = [R.gamma_sign(10, 100) == "POS", R.gamma_sign(-10, 100) == "NEG", R.gamma_sign(None, 100) == U, R.gamma_sign(5, 0) == U,
          R.put_oi_iv(110, 100, 0.18, 0.20) == "FOR", R.put_oi_iv(110, 100, 0.22, 0.20) == "AGAINST", R.put_oi_iv(90, 100, 0.18, 0.20) == U,
          R.put_oi_iv(110, None, 0.18, 0.20) == U, R.futures_build(101, 100, 11, 10) == "FOR", R.futures_build(99, 100, 11, 10) == "AGAINST",
          R.futures_build(101, 100, 9, 10) == U, R.basis_change(5.0, 4.0) == "RISING", R.basis_change(3.0, 4.0) == "FALLING", R.basis_change(None, 4.0) == U,
          R.wall_state(100, 105, None) == "AGAINST", R.wall_state(100, 95, 95) == "FOR", R.wall_state(100, 95, None) == U, R.wall_state(100, None, None) == U,
          R.wall_oi(11, 10) == "HIGHER", R.wall_oi(9, 10) == "LOWER", R.wall_oi(None, 10) == U,
          R.corridor(100, 95, 105) == "INSIDE", R.corridor(106, 95, 105) == "OUTSIDE", R.corridor(94, 95, 105) == "OUTSIDE", R.corridor(100, None, 105) == U,
          R.iv_against_rv(0.2, 0.1) == "ABOVE", R.iv_against_rv(0.1, 0.2) == "BELOW", R.iv_against_rv(None, 0.2) == U,
          R.vix_change(14, 15) == "LOWER", R.vix_change(16, 15) == "HIGHER", R.vix_change(None, 15) == U,
          R.up_down(2, 1) == "UP", R.up_down(1, 2) == "DOWN", R.high_low(2.0, 1.0) == "HIGH", R.high_low(0.5, 1.0) == "LOW",
          abs(R.annualised_basis(0.5, 10) - 18.25) < 1e-9, R.annualised_basis(0.5, 0) is None,
          abs(R.implied_vol(230.0, 23000.0, 0.01) - 0.1) < 1e-9, abs(R.unit(25200, 16) - 25200 * 0.16 / math.sqrt(252)) < 1e-9]
    out.append(("S1", all(s1), f"{sum(s1)}/{len(s1)}"))
    g = datetime(2026, 9, 1, 10, 0, tzinfo=IST)
    six = [(g - timedelta(minutes=5 * i), 100) for i in range(6)]
    rv = R.realised_vol([[100, 101], [101, 100]])                       # three returns of about 1 %: sqrt(3 * 0.0099^2 / 2 * 252)
    s2 = [R.gamma_sign(4.9, 100) == U, R.gamma_sign(5.0, 100) == "POS", R.stable_wall(six, g) == 100, R.stable_wall(six[:5], g) is None,
          R.stable_wall(six[:5] + [(six[5][0], 200)], g) is None, R.stable_wall(six[:3] + six[4:], g) is None,
          R.is_pullback(990, 1000, 20) is True, R.is_pullback(990.1, 1000, 20) is False, R.is_pullback(990, None, 20) is None,
          abs(rv - math.sqrt((2 * math.log(1.01) ** 2 + 0) / 2 * 252 + math.log(101 / 101) ** 2)) < 1e-9,
          R.gamma_half(60, 100, 0.5) == "UPPER", R.gamma_half(40, 100, 0.5) == "LOWER", R.gamma_half(-60, 100, 0.5) == U,
          R.known(g + timedelta(minutes=15), g) is True, R.known(g + timedelta(minutes=15, seconds=1), g) is False, R.known(None, g) is False]
    out.append(("S2", all(s2), f"{sum(s2)}/{len(s2)}"))
    mk = lambda w, ss: [{"week": w, "states": {"H1": s}} for s in ss]
    t = R.tally(mk("a", ["POS", "POS", "NEG", "NEG"]) + mk("b", ["POS"] * 4) + mk("c", ["POS", "NEG", "UNKNOWN", "MISSING"]) + mk("d", ["NEG"] * 5)
                + [{"week": "e", "states": {}}], "H1")
    s3 = [t["observations"] == 17, t["n"] == {"POS": 7, "NEG": 8, "UNKNOWN": 1, "MISSING": 1}, t["weeks"] == 4, t["weeks_with"] == {"POS": 3, "NEG": 3},
          t["weeks_both"] == 1, t["weeks_neither_or_thin"] == 1, t["comparison"] == "ACROSS-WEEK ONLY",
          R.tally([x for i in range(7) for x in mk(str(i), ["POS", "POS", "NEG", "NEG"])], "H1")["comparison"] == "PAIRED",
          R.tally(mk("a", ["POS"] * 4), "H1")["comparison"] == "NONE"]
    out.append(("S3", all(s3), f"{sum(s3)}/{len(s3)}"))
    runs = [{"ts": g - timedelta(seconds=1)}, {"ts": g + timedelta(minutes=10)}, {"ts": g + timedelta(minutes=10, seconds=1)}]
    t1 = [S.pick_run(runs, g) is runs[1], S.pick_run(runs[:1] + runs[2:], g) is None, S.pick_run(runs + [{"ts": g}], g)["ts"] == g,
          S.at_or_before([{"ts": g}, {"ts": g + timedelta(minutes=5)}], g + timedelta(minutes=1))["ts"] == g]
    out.append(("T1", all(t1), f"{sum(t1)}/{len(t1)}"))
    by = {(o["day"], o["grid"]): o for o in obs}
    late = by[(LATE_RUN[0].isoformat(), "11:30")]
    i3 = DAYS.index(date(2026, 9, 3))
    t2 = [late["states"]["H1"] == R.UNKNOWN, by[("2026-09-03", "10:00")]["states"]["H1"] == ("POS" if i3 % 2 == 0 else "NEG"),
          by[("2026-09-04", "10:00")]["states"]["H1"] == R.UNKNOWN, by[("2026-09-02", "13:00")]["states"]["H7"] == "FOR",
          by[("2026-09-02", "13:00")]["states"]["H9"] == "INSIDE", by[("2026-09-02", "13:00")]["states"]["H11"] in ("LOWER", "HIGHER"), by[("2026-09-02", "13:00")]["states"]["H6"] == "RISING",
          all(o["lag_s"] is not None and 0 < o["lag_s"] < 900 for o in obs)]
    out.append(("T2", all(t2), f"{sum(t2)}/{len(t2)}"))
    cut = datetime(2026, 9, 9, 13, 0, 6, tzinfo=IST)
    _, _, _, obs2, _ = run(r_src, s_src, after=cut + timedelta(seconds=41))
    strip = lambda o: {k: v for k, v in o["states"].items() if k not in ("H2", "B_VOL")}
    before = [(a, b) for a, b in zip(obs, obs2) if (a["day"], a["grid"]) <= ("2026-09-09", "13:00")]
    later = [(a, b) for a, b in zip(obs, obs2) if (a["day"], a["grid"]) > ("2026-09-09", "13:00")]
    t3 = [len(obs) == len(obs2), len(before) > 20, all(strip(a) == strip(b) and a["decision_ts"] == b["decision_ts"] and a["spot"] == b["spot"] and a["unit"] == b["unit"] for a, b in before),
          any(strip(a) != strip(b) for a, b in later)]
    out.append(("T3", all(t3), f"{sum(t3)}/{len(t3)}; {len(before)} before"))
    base = [o for o in obs if not o["expiry_day"]]
    t4 = [len(obs) == 9 * 4, sum(1 for o in obs if o["expiry_day"]) == 4, all(("H12" in o["states"]) == (o["grid"] == "14:30") for o in obs),
          all(("H3" in o["states"]) == (o["pullback"] is True) for o in obs), any(o["pullback"] is True for o in obs),
          "counted below" in S.report(obs, meta)[0] and R.tally(base, "H1")["observations"] == 32,
          all(o["week"] in EXPIRIES for o in obs), {o["week"] for o in obs if o["day"] <= "2026-09-08"} == {"2026-09-08"}]
    out.append(("T4", all(t4), f"{sum(t4)}/{len(t4)}"))
    seen = [date.fromisoformat(d) for q in w.asked for d in re.findall(r"(?:timestamptz|date) '(\d{4}-\d{2}-\d{2})", q)]
    t5 = [len(w.asked) > 10, max(seen) <= HI]
    out.append(("T5", all(t5), f"{sum(t5)}/{len(t5)}; latest date asked {max(seen)}"))
    _, _, _, obs3, meta3 = run(r_src, s_src, vix="official")
    off = {(o["day"], o["grid"]): o for o in obs3}
    o2, i2 = by[("2026-09-02", "13:00")], DAYS.index(date(2026, 9, 1))
    last_stored = 15.0 + 0.01 * (15 * 60 + 30) + 0.1 * i2                    # the 15:30 reading of 1 Sep
    p = meta["vix_parity"]
    t6 = [abs(o2["unit"] - o2["spot"] * last_stored / 100 / math.sqrt(252)) < 1e-6,
          abs(off[("2026-09-02", "13:00")]["unit"] - o2["spot"] * 20.0 / 100 / math.sqrt(252)) < 1e-6,
          off[("2026-09-04", "13:00")]["unit"] is None and off[("2026-09-04", "13:00")]["pullback"] is None,   # official stops on 2 Sep
          off[("2026-09-04", "13:00")]["states"]["H11"] == R.UNKNOWN, o2["states"]["H11"] in ("LOWER", "HIGHER"),
          p["days_both"] == sum(1 for d in DAYS if date(2026, 8, 16) <= d < date(2026, 9, 3)), p["max_pct"] is not None and 0 < p["max_pct"] < 30]
    out.append(("T6", all(t6), f"{sum(t6)}/{len(t6)}; parity days {p['days_both']}"))
    return out


MUTANTS = [
    ("M1 gamma sign reversed", "R", 'return "POS" if float(net) > 0 else "NEG"', 'return "NEG" if float(net) > 0 else "POS"', "S1"),
    ("M2 put OI and IV: FOR on IV up", "R", 'if float(iv_now) < float(iv_prev):\n        return "FOR"', 'if float(iv_now) > float(iv_prev):\n        return "FOR"', "S1"),
    ("M3 near-zero rule dropped", "R", "if r is None or r < NEAR_ZERO_R:", "if r is None:", "S2"),
    ("M4 wall stable on five points", "R", "WALL_STABLE_POINTS = 6 ", "WALL_STABLE_POINTS = 5 ", "S2"),
    ("M5 pullback at any fall", "R", ">= PULLBACK_UNITS * u", "> 0", "S2"),
    ("M6 paired week with one state", "R", "if a in ss and b in ss and valid[w] >= VALID_MIN", "if (a in ss or b in ss) and valid[w] >= VALID_MIN", "S3"),
    ("M7 thin week counted as paired", "R", "if a in ss and b in ss and valid[w] >= VALID_MIN", "if a in ss and b in ss", "S3"),
    ("M8 late input treated as known", "R", "return stored_at is not None and stored_at <= grid_ts + LATE_AFTER", "return stored_at is not None", "T2"),
    ("M9 base run before the grid time", "S", 'ok = [r for r in runs if grid_ts <= r["ts"] <= grid_ts + R.RUN_WITHIN]', 'ok = [r for r in runs if r["ts"] <= grid_ts + R.RUN_WITHIN]', "T1"),
    ("M10 base run any time later", "S", 'ok = [r for r in runs if grid_ts <= r["ts"] <= grid_ts + R.RUN_WITHIN]', 'ok = [r for r in runs if grid_ts <= r["ts"]]', "T1"),
    ("M11 walls read after the run", "S", 'ws = [w for w in data.walls.get((day, expiry), []) if w["ts"] <= run["ts"] and R.known(w["stored"], g)]',
     'ws = [w for w in data.walls.get((day, expiry), []) if R.known(w["stored"], g + timedelta(hours=9))]', "T3"),
    ("M12 today's later path used", "S", "past = [d for d in sorted(data.spot) if d < day and", "past = [d for d in sorted(data.spot) if d <= day and", "T3"),
    ("M13 basis read after the run", "S", 'now = at_or_before(data.basis[(day, e)], run["ts"])', 'now = max(data.basis[(day, e)], key=lambda r: r["ts"])', "T2"),
    ("M14 H12 at every grid time", "S", "if grid == GRID[-1]:\n        st[\"H12\"] = st[\"H1\"]", "if True:\n        st[\"H12\"] = st[\"H1\"]", "T4"),
    ("M15 H3 without a pullback", "S", "if pull:\n        st[\"H3\"] = st[\"H1\"]", "if True:\n        st[\"H3\"] = st[\"H1\"]", "T4"),
    ("M17 today's own last VIX as the previous close", "S", "vix_prev = data.vix_close.get(past[-1]) if past else None", "vix_prev = data.vix_close.get(day)", "T3"),
    ("M18 any older close used when the last session has none", "S", "vix_prev = data.vix_close.get(past[-1]) if past else None",
     "vix_prev = ([v for d, v in sorted(data.vix_close.items()) if d < day] or [None])[-1]", "T6"),
    ("M19 stored VIX taken after the session", "S", "if SESSION[0] <= t.time() < VIX_LAST_BEFORE and (t.date() not in last", "if (t.date() not in last", "T6"),
    ("M16 V2 stored-at time ignored", "S", 'elif not R.known(v["stored"], g):\n        st["H1"] = R.UNKNOWN', 'elif False:\n        st["H1"] = R.UNKNOWN', "T2"),
]


def main() -> int:
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, which, old, new, cell in MUTANTS:
        if SRC[which].count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC[which].count(old)}")
            continue
        src = dict(SRC)
        src[which] = src[which].replace(old, new)
        try:
            got = dict((n, ok) for n, ok, _ in cells(src["R"], src["S"]))
            hit = got.get(cell) is False
            why = "failed " + ",".join(n for n, ok in got.items() if not ok)
        except Exception as e:                                # a crash is not a named catch
            hit, why = False, f"crashed {type(e).__name__}: {e}"
        caught += hit
        print(f"  {'caught' if hit else 'NOT CAUGHT'} {name} -> {cell} ({why})")
    ok = all(r[1] for r in res) and caught == len(MUTANTS)
    print(f"READ1 STAGE0 {'PASS' if ok else 'FAIL'} ({sum(r[1] for r in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
