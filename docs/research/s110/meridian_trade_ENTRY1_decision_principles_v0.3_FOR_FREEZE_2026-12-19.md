<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_ENTRY1_decision_principles_v0.3_FOR_FREEZE_2026-12-19.md -->

# ENTRY-1 decision principles, v0.3 FOR FREEZE

Engine lane, Sat 19 Dec 2026, 10:40 IST. **Not frozen until the operator writes "freeze". Not applied.** v0.2 with the consultant's four amendments of 19 Dec 10:39 IST (missing data; "lean-aligned side"; premium test wording; comparators), which the operator adopted. Written with no row of the sheet seen and no result joined.

**What ENTRY-1 is for.** MERIDIAN TRADE harvests premium inside bounded risk. It does not forecast direction. ENTRY-1 asks one thing: does MERIDIAN's read choose better premium-selling entries than selling both sides blind?

**Stated limits.** The engine and the operator know how these 13 weeks ended. This is exploratory work on used weeks, not a blind test; forward weeks are the clean test. Exposure readings are modelled from open interest and do not show who traded.

## 1. Order of the decision

1. Can the market be read? If not: **flat (cannot read)**.
2. Is there a lean, confirmed by two families of evidence?
3. Is the lean still standing at 09:50?
4. Is the environment suitable for selling premium?
5. Is the premium on the lean-aligned side rich against earlier entries?
6. Then: call spread, put spread, or flat. **Flat is the default. There is no two-sided entry in ENTRY-1** (section 7).

## 2. Can it be read, and what each missing reading does

An entry on a day with a registered data defect, or with no run at the read time, is **flat (cannot read)**. Otherwise each missing reading (LATE, MISSING or UNKNOWN) has one outcome:

| Missing | Outcome |
|---|---|
| Five-session return | The price family says nothing |
| Place in the 10-session range | The price family says nothing |
| Futures reading | The positioning family says nothing |
| Basis change | A build still counts; unwinding and covering do not |
| Breadth regime | The participation family says nothing |
| Price at 09:50 against the previous close, or against the day's first price | The lean cannot be checked: **flat (cannot read)** |
| Implied against realised | The environment cannot be judged: **flat (cannot read)** |
| Net gamma sign | Allowed, marked **gamma unknown** |
| Entry quotes of the lean-aligned side | **Flat (cannot read)** |

## 3. The lean: three families, each says UP, DOWN or nothing

| Family | Says DOWN | Says UP | Says nothing |
|---|---|---|---|
| **Price** (five-session return; place in the 10-session range) | return down, and price not in the top third of the range | return up, and price not in the bottom third | the two disagree, or either is missing |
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
- **Net gamma negative:** recorded as a warning on the entry. It does not block a single lean-aligned spread. It will be reported apart, because its job is to mark the few dangerous cases.
- Positive modelled net gamma is consistent with dampened moves; it does not prove dealers are hedging that way. Implied above past realised does not prove the premium covers what comes next.

## 6. Is the premium rich

For the lean-aligned side's 0.30-delta spread at the entry quotes: credit as a share of width.

- Compared with the **median of earlier entries only**, same index, same side, same number of sessions left. The earlier entries are **all** baseline entries with usable quotes, whether or not these principles would have taken them. Nothing later than the entry is used.
- **RICH:** at or above that median. **THIN:** below it. **UNTESTED:** fewer than three earlier entries of that kind.
- An UNTESTED entry is allowed and marked. Results are reported with and without UNTESTED entries.
- RICH means rich against recent entries. It does not mean the premium covers the risk.
- Distance in expected moves is kept on the sheet but is not a test: at a fixed 0.30 delta it is close to the same number by construction.

## 7. The decision

| Read | Decision |
|---|---|
| Cannot read | Flat (cannot read) |
| Implied below realised | Flat (not paid) |
| DOWN lean, standing, call side RICH or UNTESTED | **Call spread only** |
| UP lean, standing, put side RICH or UNTESTED | **Put spread only** |
| Lean standing, lean-aligned side THIN | Flat (premium thin) |
| Contested, or lean overturned | Flat (contested) |
| No evidence of a lean | Flat (no lean) |

- The rows are applied from the top; the first that fits decides.
- "Lean-aligned side" is the side the lean points away from: calls on a DOWN lean, puts on an UP lean. It is not a safe side. A call spread in a falling market can be hurt by short covering or a reversal.
- A put spread is never sold into a standing DOWN lean. A call spread is never sold into a standing UP lean.
- **Why no two-sided entry in ENTRY-1.** This narrows the experiment, not MERIDIAN TRADE, which should in time tell four cases apart: bullish, bearish, range-bound, and nothing worth selling. No lean is not evidence of a balanced market. A two-sided position needs positive evidence of balance, and for these weeks there is no tape and walls exist for half the period only. "No lean" entries are counted and their blind-baseline result is reported, so the cost of staying out is visible.

## 8. Held fixed

Strike (0.30 delta), width (1 % of spot), size (one lot), the 2 x stop and the 13:30 expiry-day close. They are controls here, so that only the entry choice changes. The stop research (S0 to S4) is not replaced by this.

## 9. What is reported when it is applied

The classification of all 92 entries is written and hashed **before** any result is joined. Then:

| Comparison | What it shows |
|---|---|
| All 92 entries, a flat entry counting as zero, against both sides blind, calls only always, puts only always | The value of the whole policy |
| Only the entries taken, against the same three comparators on those entries | The value of choosing the side |
| The positions not taken, by flat reason (cannot read kept apart) | The value of staying out |
| Rupees per lakh of margin per day, on the margin of the positions actually held | Whether capital is used better, not just less |
| Largest fall from a peak, worst expiry week, sum of losing positions | Downside protection |

- Margin is each position's own exchange margin by day, as accepted from the margin lane. Offsets between overlapping positions are not modelled; this is stated with the figures.
- All of it by index, month, expiry week and sessions left. The 92 entries are about 26 index-weeks, not 92 independent events.
- Each section alone, so it is visible which one decides; negative-gamma, gamma-unknown and UNTESTED entries shown apart.
- A higher win rate alone shows nothing. Trading less is not by itself an improvement.
- No indicator, weight or threshold is added or changed after results are seen. This authorises no live trade.
