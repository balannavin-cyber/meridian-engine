import json, sys, glob
def key(d, ks): return tuple(str(d[k]) for k in ks)
def cmp(sqlf, indf, section, ks, fields):
    s = json.load(open(sqlf)); i = json.load(open(indf))
    S = {key(x, ks): x for x in (s.get(section) or [])}; I = {key(x, ks): x for x in (i.get(section) or [])}
    bad = [k for k in set(S) | set(I) if k not in S or k not in I or any(S[k][f] != I[k][f] for f in fields)]
    print(f"{sqlf.split('/')[-1]:24s} {section:12s} rows sql={len(S)} ind={len(I)} mismatches={len(bad)}")
    for k in sorted(bad)[:5]: print("   ", k, {f: (S.get(k, {}).get(f), I.get(k, {}).get(f)) for f in fields})
    return len(bad)
n = 0
for m, a, b in ((3, "03_a_2026-09", "06_b_2026-09"), (4, "04_a_2026-10", "07_b_2026-10"), (5, "05_a_2026-11", "08_b_2026-11")):
    for top in ("runs", "run_expiries_no_forward"):
        s, i = json.load(open(f"out_{a}.json"))[top], json.load(open(f"ind_0{m}.json"))[top]
        print(f"out_{a}.json  {top} sql={s} ind={i}"); n += s != i
    n += cmp(f"out_{a}.json", f"ind_0{m}.json", "g1", ("symbol", "spec", "leg"), ("n", "n_le", "n_le_ctl"))
    n += cmp(f"out_{a}.json", f"ind_0{m}.json", "cells", ("symbol", "spec", "stratum", "side", "d"), ("cn", "pn", "tie", "cn2", "pn2"))
    n += cmp(f"out_{a}.json", f"ind_0{m}.json", "excl", ("symbol", "spec"), ("n_disagree_below_floor", "n_unit_no_forward"))
    n += cmp(f"out_{b}.json", f"ind_0{m+3}.json", "counts", ("symbol", "spec", "bin", "d"), ("n", "n_noref", "n_cons", "n_above"))
    n += cmp(f"out_{b}.json", f"ind_0{m+3}.json", "neg_control", ("symbol", "spec", "d"), ("n", "n_cons"))
n += cmp("out_09_s1_descriptive.json", "ind_09.json", "e_medians", ("symbol", "spec"), ("n", "med_e_call", "med_e_put"))
n += cmp("out_09_s1_descriptive.json", "ind_09.json", "by_symbol", ("symbol",), ("n_runs", "n_strikes", "ratio_p50"))
print("TOTAL MISMATCHES", n)
