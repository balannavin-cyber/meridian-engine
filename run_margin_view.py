#!/usr/bin/env python3
"""Margin beside the result: each arm's rupees against the exchange margin its positions tied up. File only.

S110_MARGIN_VIEW. EXPLORATORY: used weeks. Margin is the margin lane's Stage 4 history for the 184 LIFE-1 positions
(docs/research/margin/stage4/L1_position_days.csv: SPAN + ELM from NSE Clearing's beginning-of-day file, one
position priced alone). Positions are those stored by `run_s1.py --stage paths`; the wall puts have no margin
history and are not shown.

For an arm, a position ties up its beginning-of-day margin on every session from its entry date to its exit date,
both counted. That is a position priced ALONE. Positions held together need less than the sum (the margin lane
measured about 16 % less for a put and call pair); the whole-book figure exists only for positions held to expiry
(L3_book_days.csv) and is shown for that case only.

  margin-days   the sum, over a group's positions, of each day's margin: rupees x days
  per lakh-day  rupees made for each Rs 1,00,000 of margin tied up for one day

Six expiry days still use the Stage 4 rule for which future sets the ELM base (TD-MG1-NEW-1); they may be rerun.

Usage:  python3 run_margin_view.py --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from datetime import date, datetime
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_s1 as R  # noqa: E402
import run_s2a as S2  # noqa: E402

VERSION = "MARGIN-VIEW-v1"
STAGE4 = os.path.join(ENGINE, "docs", "research", "margin", "stage4")
ARMS = ("HOLD", "S0", "S2a")
ARM_NAMES = {"HOLD": "no stop, 14:30", "S0": "2x stop, 14:30", "S2a": "2x stop, 13:30"}
LAKH = Decimal(100000)


def campaign_id(p: dict) -> str:
    return f"{p['symbol']}-{p['week']}-{p['side']}-{p['cohort']}"


def load_days(path: str) -> dict:
    """{campaign: {date: beginning-of-day margin}}; a day whose status is not OK is kept as None."""
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = datetime.strptime(r["date"], "%Y%m%d").date()
            out.setdefault(r["campaign"], {})[d] = Decimal(r["bod_total"]) if r["bod_status"] == "OK" else None
    return out


def tied_up(days: dict, entry: date, exit_: date) -> dict:
    """Margin-days of one position from its entry date to its exit date, both counted."""
    span = {d: m for d, m in days.items() if entry <= d <= exit_}
    missing = [d for d, m in span.items() if m is None]
    vals = [m for m in span.values() if m is not None]
    return {"days": len(span), "missing": len(missing), "margin_days": sum(vals) if vals else None,
            "open": days.get(entry), "peak": max(vals) if vals else None}


def arms_of(p: dict, rates: dict) -> dict:
    ev = R.evaluate(p, rates)["arms"]
    return {"HOLD": ev["HOLD"], "S0": ev["S0"], "S2a": S2.arms_of(p, rates)["S2a"]}


def report(symbol: str, rows: list, book: list) -> dict:
    out = {"ok": True}
    print(f"{VERSION} {symbol}: {len(rows)} positions with a margin history.")
    print("EXPLORATORY. Used weeks. Rupees, one lot, after costs. Margin: exchange SPAN + ELM at the start of each day, each position alone.")
    print("\n1. Checks")
    no_hist = sum(1 for x in rows if x["days"] is None)
    short = sum(1 for x in rows for a in ARMS if x["days"] is not None and x[a]["m"]["missing"])
    out_of_span = sum(1 for x in rows for a in ARMS if x["days"] is not None and x[a]["exit"] is not None
                      and x[a]["m"]["days"] != sum(1 for d in x["days"] if x["entry"] <= d <= x[a]["exit"]))
    print(f"   positions with no margin history: {no_hist}; position-arms with a day not priced: {short}; day counts that do not match: {out_of_span}")
    out["ok"] = no_hist == 0 and short == 0 and out_of_span == 0
    print("\n2. Result against margin tied up")
    print("   side  arm                  n |    rupees | open-day margin (mean)  peak (max) | days held  margin-days (Rs lakh x days) | rupees per lakh-day | credit / open-day margin")
    for side in ("PUT", "CALL"):
        sel = [x for x in rows if x["p"]["side"] == side and x["days"] is not None]
        for a in ARMS:
            ok = [x for x in sel if x[a]["rupees"] is not None and x[a]["m"]["margin_days"] is not None]
            if not ok:
                continue
            tot = sum(x[a]["rupees"] for x in ok)
            md = sum(x[a]["m"]["margin_days"] for x in ok)
            opens = [x[a]["m"]["open"] for x in ok if x[a]["m"]["open"] is not None]
            cr = [x["credit"] / x[a]["m"]["open"] for x in ok if x[a]["m"]["open"]]
            print(f"   {side:<5} {ARM_NAMES[a]:<17} {len(ok):>4} | {R.r(tot)} | {R.r(sum(opens) / len(opens), 21)} {R.r(max(x[a]['m']['peak'] for x in ok), 11)}"
                  f" | {sum(x[a]['m']['days'] for x in ok):>9} {float(md / LAKH):>29,.1f} | {float(tot / (md / LAKH)):>19.1f} | {float(sum(cr) / len(cr)) * 100:>23.1f}%")
    print("\n3. The whole book, positions held to expiry (the margin lane's L3; puts and calls together)")
    if book:
        vals = [b for b in book if b is not None]
        print(f"   days {len(book)}; margin at the start of the day: mean {R.r(sum(vals) / len(vals)).strip()}, largest {R.r(max(vals)).strip()}")
        hold = sum(x["HOLD"]["rupees"] for x in rows if x["HOLD"]["rupees"] is not None)
        print(f"   no stop, 14:30: {R.r(hold).strip()} over those days = {float(hold / (sum(vals) / LAKH)):.1f} rupees per lakh-day on the book's own margin")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    path = os.path.join(R.OUT_DIR, f"S1-paths-{a.symbol}.json")
    if not os.path.exists(path):
        raise SystemExit(f"STOP: {path} not found; run `run_s1.py --stage paths` first.")
    with open(path, encoding="utf-8") as fh:
        store = json.load(fh)
    rates = {(i, e): v for i, e, v in store["rates"]}
    hist = load_days(os.path.join(STAGE4, "L1_position_days.csv"))
    rows = []
    for p in store["positions"]:
        if p["method"] != "DELTA-0.30":
            continue
        arms = arms_of(p, rates)
        entry = datetime.fromisoformat(p["entry_ts"]).date()
        days = hist.get(campaign_id(p))
        row = {"p": p, "days": days, "entry": entry, "credit": (arms["HOLD"]["credit_quoted"] or Decimal(0)) * int(p["lot"])}
        for name, res in arms.items():
            ex = res["exit_ts"].date() if res["exit_ts"] is not None else None
            row[name] = {"rupees": res["rupees"], "exit": ex, "m": tied_up(days, entry, ex) if days is not None and ex is not None else
                         {"days": 0, "missing": 0, "margin_days": None, "open": None, "peak": None}}
        rows.append(row)
    book = []
    with open(os.path.join(STAGE4, "L3_book_days.csv"), newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["index"] == a.symbol:
                book.append(Decimal(r["bod_total"]) if r["bod_status"] == "OK" else None)
    out = report(a.symbol, rows, book)
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
