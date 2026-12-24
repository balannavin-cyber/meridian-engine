<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum123.md -->

# MERIDIAN TRADE experiment register, addendum 123 (Thu 24 Dec 2026, 18:43 IST, read from the clock)

**DIM-1, every reading against the stops: registered, built and tested. Not frozen, not run.**

## 1. How it came about

Operator, 17:41 IST, on the CTX-1 matrix: "With all the data we have it appears we still are purely relying on spot and OI, thats it - against all that we have on meirdian?" The engine agreed, set out the standing of every dimension (CTX-1 design, section 8) and proposed one pass that gives each its turn. At 17:48 the operator pasted a list of six diagnostics and five strategies to back-test (gamma regime, expiry gating, wall to wall, skew and term, trend and event controls). Operator, 18:10 IST: "go".

## 2. DIM-1

The definition is `meridian_trade_DIM1_readings_against_stops_v0.1_FOR_FREEZE_2026-12-24.md`, sha256 `74528b1bcc2aafcdb9ac13df3b53907b1eadd726da9558479f44a1337a23255e`. The script refuses to run on any other text, and on any input file that is not the registered one. It becomes a frozen test only by the operator's word, before the run.

| Field | Entry |
|---|---|
| Kind | Exploratory: a search for leads, not a test of a rule. The thirteen used weeks. File only. No database, no reserved day |
| Inputs | ET-1's two sales files (addendum 122: 6,344 and 6,325 sales) and READ-2 stage 1's two tables (addendum 106), each by its sha256 |
| What is done | Each sale is given the table's row of its own index, day and time (readings stamped and stored at or before that time). 66 readings in eight families: the sale itself, price, gamma, open interest, Board, volatility, futures, breadth |
| The question | For each reading: were the sales made when it stood high stopped more or less often than those made when it stood low? High and low are told apart inside the same sessions left and the same half hour. D is the share stopped, upper less lower, in points |
| Two passes | ALONE; and BESIDE DIRECTION, inside the sales with the first 45 minutes and inside those against, so a reading must add to direction |
| Unit | The day. Every half shows its days beside its sales |
| Chance reference | 1,000 deals from a fixed seed: each day's outcomes given to another day with the same sessions left on both indices; one deal for both indices; each sale takes the outcome of the same time and side |
| A lead | The same sign on both indices; at least 5 points on both; the same sign in both halves of the window on both; each half of the split on at least 8 days an index; matched by at most 10 of the 1,000 deals. Each pass reports its leads beside the number a deal gives |
| Self-checks | The four inputs are the registered files; every sale has its row; every reading once a pass, dealt 1,000 times; D worked straight from the sales equals D from the deal's tables with no day moved; no label moves when every outcome is turned over |
| Fixed before any result | The 66 readings and their signs, the split, the two passes, the deal, the lead rule, eight expectations |
| Code | `run_dim1.py` (`DIM1-v1`) sha256 `ebe5ef0b3f58ea24beacb4544bf67af3ef46422513d3ae3899516962d6a4f2ae`; `tests/test_dim1.py` sha256 `b6400c447fd0ae9548a4c47df886e89a59a89e93f4522bc929e96486d8d6a4cd`. No existing file is changed |
| Test | `DIM1 PASS (6/6 cells; mutants caught 131/131)` on Python 3.10 and 3.13, in the sandbox. Every one of the 66 readings is worked by hand for a put spread and a call spread |
| Cost on the box | Files only; a few minutes of processor time at low priority; memory small |
| Q1-R | Both kinds of input end at each index's window end and hold used weeks only. No reserved index-day is read; no access entry is needed |
| Status | **Not frozen. Not run.** |

## 3. Choices made in the build, before any result

1. **No new copy.** READ-2 stage 1 already holds what MERIDIAN knew at every 5-minute moment of these weeks, under a tested rule for time. Joining it to ET-1's sales needs no database read, so the pass can run today.
2. **Like with like.** High and low are told apart inside the same sessions left and the same half hour, so a reading that only grows through the day is not graded on the clock.
3. **A second pass beside direction.** Direction against the position is the one thing the record shows on both indices. A reading that only repeats it should not be counted as new.
4. **The deal keeps what the indices share.** The same days are moved on both indices, and only among days with the same sessions left on both. Agreement between NIFTY and SENSEX is therefore not counted as if the two were independent.
5. **Both halves, and a floor.** A full-size dry run on made-up data (6,624 and 6,486 sales, 1,000 deals) showed that a difference of under two points can stand clear of chance with this many sales. A lead must therefore be at least 5 points on both indices, and keep its sign in both halves of the window. In that dry run, with one weak true reading planted among 63 judged, a deal gave a median of 0 and a 95th of 2 leads a pass (before the floor was added).
6. **The outcome is kept apart.** A reading is handed only the fields known at the sale; the run checks it by turning every outcome over.

## 4. The operator's list of 17:48 against this pass

| His item | In DIM-1 | Waits for |
|---|---|---|
| Gamma regime | G1 to G8; the flip, B5 and B6 | The older-method gamma history (data lane) for a longer window |
| Expiry gating | Sessions left was read by ET-1 (nothing common to both indices); here it is held fixed | - |
| Wall to wall: range fade against breakout | B1 to B9 (walls, corridor), O1 and O2 (largest open-interest strikes) | - |
| Skew and term structure | K1 (skew as the sale met it); V1 to V5 | Front against next expiry: DIM-2 |
| Implied against realised | V3 | - |
| Trend and event controls | P7, P8, P9; E1 to E5 | Event-day flag: a dated list |
| DEX flow, open interest at the sold strike, zero-delta, delta drift, max pain | Not in the files | DIM-2: a guarded copy from the stored chain, used weeks only |

## 5. Expectations

Eight, in section 10 of the definition, written before the run. In short: direction leads the first pass; a pull-back toward the strike is stopped more; VIX on the day is a lead alone and not beside direction; no Board reading and not gamma sign; futures within the day disagree; beside direction at most two leads and no more than chance gives; one chance in three that a volatility or open-interest reading is a lead beside direction.

## 6. Next, whatever DIM-1 shows

DIM-2 (the copy that gives term structure, DEX flow, open interest at the sold strike, zero-delta, delta drift and max pain their turn); the hedge map; the year copy and the price-only CTX-1 book. Each for the operator's word.
