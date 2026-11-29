<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_result_guard_sensitivity_2026-11-29.md -->
# Result record: what the far-strike guard does to the V2 net figures, Sun 2026-11-29

**Lane:** engine (S108). **Pre-registration:** `engine_prereg_guard_sensitivity_FROZEN_2026-11-29.md`, sha256 `ff2784ba4c8d638d1b7a7d52d93e7d676aafa9f1adfaf71db50edf38ba469d1a`, frozen by the operator 29 Nov 14:49 IST (S108-K). Statement and script hashes are in its section 12.
**Run:** seven read-only statements, run once by the operator in the SQL editor on 29 Nov (no market); six outputs pasted 15:58 IST, the seventh 15:59 IST. The verdicts were computed only after all seven were in. `decide.py` sha256 `a29d9e1878777f29e47b63dc46adcbfdeb4a035802c82f4f5396257934124b1a`; its output sha256 `95d893fec6acee8b24219443be65467b48368b1ac7b8794331fab85aa9c9b8ab`. **Amendments: none.** Statements, outputs (gzip of the pasted JSON) and scripts: `guard_sensitivity/` beside this file.

## Result in one line

**Not material, on both symbols, against all three alternatives.** Ruled by the operator 29 Nov 16:49 IST (S108-L): rule v1.2 stands, the guard question is closed, no v1.3.

## Integrity checks (all pass)

| Check | Result |
|---|---|
| C1: recomputed V0 net equals stored `gex_run_v2.net_cr` | 0 failures on 19,224 runs (19,050 to 25 Nov plus 174 on 26 Nov) |
| C2: map size equals stored `n_map` | 0 failures |
| C3: stored far legs with gamma above 5e-5 exist | NIFTY 195,383; SENSEX 11,028 |
| C4: no-guard net equals V0 net where the guard removed nothing | 0 failures |
| C5: runs without stored strike rows | 0 |

C3 confirms on data the code read in the pre-registration's section 2: stored leg gammas are the vendor's values before the guard.

## Verdicts (in session, 123 days; against the current guard V0)

| Variant | Symbol | Runs | Differs from V0 | Sign flips (robust) | Peak changes | Top-share moves 5 pp | Net moves 10 % | Far gross kept, of unguarded | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| VN, no guard | NIFTY | 8,648 | 8,557 | 57 (0) | 0 | 0 | 0 | 100 % | not material |
| VS1, γ×S > 1.2 | NIFTY | 8,648 | 3,186 | 9 (0) | 0 | 0 | 0 | 47.5 % | not material |
| VS2, γ×S > 4.0 | NIFTY | 8,648 | 8,553 | 54 (0) | 0 | 0 | 0 | 91.2 % | not material |
| VA, all far gamma removed (reference) | NIFTY | 8,648 | 8,636 | 71 (0) | 0 | 0 | 0 | 0 % | not material (no verdict) |
| VN, no guard | SENSEX | 8,596 | 3,555 | 20 (0) | 0 | 0 | 0 | 100 % | not material |
| VS1, γ×S > 1.2 | SENSEX | 8,596 | 8,336 | 77 (0) | 0 | 1 | 15 | 34.3 % | not material |
| VS2, γ×S > 4.0 | SENSEX | 8,596 | 655 | 10 (0) | 0 | 0 | 0 | 92.6 % | not material |
| VA, all far gamma removed (reference) | SENSEX | 8,596 | 8,502 | 96 (0) | 0 | 5 | 16 | 0 % | not material (no verdict) |

Thresholds: robust flips 2 % of runs, peak changes 5 %, top-share moves 5 %, net moves 10 %. The largest share observed is 0.17 % (SENSEX VS1, net moves).

**Why.** Far-strike exposure is small beside the band. Summed over in-session runs, unguarded far gross is 0.71 % of band gross on NIFTY (1.332e9 against 1.864e11 Cr) and 0.35 % on SENSEX (4.41e8 against 1.260e11 Cr). The current guard (V0) keeps 52.0 % of NIFTY's far gross and 95.2 % of SENSEX's.

**The flags can fire on production data** (SENSEX VS1: 15 net moves, 1 top-share move), so the zeros are not a dead instrument.

## Near-zero net (for step 13's presentation rules, S108-M)

Under V0, |net| / Σ|net(K)| is below 0.05 on **1,383 of 8,648 NIFTY** in-session runs and **1,516 of 8,596 SENSEX** runs, about one in six. All sign flips above are near-zero flips. The sign of net gamma is not a reliable reading on those runs, whatever the guard.

## Far legs by distance (stored legs with gamma, whole window)

| Symbol | Distance | With gamma | Above 5e-5 | γ×S above 1.2 | γ×S above 4.0 |
|---|---|---|---|---|---|
| NIFTY | 5 to 7.5 % | 325,827 | 116,696 | 129,712 | 16,812 |
| NIFTY | 7.5 to 10 % | 227,538 | 56,827 | 60,341 | 47 |
| NIFTY | beyond 10 % | 144,339 | 21,860 | 24,334 | 0 |
| SENSEX | 5 to 7.5 % | 377,932 | 10,995 | 181,438 | 16,375 |
| SENSEX | 7.5 to 10 % | 104,520 | 33 | 44,248 | 49 |
| SENSEX | beyond 10 % | 29,067 | 0 | 21,588 | 0 |

## Descriptive only (no verdict)

Pre-open, post-close and each dte group: no robust flip and no peak change in any stratum for VN, VS1 or VS2. Largest single effects: SENSEX VS1 post-close (109 runs; 2 net moves, 1 top-share move).

## What it does not settle, and its limits

- Which far-strike gamma is true. The result says the answer does not reach the Board's net family.
- Computed from stored rows: first non-zero gamma per leg; duplicate leg rows not visible.
- It holds for the far-strike open interest of 25 May to 26 Nov 2026. If far-strike exposure grows materially against the band, re-check.
- "Peak" is the strike with the largest |net|; a Net peak defined on positive net only was not measured.
