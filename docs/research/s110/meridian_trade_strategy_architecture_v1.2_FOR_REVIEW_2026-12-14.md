# MERIDIAN TRADE — Strategy Architecture v1.2 (for final review)

**Written:** Mon 14 Dec 2026, 00:44 IST (engine lane, S110). **Replaces:** v1.1 of the same date (kept; superseded).
**New in v1.2 (operator, 14 Dec 00:39 to 00:44):** strikes selected on our own delta; return on December margin shown with a note; **the read sheet** (section 3): every parameter MERIDIAN computes is read against the others, not two at a time.
**Status:** not frozen. No build and no P&L run until it is. Replay on stored history only; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

## 1. Architecture (approved in principle)

MERIDIAN market intelligence → market state → position selection → campaign management → portfolio accounting. A campaign is one index and one weekly expiry. Time in the cycle is **sessions remaining after the entry session** (4, 3, 2, 1). Expiry day is 0 and is outside the first study.

A market state gives **eligibility**, not an instruction. Premium, risk and strike must each pass on their own.

## 2. Market intelligence inventory

| Dimension | MERIDIAN definition | Stored source | Replay history | Known at decision time by |
|---|---|---|---|---|
| Gamma sign, flip | Net gamma of the front expiry and its share of gross; flip level | `gamma_metrics` | from 24 Aug 2026; extension to 25 May to be investigated (section 7) | row stored-at time |
| Walls | Largest put OI and call OI strikes inside the sigma band (1.5) around spot; expiry-day window per ADR-034 | `v_gex_strike_walls`; kept in `gex_cycle_history` | from 5 Oct 2026; from 25 May if rebuilt from `gex_strike_snapshots` | row stored-at time |
| Corridor | The pair put wall to call wall with a four-valued state (inside, above call wall, below put wall, undefined). A property of the two walls. About 30 % of runs sit outside it | same | same | same |
| Pin | Gross pin: strike with the largest share of gross gamma, its lead over the runner-up, cycles held | rebuilt from `gex_strike_snapshots` | from 25 May 2026 | snapshot stored-at time |
| Max pain | Strike of least option-holder payout | `gex_pin_maxpain_history` | span to be read | row stored-at time |
| OI change | Call and put OI against the session's pre-open row, per strike and in total | `option_chain_snapshots` | from 24 Aug 2026 | chain row stored-at time |
| DEX | OI × delta × spot ÷ 1e7 per strike; call, put and net; flow since the pre-open against the book | views are newest-session only; rebuilt from `option_chain_snapshots` | from 24 Aug 2026 if rebuilt | chain row stored-at time |
| Zero-delta level | Spot at which the repriced front book carries zero net delta | view is latest only; rebuildable | to be established | chain row stored-at time |
| Delta drift | Change of the book's delta per day and per volatility point | view is latest only; needs a measurable rate; not computed on expiry day | to be established | chain row stored-at time |
| Volatility surface | Front ATM IV; put skew (IV about 2 % below the forward minus ATM); call skew; front minus next-expiry ATM IV; each one's change since the cycle's first session; VIX | views are latest only; rebuilt from `option_chain_snapshots`; VIX in `gamma_metrics` | from 24 Aug 2026 | chain row stored-at time |
| Expected move | (ATM call mid + put mid) ÷ 0.798, to the front expiry | `option_chain_snapshots` quotes | from 24 Aug 2026 | chain row stored-at time |
| Realised movement | From 5-minute spot bars | `market_spot_snapshots` | long | bar time |
| Futures OI, basis | Official end-of-day OI with the day's price change; basis | `futures_oi_eod`; futures snapshots | from 1 Sep 2026 | **last completed session only** |
| Tape | Label at the wall | tape tables | **not available for replay** | **not usable live until `written_at` is verified** |

Caveats that travel with every use: the vendor delta fails put-call parity, so the DEX **sign** is read and its size is indicative; OI with no delta is a gap, never zero; SENSEX 25, 28 and 29 Sep carry inflated DEX from untraded legs; the earlier P1 test found the day's high and low no closer to the walls than to random strikes (n = 85, NIFTY); the first futures test did not detect its effect. Every rebuilt quantity must match its live view on a free day before use.

## 3. The read sheet: five questions, every parameter

Each parameter has a direction stated here, before any run. Directions are the engine's reading and are **for the operator to mark** before freeze.

| Question | Parameters | Supports selling puts | Against |
|---|---|---|---|
| **Q1. Who is building, and which way?** | Put OI change with put IV change; DEX flow against the book; futures OI with price (last session); basis (last session); tape (absent in replay) | Put OI up with put IV down; DEX flow positive; futures price up with OI up; basis not falling | Put OI up with put IV up; DEX flow negative; futures price down with OI up; basis falling |
| **Q2. Will a move be damped or amplified?** | Net gamma sign and share of gross; spot against the flip in expected moves | Positive gamma; spot above the flip | Negative gamma; spot below the flip |
| **Q3. Where are the levels, and are they holding?** | Put wall and OI at it; corridor state; pin, lead and cycles held; max pain | Put wall below spot, stable, OI at it not falling; spot inside the corridor; pin at or above spot | OI at the put wall falling; spot below the put wall; pin below spot |
| **Q4. Is the premium worth the risk?** | Front ATM IV against realised movement; front against next expiry; VIX change; put skew | IV above realised; front IV below next expiry; VIX not rising | IV below realised; front IV above next expiry; VIX rising |
| **Q5. What pushes the market if nothing new happens?** | Delta drift per day; position of pin and max pain against spot | Drift is buying pressure; pin and max pain at or above spot | Drift is selling pressure; pin and max pain below spot |

**Recorded with no stated direction** (shown on every ledger row, no vote): the zero-delta level, put skew level, call wall distance, gamma's change with time and with volatility, concentration of gross gamma. A direction can be added by ruling.

**How the questions vote.** Each parameter with a direction reads for, against or unknown (missing, stale, or not stored by the decision time). A question's vote is the majority of its parameters; a tie, or none available, is unknown. Equal weight. Nothing is fitted. The ledger records all five votes and every parameter reading on every entry.

**How the lines read against each other.** A single line never decides. "Put OI up with put IV down" suggests puts are being written; it is confirmed when Q2, Q3 and the futures lines agree, weakened when futures show fresh shorts, and overridden when gamma is negative near the flip. The read is how many questions agree and which one disagrees.

**Thresholds still to state before freeze** (sign-based wherever possible): the window for realised movement (proposed: the last 5 completed sessions); "OI at the put wall falling" (proposed: lower than at the same cycle one session earlier); "VIX rising" and "basis falling" (proposed: against the previous session's close).

## 4. Market state (first study: mutually exclusive, tested in this order)

| Order | State | Rule | Effect |
|---|---|---|---|
| 1 | Unknown | a base-rule read is missing, stale, or not stored by the decision time | not eligible |
| 2 | Supported | **base rule:** spot above flip; net gamma positive; put wall valid, below spot, and stable | put-credit-spread candidate |
| 3 | Unsupported | base-rule reads present and at least one condition false | no short-put candidate |
| — | Neutral / contained | reserved for the later condor study | — |

- **Stable wall:** the same put-wall strike on six consecutive scheduled 5-minute observations; all six valid; a missing observation resets the count; the latest stored by the decision time.
- An unstable wall means only that Supported is not met. It is not a bearish signal.
- The base rule is the core of Q2 and Q3. The rest of the read sheet is tested on top of it (E4) and enters the eligibility rule only on evidence.

## 5. Position selection

Put credit spread, front expiry, one lot, entry at 10:00 (window to 10:30) on the entry session. Width fixed at 1 % of spot in this study only, to isolate the short strike.

| Method | Primary | Sensitivity only |
|---|---|---|
| Distance below spot | 1.0 % | 0.5 %, 1.5 % |
| Delta (operator, 14 Dec) | **0.30** | **0.35, 0.40** (values above 0.30 to be confirmed) |
| Wall | first listed strike below the put wall | — |

**Delta used (operator, 14 Dec):** our own, computed from each strike's stored IV by Black-Scholes. The vendor delta is printed beside it. The short strike is the listed strike whose own delta is nearest the target.

**Ladder printed for every candidate:** credit; credit as a share of maximum loss; own delta and vendor delta; distance from spot; distance from the wall; distance in expected moves; maximum loss; expected move to expiry.

**Minimum credit:** not set yet. Read PA-1 comes first; the threshold is fixed before any P&L run.

## 6. Sequence of work (each registered before it runs)

| Step | Question | Scope |
|---|---|---|
| PA-1 | How is credit ÷ maximum loss distributed by sessions remaining and strike method? | counts and distribution only; no outcomes |
| E1 | How does the premium opportunity change through the cycle? | 4 entry times × 3 distances |
| E2 | Does delta selection improve on distance? | 0.30 delta against 1 % distance, same entry times |
| E3 | Does the put wall improve strike selection? | first strike below the wall against a matched control |
| E4 | Does the MERIDIAN read improve results? | (a) base rule against unfiltered; (b) each of Q1, Q4, Q5 and the rest of Q2 and Q3 added one at a time; (c) the count of questions in agreement |

E1 to E4 hold to the planned close with the existing 2x risk exit. This is an **entry-selection** study; it does not validate campaign management. No winner is declared on highest P&L; all results are kept. A parameter that does not separate good entries from bad stays on the Board as description, and that is recorded.

**Honest size:** about 13 weekly cycles per index. Entries inside one week are not independent. E4 tests five questions on that sample, so its results are leads to confirm on new weeks, not findings.

**Open point on E3 for the consultant.** On the same day a control "at the same distance" as the wall strike is the same strike. Proposal: match each wall entry to control entries from other cycles with the same sessions remaining and the nearest distance in expected moves.

## 7. History extension (approved, two conditions)

Rebuild walls from `gex_strike_snapshots` back to 25 May 2026: (1) match the Board calculation where both exist, including tie-breaks and expiry-day rules; (2) use only rows stored by each decision time. In the same work, establish whether gamma sign and flip can be rebuilt and verified before 24 Aug. Note: 5-minute bid/ask quotes start 24 Aug 2026, so P&L history does not lengthen either way.

## 8. Accounting

Reported: result per lot; result per unit of maximum loss; **and return on the December 2026 margin snapshot, shown in its own column with this note: "margin is a December 2026 snapshot applied to earlier months; rough, not measured"** (operator, 14 Dec). No conclusion is drawn from that column. Historical exchange margin, broker add-ons and capital actually deployed remain the margin lane's task.

## 9. After the entry study

One complete put-credit-spread campaign end to end: read the sheet, assess the ladder, open, monitor, compare hold / harvest / protect / close, reassess independently for a bearish position, account. Condor and the near-pin threshold: a separate later study.

## 10. To confirm before freeze

1. Operator: the directions in section 3, and anything looked at that is missing from it.
2. Operator: delta values above 0.30 (proposed 0.35, 0.40).
3. Operator: the three proposed thresholds at the end of section 3.
4. Consultant: the E3 matched control; and the December-margin column, which the consultant asked to drop and the operator has ruled to keep with a note.
