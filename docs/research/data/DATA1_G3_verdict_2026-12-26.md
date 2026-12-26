<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G3_verdict_2026-12-26.md -->

# Gate G3, gamma, NIFTY, October 2026. Verdict

## 1. Formula half (Sat 26 Dec 2026): PASS

Question: does our stored chain, with the vendor's gamma, give the stored V2 rows when it goes through the engine's rule v1.2 (`merdian_compute/gamma_v2.py`, imported unchanged)? Run by the operator on the production box, read-only, finished by 19:18 IST, with `data1_g3_formula.py` at `e8ba0c3`. Definitions were written before the run and are the head of that script.

| Runs | Judged | Equal | Line 100 % |
|---|---|---|---|
| Ordinary days, before 10:00 | 112 | 112 | **PASS** |
| Ordinary days, from 10:00 | 882 | 882 | **PASS** |
| Expiry days, before 10:00 | 32 | 32 | **PASS** |
| Expiry days, from 10:00 | 244 | 244 | **PASS** |
| **All** | **1,270** | **1,270** | **PASS** |

"Equal" means, for one run: net, net top share, gross in the 5 % band, gross top share and concentration within 1e-6; the two counts the same; the same strikes, each with gamma, net and gross within 1e-6; and the same pin. Nothing differed on any run. No input error, no run without a stored row.

**Control:** the next session's chain at the same clock gives a different gross on 915 of 915 runs.

**What it does and does not prove:**
- It proves that our reading of the chain and the rule give the stored gamma figures exactly. The stored October rows are the backfilled kind (`v2-1.2-gss`): the engine made them from its per-strike table with the same module. The test took the other road, from the raw chain.
- It says nothing about our own gamma. That is the second half, the solve on last trades.
- Front expiry only: no stored V2 row exists for the next one. 18 sessions; 20 October has no stored row and 21 October is left out.

## 2. Own solve

The engine accepted the formula half on 26 Dec and allowed this one, definitions first. They are in plan section 11 and at the head of `data1_g3_own.py`. The engine confirmed them the same evening, with two additions and an amended pin line. Not run yet.
