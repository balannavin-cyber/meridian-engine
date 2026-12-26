<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_hub_tracker_S110_2026-12-12_recut.md -->
# Engine (hub) tracker, S110: re-cut with the critical path first

Clock read: 08:26 IST, Sat 2026-12-12. Replaces `engine_hub_tracker_S110_2026-12-12.md` of 05:28 IST (the operator deletes that file; the engine deletes nothing). An item closes only on pasted evidence. Every open item carries a tag or does not start.

## A. Critical path to increment 2 (S0 readiness, three Situation Contracts, the premium data contract)

| # | Item | Tag | State | Next step, owner, date |
|---|---|---|---|---|
| A1 | SC-3 Premium Evolution v1 and Fixed-Leg Premium Data Contract v1 | T1/T3 | **FROZEN 12 Dec 08:23 IST** (`rulings_s110_2026-12-12.md`) | None. Design only; no build approved |
| A2 | M1 and M2 quote coverage; SENSEX second-expiry diagnostic | S0 | **Done** | None |
| A3 | SENSEX rule cards (chain, per-strike gamma) | S0 | **Done**, applied and read back 12 Dec | None |
| A4 | Gross-pin rule card (first card on a view) | S0 | **Applied 12 Dec 08:25**; not yet judged by the checker | Operator: one status read Mon 14 Dec about 09:25; engine gives the query |
| A5 | Gross-pin parity, full session per index (SC-1 gate) | S0 | Log and job applied; first check passed on one run | Read-back after Mon 14 Dec close (SENSEX) and Wed 16 Dec close (NIFTY); then unschedule the job. Engine gives the query; operator runs |
| A6 | True write time on tape labels (SC-2 gate) | S0 | Draft DDL with the tape lane | OFL: four answers by Sun 13 Dec 18:00. Operator applies outside 08:30 to 15:55, target before Mon 08:30 |
| A7 | Which clock is `tape_live_wall.chain_run_ts` (SC-2) | S0 | Asked | OFL: next note |
| A8 | SC-1 and SC-2 text | T1 | **Candidate written** (`meridian_trade_SC1_SC2_CANDIDATE_2026-12-12.md`) | Operator: send to the consultant. SC-1 freezes after A4, A5; SC-2 also after A6, A7 |
| A9 | S0 readiness matrix, final form (per feed, per contract) | S0 | Verdicts are spread over v0.3 section 7 and today's results | Engine: one consolidated matrix after Mon 14 Dec (needs the tape lane's readiness statement, due Tue 15 Dec) |

**Increment 2 is complete when A1, A8 and A9 are frozen.** Earliest: SC-1 on Wed 16 Dec evening; SC-2 when the first day with `written_at` has been read.

## B. Dated items

| When | Item | Tag | Owner |
|---|---|---|---|
| Sat 12 Dec, from 08:45 | First real Kite login through the callback (K1). Steps in `engine_kite_cutover_checklist_2026-12-11.md`; never paste the address bar | KA (increment 1) | Operator; engine reads the journal paste |
| Mon 14 Dec, 08:50 on | First day on recorder R10-F; first morning to count toward "five clean mornings" | KA | OFL day record; engine reads |
| Mon 14 Dec, evening | Switch steps for NIFTY Tue 15 Dec: stop row covering 15 Dec; switch row `wall.move_to_stop.enabled.NIFTY`; single-expiry `run_id` check; md5 of the live views; `/tape` look planned; rollback drill | T1 (ruled capability) | Engine writes; operator applies before Tue 08:30 |
| Tue 15 Dec | NIFTY expiry-day wall window on; looks at 15:05 and 15:35 (SENSEX-only Board view for anything else: NIFTY is a reserved day) | T1 | Operator looks |
| Thu 17 Dec | SENSEX switch, same steps | T1 | As above |
| About 21 Jan 2027 | Q1-R one run; window ends 29 Jan; look in early February | T4 | Engine owns the run |

## C. Closed today

K4 breadth (not a fault; 3 Dec 31 rows short stays as K4b, low priority) · K5 SENSEX rule cards · K7 writer re-sends (cause known; no change) · K8 `v_iv_surface` revoke (read back; **Board 3D IV fence look still owed by the operator**) · X15 tape readers for the Tuesday switch · C12 access check for NIFTY 27 and 30 Nov (no price, gamma, pin, wall or quote of those days found in the engine's records; the H1-B replay record and pre-3 Dec S108 notes not opened).

## D. Named data-integrity items (S0; none blocks increment 2)

1. **21 Oct 2026:** a trading day with no chain, per-strike gamma or per-cycle history; one spot row per index. Cause not read.
2. **October 2026, SENSEX second expiry:** no-bid rows at 11 or more days to expiry (about 20 %). Days and runs not identified.
3. `tape_live_wall.chain_run_ts` against `gex_cycle_history.chain_ts`: different clocks (A7).
4. 7 Dec vendor zero price (T25): cause unknown; guards in place. Low priority.

## E. Parked keep-alive, timeboxed, after the critical path

| Item | Tag | Note |
|---|---|---|
| C3 Board pin-state labels come from the netted ranking while the Pin tile shows the gross pin | KA | Code read done. Needs one SENSEX-only Board look with the operator; then a ruling |
| C5 V1 sign-dependent Board qualifiers inventory | KA | After C3 |
| C6 `p3b2` once-daily invariant job for the V2 tables | KA | Approved, not built. Install after 16:30 on a weekday |
| K9 retire the MALPHA 06:15 push | KA | After five clean automatic mornings |
| K10 callback `unwritten` flag | KA | Small |
| K11 export S110 documents to git | Paper | At close |
| K4b 3 Dec breadth rows | KA | Low |
| Step 12 (seven `v_gex2_*` views, Board V1 to V2) | Own increment | **Does not start before increment 2 is frozen** (framework: two active increments at most) |

## F. Lanes

| Lane | Has from the engine | Owes the engine |
|---|---|---|
| OFL (tape) | `engine_to_ofl_instructions_2026-12-12.md` and its addendum | Write-time answers (Sun 18:00); `chain_run_ts` answer; Mon 14 Dec day record; S0 readiness statement (Tue 15 Dec); R-series state table; C7 plan (18 Dec) |
| FOI (futures OI) | Nothing new today | 15:45 against 15:55 comparison, about 14 Dec. **Engine owes FOI a priorities note like OFL's** |
| Retail | Nothing new today | Adopter behaviour on a weekday with no drop; reboot setting; kernel reboot stays its call. **Engine owes retail a priorities note** |
| MALPHA | — | Not in increment 2. K9 only |

## G. Q1-R reminders (unchanged)

Reserved: NIFTY 27, 30 Nov, 1, 4, 7, 8, 11, 14 Dec; SENSEX 1, 2, 3, 8, 9, 10 Dec. Next: NIFTY expiry 15 Dec; SENSEX expiry 17 Dec (controls 15 and 16 Dec). Check the data's front expiry before calling a day free. Every engine read of a reserved index-day is entered in the register before it is run and returns counts, times, statuses or flags only. Today's reads touched free days only, except the parity job, which is written to log SENSEX on 14 Dec and NIFTY on 16 Dec and nothing else.
