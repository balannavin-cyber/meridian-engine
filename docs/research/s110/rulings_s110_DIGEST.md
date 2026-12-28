<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/rulings_s110_DIGEST.md -->

# Rulings of S110: digest, and the rulings of 17 to 28 Dec 2026

Engine lane (hub). Written Mon 28 Dec 2026, 10:27 IST (clock read), at the S110 documentation close (cut-off `main` `3eaa9cb`, PR #175). PK Protocol v1.2, H2: one digest per growing record.

**Part 1 is an index; the files are the record. Part 2 is the record for the rulings that had no file.** Rulings given in chat between 17 and 28 Dec were entered until now only in register addenda, the hand-over files, or nowhere. Part 2 writes them down once. Where the operator's words are quoted they are as the engine holds them; where a row rests on the engine's running summary and not on a re-read of the chat, it says "from summary".

## Part 1. Rulings files, 10 to 16 Dec (15 files)

| File | Heading |
|---|---|
| `rulings_s110_2026-12-10.md` | S110 rulings, Thu 2026-12-10 (operator's words, with the clock) |
| `rulings_s110_2026-12-11.md` | S110 rulings, Fri 2026-12-11 (operator's words, with the clock) |
| `rulings_s110_2026-12-11_part2.md` | S110 rulings, Fri 2026-12-11, part 2 (from 12:37 IST) |
| `rulings_s110_2026-12-12.md` | S110 rulings and applied changes, Sat 2026-12-12 |
| `rulings_s110_2026-12-12_part2.md` | S110 rulings and applied changes, Sat 2026-12-12, part 2 (from 08:25 IST) |
| `rulings_s110_2026-12-12_part3.md` | S110 rulings and applied changes, Sat 2026-12-12, part 3 (from 11:45 IST) |
| `rulings_s110_2026-12-12_part4.md` | S110 rulings, 12 Dec 2026, part 4 (build 1) |
| `rulings_s110_2026-12-12_part5.md` | S110 rulings, 12 Dec 2026, part 5 (build 1, after the stage 3 replay) |
| `rulings_s110_2026-12-13.md` | S110 rulings, Sun 13 Dec 2026 (MERIDIAN TRADE: research direction and experiment X1) |
| `rulings_s110_2026-12-13_part2.md` | S110 rulings, Sun 13 Dec 2026, part 2 (MERIDIAN TRADE research direction; margin) |
| `rulings_s110_2026-12-15.md` | Rulings — S110, 15 Dec 2026 |
| `rulings_s110_2026-12-15_part2.md` | Rulings, S110, 15 Dec 2026, part 2 |
| `rulings_s110_2026-12-15_part3.md` | Rulings, S110, 15 Dec 2026, part 3 |
| `rulings_s110_2026-12-16.md` | Rulings, S110, 16 Dec 2026 |
| `rulings_s110_2026-12-16_part2.md` | Rulings and direction, S110, 16 Dec 2026, part 2: how the research is to be done |
| `engine_view_rulings_foi_ofl_2026-12-20.md` | The engine's rulings to the futures and order-flow lanes on the operator view, 20 Dec |

Rulings of 7 to 9 Dec are in `engine_h1b_acceptance_package_2026-12-09.md`, `engine_morning_automation_plan_A_2026-12-09.md` and ADR-034 (accepted Thu 10 Dec 08:27 IST: "accept"; "Go NIFTY 15, SENSEX 17").

## Part 2. Rulings of 17 to 28 Dec

Cited as "S110 rulings digest, part 2, row n". No new ID prefix is made (CLAUDE.md rule 10).

| # | Date, IST | By | Ruling | Source |
|---|---|---|---|---|
| 1 | 17 Dec | operator | Margin: the NSE file is used for both indices; BSE scripts superseded | `MR_MG1_close_inputs.md` §5 (TD-MG1-NEW-6) |
| 2 | 18 Dec | operator | A fix lane is to be opened for known defects, the engine as project manager. Opened 19 Dec 13:20 | STREAMS v0.8; `docs/research/fix/` |
| 3 | 19 Dec | operator | No sealed or automated research read of a Q1-R reserved day | hand-over §5 |
| 4 | 20 Dec | operator | "Dont use reserve days" | hand-over §5 |
| 5 | 20 Dec 08:32 | operator | "Do this": the `/tape` operator view the same day; operator-first release | hand-over §6; `engine_view_rulings_foi_ofl_2026-12-20.md` |
| 6 | 20 Dec 17:42 | operator | Candles built to 15:15 for PM-1: "yes. Remember we need to backfill this" | hand-over §6; register addendum 71 |
| 7 | 21 Dec 09:01 | operator | "You say risk is low then waive iit": one research job (OPEN-1X) in market hours. The rule stands | register addendum 92 |
| 8 | 21 Dec 11:15 to 11:25 | operator | No probe of the untouched months; no tape; four families approved for the Open Read ("Yes.") | register addendum 98 |
| 9 | 23 Dec about 09:15 | operator | TD-FIX1-NEW-1 (25 Dec calendar row) applied in market hours, this one change only | hand-over addendum 3 §1 (relayed by the fix lane) |
| 10 | 23 Dec 11:27 | operator | "all as recco'd": NIFTY 21 and 22 Dec passed to the expiry lane; the futures snapshot job's start unchanged before the Q1-R look; the fix lane may copy its register and brief into `claude/fix/` | hand-over addendum 3 §4a |
| 11 | 23 Dec 09:47, 10:23 | operator | MP-1 frozen, then run in market hours as an exception | register addenda 113, 114 |
| 12 | 24 Dec | operator | A data lane (MR-DATA) is opened to rebuild and firm up history from 1 Apr 2025; the engine rules on its gates | `MR_DATA1_brief_and_session_prompt_2026-12-24.md` (from summary) |
| 13 | 24 Dec 18:10 | operator | "go" for DIM-1 | DIM-1 definition, head |
| 14 | 26 Dec 06:42 | operator | Standing deletion approval: a lane may delete its own file from PK when it is verified at its mirror path on `origin` main after a fetch, the "still needed" test is applied, and the move is entered in its pointer. Anything not in git, another lane's file, or Tier A/B needs his word | PK Protocol v1.2, last section (from summary) |
| 15 | 26 Dec | operator | PK Protocol v1.2: "adopt". In force 09:12 IST. Lane budgets: "no. not yet, we dont know the adverse effects of this" | `docs/operational/MERDIAN_PK_Protocol_v1.md`; PR #139 |
| 16 | 26 Dec | operator | Four held notes go to git with the reference product's name replaced; three `claude/parity_eval/` files deleted ("approved"); the Muhurat checklist by the new discipline | PR #131 `11fd9ac` |
| 17 | 26 Dec 19:49 | operator | "The purpose of this lane is to fix across lanes.": the fix lane writes patch and tests in any lane's code; the owner reviews | fix lane note of 26 Dec ~19:55 |
| 18 | 26 Dec | engine | Data lane: gate definitions G1a, G2, G2c, G3, G5 accepted before each run; every verdict accepted as recorded, no line moved. Accepted methods: OI change since the previous close from 10:00, walls, corridor, max pain, gross, pin, top share, ATM IV, skew, front less next, expected move. SENSEX next expiry: no OI series from bars in any period | `docs/research/data/DATA_plan_v0.1_2026-12-24.md` §§ to 17; verdict notes |
| 19 | 26 Dec | engine | Data lane question D: a copied bar is not a trade; `trade_ts` holds the bar's own time; condition A (72 of 72 cells equal after reload) met; condition B accepted | `DATA_register.md` TD-DATA1-NEW-8 |
| 20 | 26 Dec | engine | Fix lane, 23 Dec rebuild: NIFTY done from 09:20; SENSEX proven on the point-in-time tool. The exemption for `session_gate_ticks` is replaced by point-in-time counting. The reconciler runs after NIFTY and again after SENSEX | PRs #136, #144; fix register |
| 21 | 27 Dec | engine | FX-12: tape grace 180 s on a 09:20 to 15:30 grid; futures grace 120 s (not the lane's 90); the lane's "MISSING at two absent minutes" refused, bands instead | PRs #160, #161, #162 |
| 22 | 27 Dec | operator, engine | The Fyers pull scripts go into the public repo under `tools/fyers_pull/` after a key check that prints line numbers only. The old chain puller is retired; dropping `fyers_chain_bars_3m` is the operator's call (not made) | PRs #156 to #159; branch `fix/fx-puller-intake` |
| 23 | 27 Dec | engine | Data lane: N1 and G4 PASS; N2 on our own quotes fails before 10:00 and on expiry days, so those rows carry `FWD_NOT_PROVEN`; G1c (one-sided, four new weeks) accepted as the gate; a load-role password is set by the operator only, the role switched off after each load | `DATA1_net_verdict_2026-12-27.md` |
| 24 | 28 Dec 06:52 | operator, engine | FX-12 rules applied (after a rollback block was run in error and the rules applied again). Rule to the fix lane: nothing that can be run is put before the operator unless it is meant to be run | access addenda 37, 38 |
| 25 | 28 Dec | engine, order-flow | FX-01 (recorder calendar gate) accepted; install after 16:10, before Tue 26 Jan 2027. Tape-staging PR #2 closed unmerged on the order-flow lane's word | tape repo PR #1 `98e2f47` |
| 26 | 28 Dec | engine | Data lane: G1c and SP1 accepted; step 5 (NIFTY June 2025, table `data1_series_5m`) accepted with four additions; the builder accepted at its hashes; W1 definitions accepted; a line on the contamination register is owed in each build report. A first build in market hours: the engine recommended no; the box rule makes it the operator's decision | `DATA_plan` §17; PR #174 |
| 27 | 28 Dec | engine | Futures lane: PR #170 merged; `futoi-unchanged` retired by removing it from the guard list (one edit to the frozen file allowed; a second for the docstring's "17") | PRs #170, #172 |
| 28 | 28 Dec 08:24 | operator | "Freeze. Run it now, with some checks and safegaurds": DIM-1 frozen and run in the allowed window | register addendum 125 |
| 29 | 28 Dec 09:37 | operator | "go": DIM-1R to be written for freeze | register addendum 126 |
| 30 | 28 Dec 10:24 | operator | "read doc protocol and EOS close. Create, update docs as per protocol": the documentation close is to be prepared. **He has not said the session closes** | this close |

## Part 3. Rulings still owed by the operator

SENSEX 16 and 17 Dec in the Q1-R sample; the cut-back of the margin Stage 3 record; whether `fyers_chain_bars_3m` is dropped; FX-13 (replace-mode backfill design); the 17 untracked files in the Local tree (keep or delete); the S108-J re-ruling on market-hours runs (measured hours: 21 Dec, 23 Dec, 28 Dec); whether the three proposed lines enter `CLAUDE.md` (close inputs §8).
