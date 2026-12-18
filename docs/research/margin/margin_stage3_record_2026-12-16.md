<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_stage3_record_2026-12-16.md -->

# Margin lane: Stage 3 record, broker comparison (16–17 Dec 2026)

Written by the margin lane. **Status: Stage 3 done** (accepted by the engine, `claude/engine_to_margin_stage4_2026-12-17.md`).

> **Q1-R correction, 17 Dec 2026 17:30 IST.** An earlier version of this record stated, for reserved index-days (SENSEX 16 and 17 Dec, and possibly NIFTY 17 Dec), the following, from the clearing files and the broker readings:
> - underlying and futures prices
> - an intraday index move
> - option prices and strikes
> - rupee margin totals
>
> That was the lane's error: brief §6 reserves later control days too, and the lane did not check its dates first. The engine read that version and recorded the exposure (`claude/engine_q1r_access_record_addendum14_2026-12-17.md`); the operator's rulings are pending.
>
> **On the operator's instruction (17 Dec 17:26 IST), this version holds only broker-minus-computed differences, rules and method.** Strikes are given relative to the index, and no totals, prices or levels appear. The full version is kept on Local in `C:\GammaEnginePython\margin_data\`, outside git, and does not go to PK or git. The same applies to `margin_case.py`, whose usage example has been made generic.
>
> **Going forward:** readings on reserved index-days go into PK as differences only.

## What was compared

**Readings.** The operator read Dhan web on 16 Dec (afternoon) and on 17 Dec (pre-open, late morning and early afternoon): single orders on Normal, Market, and Dhan baskets. The lane never logged in.

**Computed.** Figures come from `margin_case.py` / `margin_calc.margin` against the clearing corporations' risk files for the same day.

**The 12 readings.** "OTM" is the short strike's distance below the index when it was read.

| # | Day | Index | Position (1 lot unless stated) | Order |
|---|---|---|---|---|
| A | 16 Dec | SENSEX | short put about 1 % OTM, expiring next day | single |
| A′ | 16 Dec | SENSEX | short put about 1 % OTM, expiring in 8 days | single |
| B | 16 Dec | SENSEX | put spread, short about 1 % OTM, long 800 points lower, expiring next day | basket |
| C | 16 Dec | SENSEX | the same put spread, expiring in 8 days | basket |
| 1 | 17 Dec | SENSEX | as A′ (expiring in 7 days) | single |
| 3 | 17 Dec | SENSEX | short put about 1 % OTM, **expiring that day** | single |
| 2 | 17 Dec | SENSEX | put spread as C (expiring in 7 days) | basket |
| 4 | 17 Dec | SENSEX | put spread as B, **expiring that day** | basket |
| 5 | 17 Dec | SENSEX | short put expiring that day + long put of the same strike expiring in 7 days | basket |
| N1 | 17 Dec | NIFTY | short put about 1 % OTM, expiring in 5 days | single |
| N2 | 17 Dec | NIFTY | put spread, short as N1, long 200 points lower | basket |
| S2 | 17 Dec | SENSEX | as case 1, **2 lots** | single |

## How the rule was found (differences only)

1. **First pass, 16 Dec afternoon** (BSE intraday files, SPAN + ELM on the underlying): off by thousands of rupees in both directions. File timing was ruled out: the 14:00 and 15:45 files gave nearly the same scan risk.
2. **Net option value.** SPAN requirement = scan − NOV, so a short's premium is charged. With this, the 17 Dec pre-open nakeds came within ₹119–265 and the spreads within ₹286–347 of Dhan, once the long-leg premium was added.
3. **Dhan holds the beginning-of-day figure all session.** Re-reads at 11:44 were identical to the paisa to the 08:55 readings, while the 11:00 file (published by BSE at 11:15:24) moved the exchange figure. Against 16 Dec's beginning-of-day file, the 16 Dec afternoon nakeds came within −₹25 to +₹386.
4. **NSE Clearing's file and ELM on the near future.** On NSE's file, two different 16 Dec contracts were off by the same amount, which pointed to ELM. With ELM taken on the near-month index future in the same file, every naked came to **+₹20.00**. BSE's file with the same base left −₹211 to +₹200.

## Result: full rule, NSE beginning-of-day file, ELM on the near future

| # | Dhan − computed (broker view) | Note |
|---|---|---|
| A | +20.00 | single-order constant |
| A′ | +20.00 | single-order constant |
| B | +26.00 | |
| C | **+1,715.00** | long leg priced by Dhan at the live limit price at 15:26, not the file price (not recorded; consistent, not proven) |
| 1 | +20.00 | single-order constant |
| 3 | +20.00 | single-order constant; expiry-day ELM live |
| 2 | +53.00 | |
| 4 | +6.00 | expiry-day ELM live |
| 5 | **0.00** | expiry-day split live: the later-expiry long gives no offset |
| N1 | +20.00 | single-order constant |
| N2 | −325.00, and **0.00** with the long priced at Dhan's limit price | basket long priced at the limit set when the leg was added |
| S2 | +20.00 | 2 lots: the ₹20 does not scale with size |

**Exchange margin matches Dhan to the paisa** once two named broker items are taken out:
- a flat ₹20 on each single order (none on baskets)
- a basket's long-leg premium, which Dhan prices at the order's limit price

11 of 12 readings are within the ₹100 tolerance; C is explained by the second item.

## The rule (`margin_calc.margin`, defaults)

1. **File:** NSE Clearing's beginning-of-day file (`nsccl.<date>.i1.zip`), for both indices. Operator ruling, 17 Dec 2026 13:48 IST; it replaces the 16 Dec "BSE for SENSEX". Brokers fix the day's margin from it and hold it all session.
2. **SPAN requirement:** max(scan + calendar spread charge, short option minimum) − NOV, floored at 0 for each portfolio. On an index's expiry day, the contracts expiring that day form their own portfolio.
3. **ELM** (short legs only):
   - 2 % normally
   - 3 % if more than 10 % OTM against the underlying
   - 5.25 % if more than 9 months out
   - plus 2 % on the contract's own expiry day

   The base is the price of the nearest index future expiring on or after the date, from the same file.
4. **Totals:** exchange margin = SPAN requirement + ELM. Broker view = exchange margin + premium payable on long legs.

## Function changes made during Stage 3 (re-gated)

| Change | Tests | Planted defects |
|---|---|---|
| NOV charged; requirement floored per portfolio; `premium_payable` and `broker_view` added | 18 pass | 14 caught |
| Futures parsed (`margin_parse.py`); ELM base `near_future` by default; `elm_base_price` returned; deep-OTM still measured against the underlying | 22 pass | 18 caught (GATE PASS, rerun on Local) |

All 156 NSE files (24 Aug–17 Dec 2026) were re-parsed with futures on Local, 17 Dec 14:47–15:16, exit 0 on every file. The 26 Aug spot check passed.

## Open

**The ELM base on the near future's own expiry day:** does it stay on the expiring future or roll to the next? Readings planned before the open:
- Tue 29 Dec: sell NIFTY next-weekly put, about 1 % OTM
- Thu 31 Dec: sell SENSEX next-weekly put, about 1 % OTM

**NIFTY on its expiry day.** Planned for Tue 22 Dec, before the open: sell a put expiring that day, about 1 % OTM; and a basket of that put + buy the same strike in the next weekly expiry.

**How those readings are recorded:** differences only in PK; totals on Local (engine §3, pending the operator's ruling).

**Q1-R rulings owed by the operator** (engine addendum 14):
1. Do SENSEX 16 and 17 Dec stay in the sample?
2. This cut-back, done on the operator's instruction.
3. The recording rule for 22, 29 and 31 Dec.
