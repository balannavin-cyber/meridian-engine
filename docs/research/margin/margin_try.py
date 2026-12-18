# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_try.py -->
"""Margin lane, Stage 2: run margin_calc on real parsed files.

Run on Local (PowerShell), from the folder holding margin_calc.py:
  python -I margin_try.py 20260826 [bod|eod]
For NIFTY and SENSEX, from both clearing corporations' files, it builds a
standard set of portfolios by distance from the underlying (never by printed
strike), computes margin, and prints rupees per portfolio. It prints no option
price, no strike and no index level (Q1-R), so the output can be pasted.
"""
import os, sys, gzip, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import margin_calc as mc

ROOT = r"C:\GammaEnginePython\margin_data\parsed"
# Engine ruling S110-B4 (12 Dec 2026): NIFTY 65 from January 2026 contracts,
# SENSEX 20. Configurable; keyed by expiry.
LOTS = {"NIFTY": [{"from_expiry": "20260101", "lot": 65}],
        "SENSEX": [{"from_expiry": "20260101", "lot": 20}]}
OTM, WIDTH = 0.01, 0.01   # short strike ~1 % out of the money, wing ~1 % further

def load(exch, index, date, kind):
    p = os.path.join(ROOT, exch, f"{index}_{date}_{kind}.json.gz")
    with gzip.open(p, "rt", encoding="utf-8") as fh:
        return json.load(fh)

def expiries(day, date):
    return sorted(s["pe"] for s in day["product"]["series"] if s["pe"] >= date)

def nearest(day, pe, typ, target):
    for s in day["product"]["series"]:
        if s["pe"] == pe:
            ks = sorted(o["k"] for o in s["opts"] if o["o"] == typ)
            return min(ks, key=lambda k: abs(k - target))
    raise mc.MarginError(f"no series {pe}")

def portfolios(day, date):
    u = day["underlying_price"]
    ex = expiries(day, date)
    weekly, nxt = ex[0], ex[1]
    # monthly = the last listed expiry of its calendar month (not the weekly in use)
    last_of_month = [e for i, e in enumerate(ex) if i + 1 == len(ex) or ex[i + 1][:6] != e[:6]]
    monthly = next(e for e in last_of_month if e != weekly)
    idx = day["index"]
    def L(pe, typ, frac, lots):
        return {"index": idx, "expiry": pe, "type": typ, "lots": lots,
                "strike": nearest(day, pe, typ, u * (1 + frac))}
    pcs = lambda pe: [L(pe, "P", -OTM, -1), L(pe, "P", -OTM - WIDTH, 1)]
    return {
        "naked short put (1 lot)":        [L(weekly, "P", -OTM, -1)],
        "put credit spread (1 lot)":      pcs(weekly),
        "iron condor (1 lot)":            pcs(weekly) + [L(weekly, "C", OTM, -1), L(weekly, "C", OTM + WIDTH, 1)],
        "put credit spread, next week":   pcs(nxt),
        "put credit spread, monthly":     pcs(monthly),
        "calendar: short weekly put, long next-week put":
                                          [L(weekly, "P", -OTM, -1), L(nxt, "P", -OTM, 1)],
    }, {"weekly": weekly, "next": nxt, "monthly": monthly}

def main():
    date = sys.argv[1]
    kind = sys.argv[2] if len(sys.argv) > 2 else "bod"
    for index in ("NIFTY", "SENSEX"):
        for exch in ("nse", "bse"):
            try:
                day = load(exch, index, date, kind)
            except FileNotFoundError:
                print(f"{index} {exch}: no parsed file"); continue
            ports, ex = portfolios(day, date)
            print(f"\n{index}, {exch.upper()} file {day['source_file']} ({kind}); expiries used "
                  f"weekly {ex['weekly']}, next {ex['next']}, monthly {ex['monthly']}")
            print(f"  {'portfolio':48s} {'scan':>9s} {'spread':>8s} {'SPAN':>9s} {'NOV':>9s} {'ELM':>9s} {'SPAN+ELM':>10s}")
            for name, legs in ports.items():
                try:
                    r = mc.margin(legs, date, day, LOTS)
                    flag = ""
                    if name.startswith("put credit spread"):
                        lot = mc.lot_size(LOTS, index, legs[0]["expiry"])
                        width = abs(legs[0]["strike"] - legs[1]["strike"]) * lot
                        max_loss = width + r["net_option_value"]   # NOV is minus the credit
                        flag = f"  max loss {max_loss:,.0f}" + ("  SPAN > MAX LOSS" if r["span"] > max_loss + 1 else "  ok")
                    print(f"  {name:48s} {r['scan_risk']:9,.0f} {r['calendar_spread_charge']:8,.0f} "
                          f"{r['span']:9,.0f} {r['net_option_value']:9,.0f} {r['elm']:9,.0f} {r['total']:10,.0f}"
                          f"{'  [expiry-day split]' if r['expiry_day_split'] else ''}{flag}")
                except mc.MarginError as e:
                    print(f"  {name:48s} ERROR {e}")

if __name__ == "__main__":
    main()
