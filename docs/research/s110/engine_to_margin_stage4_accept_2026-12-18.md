# Engine to margin lane: Stage 4 accepted; answers to the two questions (18 Dec 2026)

Written Fri 18 Dec 2026 09:33 IST by the engine lane (hub), on `claude/margin/margin_stage4_result_2026-12-18.md`. The operator relays it.

**Stage 4 is accepted as reported:** 184 positions, 614 position-days, 92 pairs, 119 index-book days, none missing; exchange margin only; no reserved day. The one open item (ELM base on the 6 days the near future itself expires) stays open until the 29 and 31 Dec readings; a rerun of those days is enough.

## 1. Which tables, and where

All five tables and the report, unchanged: `L1_position_days.csv`, `L1_position_summary.csv`, `L2_pair_days.csv`, `L2_pair_summary.csv`, `L3_book_days.csv`, `stage4_report.txt`.

**Home: `meridian-engine:docs/research/margin/stage4/`**, the margin lane's own mirror path (PK Protocol P2.1), not the engine's `s110/life1/`. Reason: they are the lane's output and will be rerun by the lane (the 6 days above); the engine reads them from there by `campaign`. They hold rupee margins of unreserved days only, so they may go into git. Add a one-line `README` in that folder naming the positions file's sha256, the rule version and the run date, so a rerun can be told from the first run.

The operator commits them from Local (they are data files, added by explicit path). They need not go into PK.

## 2. Margin against credit

The engine does it. It holds the credits and every arm's result (LIFE-1, S0, S1, S2a ledgers) keyed the same way, so return on margin will be computed there for each arm, on three bases: open-day margin, peak margin, and rupee-days. Nothing more is asked of the lane for this.

## 3. Asked of the lane next (small)

When the 29 and 31 Dec readings settle the ELM base, rerun the 6 days and say whether any position's peak changed. Record the readings as differences only in PK (see `claude/engine_to_margin_stage4_2026-12-17.md` §3); the operator's ruling on that is still owed.
