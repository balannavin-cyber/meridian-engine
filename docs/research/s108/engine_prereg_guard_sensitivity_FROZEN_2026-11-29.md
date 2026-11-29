<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_prereg_guard_sensitivity_FROZEN_2026-11-29.md -->
# Pre-registration: what the far-strike guard does to the V2 net figures (FROZEN)

**Lane:** engine (MR-ENGINE, S108). **Written:** Sun 2026-11-29. **Status: FROZEN Sun 2026-11-29 14:49 IST on the operator's word ("freeze"), as drafted, no changes.** The file's sha256 is recorded in the run sheet and the result record, not here.
**Nothing has been run on production. No outcome has been read.** Claude runs no SQL; the operator does. Read-only, one look.
**Basis:** operator's rulings of 29 Nov 14:03 IST (ADR-033 accepted with averaging scoped to within 5 % of spot, in session, as a stopgap; the guard provisional pending this study; step 13 stays one release, after the guard ruling).

## 1. Question

Rule v1.2, step 3: a leg more than 5 % from spot whose vendor gamma is above 5e-5 has no gamma. **Does that guard change what the Board's V2 net family would show, compared with no guard and with a guard that scales with spot?**

Not answered here: which far-strike gamma is true. The vendor-greeks study (frozen 27 Nov, reported 29 Nov) gave no verdict on that. This study measures consequences only. A change to the rule is rule v1.3, an ADR-033 amendment, a new stamp and a recompute of history: the operator's decision after the result.

The guard acts only beyond 5 % of spot. The gross band figures and the gross pin are inside 5 % and cannot change; they are not studied.

## 2. Input check (done before this draft, by reading code)

Stored `gex_strike_snapshots.gamma_call` and `gamma_put` are the vendor's values **before** any guard. `build_gss_rows` stores `gamma_raw` (the first non-zero value per leg); the V1 guard is inside `signed_gamma_exposure` and affects only `gex_cr`. Read at `6a69dbe` (`merdian_compute/gamma.py` lines 35 to 55 and 674 to 752). The same lines are in the writer's first commit (`a776d8a`, 2026-05-26) and moved unchanged on 2026-10-25 (`11f2cbe`). So every variant can be recomputed from stored rows over the whole V2 history.

Limits of that read: it is git, not the box (the engine's 27 Nov finding was "no writer change, in git"). The stored value is the first non-zero gamma per leg, not the largest; duplicate leg rows are not visible in stored rows (as for every `v2-1.2-gss` row). The read is confirmed on data by check C3 below.

## 3. Variants

All are rule v1.2 with only step 3 changed. S is the row's spot, γ the leg's vendor gamma (> 0).

| Variant | Step 3: beyond 5 % of spot, the leg has no gamma when | Note |
|---|---|---|
| **V0** | γ > 5e-5 | the current rule |
| **VN** | never | no guard |
| **VS1** | γ × S > 1.2 | spot-scaled, anchored on NIFTY: 5e-5 × 24,200 (the spot in the code comment of 2026-05-08) = 1.21 |
| **VS2** | γ × S > 4.0 | spot-scaled, anchored on SENSEX: 5e-5 × about 80,000 |
| VA | always | reference only: all far gamma removed. Shows the most the far strikes can matter. No verdict |

The fault the guard was written for (gamma 7e-5 at strike 21,250 with spot 24,200, 12.2 % from spot) has γ × S = 1.69. V0 and VS1 remove it; VS2 and VN keep it. Stated now so that it is not discovered after the result.

## 4. Population

Every run in `gex_run_v2` stamped `v2-1.2-gss` (history from 2026-05-25), with its stored strike rows from `gex_strike_snapshots`. **Verdict population: in-session runs (09:15:00 to 15:29:59 IST), NIFTY and SENSEX separately, all dte together.** Reported, no verdict: pre-open and post-close runs; the split by dte (0, 1 to 2, 3 and more).

## 5. Per run and variant

- `net` = Σ net_cr(K) over the map; `A` = Σ |net_cr(K)| over the map (map membership is before the guard, so it is the same in every variant).
- `top` = max |net_cr(K)| / A. `peak` = the strike with the largest |net_cr(K)| (tie: nearer to spot, then lower strike).
- `z` = |net| / A. **Near-zero net: z < 0.05.**
- Far gross = Σ γ_strike × (OI_c + OI_p) × S² / 1e7 over strikes beyond 5 %; band gross the same inside 5 %.

## 6. Flags, per run, variant against V0 (runs with A > 0 in both)

| Flag | Definition |
|---|---|
| Sign flip | both nets non-zero and of opposite sign. **Robust flip:** a flip with z ≥ 0.05 in both variants. Other flips are near-zero flips and are counted separately |
| Peak change | `peak` differs. Also counted: by 2 or more strike steps, by 5 or more (step: NIFTY 50, SENSEX 100) |
| Top-share move | \|top − top₀\| ≥ 0.05 (5 percentage points) |
| Net move | \|net − net₀\| / A under VN ≥ 0.10 (a common denominator that is never near zero for the reason net is) |

## 7. Decision rule (per symbol, for VN, VS1 and VS2 against V0)

"Material" means it would change what the operator reads on the Board. It is not a claim about price or profit.

- **Material** if at least one criterion is met on the in-session runs, and the same criterion is still met after removing the 3 days with the most flagged runs:
  robust flips ≥ 2 % of runs; peak changes ≥ 5 %; top-share moves ≥ 5 %; net moves ≥ 10 %.
- **Material, concentrated in few days** if a criterion is met on all days but none survives removing those 3 days.
- **Not material** if no criterion is met.
- **Insufficient** if fewer than 1,000 runs or fewer than 20 days.

Four criteria are read with no multiplicity correction; the thresholds are fixed here and a result at the edge of one should be read as such. Reported beside every verdict: all four shares, near-zero flips, the count of runs where the variant differs from V0 at all, far gross kept against unguarded, and far unguarded gross as a share of band gross.

## 8. Integrity checks (a failure of any one means no verdict)

| Check | What | Can it fail |
|---|---|---|
| C1 | V0 net recomputed by the study SQL equals stored `gex_run_v2.net_cr` on every run (tolerance 1e-6 Cr + 1e-9 relative) | yes: shown by a planted change of one stored value in rehearsal |
| C2 | recomputed map size equals stored `n_map` on every run | yes: planted in rehearsal |
| C3 | stored far legs with gamma above 5e-5 exist, both symbols (confirms section 2 on data; step 9 found the guard removing 13.3 % of NIFTY legs and 0.6 % of SENSEX legs) | yes: zero would mean stored gammas are already guarded |
| C4 | on runs where the V0 guard removes nothing, VN net equals V0 net | yes |
| C5 | no run in the window without stored strike rows | yes |

Also reported: far legs by distance (5 to 7.5 %, 7.5 to 10 %, beyond 10 %): with gamma, above 5e-5, with γ × S above 1.2, above 4.0.

## 9. How it runs

- 7 read-only statements, one per calendar month from 2026-05-25, each returning one JSON value of per-day counts. The operator runs each in the SQL editor outside 08:30 to 15:40 IST and pastes the result. Expected time: measured in rehearsal at about 4 s per 840 runs on the sandbox database; a production month is about 3,300 runs. Not measured on production.
- `decide.py` applies sections 7 and 8 to the pasted results. Bootstrap: none (shares of counts; the 3-day removal is the stability test).
- Built and rehearsed before the freeze, on synthetic data only: the SQL agrees with an independent Python implementation on every reported figure (1,050 rows, 0 differences), and C1 and C2 pass against the real `gamma_v2.py` and fail when a stored value is changed. Hashes at this draft: statements `cad546b7e481`, `11d8fd2570c6`, `45fc867459fe`, `3dcb5f947ea3`, `b94f918734da`, `8b36daa2b744`, `9206d69bdfd0`; `decide.py` `a29d9e187877`. Full hashes are in section 12.
- Amendment rule as for step 9 (A2): after a crash before any result exists, only a fix that makes a statement run may be made, and it is recorded.

## 10. What each result would mean (the operator rules; nothing is automatic)

| Result | Reading |
|---|---|
| VN not material, both symbols | the guard does not change the Board's net family. Rule v1.2 can stand as it is and the guard question closes without a v1.3 |
| VN material on NIFTY, not on SENSEX | the fixed limit acts on NIFTY as the 27 Nov read suggested. The choice between V0, VN and a scaled limit is the operator's; this study does not say which is right |
| VS1 or VS2 material where VN is not, or the reverse | reported as found; the choice of anchor matters and is the operator's |
| Any check fails | no verdict; the reader is fixed under section 9's amendment rule |

## 11. Settled at the freeze (operator, 29 Nov 14:49 IST, "freeze" with no changes)

1. Peak = the strike with the largest |net_cr(K)| (section 5).
2. Thresholds as in section 7: robust flips 2 %, peak changes 5 %, top-share moves 5 %, net moves 10 %; near-zero 0.05; 3 days removed.
3. Two spot-scaled variants, VS1 (1.2) and VS2 (4.0).

## 12. Frozen instruments (sha256)

| File | sha256 |
|---|---|
| `01_guard_2026-05-25.sql` | `cad546b7e481ccfd2486913facd9f50704614d4c57473bf7bd9f38dfa9e78d4b` |
| `02_guard_2026-06-01.sql` | `11d8fd2570c6df67e097331b22119b5434676904f1fa0ee647352653abb97f65` |
| `03_guard_2026-07-01.sql` | `45fc867459fe102f5f01cfb88b3854c986ab52e4b169c536d279c8afa3f35691` |
| `04_guard_2026-08-01.sql` | `3dcb5f947ea360e25d8b079f1625a4a1ff3327150189a84dc721410420bdd13f` |
| `05_guard_2026-09-01.sql` | `b94f918734da40119d7bafcaf269b64ddcdd660472cf8ecbf5e6b7b14385504b` |
| `06_guard_2026-10-01.sql` | `8b36daa2b74445d3637607191d282f20d35f12b4e11f5b6d8eea72d61503aaa2` |
| `07_guard_2026-11-01.sql` | `9206d69bdfd01f0d7f05b02e100d64378ac4be781ca3273809797607cf327e46` |
| `decide.py` | `a29d9e1878777f29e47b63dc46adcbfdeb4a035802c82f4f5396257934124b1a` |
