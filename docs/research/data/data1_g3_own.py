#!/usr/bin/env python3
"""MR-DATA gate G3, our OWN solve (plan section 5, legs by section 9): gamma from the pulled Fyers bars' last trades against the stored
V2 rows, which use the vendor's gamma. NIFTY, October 2026, front expiry. Box, read-only (merdian_ro). Nothing is written.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_g3_own.py )

Written before any comparison was run; confirmed by the engine on 26 Dec 2026 with two additions (A, B) and one amendment, all marked. Definitions:
  run        a stored V2 row within 60 seconds after a 5-minute mark, 09:20 to 15:10 (to 15:00 for the expiring contract); 21 Oct left out.
             Not judged, shown: 5 Oct (the first pulled day: no earlier open interest for a leg not yet traded) and a day without a V2 row (20 Oct)
  ours       data1_solve.py on the bars finished by the mark. Open interest as in G1a: last finished bar; else the leg's last reading of an
             earlier pulled session; else 0. Prices only from a bar with volume that started in the 15 minutes before the mark (forward: 5).
             Spot is the STORED run's spot on both sides: it sets only the 5 % band, the 0.4 % strikes and the S^2 scale
  blank      THIN_FWD (tested first, the other two need a forward), THIN, THIN_ATM: no gamma row at all. Counted, never scored as a match, and
             in no median. NEW, from the engine's coverage line R5: over 10 % blanks in a group makes that group INCONCLUSIVE
  group      ordinary days and expiry days, each before 10:00 and from 10:00: four verdicts
  lines      gross in the 5 % band: |ours / stored - 1| at most 5 % (median) and at most 10 % on 90 % of runs
             pin, AMENDED by the engine before the run: same strike on 95 % of ALL runs, where on a near-tie either tied strike counts (as G2c).
             Near-tie: the STORED runner-up holds 95 % or more of the stored leader. SHOWN beside it: the plan's first line, 95 % of the runs that
             are no near-tie, with the share of near-ties
             net sign: same on 95 % of runs where the stored net is 5 % or more of the stored gross. No such run in a group: not tested, said so
             top share of gross: |ours - stored| at most 1 point (median)
  twice      every line on all rows, which is the verdict, and again without the rows marked FILLED_HIGH, shown
  NEAR_TIE   the engine's condition for that amendment: a label on every row of OURS whose own runner-up holds 95 % or more of its own leader
  control    the same marks with ours of the NEXT session, same expiry; on the expiry day itself, of the session before. (A) It must miss the
             gross line (either half of it); every line of it is shown. If it does not miss it, the group has no verdict
  scope      (B) printed above the verdict: NIFTY, front expiry, October 2026, Fyers bars, stored spot
A group's verdict: FAIL if a line it can test is missed; else INCONCLUSIVE if blanks are over their limit; else PASS.
"""
import os
import sys
from collections import Counter, defaultdict
from datetime import timedelta
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_solve as S  # noqa: E402
from data1_g3_formula import FROM, SKIP, STRIKES, SYMBOL, TO, minute, num, scope  # noqa: E402

RUNS = ("select run_id::text as run_id, expiry_date::text as expiry_date, extract(epoch from ts)::bigint as at_s, spot::text as spot, net_cr::text as net_cr, "
        "gross_band_cr::text as gross_band_cr, gross_top_share::text as gross_top_share from public.gex_run_v2 where {w}")
IST_MIN = "((extract(epoch from {c})::bigint + 19800) % 86400 / 60)::text"
# one row a leg; each reading: mark, close, open interest, start minute of the last trade (x = none)
BARS = ("select expiry_date::text as expiry_date, strike::text as strike, option_type, string_agg(" + IST_MIN.format(c="asof_ts") + " || '|' || close::text || '|' || oi::text || '|' || "
        "coalesce(" + IST_MIN.format(c="trade_ts") + ", 'x'), ' ') as readings from public.data1_overlap_bars where underlying = '{sym}' and asof_ts >= '{day} 09:15+05:30' "
        "and asof_ts <= '{day} 15:30+05:30'{more} group by 1, 2, 3")
FIRST, BLANKS, MAX_BLANK, TIE = "2026-10-05", ("THIN_FWD", "THIN", "THIN_ATM"), 0.10, 0.95
SCOPE = "SCOPE: NIFTY, front expiry, October 2026, Fyers bars, stored spot. Nothing else is tested here."


def bars_sql(sym, day, tests=False):
    """tests: also the minutes around the half-hour marks that the cut holds for gate G1b."""
    return BARS.format(sym=sym, day=day, more="" if tests else " and extract(epoch from asof_ts)::bigint % 300 = 0")


def day_bars(read, day, sym=SYMBOL, tests=False):
    """{(expiry, strike, type): {mark: (close, open interest, start minute of the last trade or None)}}"""
    out = {}
    for r in read(bars_sql(sym, day, tests)):
        leg = out[(r["expiry_date"], float(r["strike"]), r["option_type"])] = {}
        for x in r["readings"].split(" "):
            m, c, q, t = x.split("|")
            leg[int(m)] = (float(c), int(q), None if t == "x" else int(t))
    return out


def legs_at(bars, carry, expiry, mark):
    legs = {k[1:]: (None, q, None) for k, q in carry.items() if k[0] == expiry}
    legs.update({k[1:]: v[mark] for k, v in bars.items() if k[0] == expiry and mark in v})
    return legs


def stored_runs(read, day):
    """{mark: stored figures with pin, runner-up and tie share}"""
    rows = defaultdict(list)
    for r in read(STRIKES.format(w=scope(day))):
        rows[r["run_id"]].append(r)
    out = {}
    for r in read(RUNS.format(w=scope(day))):
        m = minute(r["at_s"])
        if m is not None and 560 <= m <= (900 if r["expiry_date"] == day.isoformat() else 910):
            p, second, tie = S.pin(rows[r["run_id"]])
            out[m] = {"expiry": r["expiry_date"], "spot": r["spot"], "net": num(r["net_cr"]), "gross": num(r["gross_band_cr"]), "top": num(r["gross_top_share"]),
                      "pin": p, "second": second, "tie": tie >= TIE}
    return out


def score(pairs, blanks):
    """pairs: [(stored, ours)] without the blanks. Returns the verdict and the measured values."""
    v, bad, open_ = {}, [], []
    n = len(pairs)
    if not n:
        return "INCONCLUSIVE", {}, ["no run"]
    gap = [abs(o["gross_band_cr"] / s["gross"] - 1.0) for s, o in pairs]
    v["gross median"], v["gross within 10 %"] = 100 * median(gap), 100.0 * sum(g <= 0.10 for g in gap) / n
    v["top share median"] = 100 * median(abs(o["gross_top_share"] - s["top"]) for s, o in pairs)
    clear = [(s, o) for s, o in pairs if not s["tie"]]
    v["near-ties"] = 100.0 * (n - len(clear)) / n
    v["pin, no near-tie"] = 100.0 * sum(o["pin"] == s["pin"] for s, o in clear) / len(clear) if clear else None
    v["pin, tie rule"] = 100.0 * sum(o["pin"] == s["pin"] or (s["tie"] and o["pin"] == s["second"]) for s, o in pairs) / n
    sided = [(s, o) for s, o in pairs if abs(s["net"]) >= 0.05 * s["gross"]]
    v["net sign"], v["net sign runs"] = 100.0 * sum((o["net_cr"] > 0) == (s["net"] > 0) for s, o in sided) / len(sided) if sided else None, len(sided)
    bad += ["gross median"] * (v["gross median"] > 5.0) + ["gross within 10 %"] * (v["gross within 10 %"] < 90.0) + ["top share"] * (v["top share median"] > 1.0)
    bad += ["net sign"] * bool(sided and v["net sign"] < 95.0)
    bad += ["pin"] * (v["pin, tie rule"] < 95.0)
    if blanks > MAX_BLANK * (n + blanks):
        open_.append("blanks")
    if not sided:
        open_.append("net sign not tested")
    return "FAIL" if bad else "INCONCLUSIVE" if set(open_) - {"net sign not tested"} else "PASS", v, bad + open_


def show(out, name, pairs, blanks, control=False):
    verdict, v, why = score(pairs, blanks)
    if control:
        verdict = "MISSES" if {"gross median", "gross within 10 %"} & set(why) else "NO MISS"
    f = lambda k, d=2: "-" if v.get(k) is None else "%.*f" % (d, v[k])
    out("%-34s %5d  %7s  %8s  %6s  %6s  %6s  %7s  %6s (%d)  %-12s %s" % (name, len(pairs), f("gross median"), f("gross within 10 %"), f("near-ties", 1), f("pin, no near-tie"),
        f("pin, tie rule"), f("top share median"), f("net sign"), v.get("net sign runs", 0), verdict, ", ".join(why)))
    return verdict


def main(read, days=None, out=print, first=FIRST):
    days = days or [FROM + timedelta(n) for n in range((TO - FROM).days + 1) if (FROM + timedelta(n)).weekday() < 5 and FROM + timedelta(n) not in SKIP]
    carry, ours, stored, order = {}, {}, {}, []
    out("day         expiry      V2 runs  solved  THIN_FWD  THIN  THIN_ATM  FILLED_HIGH  NEAR_TIE  filled share, median")
    for day in days:
        bars, st, d = day_bars(read, day), stored_runs(read, day), day.isoformat()
        if not bars and not st:
            out("%s  no bars and no V2 row" % d)
            continue
        order.append(d)
        stored[d], n, shares = st, Counter(), []
        for m, s in sorted(st.items()):
            o = S.solve_mark(s["spot"], legs_at(bars, carry, s["expiry"], m), m)
            ours[(d, s["expiry"], m)] = o
            n[o["blank"] or "solved"] += 1
            if not o["blank"]:
                n["high"] += o["filled_high"]
                n["tie"] += o["near_tie"]
                shares.append(100 * o["filled_share"])
        for k, v in bars.items():
            if v:
                carry[k] = v[max(v)][1]
        out("%s  %-10s  %7d  %6d  %8d  %4d  %8d  %11d  %8d  %s%s" % (d, "/".join(sorted({s["expiry"] for s in st.values()})) or "-", len(st), n["solved"], n["THIN_FWD"], n["THIN"],
            n["THIN_ATM"], n["high"], n["tie"], "%.1f %%" % median(shares) if shares else "-", "  not judged" if d <= first or not st else ""))
    pairs, blank, ctl = defaultdict(list), defaultdict(Counter), defaultdict(list)
    for i, d in enumerate(order):
        if d <= first:
            continue
        for m, s in stored[d].items():
            g = ("expiry days" if s["expiry"] == d else "ordinary days", "before 10:00" if m < 600 else "from 10:00")
            o = ours[(d, s["expiry"], m)]
            blank[g][o["blank"]] += 1
            if not o["blank"]:
                pairs[g].append((s, o))
            j = i - 1 if s["expiry"] == d else i + 1
            c = ours.get((order[j], s["expiry"], m)) if 0 <= j < len(order) else None
            if c and not c["blank"]:
                ctl[g].append((s, c))
    out("\nVERDICT, own solve of G3\n%s" % SCOPE)
    out("Lines: gross median 5, within 10 %% on 90, pin (tie rule) 95, top share 1.0, net sign 95. 'pin' without the tie rule is shown only. All in %%.\n%-34s %5s  %7s  %8s  %6s  %6s  %6s  %7s  %s" % (
        "group", "runs", "gross", "within", "near-", "pin", "pin,", "top", "net sign"))
    out("%-34s %5s  %7s  %8s  %6s  %6s  %6s  %7s  %s" % ("", "", "median", "10 %", "ties", "", "tie r.", "share", "(runs)"))
    res = {}
    for g in [(a, b) for b in ("before 10:00", "from 10:00") for a in ("ordinary days", "expiry days")]:
        n = sum(blank[g][b] for b in BLANKS)
        res[g] = show(out, "%s, %s" % g, pairs[g], n)
        show(out, "   without FILLED_HIGH", [p for p in pairs[g] if not p[1]["filled_high"]], n)
        c = show(out, "   control", ctl[g], 0, control=True)
        out("   blanks: %s of %d runs%s" % (", ".join("%s %d" % (b, blank[g][b]) for b in BLANKS), sum(blank[g].values()), "" if c == "MISSES" else "   THE CONTROL DOES NOT MISS THE GROSS LINE: no verdict"))
        if c != "MISSES":
            res[g] = "NO VERDICT"
    for b in ("before 10:00", "from 10:00"):
        r = [res[(a, b)] for a in ("ordinary days", "expiry days")]
        out("G3 OWN SOLVE, %-12s  ordinary days %s, expiry days %s" % (b, r[0], r[1]))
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
