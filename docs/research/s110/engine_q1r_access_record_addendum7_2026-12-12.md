<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum7_2026-12-12.md -->
# Engine lane: accesses to Q1-R sample days, seventh addendum (S110, Sat 12 Dec)

**Written** Sat 2026-12-12 17:17 IST (clock read), **before** any read in section 21 is run. It continues the record of 5 Dec and addenda 1 to 6, which are unchanged.

**Rule applied:** on a reserved index-day a read returns counts, times, statuses and classifications only. It returns no price, gamma, pin, wall strike, quote or anything giving the index level.

## 20. Reads made today, for the record (none touched a reserved index-day)

| Read | Days and symbols | Returned |
|---|---|---|
| M2, six pieces | NIFTY 24 Aug to 26 Nov; SENSEX 24 Aug to 30 Nov | Counts and shares |
| K5 | SENSEX 16 to 30 Nov | Row counts per cycle |
| S0 desk reads (write lag, calendar, catalogue) | SENSEX 11 Dec; NIFTY 10 Dec | Times, dates, catalogue facts |
| M5, M5b, M5c | NIFTY 2, 3, 9, 10 Dec; SENSEX 30 Nov, 4, 7, 11 Dec | Counts by label, state and match |
| M6 single-run parity | SENSEX 11 Dec (latest run) | Equality flags |
| SENSEX second-expiry diagnostic | SENSEX 21 Sep to 30 Nov | Counts by reason |
| Switch pre-check, item 5 | SENSEX 11 Dec; NIFTY 10 Dec | Run counts |

Standing objects created today: the parity job writes equality flags for **SENSEX on 14 Dec** (a free SENSEX day) and **NIFTY on 16 Dec** (a free NIFTY day) and nothing on any other day. The gross-pin rule card is judged by the contract checker on every cycle of every day, as every other card is: it yields a status and a row count, no value.

## 21. Reads planned for the wall-window switch days (execution checks for ADR-034 H1-B)

| # | Read | Day and symbol | Reserved? | What it returns |
|---|---|---|---|---|
| 21.1 | `switch_day_read_NIFTY.sql`: `gex_cycle_history` grouped by `wall_window_kind` and `wall_move_status` | NIFTY Tue 15 Dec | **Yes (expiry day)** | Cycle counts; counts of both walls present, both null, any zero; first and last cycle clock time. **No strike** |
| 21.2 | The same for SENSEX | SENSEX Thu 17 Dec | **Yes (expiry day)** | The same |
| 21.3 | The gross-pin card's status in `cycle_health` | NIFTY and SENSEX Mon 14 Dec (NIFTY a control day) | NIFTY yes | Status and reason text of the card (row counts); no value |
| 21.4 | Parity log read-back | SENSEX 14 Dec; NIFTY 16 Dec | No | Flag counts |
| 21.5 | `tape_live_label` rows carrying `written_at` | SENSEX 14 Dec only (NIFTY 14 Dec is reserved and is not read) | No | Counts and write-lag times |

**The operator's own Board looks at 15:05 and 15:35 on each switch day** are live observation by the operator, as on 8 and 10 Dec. He reports to the engine the label text of the corridor tile (window kind and reason) and whether a wall or a zero is shown. **He does not report a strike, a wall level or a price, and the engine does not ask for one.**

Each run of 21.1 to 21.5 is recorded here, in a section 22, when it happens, with anything that went beyond the plan.
