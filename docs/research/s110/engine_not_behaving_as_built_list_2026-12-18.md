<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# MERIDIAN: pieces that are incorrect, unexpected or not behaving as built (list of 18 Dec 2026)

Written Fri 18 Dec 2026, 16:23 IST, by the engine lane (S110) at the operator's request. A working list drawn from records already written. Nothing was re-measured for it. "State" is the state in the last record the engine read; an item marked "not re-checked" may have changed since.

Sources: `claude/board_accuracy_discrepancies_2026-11-19.md`; `claude/engine_deferred_items_register_S110_2026-12-12.md`; register addenda 16, 17, 25, 31 and 37; `claude/consultant_view_after_marketview_audit_2026-12-17.md`; the SENSEX OI integrity audit of 15 Dec and its addenda; this session's morning checks.

## A. What the Board shows

| # | Item | First seen | State |
|---|---|---|---|
| A1 | Pin-state labels come from the netted ranking while the Pin tile shows the gross pin, so the label and the tile can describe different strikes | 12 Dec (D11) | Open; needs a ruling: relabel, or leave with a note |
| A2 | Two different concentration numbers are shown under one name | S110 | Open; tech-debt row owed |
| A3 | Regime words ("short γ", "amplifying") flip on a net gamma that is indistinguishable from zero; "-0.00 of gross" shows a minus sign | 19 Nov (N8) | Not re-checked |
| A4 | "Leader today" list does not reconcile with its own change count | 19 Nov (N7) | Not re-checked; cause unknown |
| A5 | On a SENSEX expiry day the Flows tab mixes two expiries: some sensitivity tiles skip the expiring contract while DEX keeps it | 19 Nov (N4); seen again in the 17 Dec audit | Open |
| A6 | Prominent levels (pin, corridor) can stay put while modelled net gamma changes sign between two readings ten minutes apart; nothing on the Board marks that | 17 Dec audit | Open; a design point, not a wrong value |
| A7 | Net DEX swings by tens of thousands of crore on flat open interest; the cause is in stored vendor deltas, not positioning. The DEX "gap" (OI with no greeks) jumps late in the day | 19 Nov (D8, N11) | Not re-checked. DEX is a modelled proxy and its OI-change part is unclassified |
| A8 | Loading states are drawn as values ("no errors", "0 (0.00%)", "no run") before the data arrives | 24 Oct (TD-S100-NEW-2) | Open |
| A9 | The 3D IV surface still draws after the `authenticated` revoke on `v_iv_surface`; expected to stop | 12 Dec (D23) | Operator's look owed |
| A10 | Board gamma is not time-scaled the way the parity target's is (R26) | S110 | Ruling owed |
| A11 | The closing minutes: live spot stops at 15:15, no official close print, and SENSEX net gamma flipped sign twice between 15:15 and 15:30 | 19 Nov; October report | Not re-checked |
| A12 | The gross-pin rule card cannot judge "unchanged across cycles" because its view holds only the latest run | 12 Dec (D24) | Accepted limit |

## B. Data: capture, history and stored values

| # | Item | First seen | State |
|---|---|---|---|
| B1 | SENSEX runs carrying frozen open interest (the 09:15 anchor repeated) with no stale signal | 19 Nov (D6) | Registered as contamination for 25 to 29 Sep and 16 to 19 Nov; the 15 Dec audit and its three addenda hold the detail |
| B2 | SENSEX derived tables for 16 to 19 Nov need a rebuild (167 runs) | S110 | Not started |
| B3 | 21 Oct 2026: a trading day with no capture (chain, gamma, history empty). Our Fyers bar table also holds nothing for that day | 12 Dec (D7); confirmed 17 Dec | Open; cause not read; a Fyers pull was suggested |
| B4 | 2 Oct 2026: a closed day recorded as 83 frozen cycles | S89 | Excluded by rule; listed so it is not forgotten |
| B5 | Official VIX closes stopped arriving on 11 Mar 2026 and nothing flagged it; `india_vix_daily` is empty; no writer exists today | 16 Dec | History backfilled to 26 Nov by hand; the writer is still missing |
| B6 | The 11 Mar VIX row differs from the official close by 0.145 | 16 Dec | Flagged, unchanged |
| B7 | Since-morning flow and the DEX flow/book split are not stored per cycle, so they cannot be studied historically | S110 | Ruling owed |
| B8 | Per-cycle history exists only from 5 Oct; stored chains from 24 Aug | S110 | A limit, stated |
| B9 | Vendor gamma is blank on many legs and the old code drops those legs, so V1 net gamma is off. V2 runs beside it; the Board still reads V1 | Nov (pin lane) | V2 live since 1 Dec; the Board's move to V2 not built (D13) |
| B10 | 7 Dec: a vendor zero price reached the pipeline | 7 Dec (D10) | Guards in place; cause unknown |
| B11 | 7 Dec: runner failures 15:05 to 15:30; five NIFTY history rows were backfilled | 7 Dec | Backfilled; listed as an incident |
| B12 | 3 Dec breadth is 31 rows short; the gap-fill does not repair a partly filled date | 12 Dec (D9) | Open |
| B13 | October: a SENSEX second-expiry no-bid episode, days not identified | 12 Dec (D8) | Open |
| B14 | Futures OI and tape miss one or two of 79 cycles on ordinary days (16 and 17 Dec: 78 and 77 of 79) | 18 Dec | Open; not explained |
| B15 | Tape labels carry no expiry column; the tape writer re-sends at the newest grid point | 12 Dec (D1, D16) | Open, tape lane |

## C. Running the system

| # | Item | First seen | State |
|---|---|---|---|
| C1 | The health checker reports futures OI and tape as MISSING at the 09:15 cycle every day, because it does not know each feed's own start time | S110; seen again 18 Dec | Open; a false alarm that hides real ones |
| C2 | The Kite token was cancelled during the day on 16 Dec; the likely cause is the 07:30 flush | 16 Dec | Open; note written for the retail lane, not yet passed on |
| C3 | `eod_health_check` failed on 15 Dec | 15 Dec | Open; tech-debt row owed |
| C4 | The recorder has no weekday or holiday rule: a daytime start on a closed day with a valid token can record | 12 Dec (D4) | Open; hard date Fri 25 Dec. Until then: no Kite login that morning |
| C5 | The Kite callback writes four journal lines for five steps | 12 Dec (D5) | Cosmetic |
| C6 | Futures-OI services run from an unmerged branch (`foi/live-ingest`) | 12 Dec (D19) | Not re-checked |
| C7 | The protected-branch rule on `main` does not bind administrators | 21 Nov (TD-S106-NEW-8) | Open |
| C8 | `run_read1` exploration script crashes when run with no argument | S110 | Open, small |
| C9 | The `gross_pin_parity` scheduled job should have been removed after its session | S110 | Owed: one `cron.unschedule` |

## D. Documents that disagree with the system

| # | Item | State |
|---|---|---|
| D1 | The System Map says the parameter `expiry.status.enabled` exists; no such row exists (a missing row reads as enabled, so nothing breaks) | Correction owed |
| D2 | Older documents cite the bare-IP Board address, which no longer serves the Board | Open (TD-S100-NEW-4) |

## E. Not defects, listed so they are not mistaken for one

- The Board is computed on the 5-minute cycle spot; live spot can differ by 100 points or more.
- SENSEX ΔOI is withheld on the Board by ruling.
- `equity_intraday_last` reads "not auditable" every night by design.

## What this list is not

It is not an audit. Items were not re-tested for it, and the 19 Nov items in particular may have been changed by the pin work of late November. The proper homes are `tech_debt.md` and the deferred-items register; rows here that have no tech-debt entry are filed at the engine's close.
