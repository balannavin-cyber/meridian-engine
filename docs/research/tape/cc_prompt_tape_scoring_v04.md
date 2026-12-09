# CC prompt — Tape scoring change set for pre-registration v0.4 (Local), Thu 2026-11-05

**Operator preface (PowerShell, `C:\GammaEnginePython`, engine `main`):**
```powershell
cd C:\GammaEnginePython; git fetch origin; git log --oneline -1 origin/main
git worktree add ..\wt-tape-v04 -b tape/scoring-v04 origin/main
cd C:\wt-tape-v04; git log --oneline -1; git branch --unset-upstream 2>$null; Test-Path services\tape_scoring\score.py
```
PASS: the same sha printed twice; `True`. **No `.env` copy** — this change set never touches a database. Then `/model` → Opus and paste everything below the rule. Branch `tape/scoring-v04` has no upstream; CC pushes it explicitly to `tape-staging`.

---

You are changing the **scoring layer** (`services/tape_scoring/`) of the MERIDIAN tape pre-registration so that it implements **v0.4** literally. v0.4 is at `docs/tape/tape_preregistration_v0.4.md` on `meridian-tape-staging` `main` commit `f481d9c` (sha256 `b45477d36eba6930ab41171a3405c10cf6ecb0bd1fbb04b52d09a5c2129acd57`); the operator has placed a copy at `docs/tape/tape_preregistration_v0.4.md` in this worktree — verify its sha256 first and print `PREREG v0.4 OK` or stop. Read it, `docs/tape/scoring_plan.md`, `docs/tape/scoring_hashes.md`, `services/tape_scoring/`, `tests/tape_scoring/` and this prompt. Plan on Opus: write `docs/tape/scoring_plan_v04.md` (the diff to the v0.2 plan, by section; the new guards; the fixture changes); **STOP for approval**; then `/model` Sonnet to build. No `/clear` between plan and build.

**Scope line (binding).** Worktree `C:\wt-tape-v04`, branch `tape/scoring-v04`. `origin` = engine (**never push**), `tape-staging` (push **only** `tape/*`, no force). Never commit `.env`, never read it. **You never connect to a database, never read the extract at `C:\tape_data\`, never run `score.py` on anything but the planted fixtures.** Standard library only, Windows-safe, ASCII-only `print()`. Nothing imported by `services/tape_runner/`, nothing shipped by `install.sh`. You change only `services/tape_scoring/`, `tests/tape_scoring/`, `tests/run_offline.sh` (guard count), `docs/tape/scoring_plan_v04.md` and `docs/tape/scoring_hashes.md`. **No §5 parameter changes**: the parameter guard that lists the pre-registered literals must still pass with the same values, plus the two new §1 literals below.

## 1. The four changes (v0.4 §§1, 3, 6 — implement these, not an improvement of them)

1. **R(T) window (defect fix, v0.4 §6).** `spot_range`: `m0 = hm(t_dt)` (was `+ 1`). Bars labelled T … T+29 inclusive; `r_horizon_min` = 30 and `r_min_bars` = 25 unchanged. The **15:29** bar is excluded from every range (never selected even when in horizon). Record the defect in `scoring_hashes.md` exactly as v0.4 §6 states it.
2. **Tape sign S over the trailing window (v0.4 §1).** D30(T) = −Σ_strikes( γ_call × (Buy_call − Sell_call) + γ_put × (Buy_put − Sell_put) ) where Buy/Sell are the sums of the `tape_strike_cycle` 5-minute aggressor columns (`buy_5`, `sell_5`) over the six bins stamped T−25, T−20, …, T for that strike-leg, γ the run's `gamma_call` / `gamma_put` at T. Strikes missing some of the six rows contribute the rows present. Classified share for the S-undefined rule = (Σ buy_5 + Σ sell_5) ÷ (Σ buy_5 + Σ sell_5 + Σ uncl_5) over the same six bins and window legs (`gap` excluded and reported, as before); < 50 % → S undefined, dropped, counted. D30 = 0 → undefined, counted (`d_zero`). New literals `s_window_min = 30`, `s_window_bins = 6` in `PARAMS`, listed by the parameter guard. The cumulative `buy_cum`/`sell_cum` path is removed from S (keep the columns in the extract; they are not read for S).
3. **Reporting additions (no decision input).** Per cycle: `call_wall_in_window`, `put_wall_in_window` (bool), `gexabs_share_in_window` (Σ|gex_cr| over window strikes ÷ Σ|gex_cr| over the run); per symbol-day medians of the three. Per symbol-day: `s_sign_changes_1000_1445` (count of S sign changes over defined-S cycles in the clock). Per symbol H-B: coverage and median lead **by label** (T1, T2, T3) beside the pooled figures. All in the output JSON/CSV under a `descriptive` key; the decision functions do not read them.
4. **T4 OI_MOVE as a separate descriptive (v0.4 §3).** From `tape_strike_cycle` (or `tape_minute`, whichever carries Kite OI per strike-leg — quote the column in the plan; if no tape relation carries OI per strike-leg, say so in the plan and STOP: the operator decides), a T4 event at wall strike K when the strike-leg's Kite OI moves ≥ 5 % (`e2_oi_move_frac`, the same literal as E2) within a cycle. Reported: coverage of E2 events at K by a T4 in (T−60, T] and nearest-preceding lead. **T4 never enters the T1/T2/T3 match set** for the H-B decision.

## 2. Guards (planted truth; every guard must be able to fail)

Extend `tests/tape_scoring/gen_fixture.py` so the planted truth includes: bars where the extreme high/low sit in the bar labelled T and in the bar labelled T+30 (so the window edge is tested from both sides); a 15:29 bar carrying an extreme; per-cycle planted trailing-30 signs that **differ** from the planted cumulative signs on a chosen set of cycles; strikes with only 4 of the 6 bins present; a cycle at classified share 49 % / 51 % computed on the six-bin window; planted T4 events 1 min before an E2 alongside a planted T1 10 min before it; a day with walls outside the window.

| Guard | PASS | Mutant (×5 with control) |
|---|---|---|
| `ha-r-window` | R equals planted range over bars T…T+29 to 6 dp; the T+30 extreme is excluded; the T extreme is included; the 15:29 extreme is excluded | M-SC-R-ONE-BAR-LATE (`m0 = hm+1`), M-SC-R-INCLUDES-1529 |
| `ha-s-window` | S equals the planted trailing-30 sign on every cycle, and differs from the cumulative sign on the chosen cycles; 4-of-6-bin strikes contribute present bins; undefined at 49 %, defined at 51 % on the window volume; `d_zero` counted | M-SC-S-CUMULATIVE, M-SC-S-FIVE-BINS, M-SC-S-SHARE-CUMULATIVE |
| `hb-per-label` | per-label coverage/lead sum to the pooled counts; labels match planted | M-SC-LABELS-POOLED-ONLY |
| `hb-t4-separate` | with the T4 planted 1 min before E2 and T1 10 min before, the H-B lead is 10 (T1), the T4 lead is 1 and is reported under `descriptive` only | M-SC-T4-IN-MATCH-SET |
| `sc-descriptive-isolated` | deleting the `descriptive` block from the output leaves every verdict byte-identical | M-SC-VERDICT-READS-DESCRIPTIVE |
| `sc-params-v04` | the parameter guard lists the §5 literals with v0.2 values unchanged plus `s_window_min=30`, `s_window_bins=6`, `r_horizon_min=30`, `r_min_bars=25` | M-SC-DELTA-009 |

All existing guards (`sc-sign-only` … `sc-isolated`) must still pass; `ha-clock`, `ha-delta`, `ha-s-definition` are re-run against the new S. Add to `tests/run_offline.sh` (count stated before/after). Mutants ×5. **You run the scorer only with `--fixture`.**

## 3. Ledger

Append to `docs/tape/scoring_hashes.md`: date, head sha, pre-reg v0.4 sha256 `b45477d36eba6930ab41171a3405c10cf6ecb0bd1fbb04b52d09a5c2129acd57`, the new sha256 of `scoring_extract.sql` (unchanged unless the T4 column needs a new pure SELECT — then say so), `score.py`, `wilcoxon.py` (unchanged), the defect paragraph from v0.4 §6, and the sentence "no tape-vs-outcome query has run on a confirmatory day before this hash". The non-fixture hash check (`sc-hash-check`) must verify against the **new** entry and refuse on the old one. The operator copies the ledger beside v0.4 on `meridian-tape-staging` `main`.

## 4. Evidence, then stop

Plan; files and commits; branch pushed to `tape-staging` only (`tape/scoring-v04`), head sha; guard table with 5/5 lines; the `run_offline.sh` count before/after; the three sha256s and the ledger entry verbatim; the fixture run output proving the CLI; anything not verified; slips. Commit message: `tape: scoring v0.4 - trailing-30 S, R window fix (one bar late), per-label and T4 descriptives, ledger re-hash`.

## Rules (binding)
No database, no extract, no `.env`, no network, no scorer run on real data, no re-merge, no §5 change, never push to `origin`, push only `tape/*` to `tape-staging`, no force push. Rule 0: every guard fails for the reason it names; expected values computed in the fixture, never recalled; every figure carries its unit.
