<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_OPEN1G_gamma_sign_v0.1_FOR_FREEZE_2026-12-21.md -->

# OPEN-1G: does the sign of net gamma tell when the open's direction carries? v0.1 FOR FREEZE

Engine lane, Mon 21 Dec 2026, 10:47 IST (read from the clock). Asked for by the operator at 10:45 IST. **Not frozen until the operator writes "freeze". No code written, nothing read.**

Exploratory. It adds no rule and authorises no trade. ENTRY-1, the 2 x stop and Q1-R are untouched.

## 1. Why

OPEN-1X (register addendum 94) found the first-45-minutes rule right in one half of a year and wrong in the other, on both indices. MERIDIAN's own account of when a move carries and when it fades is the sign of dealers' net gamma: negative, moves are fed; positive, moves are damped. This asks whether that reading, known before the 10:00 entry, separates the two kinds of day.

## 2. The hypothesis, with its direction fixed now

**The candle's side beats the other side by more on entries where net gamma is NEGATIVE than on entries where it is POSITIVE.**

Measure, for a set of entries: the gap an entry = (rupees of OPEN-SIDE less rupees of MIRROR) divided by the number of entries. The quantity judged is **D = gap an entry under NEGATIVE less gap an entry under POSITIVE**. The hypothesis says D is above zero.

## 3. Two periods, four cells

| Period | Entries and results | Gamma sign | Status of the period |
|---|---|---|---|
| **Year** (1 Apr 2025 to 30 Mar 2026) | `OPEN1X-entries.json` (sha256 `6e1d3344…0663b8f7`), unchanged | `hist_gamma_metrics`: the sign of net gamma at the last bar at or before 09:55 of the entry day, front expiry as stored | seen for the rule and for its two halves; not seen split by gamma |
| **Thirteen weeks** (Aug to Nov 2026) | `OPEN1-entries.json` (sha256 `3aa041fe…7a23a020`), unchanged | the stored entry sheet's net gamma sign (V2, formed at 09:50) | seen for the rule; not seen split by gamma for this rule |

09:55 and 09:50 are used, not 10:00, because gamma figures reach the database about five minutes after their run (addendum 75): what is used must have been known at the entry. An entry with no gamma sign, or UNKNOWN, is left out and counted. NIFTY and SENSEX apart: four cells (two periods by two indices).

## 4. The judgement (fixed now)

In the year only, a chance reference: D for both indices together (entries pooled, each index's gap in its own rupees), against the same D when the gamma labels are shuffled among the entries of the same index, 2,000 shuffles, seed 20261221.

| Verdict | When |
|---|---|
| **SEPARATES** | D is above zero in all four cells, **and** the year's pooled D is above the 95th percentile of its shuffles |
| **DOES NOT SEPARATE** | D is at or below zero in two or more of the four cells |
| **MIXED** | anything else, said plainly |

A cell with fewer than 15 entries in either gamma state is "too few": it counts as not above zero for SEPARATES and is not counted against in DOES NOT SEPARATE.

Shown for description only: the gap an entry in each state and cell; the count of entries in each state by half-year; whether the second half of the year (where the rule failed) was mostly positive gamma.

No other reading is tried on these periods under this text. Still untouched after it: April to early May 2026, June to August 2026, and days going forward.

## 5. Database access

One read of `hist_gamma_metrics` for the entry days of the year, after a layout probe (columns and one day's counts; no value). The thirteen weeks are read from files only. No Q1-R day is in either period. Printed: counts and rupees. A light read; it may run in market hours under the box rule as it stands.

## 6. Expectations, written before any read

1. D is above zero in at least three of the four cells.
2. The year's pooled D does not reach the 95th percentile of its shuffles.
3. So the verdict is MIXED. The engine puts SEPARATES at about one chance in five.
4. Positive gamma is the commoner state: more than half the entries in every cell.
5. The second half of the year has a larger share of positive-gamma entries than the first.

## 7. Limits

The year's gamma series is a backfill built from traded prices and stored open interest; its sign near zero is unreliable, and no band around zero is set here. The two periods measure gamma by different rules (the old series and V2). PM-1 stage 2 found no both-index lead for the gamma sign on open positions (addendum 82), which counts against this before it starts. A year already seen in halves is not unseen data.
