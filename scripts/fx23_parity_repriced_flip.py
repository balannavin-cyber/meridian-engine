#!/usr/bin/env python3
"""FIX1 FX-23b parity: v_gex_repriced_flip before and after the exp cut-off, on stored NIFTY runs of free days.

Asked by the engine (review of FX-23, 2026-12-24): compare the view before and after on stored free-day runs with
backfill_cycle's scoping; flip and status must be equal on every run; print counts of runs compared and mismatches only.

How:
  * the LIVE definition is read (pg_get_viewdef, via backfill_cycle.live_view_defs, as merdian_ro through bin/roq.sh);
  * the AFTER text is the live text with its single exp(ARG) written out as
        CASE WHEN (ARG) < -700.0 THEN 0::double precision ELSE exp(ARG) END
    which is the body of public.exp_or_zero after inlining, so no function has to exist and nothing is created
    (the read-only role cannot create one);
  * each text is scoped to one stored chain run with backfill_cycle.scope_repriced_flip (symbol, chain ts), and
    flip and status are read from both;
  * printed per day: runs, equal, mismatched, before_errors, after_errors. No flip value, price or level is printed.
Read-only. Refused in market hours (08:30-15:50 IST on a weekday). NIFTY only; every day must be a Q1-R free day for
NIFTY (a day on or after 2026-11-27 must be in FREE_NIFTY below, which is the engine's reserved-day table read on
2026-12-23; extend it only from that table).
Usage, production box, from ~/meridian-engine, under ulimit:
  ulimit -v 700000; python3 scripts/fx23_parity_repriced_flip.py --day 2026-11-03 --day 2026-11-17 ...
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CUTOFF = "-700.0"
RESERVED_FROM = date(2026, 11, 27)
FREE_NIFTY = {date(2026, 12, d) for d in (2, 3, 9, 10, 16, 17, 23)}
IST_OFFSET = timedelta(hours=5, minutes=30)


def expand_exp(text: str) -> str:
    """Replace the single exp(ARG) with CASE WHEN (ARG) < -700.0 THEN 0 ELSE exp(ARG) END. Refuses unless exp( occurs
    exactly once and its parentheses close. Quoted literals and identifiers inside ARG are kept whole (FX-23c: the
    live view's argument holds a '...' literal, which the first version refused)."""
    n = text.count("exp(")
    if n != 1:
        raise RuntimeError(f"exp( found {n} times, expected 1; refusing")
    i = text.index("exp(")
    if i > 0 and (text[i - 1].isalnum() or text[i - 1] == "_"):
        raise RuntimeError("exp( is part of another name; refusing")
    j, depth = i + 4, 1
    while j < len(text) and depth:
        c = text[j]
        if c in ("'", '"'):
            # a quoted literal ('...') or identifier ("..."): skip it whole, so a parenthesis inside it is not
            # counted (a doubled quote inside reads as two adjacent quoted runs, which skips the same characters).
            # An E'...' string (backslash escapes) is refused.
            if c == "'" and j > 0 and text[j - 1] in "eE" and (j < 2 or not (text[j - 2].isalnum() or text[j - 2] == "_")):
                raise RuntimeError("E'...' string inside exp(); refusing")
            k = text.find(c, j + 1)
            if k < 0:
                raise RuntimeError("unterminated quote inside exp(; refusing")
            j = k + 1
            continue
        depth += (c == "(") - (c == ")")
        j += 1
    if depth:
        raise RuntimeError("unbalanced parentheses after exp(; refusing")
    arg = text[i + 4:j - 1]
    case = (f"(CASE WHEN ({arg}) < {CUTOFF}::double precision THEN 0::double precision "
            f"ELSE exp({arg}) END)")
    return text[:i] + case + text[j:]


def day_allowed(d: date) -> bool:
    return d < RESERVED_FROM or d in FREE_NIFTY


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--day", action="append", required=True, type=date.fromisoformat)
    args = ap.parse_args()
    now_ist = datetime.now(timezone.utc) + IST_OFFSET
    if now_ist.weekday() < 5 and (8, 30) <= (now_ist.hour, now_ist.minute) <= (15, 50):
        print("refused: market hours (08:30-15:50 IST on a weekday)")
        return 2
    bad = [str(d) for d in args.day if not day_allowed(d)]
    if bad:
        print(f"refused: not a NIFTY free day by the Q1-R table: {bad}")
        return 2

    import backfill_cycle as b  # read-only helpers: live_view_defs, scope_repriced_flip, psql_json
    before = b.live_view_defs()["v_gex_repriced_flip"]
    after = expand_exp(before)
    tot = {"runs": 0, "equal": 0, "mismatched": 0, "before_errors": 0, "after_errors": 0}
    for d in args.day:
        lo, hi = b._day_bounds(d)
        runs = [r["ts"] for r in b.psql_json(
            "SELECT DISTINCT ts FROM public.option_chain_snapshots "
            f"WHERE symbol = 'NIFTY' AND ts >= '{lo}' AND ts < '{hi}' ORDER BY ts")]
        c = {"runs": len(runs), "equal": 0, "mismatched": 0, "before_errors": 0, "after_errors": 0}
        for ts in runs:
            got = []
            for label, text in (("before", before), ("after", after)):
                try:
                    r = b.psql_json(f"SELECT flip, status FROM (\n{b.scope_repriced_flip(text, 'NIFTY', ts)}\n) v "
                                    "WHERE v.symbol = 'NIFTY'")
                    got.append(r[0] if r else None)
                except Exception:  # noqa: BLE001
                    c[f"{label}_errors"] += 1
                    got.append("ERROR")
            if "ERROR" in got:
                continue
            same = (got[0] is None and got[1] is None) or (
                got[0] is not None and got[1] is not None
                and got[0].get("status") == got[1].get("status") and got[0].get("flip") == got[1].get("flip"))
            c["equal" if same else "mismatched"] += 1
        for k in tot:
            tot[k] += c[k]
        print(f"day={d} " + " ".join(f"{k}={v}" for k, v in c.items()))
    ok = tot["mismatched"] == 0 and tot["after_errors"] == 0 and tot["runs"] > 0
    print("TOTAL " + " ".join(f"{k}={v}" for k, v in tot.items()))
    print("FX-23b PARITY PASS" if ok else "FX-23b PARITY FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
