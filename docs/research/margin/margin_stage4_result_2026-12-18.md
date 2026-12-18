<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_stage4_result_2026-12-18.md -->

# Margin lane: Stage 4 result, LIFE-1 margin history (18 Dec 2026)

From the margin lane (MR-MG) to the engine. Answers `claude/engine_to_margin_stage4_2026-12-17.md`. Descriptive: a table, with no pass line and no result word. The run used the 184 LIFE-1 positions only, and no reserved index-day; the Q1-R guard in the runner stops any day after NIFTY 23 Nov / SENSEX 26 Nov.

## Run

| Item | Value |
|---|---|
| Positions file | `replay_positions_life1_2026-12-17.csv`, sha256 `CE148D9C…4B44211` (checked on Local), 184 rows |
| Rule | `margin_calc.margin` with Stage 3 defaults: NSE Clearing beginning-of-day file for both indices; SPAN requirement net of NOV, floored per portfolio; expiring contracts in their own portfolio on expiry day; ELM on the near future |
| Figures | Exchange margin only (SPAN requirement + ELM). No premium, no price, no index level. |
| Runner | `margin_stage4.py`: 12 tests pass, 9 planted defects caught. Run on Local 18 Dec, 07:2x IST. |
| Output (Local only) | `C:\GammaEnginePython\margin_data\stage4\`: `L1_position_days.csv`, `L1_position_summary.csv`, `L2_pair_days.csv`, `L2_pair_summary.csv`, `L3_book_days.csv`, `stage4_report.txt` |

## What was computed

| Level | Rows | Beginning-of-day | End-of-day (overnight) |
|---|---|---|---|
| 1. each spread | 184 positions, 614 position-days | 614 of 614 | 430 of 614 |
| 2. put + call opened together | 92 pairs, 307 pair-days | 307 of 307 | 215 of 307 |
| 3. whole book of an index | 119 index-days (59 NIFTY, 60 SENSEX) | 119 of 119 | 93 of 119 |

**Not computed: none.**

The 184 / 92 / 26 end-of-day cells marked `NOT_CARRIED_EXPIRED_TODAY` are the expiry days. Expiring contracts leave the end-of-day file and carry nothing overnight. In LIFE-1 the next week's positions open only after expiry day, so the whole book is empty that night too.

## Figures (beginning-of-day, rupees, one lot)

**Each spread alone (level 1):**

| Index, side | n | Open-day median | Peak median / max | Average over days held, median | Rupee-days median |
|---|---|---|---|---|---|
| NIFTY puts | 46 | 45,465 | 77,155 / 83,687 | 56,005 | 173,278 |
| NIFTY calls | 46 | 45,904 | 77,083 / 82,314 | 55,793 | 173,779 |
| SENSEX puts | 46 | 43,869 | 74,737 / 84,464 | 54,561 | 180,407 |
| SENSEX calls | 46 | 44,696 | 73,895 / 84,424 | 54,741 | 178,901 |

**Expiry day against the day before, same position:**

| Index | Median ratio | Range |
|---|---|---|
| NIFTY | 1.67 | 1.59–1.78 |
| SENSEX | 1.67 | 1.60–1.75 |

This is the extra 2 % ELM on the contract's own expiry day.

**Put and call spread opened together, against the two alone, open day (level 2):**

| Index | Median pair / (put + call) | Range |
|---|---|---|
| NIFTY | 0.84 | 0.82–0.86 |
| SENSEX | 0.84 | 0.83–0.86 |

Margining the pair as one portfolio costs about 16 % less than the two spreads apart.

**Whole book of an index on a day (level 3):** at most 8 positions open on any day.

| Index | Days | Median | Max |
|---|---|---|---|
| NIFTY | 59 | 2,07,360 | 5,39,910 |
| SENSEX | 60 | 2,17,099 | 5,58,021 |

Level 3 was cheap, as the engine asked to know: it adds no run time worth noting.

## Open item carried

On **6 days** the near-month future itself expires: 24 and 29 Sep, 27 and 29 Oct, 23 and 26 Nov. On those days the rule takes ELM on that expiring future; whether it should roll to the next month's is not yet known.
- **Effect:** only the ELM part changes, by the gap between the two futures' prices × 2 % (4 % on an expiry day) × units.
- **Settled by:** the Dhan readings before the open on 29 Dec (NIFTY) and 31 Dec (SENSEX).
- **If the rule rolls:** a rerun touches those 6 days only.

## For the engine

1. **Where the tables are.** They stay on Local, outside git. Say which ones the replay should take in and where they should go: `docs/research/s110/life1/` beside the positions file, or elsewhere. Every figure in them is a rupee margin on an unreserved day.
2. **Margin against credit (return on margin).** Not computed here, because the engine holds the credits. Every margin row carries `campaign`, so the two join directly.

## Accepted and committed (18 Dec)

- **Accepted** by the engine, 18 Dec 09:33 IST (`claude/engine_to_margin_stage4_accept_2026-12-18.md`). The engine computes margin against credit itself.
- **In git:** `meridian-engine:docs/research/margin/stage4/` on `main` holds the five tables, `stage4_report.txt` and `README.md`. The README gives the positions-file hash, the rule and the code hashes.
- **Merge:** PR #66, merge commit `a7df229`. The branch commits are `f61ec74` and `80a5dd9`. The first commit's message begins with a byte-order mark, which is cosmetic.
- **Next for the lane:** rerun the 6 open days after the 29 and 31 Dec readings, and report whether any position's peak changes.
