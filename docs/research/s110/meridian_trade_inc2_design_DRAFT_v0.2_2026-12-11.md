<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_inc2_design_DRAFT_v0.2_2026-12-11.md -->
# MERIDIAN TRADE increment 2: S0 readiness matrix and the four design deliverables (DRAFT v0.2)

**Written** Fri 2026-12-11 by the engine lane, under the frozen framework
(`claude/MERIDIAN_TRADE_governing_framework_2026-12-10.md`). **Status: second draft for the operator and the
consultant.** Nothing here is built. It replaces v0.1 of 10 Dec (the operator deletes the v0.1 file). Tags: S0, T1, T3.

**How to read it:** section 0 says what changed. Sections 1–2 are the S0 matrix. Sections 3–5 are the three Situation
Contracts. Section 6 is the fixed-leg premium data contract. Section 7 is the record every situation writes. Section 8
lists the measurements done and owed. Section 9 lists the choices that need a ruling before a freeze.

## 0. What changed from v0.1

| # | Change | Source |
|---|---|---|
| 1 | **Q1 is answered, and it found a mismatch.** The gross pin (the definition ruled 21 Nov) uses the vendor's per-leg gamma and no net gamma. But the kept per-cycle history stores the leader of the **netted** ranking, not the gross pin. Section 3 and Q1 are rewritten | View and writer code on `main` (`b3b8c5c`), read 11 Dec |
| 2 | Per-cycle history is measured: 2026-10-05 to 2026-12-10, 45 days, 3,641 NIFTY and 3,640 SENSEX rows, 0 rows without a pin leader, 11 rows per index with the session gate not open | Operator's read, 10 Dec |
| 3 | **Correction:** tape labels exist from 30 Nov 2026 (8 days to 9 Dec), not "from November". Label counts added | Operator's read, 10 Dec |
| 4 | The twelve "unknown" feeds are named: the twelve rule cards of six hand-loaded end-of-day tape tables. The cards were retired on 10 Dec; the tables are kept | Read and applied 10 Dec |
| 5 | Tape after 15:30: the live writer writes nothing after 15:30. Its rule cards now end at 15:30 (provisional) | Read and applied 10 Dec |
| 6 | Step 0 items closed since v0.1: the tape stop-rule fix (installed 11 Dec, pin `9d3b224`), the zero-price guard on three more views, the bar timestamp fix, the timed morning checks (first live morning 11 Dec: all passed) | Records of 10 and 11 Dec |
| 7 | Expiry run status verified live on both indices under the 15:30 stop: 78 normal, 6 `LATE_EXPIRY`, 4 `POST_STOP` (NIFTY 8 Dec, SENSEX 10 Dec) | Operator's reads |
| 8 | The chain quote-coverage measurement is written and ready to run (appendix A). It is the one S0 read still owed for SC-3 | — |

## 1. S0 readiness, per feed (state on 11 Dec)

A feed is ready for a use when its source, timing and units are known, its checker gives defined states, one full
live session is verified, and its failure state produces an abstention.

| Feed | What it gives | History | Checker | Gap to "ready" |
|---|---|---|---|---|
| Option chain (`option_chain_snapshots`) | Per strike, per expiry, every 5 minutes: bid, ask, last price, OI, volume, IV, vendor greeks, spot | From 2026-08-24, about 86 runs a day. An earlier tier with quotes covers 2026-03-16 to 2026-06-03 at a thinner cadence | NIFTY OK; SENSEX "degraded" only because its expected row range is out of date (1,018 rows against 650–900) | Recalibrate the SENSEX rule card. All quotes of a run share one timestamp (a stated limit, not a gap). Quote coverage UNMEASURED (appendix A) |
| Per-strike gamma (`gex_strike_snapshots`) | Per strike, per run: call and put OI, the vendor's call and put gamma, the stored net | From 2026-05-25 | SENSEX "degraded" for the same stale range (260 rows against 100–200) | Recalibrate the rule card |
| Per-cycle history (`gex_cycle_history`) | One kept row per index, expiry and cycle: a pin leader, runner-up ratio, walls, window kind, session gate | 2026-10-05 to 2026-12-10: 45 days; 3,641 NIFTY and 3,640 SENSEX rows; 0 without a pin leader; 11 per index with the gate not open | Follows its inputs | **Its pin leader is the netted ranking's leader, not the gross pin (section 9, Q1).** 49 weekdays fall in the span and 45 days are present; the 4 absent weekdays are not yet matched to the holiday calendar |
| Gross pin view (`v_gex_pin_gross`) | Leader strike, leader share, runner-up strike and share, lead in points, which legs supplied gamma, count of strikes with OI and no gamma, expiry status | **Latest run only. No kept history.** Recomputable from `gex_strike_snapshots` (from 2026-05-25) | No rule card (known debt) | Add a rule card. Give it a kept history, or recompute at emission (Q1) |
| Index price (`market_spot_snapshots`) | Spot | Long | OK; judged to 15:30 | None |
| Tape (`tape_live_cycle`, `_wall`, `_label`, events) | Per wall, per cycle to 15:30: a label (QUIET, THINNING, HIT, ABSORBED, NO_READ) with a reason, a partial flag and a rule version; first label kept | **Live from 2026-11-30** (8 days to 9 Dec; 1,190 label rows per index). Raw ticks with 5-level depth kept | OK to 15:30 after the 10 Dec card change (first evening read still owed) | Stop-rule fix installed 11 Dec. Labels to 15:45 are a later, separate ruling. The recorder is extended to 15:55 (install due 12 or 13 Dec). **Coverage limit, section 2** |
| Futures OI, live (`futures_oi_1m`) | OI and price per contract, every minute to 15:45, plus a post-close point | From 2026-11-30 | OK | NIFTY near-month live OI differs from the official figure (up to 9.47 % on 4 Dec; the same in a second vendor). Its intraday direction is held (a stated limit) |
| Futures OI, official (`futures_oi_eod`) | Exchange end-of-day OI per contract | From 2026-09-01 | Daily rule card; automatic since 9 Dec | Published late: BSE by 17:45, NSE by 18:30 (one day measured) |
| Futures Board views (`v_futoi_board_minute`, `_day`) | Minute and day reads of the two tables above | Applied 10 Dec | — | No role, grant or route yet. Context evidence only |
| Futures bars, Fyers | One-minute price and OI | About 1.5 years | No rule card; operator-only access | Research use only. Redistribution terms before any Subscriber use |
| Breadth, daily (`breadth_indicators_daily`) | Daily breadth | Long | **Missing: not updated since 4 Dec** | Find and fix the cause (open keep-alive item) |
| Breadth, intraday (WCB) | Weighted breadth per cycle | Long | "Stale", because the daily table is its input | Follows the daily fix |

**Verdict:** no feed fails on its data. The S0 work list is now: two SENSEX rule-card recalibrations, the breadth fix,
a rule card and a history for the gross pin, and the quote-coverage measurement. None of the three contracts uses
breadth.

## 2. S0 readiness, per Situation Contract

| Contract | Essential inputs | Optional evidence | Verdict |
|---|---|---|---|
| SC-1 Structure Migration | Per-strike gamma snapshots (for the gross pin), chain OI (for the walls), index price, expiry status | Tape label at the wall; futures OI | **Ready to freeze once Q1 is ruled.** It needs no net gamma, so it does not wait for the V2 views (step 12) |
| SC-2 Wall Encounter | Everything in SC-1, plus the tape label for the wall | Futures OI | **Ready as a chain-only read. Its tape evidence is thin**, see below |
| SC-3 Premium Evolution | Chain quotes for the fixed instrument; index price | Tape depth for a depth-supported price; IV | Ready on indicative quotes **after** the coverage measurement (appendix A) |

**The tape evidence behind SC-2, as measured (30 Nov to 9 Dec, 1,190 label rows per index):**

| Label | NIFTY | SENSEX |
|---|---|---|
| QUIET | 864 | 694 |
| NO_READ | 230 (19.3 %) | 389 (32.7 %) |
| of which "wall outside the subscribed window" | not split out | 244 (20.5 % of all rows) |
| THINNING | 76 | 102 |
| HIT | 11 | 0 |
| ABSORBED | 9 | 5 |

- These are counts of labels, not of encounters. How many of them fall in cycles where spot was within one strike
  step of the wall is **UNMEASURED** (section 8, read 6).
- On SENSEX one label row in five could not be read because the wall strike was outside the strikes the recorder
  subscribes to. An encounter at such a wall has no tape evidence by construction.
- HIT and ABSORBED together are 20 rows on NIFTY and 5 on SENSEX in 8 days. Nothing can be said about how often
  they occur at an encounter, or what follows them, on this much data. SC-2 v1 therefore reports the label as an
  observation and makes no claim about its frequency or consequence.

## 3. SC-1: Structure Migration (draft)

**What it reports:** that the leading gross-pin strike, or one of the two OI walls, is a different strike from the
cycle before. It reports the change and its measured size. It does not say the change is meaningful.

- **Inputs and versions (stated in every record):**
  - the gross pin: rule of 21 Nov 2026, as built in `v_gex_strike_rank_gross` revision 3. Strikes within 5 % of spot
    are ranked on gamma × (call OI + put OI) × spot² / 1e7, where gamma is the mean of the vendor's call and put
    gamma when both are above 0, or the one that is. **It uses no net gamma, so it has no V1 or V2 variant;**
  - the walls: the largest call and put OI strikes inside the window (full-day, or the expiry-day window of ADR-034);
  - the expiry run status of ADR-034.
- **Trigger:** at cycle T, with the session gate open at T and at the previous open cycle, one of:
  - the gross-pin leader strike differs;
  - the call wall strike differs;
  - the put wall strike differs.
- **Facts stored at emission:**
  - which of the three changed;
  - the previous and current strike;
  - the runner-up strike;
  - the leader's and runner-up's shares, unrounded, and the lead in percentage points, at both cycles;
  - which legs supplied the leader's gamma (both, call only, put only), and the count of strikes in the band that
    hold OI and have no vendor gamma, at both cycles. A strike with no gamma cannot be ranked; the count shows it;
  - for a wall: the OI at the old and the new strike at both cycles, and the window bounds at both cycles;
  - the window kind and its status;
  - spot at both cycles.
- **Cause, computed from those facts, never guessed:**
  - `LEADER_CHANGED`: both strikes were inside the band or window at both cycles, and their order reversed;
  - `WINDOW_MOVED`: the old strike left the band or window, or the new strike entered it, because spot or the window
    width moved;
  - `GAMMA_APPEARED`: the new leader had no vendor gamma at the previous cycle, or the old leader has none now (new
    in v0.2; a change caused by the vendor's data, kept apart from a change in positioning);
  - `BOTH`: more than one of the above holds;
  - `UNDETERMINED`: an input for the comparison is missing.
- **No near-tie label in v1** (framework principle 7).
- **States:**
  - **Detected:** the change cycle.
  - **Developing:** each later cycle in which the new strike is still the leader. The count of cycles held is stored
    as a fact; no cycle count is a threshold.
  - **Changed:** the leader changes again. A return to the previous strike is recorded as `REVERTED`.
  - **Resolved:** the session ends, or the contract stops on expiry day.
- **Abstains (writes an abstention record, not a read) when:**
  - the session gate is not open;
  - the run's expiry status is `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`;
  - the chain run or the snapshot of either cycle is missing;
  - spot is 0 or missing (the guards of 7 and 10 Dec make such a run absent);
  - a required feed's status is not OK;
  - the expiry-day window returned no walls. That status is reported as itself.
- **Optional evidence, each stated as present, absent or stale:** the tape label at the affected wall; the change in
  total futures OI over the same cycles (SENSEX; held for NIFTY).

## 4. SC-2: Wall Encounter (draft)

**What it reports:** that spot has come to a wall, what the tape observed there, and what happened next as a fact.

- **Trigger (proposal, see section 9, Q2):** spot is within one listed strike step of a wall strike (50 points for
  NIFTY, 100 for SENSEX), and it was not at the previous open cycle. The step comes from the strike grid, not from
  outcomes.
- **Facts stored at emission:**
  - the wall (call or put), its strike and its OI;
  - spot and the distance in points;
  - the tape label for that wall at T, with its reason, partial flag and rule version;
  - the count of each label over the encounter so far.
- **What the read may say, by tape label:**

  | Label | The read may say | It may not say |
  |---|---|---|
  | QUIET | No concentrated flow and no thinning of offers was observed; both were measurable | That the wall is safe |
  | THINNING | Resting offers thinned; no concentrated flow | That the wall will break |
  | ABSORBED | Flow concentrated at the wall and the book held over the window | That it will hold |
  | HIT | Flow concentrated and offers gave way | That a break has started |
  | NO_READ | The tape could not be read, with the reason | Anything about flow or depth |

- **States:**
  - **Detected:** the first cycle inside the distance.
  - **Developing:** each later cycle still inside it.
  - **Changed:** one of three facts:
    - the tape label changed;
    - the wall itself moved (linked to an SC-1 record);
    - spot went beyond the wall strike.
  - **Resolved:** one of:
    - spot is more than one step beyond the wall (`CROSSED`);
    - spot is more than one step back from it (`LEFT`);
    - the session or the contract ended.
- **Abstains or degrades:**
  - with tape stale, missing or latched, or the label `NO_READ`, the read is chain-only and says why the tape is
    unavailable; no absorption or thinning claim is made;
  - after 15:30 the tape writes no label, so every read from 15:30 to 15:45 is chain-only until the later ruling on
    labels to 15:45;
  - with the chain missing, there is no read.
- **Optional evidence:** futures OI change with the price change over the encounter, under its conventional name
  (for example "short build-up"), marked as a convention and not as the identity of who traded.

## 5. SC-3: Fixed-Instrument Premium Evolution (draft)

**What it reports:** how the market price of the same option, or the same defined spread, has moved since an anchor
time, beside spot, IV and time left.

- **Instrument:** fixed at the anchor by symbol, expiry, strike and type; a spread fixes every leg. It never rolls to
  a new strike.
- **Anchor (proposal, see section 9, Q3):** the operator names instruments to watch. The system also anchors, at the
  first open cycle of the day, the options at the two walls and at the gross pin.
- **Facts stored per cycle:**
  - bid, ask and mid for each leg, from one run;
  - the price grade (section 6);
  - spot, IV and time to the contract's stop;
  - the change since the anchor in price, spot and IV.
- **A change counts only when it exceeds what the quote can resolve:** the move in mid since the last emitted record
  is larger than the current bid-ask spread of the instrument. For a spread, the sum of the legs' spreads is used.
  This is derived from the source's own uncertainty and is not a tuned number.
- **States:**
  - **Detected:** the anchor.
  - **Developing:** each resolvable change in the same direction.
  - **Changed:** a resolvable change in the opposite direction.
  - **Resolved:** the contract stops, the session ends, or the instrument has had no usable quote for the rest of the
    session.
- **Abstains** on a cycle where any leg has no usable quote. The cycle is stored as "no usable quote"; it is never
  filled from the last trade.
- **Attribution to spot, IV and time** is offered at the Depth level only. It is labelled approximate, with the
  unexplained remainder shown.

## 6. Fixed-leg premium data contract (draft)

| Item | Rule |
|---|---|
| Identity | (symbol, expiry date, strike, option type). A position is a fixed list of legs with side and quantity in lots. Lot size is taken per contract and date from the exchange record, never assumed |
| Mark | Per leg, per run: bid, ask, mid, last price (stored, never used for cost), OI, IV, the run's id and timestamp |
| Usable quote | bid above 0; ask at or above bid; spread within 4 ticks (0.20) or within 5 % of mid; tick 0.05. This is the rule already frozen for the expiry quote study and used in the H1-B replay |
| Sides | Opening a short: the bid. Closing a short: the ask. Opening a long: the ask. Closing a long: the bid |
| Multi-leg | Every leg priced from the same run. If one leg is unusable, the whole position has no price for that run |
| Grades | `INDICATIVE_QUOTE`: from the 5-minute chain snapshot. `DEPTH_SUPPORTED`: from tape depth, where the quantity at the quoted levels covers the position's lots. `REALISED`: an actual fill; none exist until a ledger does. A fourth, `TRADED_PRINT`, marks history that holds traded prices only; it is never used for entry or close cost |
| Costs | A versioned cost table (brokerage, exchange and statutory charges, slippage assumption), read from the official schedules when written, never recalled |
| Session | The rule of the date and the contract (framework principle 5) |
| Abstention | A missing or unusable quote is stored as such. No carry-forward |

**Historical cohorts, labelled on every result:**

| Cohort | Span | What it holds | Usable for |
|---|---|---|---|
| Q-A | 2026-08-24 to present | Quotes every 5 minutes, full chain | Indicative-quote economics |
| Q-B | 2026-03-16 to 2026-06-03 | Quotes at a thinner, changing cadence | The same, with the cadence stated |
| P | 2025-04-01 to 2026-05-07 | One-minute traded prices and OI, no quotes | Price paths only (`TRADED_PRINT`) |
| D | **From 2026-11-30** | Tick depth, inside the tape's strike window, front expiry | Depth-supported estimates |
| Reserved | Expiry days and their two control days, 2026-12-01 to 2027-01-29 | — | **Excluded from development** (expiry quote study) |

Cohort D starts one day before the reserved window opens. Most of its days are therefore a reserved day for one
index or the other. A depth-supported study before February 2027 has very few unreserved days to use; this is
stated here so nobody plans one on the assumption that "November onwards" is available.

## 7. The record every situation writes

One append-only table. A row is never updated.

- **Identity:** situation id; contract name and version; symbol; expiry.
- **State and link:** the state; the previous record of the same situation.
- **Clock and lineage:** emission time; the chain run id and time; the tape run id and rule version where used; the
  input rule versions (gross pin rule, wall window kind); the code version.
- **Facts:** the stored figures of sections 3–5, unrounded.
- **Evidence status:** for each optional source, one of present, absent, stale.
- **Readout:** text made from the facts by a versioned template. No free-form generated commentary in v1.

Abstentions are rows too, so "why was nothing said at 11:05" has an answer.

## 8. Measurements (S0)

Each returns counts, dates or statuses only.

| # | Read | State | Result |
|---|---|---|---|
| 1 | The twelve "unknown" feeds of 9 Dec | Done 10 Dec | Twelve cards of six hand-loaded tape tables; retired |
| 2 | `gex_cycle_history`: span, days, rows, rows with no pin leader | Done 10 Dec | Section 1 |
| 3 | Tape labels: span and counts by label and reason | Done 10 Dec | Section 2 |
| 4 | Chain quote coverage on unreserved history (2026-08-24 to 2026-11-30): share of legs with a usable quote, by distance from spot, hour and days to expiry | **Owed.** Query in appendix A; runs after the close | — |
| 5 | Tape after 15:30 on 9 Dec | Done 10 Dec | No rows after 15:30 |
| 6 | Wall encounters and their tape labels: cycles where spot is within one strike step of a wall, by label and reason | **Owed** (new). Query to be written against the label table's columns | — |
| 7 | The 4 weekdays between 5 Oct and 10 Dec with no `gex_cycle_history` row: which are exchange holidays | **Owed** (new) | — |
| 8 | Whether the Board's pin state and "held for cycles" are computed on the netted leader while the Pin tile shows the gross pin | **Owed** (new; code and view read, no data) | — |

## 9. Choices that need a ruling before the freeze

- **Q1. Which pin does SC-1 follow, and where does its history come from?**
  - **Found:** the pin ruled on 21 Nov is the gross pin. `v_gex_pin_gross` gives it for the latest run only. The
    per-cycle history table is written from `v_gex_strike_rank`, the **netted** ranking on the stored V1 net, so its
    "pin leader" is a different quantity. The two can name different strikes on the same run.
  - **The engine recommends option (a):** SC-1 follows the gross pin. At each cycle it computes the leader and
    runner-up for the current and the previous run from `gex_strike_snapshots`, by the same expression as the view,
    and stores the result in the situation record. Past days are replayed the same way; the inputs are kept from
    2026-05-25. This needs no change to the history table and no net gamma.
  - **Option (b):** follow the netted leader already in the history table. It is available now, but it rests on the
    V1 net, which the audit of 22 Nov found wrong in sign on 8.6–9.9 % of runs with a clearly non-zero total, and it
    is not the ruled definition.
  - **Option (c):** add gross-pin columns to the history table. Cleaner for readers; a schema change and a writer
    change on the capture path, so it is an increment of its own.
  - Read 8 decides whether the Board has the same mismatch today. That is a keep-alive question, separate from SC-1.
- **Q2. SC-2's trigger distance:** one strike step (proposed), or another rule derived before outcomes are seen.
- **Q3. SC-3's anchors:** operator-named instruments plus the three automatic ones (proposed), or operator-named only.
- **Q4. The Readout text:** fixed templates in v1 (proposed), with generated language considered only after the
  rubric exists.
- **Q5. The factual-quality rubric.** Proposed tests, frozen before evaluation:
  - every stored fact reproduces from the stored inputs;
  - no read was emitted on a stale essential input;
  - every abstention has a reason;
  - a replay of a past day yields the same records.
- **Q6 (new). SC-2's tape claims in v1:** report the label as an observation only (proposed), given 8 days of labels
  and the SENSEX window limit; revisit when read 6 and a month of labels exist.

## Appendix A. Read 4: chain quote coverage (to be run by the operator after 15:40, as postgres)

Unreserved history only (before 2026-12-01). It returns counts and shares; no price. One execution per index: run it
as written for NIFTY, then change the one literal `'NIFTY'` to `'SENSEX'` and run it again. If it times out, say so
and the engine splits it by month.

```sql
set statement_timeout = '600s';
with legs as (
  select o.symbol,
         (o.expiry_date - (o.ts at time zone 'Asia/Kolkata')::date) as dte,
         extract(hour from o.ts at time zone 'Asia/Kolkata')::int as hour_ist,
         abs(o.strike / nullif(o.spot, 0) - 1) as dist,
         (o.bid > 0 and o.ask >= o.bid
          and (o.ask - o.bid <= 0.20 or o.ask - o.bid <= 0.05 * (o.ask + o.bid) / 2)) as usable
    from public.option_chain_snapshots o
   where o.symbol = 'NIFTY'
     and o.ts >= '2026-08-24 00:00+05:30' and o.ts < '2026-12-01 00:00+05:30'
     and (o.ts at time zone 'Asia/Kolkata')::time >= time '09:15'
     and (o.ts at time zone 'Asia/Kolkata')::time <  time '15:30'
     and o.spot > 0
)
select symbol,
       case when dte = 0 then '0' when dte = 1 then '1' when dte <= 3 then '2-3'
            when dte <= 7 then '4-7' else '8+' end as dte_bucket,
       case when dist <= 0.005 then '0-0.5%' when dist <= 0.01 then '0.5-1%' when dist <= 0.02 then '1-2%'
            when dist <= 0.03 then '2-3%' when dist <= 0.05 then '3-5%' else '>5%' end as dist_bucket,
       hour_ist,
       count(*) as n_legs,
       count(*) filter (where coalesce(usable, false)) as n_usable,
       round(100.0 * count(*) filter (where coalesce(usable, false)) / count(*), 1) as pct_usable
  from legs
 group by 1, 2, 3, 4
 order by 1, 2, 3, 4;
```

Columns used (`ts`, `symbol`, `expiry_date`, `spot`, `strike`, `bid`, `ask`) are those the chain loader writes
(`ingest_option_chain_local.py` on `main`). The query has not been run anywhere; its run time is unknown.
