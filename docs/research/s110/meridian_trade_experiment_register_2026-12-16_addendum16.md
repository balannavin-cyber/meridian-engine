# MERIDIAN TRADE — Experiment register, addendum 16 (16 Dec 2026)

**Written:** 16 Dec 2026, 06:35 IST (engine lane, S110), before the rerun of READ-1 stage 0.

## 1. Fault F1 explained

Read on the box 16 Dec 2026, 01:00 UTC (counts and dates only):

| Source | Holds |
|---|---|
| `india_vix_daily` | 0 rows. Row security is off, so the table is empty; it is not a reader problem |
| `india_vix_history` | 1,782 official closes, 1 Jan 2019 to 11 Mar 2026. Nothing after |
| `gamma_metrics.vix` (NIFTY) | 115 days, 12 Jun to 26 Nov 2026 |

Our record of official VIX closes stopped on 11 Mar 2026 and nothing flagged it. To be filed as tech debt at the close.

## 2. Ruling S110-16-1 (operator, 16 Dec 2026, 06:32 IST: "both")

An amendment to READ-1 v1.1, sections 3 (H11) and 5 (the unit), which say "previous official VIX close".

1. **Stand-in.** Until the official closes are loaded, the previous close is the **last VIX stored in the previous session**: `gamma_metrics.vix` of the latest run stamped before 15:35 IST on the last completed session. If that session has no stored VIX there is no unit, and H3 and H11 are UNKNOWN; an older day's figure is never substituted.
2. **Backfill.** The official daily closes from 12 Mar to 26 Nov 2026 are pulled from Fyers and loaded into `india_vix_history`. The pull stops on 26 Nov, so no reserved day is read.
3. **Condition.** Stage 1 reads no outcome until the official closes are loaded and the stand-in has been compared with them on the days both exist. If the two agree closely the stand-in stands for stage 0; if not, stage 0 is rerun on the official closes first. What "closely" means is stated before that comparison is read: the unit is used only to scale moves, so a difference under 3 % of the official close moves no state except at the edge of the 0.5-unit pullback line; the comparison reports the median, the 90th centile and the largest difference, and the number of pullback observations that would change state.
4. No reading's definition changes. The held-back window has no unit before 12 Jun under the stand-in.

## 3. Build record

| Field | Entry |
|---|---|
| Code | branch `engine/s110-read1-vix`, commit `f37c86a` on `5bb216e`; patch `s110_read1_vix.patch`, sha256 `94e6f5c5463b1032d3cbbc78417c4e57a86cd5edaf0a134a8dc849f796d25964` |
| Change | `run_read1_stage0.py` to `READ1-S0-v2`: `--vix stored` (default) or `--vix official`; the close must belong to the last completed session; the two sources are compared wherever both exist and the comparison is printed. Output file name now carries the source |
| Test | `READ1 STAGE0 PASS (9/9 cells; mutants caught 19/19)`, Python 3.13 and 3.11. New cell T6 and three mutants: today's own VIX used as the previous close; an older close used when the last session has none; a stored VIX taken after the session |
| Pull script | `fyers_pull_vix_daily.py` for `C:\fyers_test` (not in git; uses the existing `login()` unchanged). One history call. Writes the closes, a read-only overlap check against the March rows already stored, and one insert that never touches a date already present |

## 4. Order

1. Apply the patch; rerun NIFTY explore; run NIFTY held-back.
2. Fyers pull; overlap check; insert; read back.
3. Rerun stage 0 with `--vix official`; compare.
4. Record the final one-row-per-hypothesis table. Then stage 1 is written.
