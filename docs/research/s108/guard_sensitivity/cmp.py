import json, sys, math
s = json.load(open(sys.argv[1])); r = json.load(open(sys.argv[2]))
s = s[0]["result"] if isinstance(s, list) else s.get("result", s)
bad = 0
assert s["runs"] == r["runs"], (s["runs"], r["runs"])
assert len(s["rows"]) == len(r["rows"]), (len(s["rows"]), len(r["rows"]))
for x, y in zip(s["rows"], r["rows"]):
    for k in y:
        a, b = x[k], y[k]
        if isinstance(b, str) or a is None or b is None: ok = a == b
        else: ok = math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)
        if not ok: bad += 1; print("DIFF", x["d"], x["symbol"], x["sess"], x["dstr"], x["v"], k, a, b) if bad < 15 else None
assert s["c3"] == r["c3"] or all(all(int(p[k]) == int(q[k]) for k in ("legs_above","legs_with_gamma","legs_above_s1","legs_above_s2")) for p, q in zip(s["c3"], r["c3"])), "c3"
print("rows", len(r["rows"]), "diffs", bad)
