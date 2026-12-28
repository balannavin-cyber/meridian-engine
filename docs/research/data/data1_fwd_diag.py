#!/usr/bin/env python3
"""MR-DATA, DIAGNOSIS of gate N2's miss on our own quotes (plan section 15.2; allowed by the engine 28 Dec 2026). It judges nothing, changes no line.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_fwd_diag.py )

Box, read-only. NIFTY, the nine days of N2's source Q: 23, 24, 25, 28, 29 Sep and 18, 19, 20, 23 Nov 2026. Expiry days 29 Sep and 23 Nov.
Everything in points; "gap" = our forward less the future, so a negative gap is a forward below the future.
  runs      those of N2: the stored quotes of the expiry that the future shares, marks 09:20 to 15:10 (to 15:00 on the expiry day), forward not blank
  strikes   those behind our forward: within 0.4 % of spot, a usable mid for call and put. Each gives strike + call - put
1  BID AND ASK. For each strike the forward at which it can be sold (strike + call bid - put ask) and bought (strike + call ask - put bid). Over the strikes,
   the median of each: the band. Is the future's last close inside it, above it or below it? Beside it the band's width, and whether the future is above the
   LOWEST buying price of any strike or below the HIGHEST selling price (then a trade against the options would have been open before costs)
2  CLOCK. The gap against the future's bar that begins 3, 2, 1 (N2's) minutes before the mark, at the mark, and 1 minute after: median, and median size. How
   many seconds after the mark the run was stamped
3  BELOW AND ABOVE (the engine's addition). The forward from strikes below our forward and from strikes above it, each less the future
4  HOURS TO EXPIRY (the engine's addition). The gap by whole hours to the contract's stop, 15:40, on expiry days; by day on the others, before and from 10:00
WHAT EACH ANSWER WOULD MEAN, written down before the run
  future inside the band on 9 of 10 runs    the miss is inside the options' own spread: quote mids cannot place the forward closer than that
  future outside, on one side               the two markets really stood apart, or one of the two series is not of that minute. 2 tells these apart
  gap near 0 at another minute              a clock error, in the future's bars or in the run's stamp. If the size is smallest at N2's minute: no clock error
  below and above differ by about the gap   one side's quotes bend the forward. If they agree, the quotes are consistent across strikes
  gap shrinks to 0 with the hours           it behaves like a carry. If it stays to the last hour, it is a fixed difference between the two markets
More than one can hold. None of them turns the failed verdict.
"""
import os
import sys
from collections import Counter, defaultdict
from datetime import date
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_net as N  # noqa: E402
from data1_g3_formula import SYMBOL, minute  # noqa: E402
from data1_g5 import QUOTES, mids  # noqa: E402

DAYS = [date(2026, 9, d) for d in (23, 24, 25, 28, 29)] + [date(2026, 11, d) for d in (18, 19, 20, 23)]
STEPS = (-3, -2, -1, 0, 1)
WORDS = {-3: "3 before", -2: "2 before", -1: "1 before (N2)", 0: "at the mark", 1: "1 after"}


def strikes(spot, text):
    """{strike: (mid forward, selling price, buying price)} of the strikes behind the forward."""
    mid, raw, out = mids(text), {}, {}
    for q in text.split(" "):
        k, o, b, a = q.split("|")
        raw[(float(k), o)] = (float(b), float(a))
    for k in sorted({k for k, _ in mid}):
        if (k, "CE") in mid and (k, "PE") in mid and abs(k / float(spot) - 1) <= N.S.ES.FWD_BAND:
            (cb, ca), (pb, pa) = raw[(k, "CE")], raw[(k, "PE")]
            out[k] = (k + mid[(k, "CE")] - mid[(k, "PE")], k + cb - pa, k + ca - pb)
    return out


def runs_of(read, day):
    futs = {r["expiry_date"]: dict(N.pairs(r["px"])) for r in read(N.FUTS.format(day=day))}
    if not futs:
        return []
    e, out = min(futs), []
    for r in read(QUOTES.format(sym=SYMBOL, day=day)):
        m = minute(r["at_s"])
        if r["expiry_date"] != e or m is None or not 560 <= m <= (900 if e == day.isoformat() else 910):
            continue
        s = N.S.solve_mark(r["spot"], {k: (p, 0, m - 1) for k, p in mids(r["quotes"]).items()}, m)
        x = strikes(r["spot"], r["quotes"])
        f = N.at(sorted(futs[e].items()), m)
        if s["blank"] or f is None or not x:
            continue
        F = float(s["forward"])
        if abs(F - median(v[0] for v in x.values())) > 1e-6:
            raise SystemExit("STOPPED: %s %d: these strikes do not give N2's forward" % (day, m))
        low, high = [v[0] for k, v in x.items() if k < F], [v[0] for k, v in x.items() if k > F]
        out.append({"m": m, "late": (int(r["at_s"]) + 19800) % 300, "F": F, "f": f, "sell": median(v[1] for v in x.values()), "buy": median(v[2] for v in x.values()),
                    "top_sell": max(v[1] for v in x.values()), "low_buy": min(v[2] for v in x.values()), "step": {k: futs[e].get(m + k) for k in STEPS},
                    "low": median(low) - f if low else None, "high": median(high) - f if high else None, "left": (N.stop(day) - m) / 60.0, "last": e == day.isoformat()})
    return out


def main(read, days=None, out=print):
    got = {d: runs_of(read, d) for d in (days or DAYS)}
    got = {d: r for d, r in got.items() if r}
    med = lambda x: "%+7.1f" % median(x) if x else "      -"
    out("SCOPE: NIFTY, N2's source Q, our stored quotes against the future that expires with the option. Points. Gap = our forward less the future. Judges nothing.")
    out("\n1 BID AND ASK\nday                runs   gap    band width   future inside   above   below   above the lowest buying price   below the highest selling price")
    for d, r in got.items():
        n = Counter("above" if x["f"] > x["buy"] else "below" if x["f"] < x["sell"] else "inside" for x in r)
        out("%s %-7s %4d %s   %8.1f   %9.1f %%   %5d   %5d   %8d   %24d" % (d, "expiry" if r[0]["last"] else "", len(r), med([x["F"] - x["f"] for x in r]), median(x["buy"] - x["sell"] for x in r),
            100.0 * n["inside"] / len(r), n["above"], n["below"], sum(x["f"] > x["low_buy"] for x in r), sum(x["f"] < x["top_sell"] for x in r)))
    out("\n2 CLOCK. Gap against the future's bar beginning: median, and (median size)\nday                run stamped, s after the mark   " + "".join("%-20s" % WORDS[k] for k in STEPS))
    for d, r in got.items():
        cols = []
        for k in STEPS:
            x = [y["F"] - y["step"][k] for y in r if y["step"][k] is not None]
            cols.append("%-20s" % ("%s (%.1f)" % (med(x).strip(), median(abs(v) for v in x)) if x else "-"))
        out("%s %-7s %10.0f (most %d)              %s" % (d, "expiry" if r[0]["last"] else "", median(y["late"] for y in r), max(y["late"] for y in r), "".join(cols)))
    out("\n3 STRIKES BELOW AND ABOVE OUR FORWARD, each less the future: median\nday                 all    below   above   above less below")
    for d, r in got.items():
        both = [x["high"] - x["low"] for x in r if x["low"] is not None and x["high"] is not None]
        out("%s %-7s %s %s %s   %s" % (d, "expiry" if r[0]["last"] else "", med([x["F"] - x["f"] for x in r]), med([x["low"] for x in r if x["low"] is not None]), med([x["high"] for x in r if x["high"] is not None]), med(both)))
    out("\n4 HOURS TO THE CONTRACT'S STOP")
    for d, r in got.items():
        cells = defaultdict(list)
        for x in r:
            cells["%d to %d h" % (int(x["left"]), int(x["left"]) + 1) if x["last"] else "before 10:00" if x["m"] < 600 else "from 10:00"].append(x["F"] - x["f"])
        out("%s %-7s %s" % (d, "expiry" if r[0]["last"] else "", "   ".join("%s: %s (%d)" % (k, med(v).strip(), len(v)) for k, v in cells.items())))
    return got


if __name__ == "__main__":
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        main(gate.read)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
