<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_stage1_2_record_2026-12-16.md -->

# Margin lane: Stage 1 and Stage 2 record

Written Wed 16 Dec 2026 by the margin lane. Plan: `margin_build_plan_v0.1_2026-12-16.md`. Per Q1-R, this record states no option price and no index level.

## Stage 1: parse (done)

- **Inventory first** (`margin_inventory.py`, on 26 Aug 2026 files): both files are SPAN XML 4.00 with the same structure. Lot size is not in either.
- **Parser** (`margin_parse.py`): keeps NIFTY and SENSEX options from both clearing corporations' files. It writes one compact file per exchange file, index, day and kind under `margin_data\parsed\`.
- **Run on Local, 16 Dec 2026:** 309 of 309 files parsed: 154 NSE, 154 BSE, plus BSE 16 Dec.
- **Structural check on 26 Aug** (`--check`), both exchanges' files, both indices:

| File | Index | Expiries | Options | Options without 16 values | Scan points | Spreads | Deep-ITM call check |
|---|---|---|---|---|---|---|---|
| NSE eod | NIFTY | 18 | 3,908 | 0 | 16 | 153 | 1.10 % |
| NSE eod | SENSEX | 19 | 2,978 | 0 | 16 | 171 | 1.09 % |
| BSE eod | NIFTY | 18 | 3,908 | 0 | 16 | 153 | 0.53 % |
| BSE eod | SENSEX | 19 | 2,978 | 0 | 16 | 171 | 0.52 % |

Option counts equal the inventory's per-expiry sums. The deep-ITM check compares scenario 3 with one third of the price scan; the remainder is consistent with time decay. **Gate as planned ("match PC-SPAN or exchange values for three contracts") not met**: neither is available. Structural checks stand in; the independent check is Stage 3.

### What the files showed (inputs to rulings)

1. **Interoperable clearing.** Each exchange's file carries both indices, with slightly different calendar spread charges: NIFTY 432 per unit on NSE, 424 to 432 on BSE; SENSEX 1,380 on NSE, 1,356 to 1,380 on BSE. On the NSE file, NIFTY's 432 equals 1.75 % of the index level that day (the brief's calendar charge).
2. **Calendar spreads** are flat charges per unit of net delta between two expiries, formed in the file's priority order, which differs between the two files.
3. **Short option minimum:** rate 0 in both files.
4. **One scan range per index,** shared by all its expiries. Each expiry has its own volatility and time to expiry.

## Stage 2: compute (function built, gate passed)

`margin_calc.py`, a pure function using the standard library only. It takes legs (index, expiry, strike, type, signed lots), the date, one parsed day, a lot-size table keyed by expiry, the ELM base and the expiry-day split. It returns scan risk, calendar spread charge, short option minimum, SPAN, net option value, ELM (with the rule applied per leg), total, worst scenario and source file.

**Gate** (`margin_selftest.py`): 16 tests with hand-computed values all pass, and **10 of 10 planted defects are caught**, each by the test aimed at it:

| Planted defect | Caught by |
|---|---|
| Position sign flipped | naked short, spread, condor, calendar and others |
| Legs summed one by one, no portfolio offset | spread, condor, calendar, floor |
| No expiry-day split | expiry-day test |
| ELM always on strike | ELM tests |
| Calendar spread charge dropped | two-expiry test |
| Expiry-day extra ELM dropped | expiry-day test |
| Deep-OTM test on the wrong side | deep-OTM test |
| ELM charged on long legs | spread, condor, calendar |
| Same-contract legs not netted | netting test |
| Scan floor at zero removed | floor test |

The real-file runner (`margin_try.py`) builds six standard portfolios per index and file by distance from the underlying, so its output can be pasted without strikes. Found while testing: legs in the same contract were not netted before ELM. Fixed, with its own test and planted defect.

## First real-file run (26 Aug 2026, operator's Local, 15:02 IST)

Six portfolios per index, both clearing corporations' files, beginning- and end-of-day:
- NSE and BSE files agree within about 1 % on SPAN for every portfolio.
- Portfolio offsets behave as SPAN should: the iron condor's SPAN is below the put credit spread's.
- The calendar spread charge is the size expected from rate times net delta.
- ELM dominates hedged positions: about 12,000 SPAN against about 31,600 ELM for one NIFTY spread lot, since ELM is charged on the short leg's full notional.
- **Correction to addendum 1, A2:** for credit spreads, a further expiry at the same distance showed *lower* SPAN (next week 11,364 against this week 12,298, NIFTY, NSE beginning-of-day). SPAN measures loss from the current value, and the further spread already holds more premium. Each expiry is still scanned on its own inputs. The direction depends on the structure, so A2's "needs more SPAN" is withdrawn for spreads.
- **Runner fixes:** "monthly" had picked the next-week expiry; it now takes the last listed expiry of a month. Added a check that a credit spread's SPAN never exceeds its maximum loss. Rerun (15:05 IST): all 12 credit-spread rows pass, SPAN at 80 % to 98 % of maximum loss. The monthly spread again shows the lowest SPAN of the three expiries for both indices.

## Open for Stage 3 (each settled by broker readings, not assumed)

1. **SPAN with or without NOV:** whether the broker's "SPAN" is before or after net option value. Both are reported.
2. **ELM base:** underlying or strike (addendum 1, A1). Both are supported.
3. **Expiry-day split:** implemented as a separate portfolio for contracts expiring that day; to be confirmed with case A3.4.
4. **Clearing corporation per index:** operator ruling pending; proposal is the home exchange.
5. **File per day:** operator ruling pending; proposal is beginning-of-day for entry and intraday, end-of-day for overnight.
6. **Inter-commodity credits** (NSE file has one inter-spread): not applied. Single-index portfolios only.
