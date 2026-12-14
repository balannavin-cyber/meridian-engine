#!/usr/bin/env python3
"""Cells and mutants for merdian_compute/situations/ladder.py and run_pa1_premium.py (S110, PA-1). No database.

    python3 tests/test_pa1_premium.py

Expected values are reasoned by hand in the comments (rule 0, third clause). The fake world prices puts by the
undiscounted Black formula at sigma 0.12 on a forward of 24230; the absolute put deltas it implies were worked
out separately from N(-d1) and are written below as literals.
"""

from __future__ import annotations

import math
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
LSRC = (REPO / "merdian_compute" / "situations" / "ladder.py").read_text(encoding="utf-8")
RSRC = (REPO / "run_pa1_premium.py").read_text(encoding="utf-8")
IST, UTC = timezone(timedelta(hours=5, minutes=30)), timezone.utc
PREV, EXP = "2026-11-10", "2026-11-17"
PREV_DAYS = [date(2026, 11, d) for d in (4, 5, 6, 9, 10)]
DAYS = [date(2026, 11, d) for d in (11, 12, 13, 16, 17)]
STRIKES = [23500 + 50 * i for i in range(21)]          # 23500 .. 24500
SPOT, FWD, SIGMA = 24210.0, 24230.0, 0.12
STOP = datetime(2026, 11, 17, 15, 30, tzinfo=IST)


def load(src, name):
    m = types.ModuleType(name)
    m.__file__ = str(REPO / ("run_pa1_premium.py" if name == "pa1" else "merdian_compute/situations/ladder.py"))
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def iso(dt):
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def N(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def put_price(run_ts, k):
    T = (STOP - run_ts).total_seconds() / (365 * 86400)
    d1 = (math.log(FWD / k) + SIGMA * SIGMA * T / 2) / (SIGMA * math.sqrt(T))
    return round(k * N(-(d1 - SIGMA * math.sqrt(T))) - FWD * N(-d1), 2)


def world(wall_rows=None, store_lag_s=360, no_calls=False, runs_at=None, gamma=None):
    """Chain runs every 5 minutes, stamped :06. Any chain or wall query without an upper bound at or before 10:35 of its
    day RAISES: the reader itself refuses a look past the decision window (rule 0a)."""
    wall_rows = wall_rows if wall_rows is not None else {time(9, 15): 24000, time(9, 50): 24000, time(9, 55): 23900, time(10, 0): 23900}
    runs_at = runs_at or (lambda d: [time(9, 55), time(10, 0), time(10, 5), time(10, 10)])
    gamma = gamma or {PREV: PREV_DAYS, EXP: DAYS}
    calls = []

    def bounded(sql):
        day = date.fromisoformat(sql.split("ts >= '")[1][:10])
        hi = datetime.fromisoformat(sql.split("ts < '")[1].split("'")[0])
        if hi > datetime.combine(day, time(10, 35), IST):
            raise AssertionError(f"read past the decision window: {hi}")
        return day

    def read(sql):
        calls.append(sql)
        if "trading_calendar" in sql:
            return []
        if "gamma_metrics" in sql:
            return [{"expiry": e, "day": d.isoformat()} for e, ds in gamma.items() for d in ds]
        if "expiry_contract_stop" in sql:
            return [{"stop": "15:30:00"}]
        day = bounded(sql)
        stamps = [datetime.combine(day, t, IST) + timedelta(seconds=6) for t in runs_at(day)]
        stamps = [t for t in stamps if t.time() >= time(10, 0)] if "option_chain_snapshots" in sql else stamps
        if "gex_cycle_history" in sql:
            return [{"ts": iso(datetime.combine(day, t, IST) + timedelta(seconds=6)), "put_wall_strike": w,
                     "created_at": iso(datetime.combine(day, t, IST) + timedelta(seconds=6 + store_lag_s))} for t, w in wall_rows.items()]
        if "group by 1, 2" in sql:
            return [{"run_id": t.strftime("r%d%H%M"), "ts": iso(t), "spot": SPOT} for t in stamps]
        rid = sql.split("run_id = '")[1].split("'")[0]
        t = next(x for x in stamps if x.strftime("r%d%H%M") == rid)
        out = []
        for k in STRIKES:
            p = put_price(t, k)
            out.append({"strike": float(k), "option_type": "PE", "bid": round(p - 0.05, 2), "ask": round(p + 0.05, 2), "iv": 12.0, "delta": -0.25})
            if not no_calls:
                c = round(p + FWD - k, 2)
                out.append({"strike": float(k), "option_type": "CE", "bid": round(c - 0.05, 2), "ask": round(c + 0.05, 2), "iv": 12.0, "delta": 0.75})
        return out
    read.calls = calls
    return read


def q(bid, ask):
    return {"bid": bid, "ask": ask}


def cells(L, M) -> dict:
    c = {}
    # P5 rule 0a at the reader: the fake raises on any chain or wall read past 10:35 of its day. A full pass must finish. The world
    #    holds two cycles; the first has no cycle before it, so one is kept: 4 entry points x 2 chain reads = 8.
    try:
        rd5 = world()
        cy, _ = M.X4.cycles_of("NIFTY", rd5)
        for expiry, days in cy:
            for n in M.SESSIONS_LEFT:
                M.run_entry("NIFTY", expiry, days, n, STOP, rd5)
        c["P5"] = len(cy) == 1 and sum("option_chain_snapshots" in s for s in rd5.calls) == 8
    except AssertionError:
        c["P5"] = False
        return c            # every later cell reads through the same guarded reader
    # L1 forward = median of K + call mid - put mid over the 5 strikes nearest spot. Four strikes say 24230, one says 24330:
    #    the median is 24230 (a mean would be 24250). Two usable pairs only: no forward.
    rows = {}
    for k, f in ((24100, 24230), (24150, 24230), (24200, 24330), (24250, 24230), (24300, 24230), (24400, 99999)):
        rows[(Dec(k), "PE")] = q(Dec("100.0"), Dec("100.2"))
        rows[(Dec(k), "CE")] = q(Dec("100.0") + f - k, Dec("100.2") + f - k)
    f = L.forward(rows, 24210)
    few = {k: v for k, v in rows.items() if k[0] in (Dec(24200), Dec(24250))}
    c["L1"] = f is not None and f["forward"] == Dec(24230) and f["strikes"] == [Dec(x) for x in (24100, 24150, 24200, 24250, 24300)] \
        and L.forward(few, 24210) is None
    # L2 at the money (F = K) with sigma sqrt(T) = 0.02: d1 = 0.01, absolute put delta = N(-0.01) = 0.5 - 0.39894 x 0.01 = 0.49601;
    #    put price = F x (2 N(0.01) - 1) = 24000 x 0.0079788 = 191.49. Deeper out of the money has a smaller delta.
    T = 0.04
    c["L2"] = abs(L.abs_put_delta(24000, 24000, T, 0.1) - 0.49601) < 1e-5 and abs(L.black_put(24000, 24000, T, 0.1) - 191.49) < 0.01 \
        and L.abs_put_delta(24000, 23500, T, 0.1) < L.abs_put_delta(24000, 23800, T, 0.1) < 0.5
    # L3 implied volatility returns the volatility that made the price; a price at intrinsic has none
    p = L.black_put(24230, 23900, 0.017, 0.15)
    iv = L.implied_vol_put(p, 24230, 23900, 0.017)
    c["L3"] = iv is not None and abs(iv - 0.15) < 1e-6 and L.implied_vol_put(0.0, 24230, 23900, 0.017) is None \
        and L.implied_vol_put(100.0, 24230, 24330, 0.017) is None and L.implied_vol_put(5.0, 24230, 23900, 0) is None
    # L4 nearest delta; an exact tie goes to the lower strike. 0.3125 is 0.0625 from both 0.25 and 0.375 (exact in binary).
    d = {Dec(24000): {"delta": 0.25}, Dec(24050): {"delta": 0.375}, Dec(24100): {"delta": 0.5}}
    c["L4"] = L.select_by_delta(d, 0.3125) == Dec(24000) and L.select_by_delta(d, 0.45) == Dec(24100) and L.select_by_delta({}, 0.3) is None
    # L5 credit = short BID - long ASK = 40.0 - 0.6 = 39.4; max loss = 250 - 39.4 = 210.6; ratio 39.4 / 210.6
    pick = {"short": Dec(23950), "long": Dec(23700), "width": Dec(250)}
    a = L.adequacy(pick, {(Dec(23950), "PE"): q(40.0, 40.1), (Dec(23700), "PE"): q(0.5, 0.6)})
    neg = L.adequacy(pick, {(Dec(23950), "PE"): q(0.5, 0.6), (Dec(23700), "PE"): q(0.5, 0.6)})
    c["L5"] = a["status"] == "OK" and a["credit"] == Dec("39.4") and a["max_loss"] == Dec("210.6") and a["ratio"] == Dec("39.4") / Dec("210.6") \
        and L.adequacy(pick, {(Dec(23950), "PE"): q(40.0, 40.1), (Dec(23700), "PE"): q(0.0, 0.6)})["status"] == "NO_USABLE_QUOTE" \
        and neg["status"] == "NON_POSITIVE_CREDIT" and neg["credit"] == Dec("-0.1")
    # L6 expected move at the strike nearest the forward: (100.1 + 90.1) / 0.798
    em = L.expected_move({(Dec(24200), "CE"): q(100.0, 100.2), (Dec(24200), "PE"): q(90.0, 90.2),
                          (Dec(24000), "CE"): q(250.0, 250.2), (Dec(24000), "PE"): q(20.0, 20.2)}, Dec(24230))
    c["L6"] = em == Dec("190.2") / Dec("0.798") and L.expected_move({}, Dec(24230)) is None
    # L7 only puts strictly below the bound get a delta
    rd = world()
    run = M.entry_run("NIFTY", DAYS[0], EXP, rd)
    ds = L.put_deltas(run["rows"], Dec(24230), L.years_to(run["run_ts"], STOP), run["spot"])
    c["L7"] = max(ds) == Dec(24200) and all(k < Dec("24210") for k in ds)
    # P1 the entry session: 4 left is the first day of a five-session cycle, 1 left the day before expiry; a short cycle has no 4
    c["P1"] = [M.entry_day(DAYS, n) for n in (4, 3, 2, 1)] == DAYS[:4] and M.entry_day(DAYS[2:], 4) is None and M.entry_day(DAYS[2:], 2) == DAYS[2]
    e4 = M.run_entry("NIFTY", EXP, DAYS, 4, STOP, rd)
    e1 = M.run_entry("NIFTY", EXP, DAYS, 1, STOP, world())
    m4, m1 = e4["methods"], e1["methods"]
    # P2 own delta picks. 4 sessions left (T = 0.017066): 24000 0.2689, 24050 0.3144, 24100 0.3628, 24150 0.4134.
    #    1 session left (T = 0.003367): 24100 0.2189, 24150 0.3162, 24200 0.4280 -> 0.30 and 0.35 both land on 24150.
    c["P2"] = (e4["forward"] == Dec(24230) and abs(e4["years"] - 0.017066) < 1e-6
               and [m4[f"DELTA-{t}"]["short"] for t in ("0.30", "0.35", "0.40")] == [Dec(24050), Dec(24100), Dec(24150)]
               and abs(m4["DELTA-0.30"]["own_delta"] - 0.3144) < 0.002 and abs(m4["DELTA-0.30"]["own_iv"] - 0.12) < 0.002
               and [m1[f"DELTA-{t}"]["short"] for t in ("0.30", "0.35", "0.40")] == [Dec(24150), Dec(24150), Dec(24200)]
               and m4["DELTA-0.30"]["vendor_delta"] == Dec("0.25") and e4["day"] == DAYS[0] and e1["day"] == DAYS[3])
    # P3 distance picks, spot 24210: 0.5 % -> at or below 24088.95 -> 24050; 1 % -> 23967.9 -> 23950; 1.5 % -> 23846.85 -> 23800.
    #    long = nearest to short - 242.1: 24050 -> 23807.9 -> 23800; 23950 -> 23700; 23800 -> 23557.9 -> 23550
    c["P3"] = [(m4[n]["short"], m4[n]["long"]) for n in ("DIST-0.5", "DIST-1.0", "DIST-1.5")] == \
        [(Dec(24050), Dec(23800)), (Dec(23950), Dec(23700)), (Dec(23800), Dec(23550))] \
        and m4["DIST-1.0"]["distance_pct"] == Dec(260) / Dec(24210) * 100
    # P4 the wall as known at the run (10:00:06). Stored six minutes late: the 09:55 and 10:00 rows are not known, the 09:50 row is
    #    -> wall 24000 -> short strictly below -> 23950. Stored 50 s late: the 09:55 row is known -> 23900 -> 23850.
    fast = M.run_entry("NIFTY", EXP, DAYS, 4, STOP, world(store_lag_s=50))
    c["P4"] = (e4["wall"] == Dec(24000) and m4["WALL"]["short"] == Dec(23950) and m4["WALL"]["distance_from_wall"] == Dec(50)
               and fast["wall"] == Dec(23900) and fast["methods"]["WALL"]["short"] == Dec(23850)
               and M.run_entry("NIFTY", EXP, DAYS, 4, STOP, world(wall_rows={}))["methods"]["WALL"]["status"] == "NO_WALL_KNOWN"
               and M.run_entry("NIFTY", EXP, DAYS, 4, STOP, world(wall_rows={time(9, 30): 24210}))["methods"]["WALL"]["status"] == "SPOT_NOT_ABOVE_WALL")
    # P6 no run at 10:00 but one at 10:05: the 10:05 run is the decision run. No run from 10:00 to 10:30: a state, not a guess.
    late = M.run_entry("NIFTY", EXP, DAYS, 4, STOP, world(runs_at=lambda d: [time(9, 55), time(10, 5)]))
    none = M.run_entry("NIFTY", EXP, DAYS, 4, STOP, world(runs_at=lambda d: [time(9, 55)]))
    c["P6"] = late["cycle_ts"] == datetime.combine(DAYS[0], time(10, 5), IST) and none["status"] == "NO_RUN_AT_ENTRY" and none["methods"] == {}
    # P7 the summary by hand. Ratios 0.03, 0.05, 0.12, 0.31 and one unpriced: bins <5 | 5-10 | 10-15 | 15-20 | 20-30 | >=30
    #    = 1, 1, 1, 0, 0, 1 (0.05 belongs to 5-10); median by nearest rank of 4 values is the third, 0.12.
    ent = [{"sessions_left": 4, "methods": {"DIST-1.0": {"status": "OK", "ratio": Dec(r), "own_delta": 0.2, "distance_pct": Dec(1)}}}
           for r in ("0.03", "0.05", "0.12", "0.31")] + [{"sessions_left": 4, "methods": {"DIST-1.0": {"status": "NO_USABLE_QUOTE"}}}]
    s = [x for x in M.summarise(ent) if x["method"] == "DIST-1.0"][0]
    c["P7"] = s["bins"] == [1, 1, 1, 0, 0, 1] and s["priced"] == 4 and s["entries"] == 5 and s["ratio"]["median"] == Dec("0.12") \
        and s["ratio"]["min"] == Dec("0.03") and s["ratio"]["max"] == Dec("0.31") and s["status"] == {"OK": 4, "NO_USABLE_QUOTE": 1}
    # P8 the frozen numbers, and read-only
    low = RSRC.lower()
    c["P8"] = (M.SESSIONS_LEFT == (4, 3, 2, 1) and M.DISTANCES == (Dec("0.005"), Dec("0.01"), Dec("0.015")) and M.DELTAS == (0.30, 0.35, 0.40)
               and M.BINS == (Dec("0.05"), Dec("0.10"), Dec("0.15"), Dec("0.20"), Dec("0.30")) and L.MODEL == "BLACK76-FWD-UNDISC-1"
               and all(x.lstrip().lower().startswith(("select", "with")) for x in rd.calls)
               and not any(x in low for x in ("insert into", "update public", "delete from", "supabase", "requests")))
    # P9 no call quotes: no forward, so no own delta. Delta methods say so; distance methods are still priced.
    nc = M.run_entry("NIFTY", EXP, DAYS, 4, STOP, world(no_calls=True))
    c["P9"] = nc["forward"] is None and nc["methods"]["DELTA-0.30"]["status"] == "NO_OWN_DELTA" and nc["methods"]["DIST-1.0"]["status"] == "OK" \
        and nc["methods"]["DIST-1.0"]["own_delta"] is None
    return c


LADDER_MUTANTS = {
    "LM1 the forward is a mean": (("    return {\"forward\": _median([v for _, v in near]),", "    return {\"forward\": sum(v for _, v in near) / len(near),"), ["L1"]),
    "LM2 the delta is the call's": (("    return norm_cdf(-_d1(F, K, T, sigma))", "    return norm_cdf(_d1(F, K, T, sigma))"), ["L2"]),
    "LM3 the credit is taken at the wrong sides": (("    credit = D(s[\"bid\"]) - D(l[\"ask\"])", "    credit = D(s[\"ask\"]) - D(l[\"bid\"])"), ["L5"]),
    "LM4 a delta tie goes to the higher strike": (("key=lambda k: (abs(deltas[k][\"delta\"] - target), k))", "key=lambda k: (abs(deltas[k][\"delta\"] - target), -k))"), ["L4"]),
    "LM5 puts at or above spot get a delta": (("        if typ == \"PE\" and k < D(below):", "        if typ == \"PE\":"), ["L7"]),
    "LM6 the forward needs only two pairs": (("FORWARD_MIN = 3 ", "FORWARD_MIN = 2 "), ["L1"]),
    "LM7 time uses a 252-day year": (("YEAR_SECONDS = 365 * 86400", "YEAR_SECONDS = 252 * 86400"), ["P2"]),
}
RUNNER_MUTANTS = {
    "M1 the chain is read to the session end": (("READ_UNTIL = time(10, 35) ", "READ_UNTIL = time(15, 30) "), ["P5"]),
    "M2 a wall row stored after the run is used": (("    known = [r for r in rows if RS.ts(r[\"created_at\"]) <= known_by]", "    known = rows"), ["P4"]),
    "M3 the entry session is one day late": (("    return days[-1 - left] if len(days) > left else None", "    return days[-left] if len(days) > left else None"), ["P1"]),
    "M4 the short may sit on the wall": (("        p = H.pick_put_spread(puts, spot, wall, X1.WIDTH, strict=True)", "        p = H.pick_put_spread(puts, spot, wall, X1.WIDTH, strict=False)"), ["P4"]),
    "M5 the distance is ignored": (("spot * (1 - d), X1.WIDTH", "spot, X1.WIDTH"), ["P3"]),
    "M6 a ratio on a bin edge falls in the lower bin": (("(edges[i] is None or r >= edges[i]) and (edges[i + 1] is None or r < edges[i + 1])", "(edges[i] is None or r > edges[i]) and (edges[i + 1] is None or r <= edges[i + 1])"), ["P7"]),
    "M7 spot at or below the wall still picks": (("    elif not spot > wall:", "    elif False:"), ["P4"]),
    "M8 an unpriced delta method borrows a distance pick": (("\"OK\" if p else (\"NO_OWN_DELTA\" if k is None else \"NO_STRIKE\"))", "\"OK\")\n        out[f\"DELTA-{t:.2f}\"] = out[f\"DELTA-{t:.2f}\"] if p else out[\"DIST-1.0\"]"), ["P9"]),
}


def main() -> int:
    L = load(LSRC, "ladder")
    M = load(RSRC, "pa1")
    res = cells(L, M)
    bad = [k for k, v in res.items() if not v]
    print("cells:", "all pass" if not bad else f"FAIL {bad}")
    caught = 0
    for group, src, which in ((LADDER_MUTANTS, LSRC, "ladder"), (RUNNER_MUTANTS, RSRC, "pa1")):
        for name, ((old, new), want) in group.items():
            if src.count(old) != 1:
                print(f"  NOT APPLIED ({src.count(old)} anchors): {name}")
                continue
            msrc = src.replace(old, new)
            try:
                if which == "ladder":
                    Lm = load(msrc, "ladder")
                    Mm = load(RSRC, "pa1")
                    Mm.L = Lm
                    r = cells(Lm, Mm)
                else:
                    r = cells(L, load(msrc, "pa1"))
                failed = [k for k, v in r.items() if not v]
            except Exception as e:      # a crash is not a catch by the named cell
                failed = [f"CRASH {type(e).__name__}"]
            ok = any(w in failed for w in want)
            caught += ok
            print(f"  {'caught' if ok else 'NOT CAUGHT'}: {name} -> {failed}")
    total = len(LADDER_MUTANTS) + len(RUNNER_MUTANTS)
    good = not bad and caught == total
    print(f"PA1 PREMIUM {'PASS' if good else 'FAIL'} ({len(res) - len(bad)}/{len(res)}; {caught}/{total})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
