<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_brief_addendum1_2026-12-16.md -->

# Margin lane: addendum 1 to the opening brief

Written Wed 16 Dec 2026, 07:40 IST, by the margin lane, on the operator's instruction of 07:34 IST. It adds to `claude/engine_to_margin_lane_brief_2026-12-13.md` and replaces nothing in it. It comes from the operator's two questions of 07:32 IST: does margin rise on expiry day, and does it differ for further expiries.

## A1. Expiry day: three effects, not one

The brief lists only the first.

1. **An extra 2 % extreme loss margin (ELM)** on every short index option on its own expiry day (SEBI, in force from 20 Nov 2024). This is in brief §3.
2. **No calendar offset on expiry day.** For index derivatives, a contract expiring that day gets no offset against other expiries (SEBI master circular, ch. 5, cl. 1.2.7). The worst-case loss of the expiring contracts is computed apart from the rest of the portfolio. Not in the brief.
3. **Each index has its own expiry day** (NIFTY Tuesday, SENSEX Thursday). Effects 1 and 2 apply only to positions in the index that expires that day.

**To verify (sources disagree):** is the extra 2 % taken on the underlying's value or on the strike's value? A broker help page uses underlying × lot size; a broker article uses strike × lot size. The lane settles this from the clearing corporation's circular, not from a broker page.

## A2. Further expiries: SPAN differs, ELM mostly does not

- **ELM per NSE's rule:** 2 % of notional for index options; 3 % for strikes more than 10 % out of the money from the previous close; 5.25 % for residual maturity above 9 months. So a weekly, the next weekly and the monthly all carry 2 % unless deep out of the money. Verify against the per-contract ELM file (A4), not this table.
- **SPAN differs by expiry.** It reprices each contract under the scenarios. More time left means more time value and more volatility exposure, and so larger scenario losses at the same distance from spot. The 13 Dec snapshots are both nearest-expiry. They don't stand in for further-out positions, even roughly.
- **Correction (16 Dec 2026, from the first real-file run):** "larger scenario losses" holds for naked shorts, not for credit spreads. A further-expiry spread at the same distance showed lower SPAN, because its current value already holds more premium. See `margin_stage1_2_record_2026-12-16.md`.

## A3. Added acceptance cases (Task 2), on each exchange

Beside the brief's three current-week cases:

| # | Portfolio | Day | Checks |
|---|---|---|---|
| A3.1 | Put credit spread, next week's expiry | ordinary day | SPAN by expiry |
| A3.2 | Put credit spread, monthly expiry | ordinary day | SPAN by expiry |
| A3.3 | Put credit spread, current week | **its expiry day, morning** | extra 2 % ELM; strike or underlying base |
| A3.4 | Short this week, long next week, same strike | **expiry day of the short** | calendar offset withdrawn |
| A3.5 | Short strike more than 10 % out of the money | ordinary day | 3 % ELM |

## A4. Task 1 question 3 has a candidate answer

NSE Clearing publishes a daily per-contract ELM file, `F_AEL_OPT_CONTRACTS_DDMMYYYY.CSV`. From 9 Jun 2026 it lists every index and stock contract, futures included, with that date's ELM percentage (NCL circular 070/2025, ref NCL/CMPT/74569, 5 Jun 2026). Still open: whether it can be downloaded publicly for past dates, and what BSE/ICCL publishes in its place.

## A5. For the engine, meanwhile

Every replay day that is the expiry day of the position's own index is flagged in the December-margin column. On those days the snapshot understates margin by at least the extra 2 % ELM. Ordinary days on a next-week or monthly position are flagged too, because the snapshot is nearest-expiry only.
