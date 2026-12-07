# pk: lane=expiry; git=meridian-engine:docs/research/expiry/m2/m2_read.py
"""Applies the M2 lines to the operator's pasted M2-A output (path as argv[1])."""
import json, sys
A = json.load(open(sys.argv[1]))
for sym in ("NIFTY", "SENSEX"):
    rows = [r for r in A if r["symbol"] == sym]
    for label, days in (("all expiry days", rows), ("days with >= 40 runs", [r for r in rows if r["n_runs"] >= 40])):
        sh = [r["n_any_diff"] / r["n_runs"] for r in days]
        ge20 = sum(1 for x in sh if x >= 0.20); lt5 = sum(1 for x in sh if x < 0.05)
        n = len(days); runs = sum(r["n_runs"] for r in days); diff = sum(r["n_any_diff"] for r in days)
        print(f"{sym} [{label}]: days {n}; >=20% on {ge20}/{n} ({ge20/n:.0%}); <5% on {lt5}/{n} ({lt5/n:.0%}); "
              f"between on {n-ge20-lt5}; pooled {diff}/{runs} ({diff/runs:.1%}); "
              f"put {sum(r['n_put_diff'] for r in days)}, call {sum(r['n_call_diff'] for r in days)}; "
              f"undefined {sum(r['n_priced_undef'] for r in days)}; day share min/median/max "
              f"{min(sh):.0%}/{sorted(sh)[n//2]:.0%}/{max(sh):.0%}")
    big = sorted(rows, key=lambda r: -r["n_any_diff"] / r["n_runs"])[:4]
    print("   largest:", ", ".join(f"{r['d']} {r['n_any_diff']}/{r['n_runs']}" for r in big))
