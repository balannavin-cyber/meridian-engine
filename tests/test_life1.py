#!/usr/bin/env python3
"""LIFE-1: the marks, legs, segments, extremes and attribution of a position's life, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  L1  a mark is taken at the wrong time (close after 15:30, open before 09:20, an expiry mark off its time)
  L2  the cost to close or a leg is taken at the wrong side of the quote; the two legs do not add to the position
  L3  the lines of a life do not add up to credit minus cost to close; the entry spread is lost
  L4  PREFIX PROPERTY (rule 0a): data after a mark changes that mark or the extremes of a day already ended
  L5  a part of life is given the wrong name (a night counted as a session)
  L6  an UNKNOWN mark is filled from a later cycle, or a segment is bridged across it
  L7  the attribution has the wrong sign or does not add back to the segment
  L8  a day's worst point is missed or mis-signed, so a dip inside the day is hidden
  L9  the best close includes expiry-day marks; the result if closed differs from the campaign ledger
  L10 intrinsic and time value are wrong for a spread the index has gone through
  L11 the call side is not the mirror of the put side (rule 22)
  E1  the runner's tables do not run end to end on built lives, or its lines do not reconcile there
"""
from __future__ import annotations

import contextlib
import importlib
import io
import os
import sys
import tempfile
import types
from datetime import datetime, time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_carry1 as TC  # noqa: E402  (the synthetic week and its chain)
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402

SRC = (REPO / "merdian_compute" / "situations" / "lifecycle.py").read_text(encoding="utf-8")
D1, D2, D3, IST = TC.D1, TC.D2, TC.D3, TC.IST
META = {"symbol": "TEST", "week": TC.EXP, "lot": TC.LOT, "rates": TC.RATES, "exchange": "NSE"}
LABELS = ["ENTRY", "EOD-2", "OPEN-1", "EOD-1", "OPEN-0", "EXP 10:00", "EXP 13:30", "EXP 14:15", "EXP 14:30", "EXP 15:15"]


def load(src: str):
    importlib.import_module("merdian_compute.situations")
    m = types.ModuleType("merdian_compute.situations.lifecycle_under_test")
    m.__package__ = "merdian_compute.situations"
    exec(compile(src, "lifecycle.py", "exec"), m.__dict__)
    return m


def at(d, hh, mm):
    return datetime(d.year, d.month, d.day, hh, mm, tzinfo=IST)


def lives(LF, data) -> dict:
    cyc = K.mark_at(data[D1], at(D1, 10, 0))
    run = cyc["run"]
    F, T = TC.ft(run)
    k = L.select_by_delta(L.put_deltas(run["rows"], F, T, run["spot"]), 0.30)
    puts = sorted(s for s, typ in run["rows"] if typ == "PE")
    pp = H.pick_put_spread(puts, run["spot"], k, K.WIDTH, strict=False)
    cp = C.pick_call_spread(run["rows"], run["spot"], F, T, 0.30, K.WIDTH)
    return {"PUT": LF.life("PUT", H.spread_legs(TC.EXP, pp), pp, cyc, TC.DAYS, data, TC.ft, META),
            "CALL": LF.life("CALL", C.call_legs(TC.EXP, cp), cp, cyc, TC.DAYS, data, TC.ft, META)}


def cells(src=None) -> list:
    LF = load(src or SRC)
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:  # a mutant may crash; that is a caught cell
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))
    data, _ = TC.world()
    P = lives(LF, data)
    put = P["PUT"]
    by = {m["label"]: m for m in put["marks"]}

    def l1():
        ok = ([m["label"] for m in put["marks"]] == LABELS and by["EOD-2"]["ts"] == at(D1, 15, 30) and by["OPEN-1"]["ts"] == at(D2, 9, 20)
              and by["EOD-1"]["ts"] == at(D2, 15, 30) and by["OPEN-0"]["ts"] == at(D3, 9, 20) and by["EXP 13:30"]["ts"] == at(D3, 13, 30)
              and by["EXP 14:30"]["ts"] == at(D3, 14, 30) and by["EXP 15:15"]["ts"] == at(D3, 15, 15) and put["cohort"] == 2
              and [m["left"] for m in put["marks"]] == [2, 2, 1, 1, 0, 0, 0, 0, 0, 0])
        return ok, f"labels {len(put['marks'])}; close at {by['EOD-2']['ts'].time()}, open at {by['OPEN-1']['ts'].time()}"
    cell("L1", l1)

    def l2():
        sb, sa = TC.quote(data, D1, "15:30", put["short"], "PE")
        lb, la = TC.quote(data, D1, "15:30", put["long"], "PE")
        esb, _ = TC.quote(data, D1, "10:00", put["short"], "PE")
        _, ela = TC.quote(data, D1, "10:00", put["long"], "PE")
        m = by["EOD-2"]
        legs = LF.leg_pnl(put, m)
        adds = all(LF.leg_pnl(put, x)["short"] + LF.leg_pnl(put, x)["long"] == LF.cumulative(put, x) for x in put["marks"])
        ok = (m["L"] == sa - lb and put["credit"] == esb - ela and legs["short"] == esb - sa and legs["long"] == lb - ela and adds)
        return ok, f"cost to close {m['L']} want {sa - lb}; legs add to the position at every mark: {adds}"
    cell("L2", l2)

    def l3():
        rc = LF.reconcile(put)
        rc2 = LF.reconcile(put, "EOD-2")
        ok = (rc["lines"] == rc["credit_minus_cost"] and rc2["lines"] == rc2["credit_minus_cost"]
              and LF.entry_spread(put) == Dec("-0.2000") and rc["lines"] != rc2["lines"])
        return ok, f"lines {rc['lines']} vs {rc['credit_minus_cost']}; entry spread {LF.entry_spread(put)}"
    cell("L3", l3)

    def l4():
        def later(ts):
            return TC.base_spot(ts) + (150.0 if (ts.date(), ts.time()) > (D1, time(15, 30)) else 0.0)
        d2_, _ = TC.world(spot=later)
        Q = lives(LF, d2_)["PUT"]
        keys = ("ts", "L", "spot", "short_delta", "atm_vol", "intrinsic", "short_ask", "long_bid")
        same = all(put["marks"][i][k] == Q["marks"][i][k] for i in (0, 1) for k in keys)
        day = all(put["days"][0][k] == Q["days"][0][k] for k in ("start", "end", "best", "worst", "best_ts", "worst_ts", "n"))
        return same and day and put["marks"][2]["L"] != Q["marks"][2]["L"], f"marks to the first close unchanged {same}; that day's extremes unchanged {day}"
    cell("L4", l4)

    def l5():
        got = [s["type"] for s in LF.segments(put)]
        want = ["ENTRY-DAY", "OVERNIGHT", "SESSION", "OVERNIGHT", "EXP open-10:00", "EXP 10:00-13:30", "EXP 13:30-14:15",
                "EXP 14:15-14:30", "EXP 14:30-15:15"]
        return got == want and set(got) <= set(LF.SEGMENT_TYPES), f"{got}"
    cell("L5", l5)

    def l6():
        drop = {(D2, t): [(put["short"], "PE")] for t in ("15:15", "15:20", "15:25", "15:30")}
        drop[(D3, "13:30")] = [(put["short"], "PE")]
        dm, _ = TC.world(drop=drop)
        q = lives(LF, dm)["PUT"]
        b = {m["label"]: m for m in q["marks"]}
        segs = {(s["from"], s["to"]): s for s in LF.segments(q)}
        ok = (b["EOD-1"]["L"] is None and b["EOD-1"]["why"] == "NO_USABLE_QUOTE" and b["EXP 13:30"]["L"] is None
              and b["EXP 13:30"]["ts"] == at(D3, 13, 30) and segs[("OPEN-1", "EOD-1")]["gain"] is None
              and segs[("EOD-1", "OPEN-0")]["gain"] is None and segs[("EXP 10:00", "EXP 13:30")]["gain"] is None
              and LF.reconcile(q) is None and LF.peaks(q, TC.SLIP)["peak_label"] == "EOD-2" and b["EXP 14:15"]["L"] is not None)
        return ok, f"missing close -> {b['EOD-1']['why']}; missing 13:30 not taken from 13:35; lines not bridged"
    cell("L6", l6)

    def l7():
        def gap_down(ts):
            return 20000.0 - (100.0 if ts.date() >= D2 else 0.0)
        dg, _ = TC.world(spot=gap_down)
        q = lives(LF, dg)["PUT"]
        segs = LF.segments(q)
        night, first = segs[1], segs[0]
        a, a0 = night["attr"], first["attr"]
        back = all(abs((s["attr"]["spot"] + s["attr"]["time"] + s["attr"]["vol"] + s["attr"]["other"]) - float(s["gain"])) < 1e-9
                   for s in segs if s["attr"])
        ok = (night["type"] == "OVERNIGHT" and a["spot"] < 0 and abs(a["spot"]) > abs(a["time"]) and a["time"] > 0
              and abs(a["vol"]) < 0.5 and abs(a0["spot"]) < 1e-9 and a0["time"] > 0 and back and float(night["gain"]) < 0)
        return ok, f"night with a 100-point fall: spot {a['spot']:.2f} time {a['time']:.2f} vol {a['vol']:.2f} other {a['other']:.2f}; adds back {back}"
    cell("L7", l7)

    def l8():
        def spike(ts):
            return 20000.0 - (200.0 if ts.date() == D2 and time(11, 30) <= ts.time() <= time(11, 45) else 0.0)
        ds, _ = TC.world(spot=spike)
        q = lives(LF, ds)["PUT"]
        d = q["days"][1]
        ok = (d["day"] == D2 and time(11, 30) <= d["worst_ts"].time() <= time(11, 45) and d["worst"] > max(d["start"], d["end"]) * 2
              and d["best"] <= min(d["start"], d["end"]) and d["start_label"] == "OPEN-1" and d["end_label"] == "EOD-1"
              and q["days"][2]["end_label"] == "EXP 14:30")
        return ok, f"start {d['start']} end {d['end']} worst {d['worst']} at {d['worst_ts'].time()}"
    cell("L8", l8)

    def l9():
        pk = LF.peaks(put, TC.SLIP)
        eods = [LF.net_if_closed(put, by[x], TC.SLIP) for x in ("EOD-2", "EOD-1")]
        want = K.campaign_rupees(put["legs"], put["q_open"], by["EXP 14:30"]["q"], TC.LOT, TC.RATES, "NSE", TC.SLIP)
        late = LF.net_if_closed(put, by["EXP 15:15"], TC.SLIP)
        ok = (pk["final"] == want and pk["peak_eod"] == max(eods) and pk["peak_label"].startswith("EOD") and pk["giveback"] == max(eods) - want
              and late > max(eods) and pk["ever_ahead"] == (max(eods) > 0))
        return ok, f"best close {pk['peak_eod']} at {pk['peak_label']}; final {pk['final']}; later expiry mark {late} not counted as a close"
    cell("L9", l9)

    def l10():
        def through(ts):
            return 19800.0 if ts.date() >= D2 else 20000.0
        dt_, _ = TC.world(spot=through)
        q = lives(LF, dt_)["PUT"]
        m = {x["label"]: x for x in q["marks"]}["EOD-1"]
        ks, kl = float(q["short"]), float(q["long"])
        want = max(0.0, ks - 19800.0) - max(0.0, kl - 19800.0)
        ok = (ks > 19800.0 and abs(m["intrinsic"] - want) < 1e-9 and want > 0 and abs(m["time_value"] - (float(m["L"]) - want)) < 1e-9
              and m["dist"] < 0 and by["EOD-2"]["intrinsic"] == 0.0 and by["EOD-2"]["dist"] > 0)
        return ok, f"short {ks:.0f}, spot 19800: intrinsic {m['intrinsic']:.1f} want {want:.1f}; time value {m['time_value']:.2f}"
    cell("L10", l10)

    def l11():
        def up(ts):
            return 20300.0 if ts.date() >= D2 else 20000.0
        du, _ = TC.world(spot=up)
        c = lives(LF, du)["CALL"]
        m = {x["label"]: x for x in c["marks"]}["EOD-1"]
        sb, sa = TC.quote(du, D2, "15:30", c["short"], "CE")
        lb, la = TC.quote(du, D2, "15:30", c["long"], "CE")
        ks, kl = float(c["short"]), float(c["long"])
        want = max(0.0, 20300.0 - ks) - max(0.0, 20300.0 - kl)
        e = c["marks"][0]
        ok = (ks < kl and m["L"] == sa - lb and abs(m["intrinsic"] - want) < 1e-9 and want > 0 and m["dist"] < 0 and e["dist"] > 0
              and LF.leg_pnl(c, m)["long"] > 0 and LF.leg_pnl(c, m)["short"] < 0 and LF.reconcile(c)["lines"] == LF.reconcile(c)["credit_minus_cost"])
        return ok, f"call through its short strike: intrinsic {m['intrinsic']:.1f} want {want:.1f}; bought leg {LF.leg_pnl(c, m)['long']}"
    cell("L11", l11)

    def e1():
        import run_life1 as R
        saved, R.LF = R.LF, LF
        try:
            ps = list(P.values())
            flat = R.flatten(ps)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                out = R.report("TEST", ps, {}, 1, flat)
            text = buf.getvalue()
            with tempfile.TemporaryDirectory() as tmp:
                path = os.path.join(tmp, "marks.csv")
                R.write_csv(path, flat["marks"])
                lines = Path(path).read_text(encoding="utf-8").splitlines()
        finally:
            R.LF = saved
        net = sum(s["final"] for s in flat["summ"])
        want = sum(K.campaign_rupees(p["legs"], p["q_open"], LF.by_label(p, "EXP 14:30")["q"], TC.LOT, TC.RATES, "NSE", TC.SLIP) for p in ps)
        ok = (out["reconcile_bad_PUT"] == 0 and out["reconcile_bad_CALL"] == 0 and len(flat["marks"]) == 20 and len(lines) == 21
              and len(flat["segs"]) == 18 and len(flat["days"]) == 6 and net == want and "lines do not add up: 0" in text
              and out["parity"]["equal"] is False and all(k in text for k in ("\nA. ", "\nB. ", "\nC. ", "\nD. ", "\nE. ", "\nF. ", "\nG. ", "\nH. ", "\nI. "))
              and out["exit"]["BOTH:EXP 14:30"] == float(net))
        return ok, f"tables A to I print; {len(flat['marks'])} marks, {len(flat['segs'])} segments, {len(flat['days'])} days; net {net} = ledger {want}"
    cell("E1", e1)
    return res


MUTANTS = [
    ("the cost to close is taken at the wrong side of the quote", "    Lq = H.close_cost(q)\n    short = next", "    Lq = H.open_credit(q)\n    short = next", "L2"),
    ("the close is read after 15:30", "last_usable(cyc, legs, K.CLOSE_FROM, K.CLOSE_UNTIL),", "last_usable(cyc, legs, K.CLOSE_FROM, time(15, 40)),", "L1"),
    ("the open is read before 09:20", "first_usable(cyc, legs, K.OPEN_FROM), ft,", "first_usable(cyc, legs, time(9, 15)), ft,", "L1"),
    ("the sold leg is marked at its bid", 'pos["entry_short_bid"] - m["short_ask"]', 'pos["entry_short_bid"] - m["short_bid"]', "L2"),
    ("the entry spread is dropped", 'return pos["credit"] - pos["marks"][0]["L"]', 'return pos["credit"] - pos["credit"]', "L3"),
    ("a day's extremes read past its last mark", '        if not a["ts"] <= c["cycle_ts"] <= b["ts"]:', '        if c["cycle_ts"] < a["ts"]:', "L4"),
    ("a night is called a session", '    if a["kind"] == "EOD" and b["kind"] == "OPEN":\n        return "OVERNIGHT"',
     '    if a["kind"] == "EOD" and b["kind"] == "OPEN":\n        return "SESSION"', "L5"),
    ("a missing timed quote is taken from a later cycle", "K.mark_at(cyc, at), ft))", "first_usable(cyc, legs, t), ft))", "L6"),
    ("a segment is bridged across an unknown mark", '        if a["L"] is not None and b["L"] is not None:\n            row["gain"] = a["L"] - b["L"]',
     '        if a["L"] is not None:\n            row["gain"] = a["L"] - (b["L"] if b["L"] is not None else a["L"])', "L6"),
    ("the attribution has the wrong sign", "spot, tm, vol = m0 - m1, m1 - m2, m2 - m3", "spot, tm, vol = m1 - m0, m1 - m2, m2 - m3", "L7"),
    ("the worst point of the day is the lowest cost", "        if worst is None or Lq > worst[0]:", "        if worst is None or Lq < worst[0]:", "L8"),
    ("expiry-day marks count as a close", 'for m in pos["marks"] if m["kind"] == "EOD" and m["L"] is not None]',
     'for m in pos["marks"] if m["kind"] in ("EOD", "EXP") and m["L"] is not None]', "L9"),
    ("intrinsic value of a call is computed as a put", 'v = max(0.0, k - spot) if leg["opt_type"] == "PE" else max(0.0, spot - k)', "v = max(0.0, k - spot)", "L11"),
    ("distance to the short strike ignores the side", '((st["spot"] - k_short) if put else (k_short - st["spot"]))', '(st["spot"] - k_short)', "L11"),
    ("time value is not cost less intrinsic", "time_value=float(Lq) - intr,", "time_value=float(Lq),", "L10"),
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
        got = {n: ok for n, ok, _ in cells(SRC.replace(old, new))}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"LIFE1 {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
