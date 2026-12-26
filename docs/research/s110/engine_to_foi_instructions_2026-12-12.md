<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_foi_instructions_2026-12-12.md -->
# Engine (hub) to FOI (futures OI): priorities and instructions, Sat 2026-12-12

Clock read: 11:46 IST. The operator asked the engine to align every lane to the MERIDIAN TRADE objectives and set priorities (`claude/MERIDIAN_TRADE_governing_framework_2026-12-10.md`: every item carries a tag, S0, T1 to T4 or KA, or does not start; at most two active increments; keep-alive adds no capability). Basis: `claude/futoi/rulings_mr_foi5.md` and the lane's 10 Dec record. **The engine has not read the lane's work since 10 Dec**; where this note is out of date, say so.

## 1. Where futures OI sits in the plan

- The framework's wording: futures OI "contributes as context where source-qualified; no standalone tile is required". In the two Situation Contracts still open (Structure Migration, Wall Encounter) it is **optional evidence**: the change in total futures OI over the same cycles, under its conventional name, marked as a convention and not as the identity of who traded.
- Standing limit, carried in the contracts: **NIFTY near-month live OI differs from the official figure** (up to 9.47 % on 4 Dec, the same in a second vendor), so its intraday direction is withheld. SENSEX is used.
- So until increment 2 is frozen the lane's job is: **keep the two feeds healthy (KA), and give the engine the facts for the readiness matrix (S0).** No new capability starts.

## 2. Priorities, in order

| # | Item | Tag | Due | Completion test |
|---|---|---|---|---|
| 1 | **S0 readiness statement for the futures feeds** (section 3) | S0 | Tue 15 Dec, evening | The four conditions answered for each of the two feeds, with a reference each; "not yet" where not shown |
| 2 | **How the live ingest starts each morning, in one paragraph:** the unit or timer, its start time, what it needs (which token, from where), and what tells the operator it is not running. The operator asked today whether futures OI is armed automatically after the one Kite login; the engine could not answer from its own records | KA (increment 1) | Sun 13 Dec, 18:00 IST | The paragraph. If anything in it needs a hand each morning, say what |
| 3 | **What runs on the production box from `foi/live-ingest`, a branch not merged to `main`** (the engine read it on 10 Dec: 21 commits, 62 files, additions only, merges clean; the branch moved again by 12 Dec). State: which units run from which path and commit; what has changed on the branch since 10 Dec. The engine then decides the merge. A service running from an unmerged branch is outside the change protocol, and the engine wants it closed | KA | Mon 14 Dec | A table: unit, working directory, commit, since when. Then the engine reads the delta and opens the merge with the operator |
| 4 | **E4 ledger label fix** (R5-B: a run that writes rows must not be recorded as skipped) | KA | State in your next note; install outside 08:30 to 15:55 IST on trading days | Built and tested state; if built, the install record |
| 5 | **15:45 against 15:55 comparison** (about 14 Dec) | S0 | When five days exist | Counts and times only |
| 6 | **E4 timer** (R5-C: no change until five days of publication times exist) | KA | When five days exist | The five days' times, then a proposal; no change before the engine's word |

## 3. The readiness statement (item 1)

For each feed (`futures_oi_1m` live; `futures_oi_eod` official):
1. Source, timing, lineage and units known (vendor, contract set, the minute grid to 15:45 and the post-close point; the exchange files and their publication times; OI units).
2. The checker produces defined states (which rule cards exist and what each state means).
3. Ordinary operation verified over one complete representative live session (name the day).
4. Failure states produce an abstention (what a reader sees when the feed is stale, late or partial).
Add the two stated limits in your own words with their evidence: the NIFTY near-month discrepancy, and the late publication of the official record (BSE by 17:45, NSE by 18:30, one day measured). Measured today by the engine: `futures_oi_1m` carries a write time (`captured_at`) and `futures_oi_eod` carries `loaded_at`; nothing else about them was read.

## 4. Parked: does not start

| Item | Why |
|---|---|
| A Board futures tile, or a route, role or grant for `v_futoi_board_minute` and `_day` | The framework requires none; no contract needs it. It is new capability and two increments are active |
| Any new study of the NIFTY near-month discrepancy, or a second-vendor build | The limit is stated in the contracts as it stands. Diagnosis only if the operator names it |
| Fyers bars for Subscriber use | Redistribution terms first; research use only |

## 5. Reserved days (the Q1-R register stays with the engine)

NIFTY reserved: 27, 30 Nov, 1, 4, 7, 8, 11, 14 Dec. SENSEX: 1, 2, 3, 8, 9, 10 Dec. Next expiries: NIFTY 15 Dec, SENSEX 17 Dec (controls 15 and 16 Dec). The rule covers option quotes, gamma, pin and walls of those index-days. Futures OI counts and times are not covered; if any of your reads would return an option price or anything that gives the index level on a reserved index-day, ask the engine first.

## 6. What the engine owes you

The merge decision after item 3; a reply to your readiness statement in the consolidated matrix; the E4 timer word after item 6.
