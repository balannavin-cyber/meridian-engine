<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_ENTRY1_decision_principles_v0.2_DRAFT_2026-12-19.md -->

# ENTRY-1 decision principles, v0.2 DRAFT for review

Engine lane, Sat 19 Dec 2026, 10:06 IST. **Draft. Not frozen. Not applied.** Replaces v0.1 after the consultant's review of 19 Dec and the coverage in register addendum 40. Written with no row of the sheet seen and no result joined. The operator freezes the final text.

**What ENTRY-1 is for.** MERIDIAN TRADE harvests premium inside bounded risk. It does not forecast direction. ENTRY-1 asks one thing: does MERIDIAN's read choose better premium-selling entries than selling both sides blind?

**Stated limits.** The engine and the operator know how these 13 weeks ended. This is exploratory work on used weeks, not a blind test; forward weeks are the clean test. Exposure readings are modelled from open interest and do not show who traded.

## 1. Order of the decision

1. Can the market be read? If not: **flat (cannot read)**.
2. Is there a lean, confirmed by two families of evidence?
3. Is the lean still standing at 09:50?
4. Is the environment suitable for selling premium?
5. Does the premium on the safe side pay?
6. Then: call spread, put spread, or flat. **Flat is the default. There is no two-sided entry in ENTRY-1** (section 7).

## 2. Can it be read

Needed at the entry: five-session return, price at 09:50 against the previous close, net gamma sign, implied against realised. If any two are LATE, LEFT OUT, MISSING or UNKNOWN: **flat (cannot read)**. These entries are reported apart from chosen flats.

## 3. The lean: three families, each says UP, DOWN or nothing

| Family | Says DOWN | Says UP | Says nothing |
|---|---|---|---|
| **Price** (five-session return; place in the 10-session range) | return down, and price not in the top third of the range | return up, and price not in the bottom third | the two disagree, or the return is missing |
| **Positioning** (futures, four cases; basis change) | short build, unless basis is rising. Long unwinding only if basis is falling | long build, unless basis is falling. Short covering only if basis is rising | anything else, including futures unknown |
| **Participation** (breadth regime at the read) | bearish | bullish | neutral or missing |

- Short build and long build are positions being opened: they count on their own. Long unwinding and short covering are positions being closed: weaker, so they count only when basis agrees.
- The futures reading compares the same contract on the last two completed sessions, so a roll is not read as liquidation. It is one session old at the entry; section 4 is the check on that.
- No size thresholds: direction by sign. The raw changes are kept on the sheet. This is a known weakness; a tiny move counts as a move.
- **A lean exists** when two families say the same thing and the third does not say the opposite. Otherwise the entry is one of:
  - **Contested:** families point opposite ways.
  - **No evidence of a lean:** fewer than two families speak.
- Put OI with IV, the opening gap and VIX change are **not** votes.

## 4. Is the lean still standing at 09:50

- A DOWN lean is **overturned** if price at 09:50 is above the previous close **and** above the day's first price. The mirror for UP.
- An overturned lean is treated as **contested**.
- Breadth's first reading of the morning and VIX change are kept on the sheet as context, not as tests.

## 5. Environment for selling premium

- **Implied below realised:** the market has been moving more than the premium pays for. **Flat.** No exception.
- **Net gamma negative:** recorded as a warning on the entry. It does not block a single safe-side spread. It will be reported apart, because its job is to mark the few dangerous cases.
- Positive modelled net gamma is consistent with dampened moves; it does not prove dealers are hedging that way. Implied above past realised does not prove the premium covers what comes next.

## 6. Does the premium pay

For the candidate side's 0.30-delta spread at the entry quotes: credit as a share of width.

- Compared with the **median of earlier entries only**, same index, same number of sessions left. Nothing later than the entry is used.
- With fewer than three earlier entries of that kind, the test is **not yet available**: the entry is allowed and marked. Results are reported with and without marked entries.
- Distance in expected moves is kept on the sheet but is not a test: at a fixed 0.30 delta it is close to the same number by construction.

## 7. The decision

| Read | Decision |
|---|---|
| Cannot read | Flat (cannot read) |
| Implied below realised | Flat (not paid) |
| DOWN lean, standing, call side passes section 6 | **Call spread only** |
| UP lean, standing, put side passes section 6 | **Put spread only** |
| Lean standing, safe side fails section 6 | Flat (premium too thin) |
| Contested, or lean overturned | Flat (contested) |
| No evidence of a lean | Flat (no lean) |

- A put spread is never sold into a standing DOWN lean. A call spread is never sold into a standing UP lean.
- **Why no two-sided entry.** No lean is not evidence of a balanced market. A two-sided position needs positive evidence of balance, and for these weeks there is no tape and walls exist for half the period only. "No lean" entries are counted and their blind-baseline result is reported, so the cost of staying out is visible.

## 8. Held fixed

Strike (0.30 delta), width (1 % of spot), size (one lot), the 2 x stop and the 13:30 expiry-day close. They are controls here, so that only the entry choice changes. The stop research (S0 to S4) is not replaced by this.

## 9. What is reported when it is applied

1. The classification of all 92 entries, hashed **before** any result is joined.
2. Counts of each decision and each flat reason, by index, month, expiry week and sessions left. The 92 entries are about 26 index-weeks, not 92 independent events.
3. Results of positions taken, against three comparators on the same entries: both sides blind, calls only always, puts only always.
4. Results of positions **not** taken, by flat reason.
5. Each section alone, so it is visible which one decides.
6. The four questions: does it avoid damaging positions; does it keep a fair share of the profitable ones; does it improve rupees per unit of margin on what is taken; does that hold across weeks, months and both indices. A higher win rate alone answers none of them.
