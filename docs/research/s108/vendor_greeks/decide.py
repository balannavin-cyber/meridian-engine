"""Applies the frozen decision rules (engine_prereg_vendor_greeks_FROZEN_2026-11-27.md, sha256 1419b1e5...) to the
nine pasted outputs. Usage: python3 decide.py <dir with 02..09 json outputs named out_0N_*.json>. Prints the report."""
import json, sys, glob, random, collections
D = sys.argv[1] if len(sys.argv) > 1 else "."
def load(prefix): return json.load(open(glob.glob(f"{D}/out_{prefix}*.json")[0]))
A = [load(p) for p in ("03", "04", "05")]; B = [load(p) for p in ("06", "07", "08")]; S1 = load("09"); COV = load("02")
SPECS = ["P1", "P2", "P3", "P4"]
print("== Step 0: vega unit (near 1 = per volatility point)")
for v in COV["vega_unit"]: print(f"   {v['symbol']}: median {v['median_vega_over_bs_per_point']} over {v['n']} legs")
print("   runs sampled (a):", [a["runs"] for a in A], " run-expiries with no parity forward:", [a["run_expiries_no_forward"] for a in A])
# ---- gate
g1 = collections.defaultdict(lambda: [0, 0, 0])
for a in A:
    for x in a["g1"] or []:
        z = g1[(x["symbol"], x["spec"], x["leg"])]; z[0] += x["n"]; z[1] += x["n_le"]; z[2] += x["n_le_ctl"]
def med_le(n, k):          # median <= 0.10 ?   from counts; exact except the tie case
    if n == 0: return None
    return True if 2 * k > n else (False if 2 * k < n else "edge")
passing = collections.defaultdict(list)
print("\n== Gate G1 (median |ln(vendor/BS)| <= 0.10, calls and puts) and G2 (sigma x1.5 must fail)")
for sym in sorted({k[0] for k in g1}):
    for sp in SPECS:
        r = {leg: g1[(sym, sp, leg)] for leg in ("CE", "PE")}
        G1 = all(med_le(v[0], v[1]) is True for v in r.values()); G2fail = all(med_le(v[0], v[2]) is False for v in r.values())
        ok = G1 and G2fail
        if ok: passing[sym].append(sp)
        print(f"   {sym} {sp}: G1 legs<=0.10 CE {r['CE'][1]}/{r['CE'][0]}, PE {r['PE'][1]}/{r['PE'][0]} -> {'pass' if G1 else 'FAIL'}; "
              f"G2 CE {r['CE'][2]}/{r['CE'][0]}, PE {r['PE'][2]}/{r['PE'][0]} -> {'fails as required' if G2fail else 'DOES NOT FAIL'}; spec {'PASSES' if ok else 'not passing'}")
    print(f"   {sym}: passing specs {passing[sym] or 'none -> reference not matched, no verdict'}")
# ---- (a)
rng_seed = 20261127
def boot(days, n=2000):
    rng = random.Random(rng_seed); ws = []
    for _ in range(n):
        smp = [days[rng.randrange(len(days))] for _ in days]; c = sum(x[0] for x in smp); p = sum(x[1] for x in smp)
        if c + p: ws.append(c / (c + p))
    ws.sort(); return ws[int(0.025 * len(ws))], ws[int(0.975 * len(ws)) - 1]
cells = collections.defaultdict(list)
for a in A:
    for x in a["cells"] or []: cells[(x["symbol"], x["spec"], x["stratum"], x["side"])].append((x["cn"], x["pn"], x["tie"], x["cn2"], x["pn2"]))
def cat_a(days):
    c = sum(x[0] for x in days); p = sum(x[1] for x in days); nd = len([x for x in days if x[0] + x[1] > 0])
    if c + p < 200 or nd < 5: return "insufficient", c, p, None, None
    w = c / (c + p); lo, hi = boot([(x[0], x[1]) for x in days if x[0] + x[1] > 0])
    if w >= 0.60 and lo > 0.50: k = "call leg nearer"
    elif w <= 0.40 and hi < 0.50: k = "put leg nearer"
    else: k = "neither"
    return k, c, p, w, (lo, hi)
print("\n== Question (a): which leg is nearer, by symbol, stratum and side (verdict stands only if all passing specs agree)")
for sym in ("NIFTY", "SENSEX"):
    for st in ("S2", "S3", "S4"):
        for side in ("below", "above"):
            res = {}
            for sp in passing[sym]:
                k, c, p, w, ci = cat_a(cells.get((sym, sp, st, side), [])); res[sp] = k
                c2 = sum(x[3] for x in cells.get((sym, sp, st, side), [])); p2 = sum(x[4] for x in cells.get((sym, sp, st, side), []))
                print(f"   {sym} {st} {side:5s} {sp}: call {c}, put {p}, W {w if w is None else round(w, 3)}, CI {ci if ci is None else tuple(round(v, 3) for v in ci)} -> {k}"
                      f"   [common-IV view: call {c2}, put {p2}]")
            if not passing[sym]: verdict = "no verdict (no passing spec)"
            elif len(set(res.values())) == 1: verdict = res[passing[sym][0]].upper() if res[passing[sym][0]] != "insufficient" else "insufficient"
            else: verdict = "depends on the convention, no verdict"
            print(f"   => {sym} {st} {side}: {verdict}")
# ---- (b)
cnt = collections.defaultdict(list); nc = collections.defaultdict(lambda: [0, 0])
for b in B:
    for x in b["counts"] or []: cnt[(x["symbol"], x["spec"], x["bin"])].append((x["n"], x["n_cons"], x["n_above"]))
    for x in b["neg_control"] or []: z = nc[(x["symbol"], x["spec"])]; z[0] += x["n"]; z[1] += x["n_cons"]
def cat_b(days):
    n = sum(x[0] for x in days); cs = sum(x[1] for x in days); ab = sum(x[2] for x in days)
    if n < 200 or len(days) < 5: return "insufficient", n, cs, ab
    k = "real" if cs >= 0.80 * n else ("artefact" if ab >= 0.80 * n else "mixed")
    big = [x for x in days if x[0] >= 30]
    def dk(x): return "real" if x[1] >= 0.80 * x[0] else ("artefact" if x[2] >= 0.80 * x[0] else "mixed")
    if big and sum(dk(x) == k for x in big) < 0.80 * len(big): k = "unstable across days"
    return k, n, cs, ab
print("\n== Question (b): far-strike gammas above 5e-5 (verdict for NIFTY; conditional on the reference holding at small gamma)")
for sym in ("NIFTY", "SENSEX"):
    for bn in ("5-6", "6-7.5"):
        res = {}
        for sp in passing.get(sym, []):
            n0, c0 = nc[(sym, sp)]; ncok = n0 > 0 and c0 >= 0.90 * n0
            k, n, cs, ab = cat_b(cnt.get((sym, sp, bn), []))
            if not ncok: k = "no verdict (negative control failed)"
            res[sp] = k
            print(f"   {sym} {bn}% {sp}: n {n}, consistent {cs}, above-reference {ab}, negative control {c0}/{n0} -> {k}")
        lab = "verdict" if sym == "NIFTY" else "comparison only"
        if not passing.get(sym): v = "no verdict (no passing spec)"
        elif len(set(res.values())) == 1: v = list(res.values())[0]
        else: v = "depends on the convention, no verdict"
        print(f"   => {sym} {bn}% ({lab}): {v}")
print("\n== S1 (dte 0 after 15:30 IST): descriptive only, no verdict")
print("  ", json.dumps(S1["by_symbol"])); print("  ", json.dumps(S1["e_medians"]))
