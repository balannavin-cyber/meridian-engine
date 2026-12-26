<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_m2_fixture_rule_2026-12-11.md -->
# Structure-level quote coverage (measurement M2): the specification (FROZEN)

**FROZEN Fri 2026-12-11 12:37 IST by the operator's words "Freeze m2"** (clock read 12:37:56 IST after his message).
The consultant approved the fixtures unchanged the same day and asked for four mechanical definitions first; they
are amendment 2. **When it was frozen no query had been written or run against it, and no coverage figure of any
kind had been seen.** From here nothing is edited. A fault is recorded as a dated amendment at the end, and both
results are kept.

**Stamps corrected at the freeze.** Earlier copies of this file carried the times 12:40, 13:05 and 13:20. Those were
written ahead of the clock. The true order, bounded by the operator's message clocks: first written between 12:27
and 12:31; amendment 1 between 12:31 and 12:33; amendment 2 between 12:33 and 12:37. The text of the rule did not
change between amendment 2 and the freeze.

**Amendment 1 (before any query or result).** The day range is corrected for NIFTY: NIFTY 27 Nov and 30 Nov are
control days of the NIFTY expiry of 1 Dec in the expiry quote study and are reserved, so NIFTY ends 2026-11-26.
Source: the frozen pre-registration, section 3; `engine_q1r_reserved_days_and_tape_2026-12-11.md`.

**Amendment 2 (before any query or result; the consultant's four points and one addition):**
1. **E2** is the immediately following actual expiry of the index, not "the next one captured" (section 2, step 3).
2. **Several runs in one mark:** the earliest is used, and all legs come from that one run (section 3).
3. **Marks** are strictly before the contract's stop; the time-left buckets have exact bounds (sections 3 and 4).
4. **Denominators:** completeness is reported both over formed fixtures and over all eligible fixture-days
   (section 4).
5. **Added:** the number of trading days left out because no valid anchor run existed (section 4).

**Purpose.** To measure whether a fixed multi-leg position has a complete, usable price path in the 5-minute chain
snapshots. These are measurement fixtures. They are not strategies, and nothing here is tuned to make them price well.

## 1. Data

- **Table:** `option_chain_snapshots` (bid, ask, strike, option type, expiry, spot, run id, time).
- **Days:** every trading day from 2026-08-24 to **2026-11-26 inclusive for NIFTY** and to **2026-11-30 inclusive
  for SENSEX**. Every later day, and NIFTY 27 and 30 Nov, are excluded (reserved for the expiry quote study, or
  inside its window).
- **Indices:** NIFTY and SENSEX, each measured separately.

## 2. How the instruments are selected (per index, per day)

1. **Anchor run:** the earliest chain run of the day whose time is at or after 09:15 IST and whose spot is above 0.
   A trading day with no such run has no fixtures; it is counted (section 4).
2. **Reference spot S0:** the spot stored on the anchor run.
3. **Expiries.**
   - **The index's expiry list** is the ordered set of dates that appear as the front (nearest) expiry of that index
     on any day in the table. Every actual expiry is the front expiry on its own last day, and the front expiry is
     always captured, so this list is the exchange's sequence of expiries as far as the table can show it. Reading
     the dates in this list is a calendar read; no price is involved.
   - **E1** is the first date in that list on or after the day.
   - **E2** is the next date in that list after E1. It is the immediately following actual expiry, whether or not
     the anchor run captured it.
4. **Strike step:** the smallest positive difference between adjacent listed strikes of that expiry within 2 % of S0
   on the anchor run. It is stored with the result.
5. **Centre strike K0:** the listed strike of that expiry nearest to S0. A tie goes to the lower strike.
6. **Fixtures, for each of E1 and E2:**

   | Fixture | Legs |
   |---|---|
   | F1 call credit spread | Short call at Kc, the listed strike nearest to S0 × 1.01 (tie to the lower). Long call at Kc + 2 steps |
   | F2 put credit spread | Short put at Kp, the listed strike nearest to S0 × 0.99 (tie to the lower). Long put at Kp − 2 steps |
   | F3 iron fly | Short call and short put at K0. Long call at K0 + 4 steps. Long put at K0 − 4 steps |

   That is 3 fixtures × 2 expiries × 2 indices: 12 eligible fixture-days per day with a valid anchor.
7. **Fixed for the day.** Strikes are never re-centred when spot moves. A new day selects again from its own anchor.
8. **No substitution, and no silent skip.** A fixture is `NOT_FORMABLE` for the day when the expiry has no rows at
   the anchor time (for E2: the following expiry was not captured), or a required strike has no row there. It is
   counted and reported. No other strike or expiry is used in its place.

The selection uses only the anchor run's spot, the expiry list and the list of strikes. It reads no bid or ask, on
the anchor run or later.

## 3. The path that is measured

- **Marks:** every 5-minute mark from the anchor run's mark onward that is **strictly before** the end of trading for
  that contract on that day. A mark at the stop itself is not a scheduled mark. The end is the session end of that
  date, or the contract's stop on its last day, both taken from the dated session rule. The engine reads the dated
  rule from the records before the query is written; it is not stated here from memory.
- **A run belongs to a mark** when its time is at or after the mark and less than 5 minutes after it.
- **One run per mark:** if several runs of the expiry fall in a mark, the **earliest** is used. A run is never chosen
  for its quotes. **All legs of a fixture are read from that one run id.**
- **Each scheduled mark gets exactly one class per formed fixture:**

  | Class | Meaning |
  |---|---|
  | `CHAIN_MISSING` | No chain run for that index and expiry in the mark |
  | `LEG_MISSING` | A run exists, but at least one leg has no row in it |
  | `UNUSABLE` | Every leg has a row, and at least one fails the usable-quote rule |
  | `COMPLETE` | Every leg has a usable quote in the same run |

- **Usable quote** (the rule already frozen for the expiry quote study): bid above 0; ask at or above bid; ask minus
  bid at most 0.20, or at most 5 % of the mid.

`NOT_FORMABLE`, `CHAIN_MISSING`, `LEG_MISSING`, `UNUSABLE` and `COMPLETE` stay five distinct outcomes in every table.

## 4. What is reported

**Population, per index:**
- trading days in the range (from the trading calendar);
- of those, days with no chain run at all, and days with runs but no valid anchor run;
- eligible fixture-days (days with a valid anchor × 6), formed fixture-days, and `NOT_FORMABLE` fixture-days, the
  last split by reason (expiry not captured; strike not listed).

**Coverage, for each index, fixture, expiry (E1 or E2) and days-to-expiry bucket (0, 1, 2–3, 4–7, 8 and over):**
- marks scheduled, and the count in each of the four mark classes;
- **the share of marks `COMPLETE`, on two denominators shown side by side:**
  - over the scheduled marks of formed fixtures;
  - over the scheduled marks of all eligible fixture-days, where every scheduled mark of a `NOT_FORMABLE`
    fixture-day counts as not complete;
- the longest run of consecutive scheduled marks that are not `COMPLETE`, over all days and as a per-day median;
- the count of fixture-days with every scheduled mark `COMPLETE`.

**The same counts by time left to the end of trading,** where T is the minutes from the mark to the end. The buckets
do not overlap:

| Bucket | Bounds |
|---|---|
| Over 3 hours | T > 180 |
| 1 to 3 hours | 60 < T ≤ 180 |
| 30 to 60 minutes | 30 < T ≤ 60 |
| Last 30 minutes | 0 < T ≤ 30 |

No price, spread value or strike is output. Only counts and shares.

## 5. How this meets the consultant's conditions

| Condition | How |
|---|---|
| Reproducible | Every step is a deterministic function of stored data: earliest run at or after 09:15 with a positive spot; the expiry list; nearest listed strike with ties to the lower; step from the listed grid; earliest run in each mark |
| Representative | Two two-leg spreads (one on each side) and one four-leg fly, on the front and the following expiry, with widths fixed here (2 steps; wings 4 steps) |
| No selection bias | Selection reads no bid or ask. A fixture is never replaced or dropped; an unformable one is counted, with its reason |
| Complete-path measurement | All legs must be usable in the same run. The five outcomes are counted apart. The longest gap is reported. Completeness is also shown over all eligible fixture-days |

## 6. Rules about the result

- A poorly quoted fixture is a finding. It is not replaced.
- Any fixture added later is a separate, prospective measurement with its own dated rule, and is reported apart.
- **What `COMPLETE` means, and does not.** It means every leg met the predeclared quote rule in one snapshot. It does
  not establish that the legs could be traded together at those prices. The quote rule allows a spread of up to four
  ticks even where that is a large share of a low-priced option's value. **No result of M2 is to be described as
  evidence of executable strategy economics.**

## 7. Known limits, stated before the run

- All quotes of a chain run share one timestamp; legs are simultaneous to the snapshot, not to a trade.
- Whether the following expiry (E2) was captured throughout the span is not known. Where it was not, the E2
  fixtures are `NOT_FORMABLE`, and the all-eligible denominator shows the cost.
- The expiry list comes from the table. An expiry on a day with no chain run at all would be missing from it; the
  population counts show such days.
- Widths in steps mean different distances in points on the two indices, and across expiries if the listed grid
  differs. The stored step makes that visible.
- The 1 % offset for the spreads and the widths are the engine's choice of a plain, typical shape. They are not
  derived from anything and are not claimed to be optimal or standard.

## Amendments after the freeze

None.
