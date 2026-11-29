"""Guard study decision script. Usage: decide.py out_*.json  (the pasted results, one per statement). Applies the frozen rules only."""
import json, sys, glob, collections
TH = {"flip_robust": 0.02, "peak": 0.05, "top": 0.05, "net": 0.10}   # share of valid in-session runs
MIN_RUNS, MIN_DAYS, DROP_DAYS = 1000, 20, 3
rows, c3, nruns, nomatch = [], collections.Counter(), 0, 0
for f in sorted(sys.argv[1:]):
    d = json.load(open(f)); d = d[0]["result"] if isinstance(d, list) else d.get("result", d)
    rows += d["rows"]; nruns += d["runs"]; nomatch += d["runs_without_strike_rows"]
    for x in d["c3"]:
        for k in ("legs_above", "legs_with_gamma", "legs_above_s1", "legs_above_s2"): c3[(x["symbol"], x["bin"], k)] += x[k]
print(f"runs read {nruns}; runs with no stored strike rows {nomatch}")
c1 = sum(x["c1_fail"] for x in rows); c2 = sum(x["c2_fail"] for x in rows); c4 = sum(x["c4_fail"] for x in rows)
print(f"C1 (V0 net equals stored gex_run_v2.net_cr): {c1} failures; C2 (n_map): {c2}; C4 (no-guard equals V0 where the guard never acted): {c4}")
stop = c1 or c2 or c4 or nomatch
for s in ("NIFTY", "SENSEX"):
    ab = sum(c3[(s, b, "legs_above")] for b in ("b05_075", "b075_10", "b10p"))
    print(f"C3 {s}: stored far legs with gamma above 5e-5: {ab}" + ("" if ab > 0 else "  <-- FAIL: stored gammas look guarded"))
    for b in ("b05_075", "b075_10", "b10p"):
        print(f"     {b}: with gamma {c3[(s,b,'legs_with_gamma')]}, above 5e-5 {c3[(s,b,'legs_above')]}, gamma x spot above 1.2 {c3[(s,b,'legs_above_s1')]}, above 4.0 {c3[(s,b,'legs_above_s2')]}")
    stop = stop or ab == 0
if stop: print("STOP: an integrity check failed. No verdict."); sys.exit(1)
def verdict(sym, v):
    days = collections.defaultdict(collections.Counter)
    for x in rows:
        if x["symbol"] == sym and x["v"] == v and x["sess"] == "in":
            for k in ("n_valid", "n_flip", "n_flip_robust", "n_peak", "n_peak_2", "n_peak_5", "n_top", "n_net", "n_any", "n_differs", "n_nearzero0", "n_runs"): days[x["d"]][k] += x[k]
            for k in ("far_gross", "far_gross_n", "band_gross"): days[x["d"]][k] += x[k]
    def tot(ds): 
        t = collections.Counter()
        for d in ds: t.update(days[d])
        return t
    t = tot(days); n = t["n_valid"]
    if n < MIN_RUNS or len(days) < MIN_DAYS: return "insufficient", t, len(days), {}
    keys = {"flip_robust": "n_flip_robust", "peak": "n_peak", "top": "n_top", "net": "n_net"}
    met = {k: t[c] / n >= TH[k] for k, c in keys.items()}
    worst = sorted(days, key=lambda d: -days[d]["n_any"])[:DROP_DAYS]
    t2 = tot([d for d in days if d not in worst]); n2 = max(t2["n_valid"], 1)
    met2 = {k: t2[c] / n2 >= TH[k] for k, c in keys.items()}
    if not any(met.values()): res = "not material"
    elif any(met[k] and met2[k] for k in met): res = "material"
    else: res = "material, concentrated in few days"
    return res, t, len(days), {k: (round(t[c] / n, 4), met[k], round(t2[c] / n2, 4)) for k, c in keys.items()}
for sym in ("NIFTY", "SENSEX"):
    print(f"\n== {sym}, in session, against the current guard (V0)")
    for v, name in (("VN", "no guard"), ("VS1", "gamma x spot > 1.2"), ("VS2", "gamma x spot > 4.0"), ("VA", "reference: all far gamma removed")):
        res, t, nd, det = verdict(sym, v)
        fg = t["far_gross"]; fn = t["far_gross_n"]; bg = t["band_gross"]
        print(f"   {v} ({name}): runs {t['n_valid']} on {nd} days; differs from V0 on {t['n_differs']}; near-zero net under V0 on {t['n_nearzero0']}")
        print(f"      sign flips {t['n_flip']} (robust {t['n_flip_robust']}); peak changes {t['n_peak']} (2+ steps {t['n_peak_2']}, 5+ steps {t['n_peak_5']}); top share moves 5 pp+ {t['n_top']}; net moves 10 %+ {t['n_net']}")
        print(f"      far gross kept {fg:.4g} Cr of {fn:.4g} Cr unguarded ({(fg / fn if fn else 0):.1%}); far unguarded over band gross {(fn / bg if bg else 0):.2%}")
        print(f"      shares (all days, criterion met, with the 3 heaviest days removed): {det}")
        print(f"      => {res}" + ("  (reference only, no verdict)" if v == "VA" else ""))
print("\nStrata (pre-open, post-close, and by dte) are in the pasted rows; descriptive only.")
