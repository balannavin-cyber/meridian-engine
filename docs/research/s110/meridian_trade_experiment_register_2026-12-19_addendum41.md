<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum41.md -->

# MERIDIAN TRADE experiment register, addendum 41: consultant's review of the ENTRY-1 principles; evidence sheet v2 registered

Engine lane, Sat 19 Dec 2026, written 10:06 IST. Registered before the v2 read is run. No result has been joined to any sheet.

## 1. Consultant's review (relayed by the operator, 19 Dec 10:03 IST), logged as the consultant's view

| Point | Consultant | Engine |
|---|---|---|
| Futures in all four cases of price and OI | Approve; keep building apart from closing | Adopted: closing cases count only with basis agreeing |
| Put OI with IV as a vote | Remove; keep on the sheet; revisit with like-for-like intraday windows | Adopted |
| Equal votes | Group into price, positioning, participation; need two families | Adopted |
| "Is the lean live" by gap or VIX | Weak; use price at 09:50 against the close and against the open | Adopted. Note: the sheet's gap column was already price at 09:50 against the previous close, not the open; v2 adds price since the day's first reading |
| Gamma, implied against realised | Keep, with qualified wording | Adopted; "room to spare" exception removed |
| Premium test on full-sample medians | Look-ahead; pooling sessions-left is wrong | Adopted: earlier entries only, same sessions left |
| No lean permits two-sided | Reject; neutral, contested and unknown are different | Adopted: no two-sided entry in ENTRY-1; the three are reported apart |
| Safeguards 1 to 6 | | Adopted (section 3) |

The principles are redrafted as v0.2 (same folder). They are a draft until the operator freezes them in his own words.

## 2. Evidence sheet v2 (registered)

Version ENTRY-SHEET-v2, same 92 entries, same read time (09:50), same storage-time rule. Added columns, all evidence, none a result:

| Column | Meaning |
|---|---|
| fut_state | LONG_BUILD, SHORT_BUILD, LONG_UNWIND, SHORT_COVER, FLAT, UNKNOWN, MISSING: same contract, last completed session against the one before |
| fut_px_chg_pct, fut_oi_chg_pct, fut_contract, fut_reading_day | The raw changes, the contract, and the session the reading belongs to |
| since_open_pct | Price at the read against the session's first 5-minute price |
| vix_chg_pct | VIX at the read against the previous close |
| breadth_first_score | The first breadth reading of the morning |

Coverage now also shows the 10-session range (missing from addendum 40), the range by thirds, and the breadth regimes.

## 3. Safeguards

1. v1 sheets and their hashes (addendum 40) are untouched; v2 writes new files with their own hashes.
2. The seven SENSEX entries that cannot be read are reported apart from chosen flats.
3. Rules and the resulting classification are frozen and hashed before results are joined.
4. Results by expiry week and sessions left as well as index and month.
5. The 2 x stop is unchanged in ENTRY-1.

## 4. Expectations, written before the v2 read

1. The four-case futures reading has a state on at least 35 of 46 NIFTY entries (it had 12).
2. Fewer than half of the entries end with a standing lean under v0.2; most are flat. If so, the experiment is thin and that is the finding.
