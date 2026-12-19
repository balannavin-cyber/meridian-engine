#!/usr/bin/env python3
"""ENTRY-1: apply the frozen decision principles (v0.3, frozen by the operator 2026-12-19 10:41 IST) to the evidence sheet.

Stage `classify` reads ONLY runtime/s1/ENTRY-SHEET-v2-<SYM>.csv (evidence, no result) and writes one decision per
entry: CALL (call spread only), PUT (put spread only) or FLAT with its reason. It imports nothing that holds a result
and opens no result file. The classification file is hashed; results are joined by a separate stage, only after that
hash is on record.

The rules are the text of docs/research/s110/meridian_trade_ENTRY1_decision_principles_v0.3_FOR_FREEZE_2026-12-19.md,
section by section. Nothing here may be changed after a result has been seen.

  python3 run_entry_apply.py --stage classify --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
import sys
from collections import Counter
from statistics import median

VERSION = "ENTRY-APPLY-v1 (principles v0.3)"
PRINCIPLES_SHA256 = "b7fd59e3bf6bd565fef3681a02ee28d9e232ab37a8338760f3e25bd51d3dab76"
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runtime", "s1")
NEED_EARLIER = 3                                   # section 6: fewer earlier entries of the kind -> UNTESTED
CLASS = ("symbol", "week", "entry_day", "entry_ts", "sessions_left", "price_family", "positioning_family", "participation_family",
         "lean", "standing", "implied_vs_realised", "premium_side", "premium_test", "earlier_entries", "gamma_flag", "decision", "reason")
REASONS = ("cannot read", "not paid", "contested", "no lean", "premium thin")


def num(v):
    return None if v in (None, "") else float(v)


def price_family(row: dict) -> str:
    """Section 3. Five-session return with the place in the 10-session range; either missing -> nothing."""
    r, p = num(row.get("ret_5d_pct")), num(row.get("range_pos_10d"))
    if r is None or p is None:
        return "NONE"
    if r < 0 and p <= 2 / 3:
        return "DOWN"
    if r > 0 and p >= 1 / 3:
        return "UP"
    return "NONE"


def positioning_family(row: dict) -> str:
    """Section 3. A build counts unless basis opposes it; unwinding and covering count only with basis agreeing."""
    f, b = row.get("fut_state"), row.get("H6")
    if f == "SHORT_BUILD":
        return "NONE" if b == "RISING" else "DOWN"
    if f == "LONG_BUILD":
        return "NONE" if b == "FALLING" else "UP"
    if f == "LONG_UNWIND":
        return "DOWN" if b == "FALLING" else "NONE"
    if f == "SHORT_COVER":
        return "UP" if b == "RISING" else "NONE"
    return "NONE"


def participation_family(row: dict) -> str:
    return {"BEARISH": "DOWN", "BULLISH": "UP"}.get(str(row.get("breadth_regime") or "").upper(), "NONE")


def lean_of(votes: list) -> str:
    """Two families the same way and the third not opposite. Opposite votes -> CONTESTED."""
    up, down = votes.count("UP"), votes.count("DOWN")
    if up and down:
        return "CONTESTED"
    return "UP" if up >= 2 else "DOWN" if down >= 2 else "NO_LEAN"


def standing(lean: str, vs_close: float, since_open: float) -> str:
    """Section 4. A DOWN lean is overturned if price at the read is above the previous close AND above the day's first price."""
    if lean == "DOWN" and vs_close > 0 and since_open > 0:
        return "OVERTURNED"
    if lean == "UP" and vs_close < 0 and since_open < 0:
        return "OVERTURNED"
    return "STANDING"


def premium_test(row: dict, side: str, earlier: list) -> tuple:
    """Section 6. `earlier`: every baseline entry strictly before this one (same index). Same side, same sessions left."""
    col = f"{side}_credit_pct_width"
    past = [num(x[col]) for x in earlier if x["sessions_left"] == row["sessions_left"] and num(x.get(col)) is not None]
    mine = num(row.get(col))
    if mine is None:
        return "NO_QUOTE", len(past)
    if len(past) < NEED_EARLIER:
        return "UNTESTED", len(past)
    return ("RICH" if mine >= median(past) else "THIN"), len(past)


def classify(rows: list) -> list:
    """rows: the sheet's rows of ONE index. Returns one classification per row, in the sheet's order."""
    rows = sorted(rows, key=lambda x: x["entry_ts"])
    out = []
    for i, row in enumerate(rows):
        c = {k: row[k] for k in ("symbol", "week", "entry_day", "entry_ts", "sessions_left")}
        votes = [price_family(row), positioning_family(row), participation_family(row)]
        c.update({"price_family": votes[0], "positioning_family": votes[1], "participation_family": votes[2], "lean": lean_of(votes),
                  "standing": "", "implied_vs_realised": row.get("H10"), "premium_side": "", "premium_test": "", "earlier_entries": "",
                  "gamma_flag": {"NEG": "negative gamma", "POS": ""}.get(row.get("H1"), "gamma unknown")})
        vs_close, since_open = num(row.get("gap_pct")), num(row.get("since_open_pct"))

        def done(decision, reason=""):
            c.update({"decision": decision, "reason": reason})
            out.append(c)

        # section 2: defect day, no run, a late read, no price at the read, or no implied-against-realised
        if row.get("H1") == "LEFT OUT" or not row.get("read_ts") or vs_close is None or since_open is None or row.get("H10") not in ("ABOVE", "BELOW"):
            c["gamma_flag"] = ""
            done("FLAT", "cannot read")
            continue
        if row["H10"] == "BELOW":                                            # section 5
            done("FLAT", "not paid")
            continue
        if c["lean"] == "CONTESTED":
            done("FLAT", "contested")
            continue
        if c["lean"] == "NO_LEAN":
            done("FLAT", "no lean")
            continue
        c["standing"] = standing(c["lean"], vs_close, since_open)
        if c["standing"] == "OVERTURNED":
            done("FLAT", "contested")
            continue
        side = "call" if c["lean"] == "DOWN" else "put"                      # the lean-aligned side; not a safe side
        earlier = [x for x in rows[:i] if x["entry_ts"] < row["entry_ts"]]
        test, n = premium_test(row, side, earlier)
        c.update({"premium_side": side.upper(), "premium_test": test, "earlier_entries": n})
        if test == "NO_QUOTE":
            done("FLAT", "cannot read")
        elif test == "THIN":
            done("FLAT", "premium thin")
        else:
            done(side.upper())
    return out


def report(symbol: str, cls: list) -> None:
    print(f"{VERSION} {symbol}: {len(cls)} entries classified. NO RESULT WAS READ OR JOINED.")
    d = Counter(x["decision"] if x["decision"] != "FLAT" else "FLAT: " + x["reason"] for x in cls)
    print("\n1. Decisions")
    for k in ("CALL", "PUT") + tuple("FLAT: " + r for r in REASONS):
        print(f"   {k:<22} {d[k]:>3}")
    print("\n2. By month (call / put / flat)")
    for m in sorted({x["entry_day"][:7] for x in cls}):
        g = [x for x in cls if x["entry_day"][:7] == m]
        print(f"   {m}  {sum(x['decision'] == 'CALL' for x in g):>2} / {sum(x['decision'] == 'PUT' for x in g):>2} / {sum(x['decision'] == 'FLAT' for x in g):>2}")
    print("\n3. By sessions left (call / put / flat)")
    for s in sorted({x["sessions_left"] for x in cls}, reverse=True):
        g = [x for x in cls if x["sessions_left"] == s]
        print(f"   {s}  {sum(x['decision'] == 'CALL' for x in g):>2} / {sum(x['decision'] == 'PUT' for x in g):>2} / {sum(x['decision'] == 'FLAT' for x in g):>2}")
    print("\n4. The families (UP / DOWN / nothing)")
    for f in ("price_family", "positioning_family", "participation_family"):
        v = Counter(x[f] for x in cls)
        print(f"   {f:<22} {v['UP']:>2} / {v['DOWN']:>2} / {v['NONE']:>2}")
    v = Counter(x["lean"] for x in cls)
    print(f"   lean: UP {v['UP']}, DOWN {v['DOWN']}, contested {v['CONTESTED']}, no lean {v['NO_LEAN']};"
          f" overturned at the read: {sum(x['standing'] == 'OVERTURNED' for x in cls)}")
    taken = [x for x in cls if x["decision"] != "FLAT"]
    print(f"\n5. Of the {len(taken)} taken: premium UNTESTED {sum(x['premium_test'] == 'UNTESTED' for x in taken)}, RICH {sum(x['premium_test'] == 'RICH' for x in taken)};"
          f" negative gamma {sum(x['gamma_flag'] == 'negative gamma' for x in taken)}, gamma unknown {sum(x['gamma_flag'] == 'gamma unknown' for x in taken)};"
          f" expiry weeks with at least one position: {len({x['week'] for x in taken})} of {len({x['week'] for x in cls})}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=("classify",))
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    src = os.path.join(OUT_DIR, f"ENTRY-SHEET-v2-{a.symbol}.csv")
    if not os.path.exists(src):
        raise SystemExit(f"STOP: {src} not found; run `run_entry_sheet.py --stage sheet` first.")
    with open(src, "rb") as fh:
        sheet_hash = hashlib.sha256(fh.read()).hexdigest()
    with open(src, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    odd = sorted({str(x["breadth_regime"]) for x in rows} - {"BULLISH", "BEARISH", "NEUTRAL", "", "MISSING"})
    cls = classify(rows)
    path = os.path.join(OUT_DIR, f"ENTRY-CLASS-{a.symbol}.csv")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(CLASS)
        for x in cls:
            w.writerow([x[k] for k in CLASS])
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    report(a.symbol, cls)
    if odd:
        print(f"\n   NOTE: breadth regime labels not named in the principles, counted as nothing: {', '.join(odd)}")
    print(f"\nprinciples sha256 {PRINCIPLES_SHA256}\nsheet read  {src}\nsheet sha256 {sheet_hash}\nwritten {path}\nclassification sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
