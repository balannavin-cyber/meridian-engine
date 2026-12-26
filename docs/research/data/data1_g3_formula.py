#!/usr/bin/env python3
"""MR-DATA gate G3, the formula half (plan section 5): our own stored chain, with the VENDOR's gamma, through the engine's rule v1.2
(merdian_compute/gamma_v2.py, imported unchanged) must give the stored V2 rows. NIFTY, October 2026. Box, read-only (merdian_ro).

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g3_formula.py )

Written before any comparison. Definitions:
  run        a stored chain within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract); 5 to 30 Oct, 21 Oct left out
  figures    net_cr, net_top_share, gross_band_cr, gross_top_share, gross_hhi: |ours - stored| <= 1e-6 of the larger; n_map, n_zero: equal
  strikes    the same strikes; gamma_strike, net_cr, gross_cr of each within 1e-6
  pin        the band strike with the largest gross, ours against the stored strike rows
  no stored  only expiries that have stored V2 rows that day are read; a run of such an expiry without a stored row is counted, not judged
  control    the same marks with the NEXT session's chain of the same expiry: gross_band_cr must differ by more than 1e-6
The verdict is given twice, before 10:00 and from 10:00 (engine, 26 Dec). Line: 100 % of runs. Nothing is written.
"""
import os
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta

ENGINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, ENGINE)
from merdian_compute import gamma_v2 as V  # noqa: E402

SYMBOL, FROM, TO, SKIP = "NIFTY", date(2026, 10, 5), date(2026, 10, 30), {date(2026, 10, 21)}
TOL = 1e-6
# no column may be called t: the box's reader names the whole row t (replay_situations.psql_json)
FIGURES = ("net_cr", "net_top_share", "gross_band_cr", "gross_top_share", "gross_hhi")
COUNTS = ("n_map", "n_zero")
CHAIN = ("select run_id::text as run_id, expiry_date::text as expiry_date, extract(epoch from ts)::bigint as at_s, strike::text as strike, option_type, "
         "oi::text as oi, gamma::text as gamma, spot::text as spot from public.option_chain_snapshots where {w}")
RUNS = ("select run_id::text as run_id, expiry_date::text as expiry_date, rule_version, n_map, n_zero, net_cr::text as net_cr, net_top_share::text as net_top_share, "
        "gross_band_cr::text as gross_band_cr, gross_top_share::text as gross_top_share, gross_hhi::text as gross_hhi from public.gex_run_v2 where {w}")
STRIKES = ("select run_id::text as run_id, strike::text as strike, in_band, gamma_strike::text as gamma_strike, net_cr::text as net_cr, gross_cr::text as gross_cr "
           "from public.gex_strike_v2 where {w}")


def num(x):
    return None if x is None else float(x)


def same(a, b):
    a, b = num(a), num(b)
    if a is None or b is None:
        return a is b
    return abs(a - b) <= TOL * max(abs(a), abs(b))


def minute(t):
    """IST minute of the 5-minute mark this run belongs to, or None."""
    s = (int(t) + 19800) % 86400
    return s // 60 if s % 300 < 60 and (s // 60) % 5 == 0 else None


def pin(rows, band="in_band"):
    best = None
    for r in rows:
        g = num(r["gross_cr"])
        if r[band] and g > 0 and (best is None or (g, -num(r["strike"])) > best):
            best = (g, -num(r["strike"]))
    return None if best is None else -best[1]


def scope(day):
    return "symbol = '%s' and ts >= '%s 09:15+05:30' and ts < '%s 15:12+05:30'" % (SYMBOL, day, day)


def day_chain(read, day, expiries):
    """{(expiry, mark): (run_id, strike rows, run figures) or an error text}"""
    runs = defaultdict(list)
    for r in read(CHAIN.format(w=scope(day) + " and expiry_date in (%s)" % ", ".join("date '%s'" % e for e in sorted(expiries)))):
        m = minute(r["at_s"])
        if m is not None and 560 <= m <= (900 if r["expiry_date"] == day.isoformat() else 910):
            runs[(r["expiry_date"], m, r["run_id"])].append(r)
    out = {}
    for (exp, m, rid), rows in runs.items():
        try:
            spot = next(r["spot"] for r in rows if r["spot"])
            sr = V.build_v2_strike_rows(rows, spot)
            out[(exp, m)] = (rid, sr, V.summarise_v2_run(sr))
        except (V.V2InputError, StopIteration) as e:
            out[(exp, m)] = (rid, None, "input error: %s" % e)
    return out


def check_run(ours_rows, ours, stored, stored_rows):
    """List of what differs; empty means the run is reproduced."""
    bad = [f for f in FIGURES if not same(ours[f], stored[f])] + [c for c in COUNTS if int(ours[c]) != int(stored[c])]
    a, b = {num(r["strike"]): r for r in ours_rows}, {num(r["strike"]): r for r in stored_rows}
    if set(a) != set(b):
        bad.append("strikes")
    elif any(not same(a[k][f], b[k][f]) for k in a for f in ("gamma_strike", "net_cr", "gross_cr")):
        bad.append("strike values")
    if pin(ours_rows) != pin(stored_rows):
        bad.append("pin")
    return bad


def main(read, days=None, out=print):
    days = days or [FROM + timedelta(n) for n in range((TO - FROM).days + 1) if (FROM + timedelta(n)).weekday() < 5 and FROM + timedelta(n) not in SKIP]
    tally, why, ctl, prev, versions, sessions = defaultdict(Counter), Counter(), Counter(), None, Counter(), 0
    out("day         runs  judged  equal  no stored  input error")
    for day in days:
        w = scope(day)
        stored = {r["run_id"]: r for r in read(RUNS.format(w=w))}
        if not stored:
            out("%s  no stored V2 row: not judged" % day)
            prev = None
            continue
        chain = day_chain(read, day, {r["expiry_date"] for r in stored.values()})
        sessions += 1
        srows = defaultdict(list)
        for r in read(STRIKES.format(w=w)):
            srows[r["run_id"]].append(r)
        n = Counter()
        for (exp, m), (rid, rows, fig) in sorted(chain.items()):
            part = tally[("expiry day" if exp == day.isoformat() else "ordinary", "before 10:00" if m < 600 else "from 10:00")]
            n["runs"] += 1
            if rows is None:
                n["error"] += 1
                why[fig[:80]] += 1
                part["error"] += rid in stored
                continue
            if rid not in stored:
                n["none"] += 1
                continue
            versions[stored[rid]["rule_version"]] += 1
            bad = check_run(rows, fig, stored[rid], srows[rid])
            n["judged"] += 1
            part["judged"] += 1
            n["equal"] += not bad
            part["equal"] += not bad
            why.update(bad)
        if prev:
            for key, (gross, _) in prev.items():
                if key in chain and chain[key][1] is not None:
                    ctl["runs"] += 1
                    ctl["differs"] += not same(gross, chain[key][2]["gross_band_cr"])
        prev = {k: (num(stored[v[0]]["gross_band_cr"]), 0) for k, v in chain.items() if v[0] in stored}
        out("%s  %4d  %6d  %5d  %9d  %11d" % (day, n["runs"], n["judged"], n["equal"], n["none"], n["error"]))
    out("\nVERDICT, formula half of G3 (line 100 %)")
    good = bool(tally)
    for key in sorted(tally):
        c = tally[key]
        ok = c["judged"] > 0 and c["equal"] == c["judged"] and not c["error"]
        good &= ok
        out("%-10s  %-12s  judged %5d  equal %5d  %7.3f %%  stored but not computable %d  %s" % (
            key + (c["judged"], c["equal"], 100.0 * c["equal"] / c["judged"] if c["judged"] else 0.0, c["error"], "PASS" if ok else "FAIL")))
    out("what differed: %s" % (dict(why) or "nothing"))
    out("control: gross differs on %d of %d runs" % (ctl["differs"], ctl["runs"]))
    out("sessions %d  stored rule versions %s" % (sessions, dict(versions)))
    out("G3 FORMULA %s" % ("PASS" if good and ctl["runs"] and ctl["differs"] == ctl["runs"] else "NOT PASSED"))
    return 0


if __name__ == "__main__":
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        sys.exit(main(gate.read))
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
