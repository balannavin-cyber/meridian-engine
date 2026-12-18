# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_case.py -->
"""Margin lane, Stage 3: compute exact legs from one parsed file, beside a broker figure.

Run on Local (PowerShell), from the folder holding margin_calc.py:
  python -I margin_case.py <exch> <INDEX> <YYYYMMDD> <kind> "<legs>" [broker_total]
    exch    nse | bse
    kind    bod | i01..i04 | eod
    legs    comma-separated  EXPIRY:STRIKE:TYPE:LOTS   (LOTS + long, - short)
Example:
  python -I margin_case.py nse NIFTY 20260826 bod "<EXPIRY>:<SHORT_STRIKE>:P:-1,<EXPIRY>:<LONG_STRIKE>:P:1" <broker_total>
Prints each component under two ELM bases (near_future, the settled rule;
underlying, for comparison): exchange
margin (SPAN requirement + ELM), premium payable on long legs, and the
broker view (exchange margin + premium payable) with its difference to the
broker figure. broker_total is what the broker's order window or basket
shows as the margin needed (Dhan "Final Margin").
Prints no option price; prints the ELM base price (an index futures price) to the console only, never into a note (Q1-R).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import margin_calc as mc
from margin_try import load, LOTS

def parse_legs(index, text):
    out = []
    for part in text.split(","):
        exp, k, typ, lots = part.strip().split(":")
        out.append({"index": index, "expiry": exp, "strike": float(k), "type": typ.upper(), "lots": int(lots)})
    return out

def main(a):
    exch, index, date, kind, legs_text = a[:5]
    broker = float(a[5]) if len(a) > 5 else None
    day = load(exch, index, date, kind)
    legs = parse_legs(index, legs_text)
    print(f"{index} {date} from {day['source_file']} ({kind}); legs: {legs_text}")
    for base in ("near_future", "underlying"):
        r = mc.margin(legs, date, day, LOTS, elm_base=base)
        print(f"\n  ELM base: {base}   scan {r['scan_risk']:,.2f}  spread {r['calendar_spread_charge']:,.2f}  "
              f"NOV {r['net_option_value']:,.2f}  SPAN req {r['span_requirement']:,.2f}  ELM {r['elm']:,.2f}  "
              f"ELM base price {r['elm_base_price']:,.2f}  worst scenario {r['worst_scenarios']}{'  [expiry-day split]' if r['expiry_day_split'] else ''}")
        print(f"    exchange margin   {r['total']:12,.2f}")
        print(f"    premium payable   {r['premium_payable']:12,.2f}")
        diff = f"   broker {broker:,.2f}  difference {broker - r['broker_view']:+,.2f}" if broker is not None else ""
        print(f"    broker view       {r['broker_view']:12,.2f}{diff}")

if __name__ == "__main__":
    if len(sys.argv) < 6:
        print(__doc__); sys.exit(1)
    main(sys.argv[1:])
