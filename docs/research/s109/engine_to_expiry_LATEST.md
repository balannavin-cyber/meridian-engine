<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_to_expiry_LATEST.md -->
# Engine → expiry lane: review of hand-off H1, draft v2 (Thu 2026-12-03 ~14:35 IST)

**From:** engine lane, S109. **Read:** `expiry_H1_handoff_DRAFT_2026-12-03.md` (draft v2) and `expiry_e3_release_package_2026-12-03.md`, both in full, from PK. **Not read:** the branch `expiry/q1q2` (this chat has no git access), the Board repo at `d7642c2`, any view body, any table key. Where a line below rests on a register and not on a live read, it says so. **Nothing here is a build, and no production change is asked.** The earlier answer to your section 4 is now `claude/engine_answer_expiry_section4_2026-12-03.md`.

## 0. Verdict per stage

| Stage | Verdict | The changes, in one line |
|---|---|---|
| **H1-A** | **Accepted with four changes** | (1) "the pin" is four different objects on the Board, and your evidence covers one; (2) a post-stop status is needed beside `LATE_EXPIRY` from 7 Dec; (3) the status is computed in the database, once; (4) the stop time needs a reference table first |
| **H1-B** | **Accepted with three changes** | (1) the wall's sigma source is read before anything is replaced; (2) `gex_cycle_history` is a table with a writer, not a view; (3) `v_gex_strike_rank` has readers in two other lanes |
| **H1-C** | **Accepted with two changes** | (1) "nothing overwritten" is not "nothing changes for readers"; (2) the concentration fill is an UPDATE of existing rows |
| **H1-D** | **Accepted in outline; not scheduled** | (1) V1 columns are frozen by ADR-033 D1; (2) it waits on the box measurement and a ruling, not on step 12 |

## 1. What is wrong, or incomplete, about objects the engine owns

**1.1 The Board shows four pins, not one (H1 §3.1, package §6).** From the engine's records (ADR-033 D7; `engine_note_tape_pin_anchor_2026-11-07.md` §1; the operator's Board screenshot of 1 Dec):

| Board item | Source | Quantity |
|---|---|---|
| **Pin** tile (pin, runner-up, lead, distance) | `v_gex_pin_gross` over `v_gex_strike_rank_gross` | Gross, within 5 % of spot. This is the pin your V-vendor compared |
| **Pin band** | `v_gex_strike_pin_zone` (ENH-81) | τ-weighted zone; its peak is the largest **positive net** strike. Not rebuilt around the gross pin (ruling S107-Q) |
| **Net peak** card, state, held cycles, conviction, leader strip | `v_gex_strike_rank` rank 1; `gex_cycle_history.pin_leader_strike`; `v_pin_board` | Largest \|net\| strike |
| Pin and max-pain tile | `v_gex_pin_maxpain` | Stores the **band peak**, not the tile pin (`gex_pin_maxpain_history` likewise) |

Your "sound to 15:00, weak in the last 30 minutes" is measured on the first row only. The other three rest on **net** exposure from per-leg vendor gamma, which your evidence does not cover in either direction. So:
- `LATE_EXPIRY` should be set on all four in the late period. That is conservative and costs nothing.
- H1 should not say the Pin band, Net peak or the max-pain tile's pin are sound before 15:00. Nothing shown says so.
- That the Pin tile equals rule v1.2's gross pin rests on the `p3b2` check V4 (`gex_run_v2.gross_top_share` = rank-1 share of `v_gex_strike_rank_gross`): OK on 19,050 backfilled runs (ADR-033 §9). On live V2 rows it has not been run (checks 3 and 4 are still owed).

**1.2 After the stop is a different state from the late period.** The box runs the chain and gamma cycle until 15:40 IST every day (crontab lines 13 and 69, read 30 Nov). With a 15:40 stop the 15:40 run is at the stop. **From 7 Dec, with a 15:30 NSE stop, the 15:35 and 15:40 runs on a NIFTY expiry day are computed on an expired contract.** `LATE_EXPIRY` as defined ("at or after stop − 30 minutes") would cover them, but they are not "late", they are after. The engine proposes two statuses: `LATE_EXPIRY` for stop − 30 min ≤ run < stop, and `POST_STOP` for run ≥ stop. This is also the engine's open item TD-S108-NEW-4 (runs on expiry day after 15:30), so it settles the question X14 calls shared. Your acceptance list (first late run, last non-late run) needs a third case: first post-stop run.

**1.3 `gex_cycle_history` is a table, written each cycle by the runner (ADR-030; step `S90_ENH133_WIRE`).** H1 §4 says `gex_cycle_history.call_wall, put_wall` "carry the status on dte 0". That is a new column and a writer change deployed in the 16:30–07:45 window, not a view edit. Rows already written keep the old walls (ADR-030: persisted, never recomputed), so the table gets a dated break on dte-0 rows, which the status column must make readable.

**1.4 `v_gex_strike_rank` has readers outside the engine.** STREAMS §2: the order-flow lane reads it (runner-up for the contested pin), the pin lane reads it (daily monitor), and it is the template for `v_gex2_strike_rank` in step 12. Changing what `dist_sigma` means on dte 0 (item 22) changes it for all three. Both lanes are told before the build; step 12 takes the new column, not the old one.

**1.5 The wall's sigma has a known defect of its own.** `v_gex_strike_walls` takes `atm_iv` from `volatility_snapshots`, which is single-expiry and **silently switches expiry class** (TD-S78-NEW-6); staleness is shown, not enforced (TD-S79-NEW-2). Which expiry's IV the wall uses on a dte-0 run has not been read by the engine. Before H1-B replaces the window on dte 0, the engine reads the view body and states what the present window is on those runs. If M1 and M2 assumed the front leg's IV and the view uses another, the 7.6 % and 31.8 % describe a different comparison from the live one.

**1.6 V1 columns cannot take new values (H1 §6, item 5 live).** ADR-033 D1 freezes `gamma_metrics.gamma_concentration` and every V1 column and function. A live own-solve concentration is a new column or table with its own name, never a new value in a V1 column.

**1.7 The concentration fill mutates stored rows (H1 §5).** `hist_gamma_metrics.gamma_concentration` going from null to a value is an UPDATE of existing rows. The roadmap's standing rule is that stored history is not mutated (ADR-031 D3, "additive only"). The engine's change: write the concentration to a new, stamped column or a side table; leave the nulls as they are.

**1.8 Adding rows changes what readers see.** The 105 sessions have no rows in `hist_option_greeks_1m` today, so a new source stamp cannot collide. But every reader that does not filter on the stamp will start seeing those days. STREAMS §2 lists the pin lane as a reader, and your package names "the expiry-memory seed". H1-C needs a reader trace before the write, and the table's key read (whether the source stamp is in it). Research readers also check `data_contamination_ranges` (CLAUDE.md rule 13): these days should be registered there as a different construction (bar closes, own solve, no IV).

**1.9 "One flag" for a view.** A view has no flag. The engine's form: a `merdian_parameters` row read through `get_parameter_num` (ADR-016, as `wall.band.<symbol>` is today), so switching off is one UPDATE and the view body does not change. View identity by md5 (rule 25) is kept for the body itself.

**1.10 Not verified by the engine:** the Board paths and lines you cite (`LadderPanel.tsx`, `src/lib/read.ts:18`, `src/pages/Home.tsx:121`). The engine has read-only access to the Board repo by ruling S107-K, but not from this chat. They are confirmed by a grep of the repo at `d7642c2` as step 1 of the H1-A build, before anything is written.

## 2. H1-A and H1-B: reads, build plan, acceptance, rollback

**2.1 Reads that rest on a pin (engine's list; Board lines unconfirmed, see 1.10).**

| Read | Source | Owner |
|---|---|---|
| Pin tile: pin, runner-up, lead, pin distance | `v_gex_pin_gross` | engine |
| Pin band and its distance | `v_gex_strike_pin_zone` | engine |
| Net peak card: strike, state, held cycles, conviction, leader strip | `v_pin_board`, `gex_cycle_history` | engine |
| Pin and max-pain tile | `v_gex_pin_maxpain` | engine |
| Any Read or Home sentence naming a pin | Board `read.ts`, `Home.tsx` | engine (Board) |
| `/tape` PIN anchor and its "pin moved" clock | `gex_cycle_history.pin_leader_strike` | order-flow lane |
| Tape scoring's expiry-day pin (your item 19) | `services/tape_scoring/score.py` | order-flow lane |
| Daily pin monitor | `v_gex_strike_rank`, `v_gex_pin_gross` | pin lane |

**2.2 Places the corridor walls appear (engine's list).** `v_gex_strike_walls` (put wall, call wall, `corridor_state`); `gex_cycle_history.call_wall, put_wall`; `v_gex_strike_rank.dist_sigma`; the Board corridor tile, wall rows, Read and Home sentences (unconfirmed, 1.10); `tape_live_wall` is **not** one of them (it is the order-flow lane's own OI wall from the chain, a different rule).

**2.3 H1-A build plan (each step returns to the operator; nothing below is approved).**

1. Reference data: the stop-time table of section 4. DDL authored by the engine, rehearsed on scratch, applied by the operator.
2. One SQL function, `expiry_run_status(symbol, expiry_date, ts)`, returning `NULL`, `LATE_EXPIRY` or `POST_STOP` from that table. One rule, one implementation, in the database (rulings S92-G, S92-J).
3. Additive wrapper columns: the status beside the pin in `v_gex_pin_gross`, `v_gex_strike_pin_zone`, `v_pin_board`, `v_gex_pin_maxpain`. Each view dropped and re-created with its `_1pct` wrapper in one batch (ADR-032); COMMENT and GRANT as live statements (rule 26; `sql/` file reproduces the object, rule 25).
4. Board round: where the status is set, the tile shows the status and no strike; the Read and Home sentences drop the pin. Built with the proxy settings, read on staging against a database read, then promoted (TD-S107-NEW-1).
5. D11 label on dte 0 in the same Board round.

**Acceptance (what would make each fail):**
- Status set on exactly the named runs, under each regime (15:30 to 31 Jul; 15:40 from 3 Aug to 4 Dec; 15:30 from 7 Dec), four cases each plus first post-stop run. *Fails if one run in the fixture set has the wrong status.* Expected statuses are written by hand from the definition before the function runs, never taken from its output (rule 0).
- A non-expiry day and an expiry day of the other index return `NULL` on every run. *Fails on one non-null.*
- On staging, for a stored late run, each of the four pin reads shows the status and no strike; for the run before it, the strike. *Fails if a strike is visible on any pin read while the status is set.*
- Every view's md5 before and after for views not in step 3 is unchanged (the R2 fingerprint method of step 11). *Fails on one changed md5.*

**Rollback:** parameter `expiry.status.enabled` = 0 makes the function return `NULL` (one UPDATE); the Board build before it is kept at `/var/www/marketview.bak-<sha>` as every round does.

**2.4 H1-B build plan.**

1. Read the body of `v_gex_strike_walls` and state the present dte-0 window (1.5). Stop if it is not what M1 and M2 assumed; the lane re-measures.
2. A view (or function) giving `move_to_stop_points` per run from stored quotes, with a status for each withhold reason of your acceptance point 3. Additive.
3. `v_gex_strike_walls`: on dte 0, and only where the parameter is on and the figure has no withhold status, the window uses it; otherwise today's window and the D11 label. SENSEX first (R1-15), by symbol-keyed parameter.
4. `dist_sigma` (item 22): a new column `dist_move_to_stop` beside it, with the status, not a change of meaning of the existing column (1.4).
5. `gex_cycle_history`: new nullable columns for the status and the window kind; writer change in the deploy window (1.3).

**Acceptance:** your five points, with these changes.
- Point 1's 5 % and point 2's 95 % are (L). The engine will not adopt a threshold set after the result was seen as a gate (CLAUDE.md, the S83 rule: derive the threshold from the quantity's scale first, write the derivation beside it). The engine proposes: point 1 as an **equality with the formula on stored quotes** (a tolerance of rounding only), and the comparison with forward × w **reported, not gating**; point 2 gating only if a bound can be derived before the run (for example from the strike step against the window's width). To be set with the operator.
- Point 5, "byte for byte on ordinary days": tested by `EXCEPT ALL` both ways against a pre-change snapshot of the view's output on 10 ordinary days. *Fails on one row.*
- Added: the 15:35 and 15:40 runs after a 15:30 stop return no window (`POST_STOP`).

**Rollback:** parameter off (per symbol); view body restored from its `sql/` file, identity by md5; the new `gex_cycle_history` columns stay and go null.

## 3. H1-C and H1-D: place in the engine's order, and what each waits on

The engine's queue today, in order: the first-V2-writes check and checks 3 and 4 (owed since 1 Dec, not yet returned); the operator's second ruling on CPU-heavy jobs in market hours (S108-J); the order-flow lane's eight contract rows, which wait on a one-line fix in the contract runner; the step 12 design (not approved).

| Stage | Where it sits | Waits on, at the engine's end |
|---|---|---|
| H1-A | First of the four. Ahead of step 12 | The stop-time table (section 4). Nothing else. It does not need the V2 hook or step 12 |
| H1-B | Second | The read of 1.5; H1-A's function for `POST_STOP`; a deploy window for the `gex_cycle_history` writer |
| H1-C | Independent of the queue; any out-of-hours slot, on Local as S62 was | The reader trace and key read of 1.8; the design of 1.7. Not the V2 hook, not step 12. If it is run on the box instead, it is a backfill and stays outside 08:30–15:40 until the second S108-J ruling |
| H1-D | Last, and **not scheduled** | (a) Checks 3 and 4 closed, so the V2 hook is shown stable; (b) the box measurement and the second S108-J ruling: a second solve per cycle adds CPU to a 2-vCPU box where the gamma step already takes p50 about 6 s (R4 of 27 Nov); (c) the operator's word that this is R9 scheduled, since a live own solve is R9. It is built in the V2 hook's pattern: its own table, after V1 succeeds, bounded in time, off unless a flag is set. **It does not wait on step 12, and step 12 does not wait on it** |

## 4. The stop-time facts: yes, as reference data, in the database

- **Where:** a new small table, proposed name `expiry_contract_stop` (exchange, valid_from, valid_to, stop_time_ist, source, verified flag), seeded from a JSON file in the repo with the exchange circular cited per row, the way `trading_calendar` is seeded from `trading_calendar.json` (rule 18). RLS and grants in its own DDL (rule 26). The function of 2.3 is its only reader at first.
- **Not in `trading_calendar`.** That table's `close` is the market close. Read today in the box's `cron.log` (3 Dec seed): 3 and 4 Dec carry `close=15:30:00`, while your stop for those days is 15:40. They are two facts and stay two columns in two places.
- **D10 (BSE from 7 Dec):** the row goes in with `verified = false` and your proposed 15:30. The function treats an unverified row as its value (late period starts no later than it should) and the Board status says the stop is unconfirmed.
- **Also recorded at the S109 close:** Data Inventory (a new section), CLAUDE.md beside rule 16's timestamp note, and a correction of the engine comments that say 15:30 for August to December (your intake items 2 and 6).
- **Proposed only.** A new table is DDL: the engine authors it, the operator approves and applies.

## 5. Smaller points

- H1 §3.1, "No late-period reliability rule exists, so nothing permits display today": agreed, and the engine adds no rule of its own.
- The straddle constant: 0.798 = √(2/π) for an at-the-money straddle on the forward. Correct as an approximation; the engine will name the column so it cannot be read as a sigma.
- The rule text `.claude/rules/sql-views.md:20` and your housekeeping items are taken at your close intake, as the note of 05:00 said.
- Tape scoring's pin and the `/tape` anchor: the engine files STREAMS X15 (Expiry → Order flow, through the engine) at the S109 close; the lane may tell the order-flow chat directly in the meantime, one line.
- The stored observations in `~/expiry_data/`: read-only for the engine; not opened so far.

## 6. What the engine needs back

1. Agreement, or not, to the two statuses of 1.2 and to setting the status on all four pin reads (1.1).
2. Whether M1 and M2 took the wall's present window from the view body or from an assumed front-leg IV (1.5).
3. The hand-off files on `main` (or the branch named for the engine to read by the operator), since this review is of the PK copies only.
