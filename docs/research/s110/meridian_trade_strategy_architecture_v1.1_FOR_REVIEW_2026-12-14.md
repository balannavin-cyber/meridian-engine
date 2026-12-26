# MERIDIAN TRADE — Strategy Architecture v1.1 (for final review)

**Written:** Mon 14 Dec 2026, 00:28 IST (engine lane, S110). **Replaces:** `meridian_trade_strategy_architecture_v1_DRAFT_2026-12-14.md` (kept; superseded).
**Takes in:** the consultant's review of v1 (five decisions, eight mandatory corrections, the four-experiment sequence) and the operator's ruling of 14 Dec 00:27: **strike delta from 0.30 onwards**.
**Status:** not frozen. No build and no P&L run until it is. Replay on stored history only; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

## 1. Architecture (approved in principle)

MERIDIAN market intelligence → market state → position selection → campaign management → portfolio accounting. A campaign is one index and one weekly expiry. Time in the cycle is **sessions remaining after the entry session** (4, 3, 2, 1). Expiry day is 0 and is outside the first study.

A market state gives **eligibility**, not an instruction. Premium, risk and strike must each pass on their own.

## 2. Market intelligence inventory

| Dimension | MERIDIAN definition | Stored source | Cadence | Replay history | Known at decision time by |
|---|---|---|---|---|---|
| Gamma sign, flip | Net gamma of the front expiry; flip level | `gamma_metrics` | 5 min | from 24 Aug 2026; extension to 25 May to be investigated (section 6) | row stored-at time |
| Walls | Largest put OI and call OI strikes inside the sigma band (band 1.5) around spot; expiry-day window per ADR-034 | `v_gex_strike_walls` (latest run); kept in `gex_cycle_history` | 5 min | from 5 Oct 2026; from 25 May if rebuilt from `gex_strike_snapshots` | row stored-at time |
| Corridor | The pair put wall to call wall, with a four-valued state: inside, above call wall, below put wall, undefined. It is a property of the two walls, not a separate measurement. About 30 % of runs sit outside it. The earlier P1 test found the day's high and low no closer to the walls than to random strikes at the same distance (n = 85, NIFTY) | same as walls | 5 min | same as walls | same |
| Pin | Gross pin: strike with the largest share of gross gamma, with its lead over the runner-up | rebuilt from `gex_strike_snapshots` (the stored "pin leader" is a different quantity and is not used) | 5 min | from 25 May 2026 | snapshot stored-at time |
| DEX | Per strike: OI × the option's delta × spot ÷ 1e7, calls plus, puts minus; summed to call, put and net | `v_dex_standing_book` (newest session only; **no kept history**). Rebuildable from `option_chain_snapshots` | 5 min | from 24 Aug 2026 if rebuilt | chain row stored-at time |
| Volatility surface | Four measures only: front ATM IV; put skew (IV at the strike about 2 % below the forward minus ATM); call skew (the same above); front minus next-expiry ATM IV. Plus each one's change since the cycle's first session | `v_iv_term_structure`, `v_iv_surface` (latest only). Rebuildable from `option_chain_snapshots` | 5 min | from 24 Aug 2026 if rebuilt | chain row stored-at time |
| Expected move | (ATM call mid + put mid) ÷ 0.798, to the front expiry | `option_chain_snapshots` quotes | 5 min | from 24 Aug 2026 | chain row stored-at time |
| Futures OI | Official end-of-day OI | `futures_oi_eod` | daily | from 1 Sep 2026 | **last completed session only** |
| Tape | Label at the wall | tape tables | 5 min | **not available for replay** | **not usable for live decisions either until its true write time (`written_at`) is verified** |

DEX caveats that travel with every use: the vendor delta fails put-call parity, so the **sign** is read and the size is indicative; OI with no published delta is a gap, never zero; SENSEX 25, 28 and 29 Sep carry inflated figures from untraded legs. Rebuilt DEX, IV measures and walls must match the live views on a free day before use.

## 3. Market state (first study: mutually exclusive, tested in this order)

| Order | State | Rule | Effect |
|---|---|---|---|
| 1 | Unknown | any required read missing, stale, or not stored by the decision time | not eligible |
| 2 | Supported | spot above flip; net gamma positive; put wall valid, below spot, and stable | put-credit-spread candidate |
| 3 | Unsupported | all reads present and at least one Supported condition false | no short-put candidate |
| — | Neutral / contained | reserved for the later condor study | — |

- **Stable wall:** the same put-wall strike on six consecutive scheduled 5-minute observations; all six valid; a missing observation resets the count; the latest must be stored by the decision time.
- An unstable wall means only that the Supported condition is not met. It is not a bearish signal. "Put wall falling" is removed.
- DEX sign and the four volatility measures are **recorded on every ledger row but are not in the eligibility rule** in this study: no rule for them has been ruled, and inventing one now would be an arbitrary rule.

## 4. Position selection

Put credit spread, front expiry, one lot, entry at 10:00 (window to 10:30) on the entry session. Width fixed at 1 % of spot in this study only, to isolate the short strike; it is not a recommendation.

| Method | Primary | Sensitivity only |
|---|---|---|
| Distance below spot | 1.0 % | 0.5 %, 1.5 % |
| Delta (operator, 14 Dec) | **0.30** | **0.35, 0.40** — values above 0.30 to be confirmed by the operator |
| Wall | first listed strike below the put wall | — |

The consultant's 0.10, 0.15 and 0.20 are dropped from the P&L comparisons by the operator's ruling; they stay visible in the ladder.

**Which delta.** The vendor delta is known to be unreliable in size. Proposal: select on a delta computed from each strike's own stored IV by Black-Scholes, and print the vendor delta beside it. To be ruled.

**Ladder printed for every candidate:** credit; credit as a share of maximum loss; delta; distance from spot; distance from the wall; distance in expected moves; maximum loss; expected move to expiry.

**Minimum credit:** not set yet. Read PA-1 (section 5) comes first; the threshold is then fixed before any P&L run.

## 5. Sequence of work (each registered before it runs)

| Step | Question | Scope |
|---|---|---|
| PA-1 | How is credit ÷ maximum loss distributed by sessions remaining and by strike method? | counts and distribution only; no outcomes |
| E1 | How does the premium opportunity change through the cycle? | 4 entry times × 3 distances |
| E2 | Does delta selection improve on distance? | 0.30 delta against 1 % distance, same entry times |
| E3 | Does the put wall improve strike selection? | first strike below the wall against a matched control |
| E4 | Does the state filter improve results? | eligible against unfiltered positions |

E1 to E4 hold to the planned close with the existing 2x risk exit. This is an **entry-selection** study; it does not validate campaign management. No winner is declared on highest P&L; all results are kept.

**Open point on E3 for the consultant.** On the same day, a control "at the same distance" as the wall strike is the same strike. The engine's proposal: match each wall entry to control entries from **other cycles** with the same sessions remaining and the nearest distance in expected moves. The sample will be small and that will be stated.

## 6. History extension (approved, two conditions)

Rebuild walls from `gex_strike_snapshots` back to 25 May 2026: (1) match the Board calculation where both exist, including tie-breaks and expiry-day rules; (2) use only rows stored by each decision time. In the same piece of work, establish whether gamma sign and flip can be rebuilt and verified before 24 Aug; if not, the full state history still starts in August and that is stated. Note: 5-minute bid/ask quotes start 24 Aug 2026, so P&L history does not lengthen either way.

## 7. Accounting

Reported: result per lot, and result per unit of maximum loss. Not reported: any return on margin. The December margin snapshots are not used for historical claims. Historical exchange margin (NSE SPAN files and exposure margin; the BSE/ICCL equivalent), broker add-ons and capital actually deployed are the margin lane's task (`engine_to_margin_lane_brief_2026-12-13.md`, to be extended with these four distinctions).

This tightens the operator's 13 Dec ruling ("for now we will use the dec margin knowing fully well it differs"). It stands unless the operator says otherwise.

## 8. After the entry study

One complete put-credit-spread campaign end to end: read the state, assess the ladder, open, monitor, compare hold / harvest / protect / close, reassess independently for a bearish position, account. Condor and the near-pin threshold: a separate later study.

## 9. To confirm before freeze

1. Operator: delta values above 0.30 (proposed 0.35, 0.40), and which delta is used (own from IV, or vendor).
2. Operator: section 7 in place of the December-margin ruling.
3. Consultant: the E3 matched control.
