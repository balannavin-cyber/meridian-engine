#!/usr/bin/env python3
"""MR-DATA gate W1 (engine, 28 Dec 2026, ~08:30 IST, on point 3a): the walls on OUR OWN window. NIFTY, 2 to 13 Nov 2026, front and next. Box, read-only.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_wallvol.py )

Written before any such comparison. G2c proved the walls with the STORED volatility in the window, on both sides alike. The older year has none, so the rebuild
uses our own ATM IV. This gate asks whether that moves a wall.
  stored   the stored chain's open interest, and the window from stored figures. Front: spot, ATM IV and dte of gex_cycle_history, the Board's own. Next: the
           stored chain's spot, and the mean vendor IV of call and put at the strike nearest spot. As in G2c, where the front equals the Board on 100 %
  ours     the builder itself, data1_build.day_rows, on the Fyers bars of those days: bars' open interest, our own ATM IV, stored spot. 30 Oct gives the carry
  line     G2c's, unchanged: both walls the same strike on 98 % of runs; where the stored runner-up holds 98 % or more of the leader, either of the two counts
  groups   front ordinary days, front expiry days (3 and 9 Nov, to 15:00), next. Three verdicts, all marks 09:20 to 15:10. From 10:00: shown
  blanks   a run where our side has no wall is a miss. A run without a stored window is not judged, and counted
  control  our walls of the next session, same contract; on its last day of the session before. Below 98 %, or no verdict
  shown    our window's width against the stored one, median and largest gap; and of the misses, how many are cured by the stored window with our open interest
A PASS answers limit 3 of the step 5 proposal. A MISS means that rebuilt walls carry a label that their window is unchecked. It does not hold up the builder.
"""
import os
import sys
from collections import defaultdict
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_build as B  # noqa: E402
from data1_g3_formula import minute, scope  # noqa: E402
from data1_g3_own import day_bars  # noqa: E402
from data1_net import ANCHOR, NOV  # noqa: E402

CHAIN = ("select extract(epoch from ts)::bigint as at_s, max(run_id::text) as run_id, expiry_date::text as expiry_date, max(spot)::text as spot, string_agg(strike::text || '|' || option_type || '|' || coalesce(oi, 0)::text || '|' || "
         "coalesce(iv::text, 'x'), ' ') as legs from public.option_chain_snapshots where {w} and expiry_date in ({e}) group by 1, 3")
BOARD = ("select run_id::text as run_id, expiry_date::text as expiry_date, spot::text as spot, atm_iv::text as atm_iv, dte from public.gex_cycle_history where symbol = 'NIFTY' and atm_iv is not null and spot is not null "
         "and run_id in (select run_id from public.option_chain_snapshots where {w})")


def two(oi, spot, w):
    """(largest, runner-up if tied else None), lower strike on an exact tie."""
    x = sorted((-q, k) for k, q in oi.items() if abs(k - spot) <= w and q > 0)
    return (x[0][1] if x else None, x[1][1] if len(x) > 1 and x[1][0] <= B.WALL_TIE * x[0][0] else None)


def stored_day(read, day, exps):
    board = {(r["run_id"], r["expiry_date"]): (float(r["spot"]), float(r["atm_iv"]), int(r["dte"])) for r in read(BOARD.format(w=scope(day)))}
    out, spots = {}, {}
    for r in read(CHAIN.format(w=scope(day), e=", ".join("date '%s'" % e for e in exps))):
        m, e = minute(r["at_s"]), r["expiry_date"]
        if m is None or not 560 <= m <= 910:
            continue
        spots[m] = (r["spot"], m - 1)
        if e == day.isoformat() and m > 900:
            continue
        oi, iv = {"CE": {}, "PE": {}}, defaultdict(list)
        for q in r["legs"].split(" "):
            k, o, n, v = q.split("|")
            oi[o][float(k)] = float(n)
            if v != "x" and float(v) > 0:
                iv[float(k)].append(float(v))
        s, near = float(r["spot"]), min(set(oi["CE"]) | set(oi["PE"]), key=lambda k: (abs(k - float(r["spot"])), k))
        if e == exps[0]:
            win = board.get((r["run_id"], e))
        else:
            win = (s, sum(iv[near]) / len(iv[near]), (B.date.fromisoformat(e) - day).days) if iv[near] else None
        w = B.full_window(*win) if win else None
        out[(e, m)] = None if w is None else (two(oi["PE"], win[0], w), two(oi["CE"], win[0], w), win[0], w)
    return out, spots


def main(read, days=None, out=print, anchor=ANCHOR):
    days, carry, got = days or NOV, B.Carry(), {}
    close = lambda d, at: carry.close(d, {k: (x[max(x)][1], x[max(x)][2] or 939) for k, x in at.items() if x})
    close(anchor, day_bars(read, anchor))
    for d in days:
        at = day_bars(read, d)
        exps = sorted({k[0] for k in at if k[0] >= d.isoformat()})[:2]
        ref, spots = stored_day(read, d, exps)
        old, seen = carry.now()
        rows, _ = B.day_rows(d, {k: {m: v for m, v in x.items() if m <= 910} for k, x in at.items()}, old, seen, spots, "fyers_chain_bars_1m", "option_chain_snapshots", "-")
        for r in rows:
            m, e = r["ts"].hour * 60 + r["ts"].minute + 330, r["expiry_date"]
            if (e, m) in ref:
                oi = {o: {k[1]: (x[m][1] if m in x else old.get(k, (0,))[0]) or 0 for k, x in at.items() if k[0] == e and k[2] == o} for o in ("CE", "PE")}
                got[(d.isoformat(), e, m)] = (r["expiry_rank"], (r["put_wall"], r["call_wall"]), r["wall_window_pts"], ref[(e, m)], oi)
        close(d, at)
    order, groups = [d.isoformat() for d in days], defaultdict(list)
    fits = lambda mine, ref: all(a is not None and a in (b, c) for a, (b, c) in zip(mine, ref[:2]))
    for (d, e, m), (rank, mine, width, ref, oi) in sorted(got.items()):
        g = "next" if rank == 2 else "front, expiry days" if d == e else "front, ordinary days"
        if ref is None:
            groups[g].append(None)
            continue
        i = order.index(d)
        near = next((got[(order[j], e, m)] for j in (i + 1, i - 1) if 0 <= j < len(order) and (order[j], e, m) in got), None)
        same_window = fits((two(oi["PE"], ref[2], ref[3])[0], two(oi["CE"], ref[2], ref[3])[0]), ref)
        groups[g].append((m, fits(mine, ref), fits(near[1], ref) if near else None, 100.0 * abs(width / ref[3] - 1) if width else None, same_window, "%s %02d:%02d %s: ours %s, stored %s" % (d, m // 60, m % 60, e, mine, ref[:2])))
    out("SCOPE: NIFTY, 2 to 13 November 2026, Fyers bars, stored spot. Walls on a window from OUR ATM IV against the stored walls.")
    res = {}
    for g in ("front, ordinary days", "front, expiry days", "next"):
        x = [r for r in groups[g] if r]
        if not x:
            res[g] = "INCONCLUSIVE"
            out("W1 %-22s INCONCLUSIVE  no run" % g)
            continue
        ok, ten, ctl, gap = 100.0 * sum(r[1] for r in x) / len(x), [r[1] for r in x if r[0] >= 600], [r[2] for r in x if r[2] is not None], [r[3] for r in x if r[3] is not None]
        misses = bool(ctl) and 100.0 * sum(ctl) / len(ctl) < 98.0
        res[g] = "NO VERDICT" if not misses else "PASS" if ok >= 98.0 else "FAIL"
        out("W1 %-22s %-10s runs %4d  walls the same %6.2f %% (98)   from 10:00 %6.2f %%   control %6.2f %%   no stored window %d   window against stored: median %.2f %%, largest %.2f %%" % (
            g, res[g], len(x), ok, 100.0 * sum(ten) / len(ten) if ten else 0.0, 100.0 * sum(ctl) / len(ctl) if ctl else 0.0, sum(r is None for r in groups[g]), median(gap) if gap else 0.0, max(gap) if gap else 0.0))
        bad = [r for r in x if not r[1]]
        out("      misses %d, of which right with the stored window: %d" % (len(bad), sum(r[4] for r in bad)))
        for r in bad[:15]:
            out("      %s" % r[5])
    return res


if __name__ == "__main__":
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
