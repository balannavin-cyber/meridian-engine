<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_result_vendor_greeks_2026-11-29.md -->
# Result record: vendor gamma against Black-Scholes (pin lane step 12a), Sun 2026-11-29

**Lane:** engine (S108). **Pre-registration:** `engine_prereg_vendor_greeks_FROZEN_2026-11-27.md`, sha256 `1419b1e52ae149c02bf6c7da2433806e0414adafac257900b60294f6737c0de5`, frozen by the operator Fri 27 Nov 18:35 IST (S108-D). That file carries no `pk:` line and is not edited (its hash is the record).
**Run:** nine read-only statements, written and rehearsed on synthetic data on 28 Nov after the freeze, run once by the operator in the SQL editor, outputs pasted 29 Nov 09:17 IST. `decide.py` sha256 `2dc4fd727c4f958c6a76d2b548faf3c3d17079a78cc8b7f7ec03acfb349182e6`; its output sha256 `a532aebd17f2e72e52aeafd591df26ffd507b25dfb064a1dc452f7d0871904d0`. Statements, outputs and scripts: `vendor_greeks/` beside this file.
**Amendments:** none. Statement 1 returned every column the SQL needs; no statement was split or changed after the first production run.

## Result in one line

The reference gate passed for all four specs on both symbols. **Neither question has a verdict under the frozen rules.**

## Step 0 and gate

| Item | NIFTY | SENSEX |
|---|---|---|
| Vega unit ratio (near 1 = per volatility point) | 1.018 (4,218 legs) | 1.0189 (4,168 legs) |
| Passing specs (G1 and G2) | P1, P2, P3, P4 | P1, P2, P3, P4 |

Runs sampled for (a), by month: 1,042 / 949 / 850. Run-expiries with no parity forward: 0.

G1 counts (legs within 0.10, of legs): NIFTY P1 CE 16,495 / PE 18,501 of 19,733; P3 CE 17,523 / PE 19,089. SENSEX P1 CE 16,933 / PE 17,500 of 19,187; P3 CE 18,105 / PE 18,500. G2 (σ × 1.5) failed on every spec, as required.

## Question (a): which leg is nearer

**Insufficient in all 12 cells** (both symbols, S2, S3, S4, below and above the forward): fewer than 200 decided units or fewer than 5 days in every cell. With both legs at or above 2e-4, strikes whose legs differ by more than 2 times are rare. No verdict.

## Question (b): NIFTY far-strike gammas above 5e-5 (dte 3 and more, in session)

| Bin | n | Consistent, by spec P1 / P2 / P3 / P4 | Above-reference | Per-spec outcome | Verdict |
|---|---|---|---|---|---|
| NIFTY 5 to 6 % | 8,355 | 5,966 / 5,236 / 6,511 / 5,795 | 23 / 21 / 9 / 8 | P1, P3 unstable across days; P2, P4 negative control failed | **depends on the convention, no verdict** |
| NIFTY 6 to 7.5 % | 6,354 | 4,774 / 4,467 / 5,280 / 5,197 | 18 / 22 / 12 / 8 | same | **depends on the convention, no verdict** |
| SENSEX 5 to 6 % (comparison) | 894 | 869 / 880 / 881 / 888 | 0 | real under all four | real (comparison only) |
| SENSEX 6 to 7.5 % (comparison) | 79 | 78 / 79 / 78 / 79 | 0 | insufficient | insufficient |

Negative control (NIFTY near-strike consistent share, must be at least 0.90): P1 30,281 of 33,054 (0.916); P2 27,044 (0.818, fails); P3 30,419 (0.920); P4 27,134 (0.821, fails).

## Descriptive only (no decision rule)

- **S1, dte 0 after 15:30 IST.** Call gamma over put gamma, median: NIFTY 0.16 (23 runs, 594 strikes), SENSEX 0.09 (22 runs, 276 strikes). Median error against the reference under P3: NIFTY call 0.741, put 0.171; SENSEX call 0.595, put 0.067. Put gamma is much nearer Black-Scholes after the close. No verdict (S108-A, item 3).
- **Resolution.** Every far-leg vendor gamma in (b) is an exact multiple of 1e-5 (all 14,709 NIFTY and 973 SENSEX legs).
- **IV outside 1 to 100.** NIFTY far legs in (b): 3,249 of 14,709 (22 %). By month, 5 to 6 % then 6 to 7.5 %: Sep 769 of 2,704 and 1,029 of 2,291; Oct 261 of 2,946 and 689 of 2,495; Nov 229 of 2,705 and 272 of 1,568. SENSEX: 0 of 973. Which side of the range, and whether the same holds nearer spot, not measured. TD-S108-NEW-3 (record it, no clamping).

## What it does not settle

Which leg's gamma is right where the two disagree; whether NIFTY far-strike gamma above 5e-5 is real; the vendor's convention beyond "all four specs pass the gate". Above-reference legs are under 0.5 % of NIFTY far legs, which is against "inflated", but the frozen rule gives no verdict and none is claimed.

## What followed (operator, 29 Nov; `rulings_s108.md`)

No repeat of this study (S108-I). Leg averaging ruled on Assumption Register §D.61.1 instead (S108-G); the guard ruled on a separate study (`engine_result_guard_sensitivity_2026-11-29.md`, S108-L).
