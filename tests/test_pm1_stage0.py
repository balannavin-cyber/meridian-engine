#!/usr/bin/env python3
"""PM-1 stage 0: the observation points on hand-built lives, and one end-to-end pass on the synthetic week.

Rule 0 -- what each cell would catch:
  P1  a level point is not the FIRST checkpoint at or above its level; IHV has the wrong sign
  P2  GB uses a peak not yet seen; Z fires without a P25 before it; the four classes are mis-assigned
  P3  the checkpoint at which the stop fires is treated as a point; "no chance to act" is claimed for a planned exit
  P4  EOS is valued from a stale quote, depends on surviving the night, or exists on expiry day; sessions ahead
      are counted from how long the position lived
  P5  a position stopped at expiry day's first quote is given an XD
  P6  the largest fall is not measured from the first level; a thinly covered interval is called comparable
  P7  the life built from a stored path does not end at the stop arm's own result
"""
from __future__ import annotations

import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_pm1_stage0 as P  # noqa: E402

SRC = (REPO / "run_pm1_stage0.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))
A, B, C = date(2026, 9, 7), date(2026, 9, 8), date(2026, 9, 9)


def at(d, hh, mm):
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=IST)


def mk(vals, ts=None, stopped=False, credit=1000, xd=C, entry=None):
    ts = ts or [at(A, 10, 5) + timedelta(minutes=5 * k) for k in range(len(vals))]
    v = [None if x is None else D(x) for x in vals]
    return {"week": "w", "left": 2, "side": "PUT", "ts": ts, "vals": v, "costs": [None if x is None else D(credit) - x for x in v],
            "credit_r": D(credit), "rupees": v[-1], "stopped": stopped, "entry_ts": entry or at(ts[0].date(), 10, 0), "xd": xd,
            "days": [A, B, C], "spots": []}


def kinds(L, M):
    return {o["kind"]: o for o in M.observations(L)["obs"]}


def cells(mod=None) -> list:
    M = mod or P
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def p1():
        k = kinds(mk([100, 250, 240, 510, 760, 900]), M)
        ok = (k["P25"]["value"] == 250 and k["P25"]["min_from_entry"] == 10 and k["P50"]["value"] == 510 and k["P75"]["value"] == 760
              and k["P25"]["ihv"] == 650 and k["P25"]["cls"] == "BETTER_NO_DIP" and k["P25"]["improve"] == 650 and k["P25"]["deteriorate"] == -10
              and k["P25"]["final"] == "WON" and k["P25"]["room"] == 2000 - 750 and "GB" not in k and "Z" not in k)
        return ok, "250 of 1,000 is P25 at the second checkpoint; holding from there added 650"
    cell("P1", p1)

    def p2():
        k = kinds(mk([300, 400, 140, -10, -50, 200]), M)
        early = kinds(mk([300, 40, 600]), M)
        none = kinds(mk([-10, 300, 500]), M)
        dip = kinds(mk([300, 0, 500]), M)
        bad = kinds(mk([300, 100, -2000], stopped=True), M)
        ok = (k["GB"]["value"] == 140 and k["Z"]["value"] == -10 and k["P25"]["cls"] == "LITTLE_WORSE" and early["GB"]["value"] == 40
              and "Z" not in none and dip["P25"]["cls"] == "BETTER_AFTER_DIP" and bad["P25"]["cls"] == "MUCH_WORSE" and bad["P25"]["final"] == "STOPPED"
              and k["Z"]["cls"] == "BETTER_NO_DIP")
        return ok, "GB against the peak seen so far; Z only after P25; four classes from the observation's own value"
    cell("P2", p2)

    def p3():
        a = kinds(mk([100, 300], stopped=True), M)
        b = kinds(mk([300, None, -2000], stopped=True), M)
        c = kinds(mk([300, 100, -2000], stopped=True), M)
        d = kinds(mk([300, 400]), M)
        ok = ("P25" not in a and b["P25"]["no_chance"] and b["P25"]["chances"] == 0 and not c["P25"]["no_chance"] and c["P25"]["chances"] == 1
              and not d["P25"]["no_chance"] and d["P25"]["min_left"] == 5)
        return ok, "the stop's own checkpoint is no point; no chance to act needs a stop with no usable quote before it"
    cell("P3", p3)

    def p4():
        ts = [at(A, 14, 55), at(A, 15, 0), at(A, 15, 10), at(A, 15, 15), at(A, 15, 20), at(B, 9, 15), at(B, 15, 15), at(C, 9, 15), at(C, 13, 30)]
        o = M.observations(mk([50, None, 70, None, 80, 90, 95, 100, 120], ts))["obs"]
        eos = [x for x in o if x["kind"] == "EOS"]
        stale = [x for x in M.observations(mk([50, None, None, None, 80, 90, 95, 100, 120], ts))["obs"] if x["kind"] == "EOS"]
        late = [x for x in M.observations(mk([50, None, 70, None, -2000], ts[:5], stopped=True))["obs"] if x["kind"] == "EOS"]
        onit = [x for x in M.observations(mk([50, None, 70, -2000], ts[:4], stopped=True))["obs"] if x["kind"] == "EOS"]
        nxt = [x for x in M.observations(mk([50, 60, -2000], [at(A, 15, 10), at(A, 15, 15), at(B, 9, 15)], stopped=True))["obs"] if x["kind"] == "EOS"]
        ok = (len(eos) == 2 and eos[0]["value"] == 70 and eos[0]["sessions_ahead"] == 2 and eos[1]["value"] == 95 and eos[1]["sessions_ahead"] == 1
              and len(stale) == 2 and stale[0]["fresh"] is False and stale[0]["value"] is None
              and len(late) == 1 and late[0]["no_chance"] and not onit
              and len(nxt) == 1 and nxt[0]["next_open_stop"] and nxt[0]["no_chance"] and nxt[0]["sessions_ahead"] == 2)
        return ok, "15:15, a quote from 15:00 on, never a stale one; exists though a stop follows at 15:20; none on expiry day"
    cell("P4", p4)

    def p5():
        x = M.observations(mk([10, -2000], [at(B, 15, 15), at(C, 9, 15)], stopped=True, entry=at(B, 10, 0)))
        y = M.observations(mk([10, 20, 30], [at(B, 15, 15), at(C, 9, 15), at(C, 13, 30)], entry=at(B, 10, 0)))
        ok = (x["stopped_at_xd_open"] and not any(o["kind"] == "XD" for o in x["obs"]) and not y["stopped_at_xd_open"]
              and [o["value"] for o in y["obs"] if o["kind"] == "XD"] == [20])
        return ok, "a stop at expiry day's first quote is counted apart; otherwise XD is that first quote"
    cell("P5", p5)

    def p6():
        L = mk([0], [at(A, 10, 5)])
        L["spots"] = [(at(A, 10, 0) + timedelta(minutes=5 * k, seconds=30), s) for k, s in enumerate([100, 101, 99, 100, 98, 99, 100, 100, 100, 100])]
        full = {P.key5(t): v for (t, _), v in zip(L["spots"], [200, 198, 199, 190, 195, 196, 197, 198, 199, 200])}
        thin = dict(list(full.items())[:8])
        a, b = M.matched(L, full), M.matched(L, thin)
        ok = (M.fall_pct([100, 101, 99]) == 1.0 and M.fall_pct([100, 101]) == 0.0 and abs(a["own"] - 2.0) < 1e-9 and abs(a["other"] - 5.0) < 1e-9
              and a["comparable"] and not b["comparable"] and b["other"] is None and M.key5(at(A, 10, 7).replace(second=30)) == at(A, 10, 5))
        return ok, "falls are measured from the first level; eight of ten checkpoints is not comparable"
    cell("P6", p6)

    def p7():
        rates = dict(T1.TC.RATES)
        big = T1.find(T1.D2, time(11, 0), time(12, 0), 2.2, 3.5)
        ok = True
        for spot in (None, T1.fall(T1.D2, time(11, 0), time(12, 0), big)):
            pl, cl, cyc = T1.setup(spot)
            for p in (T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")):
                L = M.life(p, rates)
                o = M.observations(L)["obs"]
                ok &= L["rupees"] == M.S2.arms_of(p, rates)["S2a"]["rupees"] and all(x["value"] + x["ihv"] == L["rupees"] for x in o if x["fresh"])
                ok &= all(x["ts"] < L["ts"][-1] or not L["stopped"] for x in o)
        pl, cl, cyc = T1.setup()
        calm = {o["kind"] for o in M.observations(M.life(T2.pos(pl, cyc), rates))["obs"]}
        d = M.build("X", [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], rates, [], check=lambda p, r: M.S2.arms_of(p, r)["S2a"]["rupees"])
        ok &= {"P25", "P50", "EOS", "XD"} <= calm and d["mismatch"] == 0 and len(d["lives"]) == 2
        return ok, "the life ends at the stop arm's own result; a calm put passes P25, P50, the closes and expiry-day open"
    cell("P7", p7)
    return res


MUTANTS = [
    ("holding value has the wrong sign", '    ihv = L["rupees"] - v', '    ihv = v - L["rupees"]', "P1"),
    ("a level needs to be exceeded", "            if name not in done and v >= lvl * C:", "            if name not in done and v > lvl * C:", "P1"),
    ("GB uses the highest value of the whole life", "        peak = v if peak is None else max(peak, v)", "        peak = max(x for x in vals if x is not None)", "P2"),
    ("Z fires without a P25", '        if "Z" not in done and p25_at is not None and i > p25_at and v <= 0:', '        if "Z" not in done and v <= 0:', "P2"),
    ("a dip is not told from no dip", '("BETTER_AFTER_DIP" if det <= -band else "BETTER_NO_DIP")', '("BETTER_NO_DIP" if det <= -band else "BETTER_NO_DIP")', "P2"),
    ("the stop's checkpoint is a point", '    last = n - 1 if not L["stopped"] else n - 2', "    last = n - 1", "P3"),
    ("no chance to act is claimed for a planned exit", '    o["no_chance"] = o["chances"] == 0 and L["stopped"] and i < n - 1', '    o["no_chance"] = o["chances"] == 0 and i < n - 1', "P3"),
    ("EOS takes a stale quote", "        fresh = [k for k in idx if vals[k] is not None and ts[k].time() >= EOS_FRESH]", "        fresh = [k for k in idx if vals[k] is not None]", "P4"),
    ("EOS needs the position to survive the day", '        if not (L["entry_ts"] < cut < exit_ts):', '        if not (L["entry_ts"] < cut < exit_ts) or exit_ts.date() == d:', "P4"),
    ("sessions ahead counted from how long it lived", '    o["sessions_ahead"] = sum(1 for d in L["days"] if L["ts"][i].date() < d <= L["xd"])', '    o["sessions_ahead"] = len({t.date() for t in L["ts"] if t.date() > L["ts"][i].date()})', "P4"),
    ("a stop at expiry day's open gets an XD", '            if L["stopped"] and first == n - 1:', "            if False:", "P5"),
    ("the fall is peak to trough", "(levels[0] - min(levels)) / levels[0] * 100)", "(max(levels) - min(levels)) / levels[0] * 100)", "P6"),
    ("thin coverage is comparable", "    ok = bool(keys) and len(seen) / len(keys) >= need", "    ok = bool(keys)", "P6"),
    ("the life stops one checkpoint early", "    for t, q, s in rows[i_in + 1:i_out + 1]:", "    for t, q, s in rows[i_in + 1:i_out]:", "P7"),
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
        m = types.ModuleType("run_pm1_stage0_under_test")
        m.__file__ = str(REPO / "run_pm1_stage0.py")
        exec(compile(SRC.replace(old, new), "run_pm1_stage0.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"PM1-STAGE0 {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
