# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_selftest.py -->
"""Margin lane, Stage 2 gate: run the tests, then plant known defects in
margin_calc and confirm the tests catch every one.

Run:  python -I margin_selftest.py      (from the folder holding margin_calc.py
                                         and test_margin_calc.py)
Prints one line per planted defect and ends with GATE PASS or GATE FAIL.
"""
import os, sys, types, unittest, importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

DEFECTS = {
    "sign of positions flipped":
        ('l["units"] * l["ra"][s] for l in rlegs', '-l["units"] * l["ra"][s] for l in rlegs'),
    "legs summed one by one, no portfolio offset":
        ('scan = max(0.0, losses[worst])',
         'scan = sum(max(0.0, max(l["units"] * a for a in l["ra"])) for l in rlegs)'),
    "no expiry-day split":
        ('split = expiry_day_split and expiring and len(expiring) < len(rlegs)', 'split = False'),
    "ELM always on strike":
        ('base = {"near_future": fut, "underlying": underlying, "strike": k}[elm_base]', 'base = k'),
    "ELM on the underlying when the future is asked for":
        ('base = {"near_future": fut, "underlying": underlying, "strike": k}[elm_base]',
         'base = {"near_future": underlying, "underlying": underlying, "strike": k}[elm_base]'),
    "far future taken instead of the near one":
        ('return futs[0]["p"]', 'return futs[-1]["p"]'),
    "expired future not skipped":
        ('if x.get("pe", "") >= date and x.get("p")', 'if x.get("p")'),
    "deep-OTM measured against the future":
        ('deep = k < underlying * (1 - DEEP_OTM_FRACTION)', 'deep = k < (fut or underlying) * (1 - DEEP_OTM_FRACTION)'),
    "calendar spread charge dropped":
        ('spread += n * sp["rate"]', 'spread += 0'),
    "expiry-day extra ELM dropped":
        ('extra = ELM_EXPIRY_EXTRA if l["expiry"] == date else 0.0', 'extra = 0.0'),
    "deep-OTM test on the wrong side":
        ('deep = k < underlying * (1 - DEEP_OTM_FRACTION)', 'deep = k > underlying * (1 + DEEP_OTM_FRACTION)'),
    "ELM charged on long legs too":
        ('if l["units"] >= 0:\n            continue', 'if False:\n            continue'),
    "same-contract legs not netted":
        ('netted[key] = netted.get(key, 0) + int(lg.get("lots") or 0)',
         'netted[(key[0], key[1] + 1e-9 * len(netted), key[2])] = int(lg.get("lots") or 0)'),
    "scan floor at zero removed":
        ('scan = max(0.0, losses[worst])', 'scan = losses[worst]'),
    "net option value ignored":
        ('"req": max(risk - nov, 0.0)', '"req": risk'),
    "requirement floored on the total, not per portfolio":
        ('"req": max(risk - nov, 0.0)', '"req": risk - nov'),
    "short premium credited instead of charged":
        ('"req": max(risk - nov, 0.0)', '"req": max(risk + nov, 0.0)'),
    "premium payable counts short legs too":
        ('for l in rlegs if l["units"] > 0)', 'for l in rlegs if l["units"] != 0)'),
}

def run_suite(module):
    import test_margin_calc as t
    t.mc = module
    suite = unittest.defaultTestLoader.loadTestsFromModule(t)
    res = unittest.TextTestRunner(stream=open(os.devnull, "w"), verbosity=0).run(suite)
    run_suite.last = sorted({c.id().split(".")[-1] for c, _ in res.failures} |
                            {c.id().split(".")[-1] + "(error)" for c, _ in res.errors})
    return res.wasSuccessful(), res.testsRun

def main():
    import margin_calc
    ok, n = run_suite(margin_calc)
    print(f"clean code: {n} tests, {'all pass' if ok else 'FAILURES'}")
    gate = ok
    src = open(os.path.join(HERE, "margin_calc.py"), encoding="utf-8").read()
    for name, (old, new) in DEFECTS.items():
        if src.count(old) != 1:
            print(f"  [setup error] defect '{name}': pattern found {src.count(old)} times")
            gate = False
            continue
        mod = types.ModuleType("margin_calc_mutant")
        exec(compile(src.replace(old, new), "margin_calc_mutant", "exec"), mod.__dict__)
        caught = not run_suite(mod)[0]
        print(f"  planted defect: {name:45s} {'caught' if caught else 'NOT CAUGHT'}  by {', '.join(run_suite.last) or '-'}")
        gate = gate and caught
    print("GATE PASS" if gate else "GATE FAIL")
    return 0 if gate else 1

if __name__ == "__main__":
    sys.exit(main())
