<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_m1_coverage_result_2026-12-11.md -->
# Measurement M1: leg-level usable-quote coverage of the option chain (result, Fri 2026-12-11)

**Run** by the operator in the SQL editor, results pasted 16:13 IST. **Written** by the engine lane the same hour.
Tag: S0. It is the first-pass diagnostic for the Premium Evolution contract (SC-3). The structure-level pass (M2,
specification frozen 12:37 IST) has not been run.

## What was measured

- **Table:** `option_chain_snapshots`. **Rows:** every option leg row with spot above 0, 09:15 to 15:39 IST.
- **Days:** 2026-08-24 to 2026-11-26 for NIFTY, to 2026-11-30 for SENSEX. No reserved day of the expiry quote study.
- **Usable quote:** bid above 0; ask at or above bid; spread at most 0.20 or at most 5 % of the mid.
- **Grouped by** days to expiry, distance of the strike from spot, and time of day. The session in this period ended
  at 15:40 (dated stop table), so 15:30–15:39 is its own bucket.
- **Output:** counts and shares only. 240 groups per index. The query text is in the chat record of 11 Dec 16:07.

## Result: share of leg rows with a usable quote, 09:15 to 15:29

Each cell is the lowest and highest of the seven time buckets from 09:15 to 15:29.

**NIFTY**

| Days to expiry | 0–0.5 % | 0.5–1 % | 1–2 % | 2–3 % | 3–5 % |
|---|---|---|---|---|---|
| 0 | 100 | 100 | 99.4–100 | 97.5–100 | 85.2–95.3 |
| 1 | 100 | 100 | 99.7–100 | 97.1–100 | 87.7–96.4 |
| 2–3 | 100 | 100 | 100 | 97.9–100 | 84.7–95.4 |
| 4–7 | 100 | 99.9–100 | 99.5–100 | 96.8–99.2 | 86.8–95.8 |
| 8 and over | 99.9–100 | 99.4–100 | 98.3–99.8 | 96.3–99.8 | 91.0–98.4 |

**SENSEX**

| Days to expiry | 0–0.5 % | 0.5–1 % | 1–2 % | 2–3 % | 3–5 % |
|---|---|---|---|---|---|
| 0 | 99.8–100 | 99.3–100 | 97.0–99.3 | 83.3–89.3 | 62.1–72.5 |
| 1 | 99.9–100 | 99.2–100 | 93.9–99.4 | 80.3–90.2 | 61.3–71.1 |
| 2–3 | 99.9–100 | 99.4–100 | 94.6–98.9 | 75.5–84.3 | 55.5–64.4 |
| 4–7 | 95.1–96.2 | 93.0–95.4 | 87.9–93.6 | 64.8–77.5 | 37.8–53.3 |
| 8 and over | 90.9–97.3 | 86.2–95.0 | 75.1–89.8 | 44.0–61.4 | 9.2–18.0 |

**Beyond 5 % of spot:** 19 to 35 % on NIFTY; 1 to 34 % on SENSEX.

## The last interval, 15:30 to 15:39

| | 0–0.5 % | 0.5–1 % | 1–2 % | 2–3 % | 3–5 % |
|---|---|---|---|---|---|
| NIFTY, expiry day | 64.8 | 71.1 | 74.4 | 65.1 | 54.3 |
| NIFTY, other days | 100 | 100 | 99.8–100 | 99.0–100 | 94.2–97.7 |
| SENSEX, expiry day | 77.4 | 81.1 | 76.9 | 59.3 | 39.8 |
| SENSEX, other days | 96.2–100 | 94.5–100 | 88.2–98.9 | 59.1–88.9 | 17.9–71.2 |

## What it shows

1. **NIFTY:** within 3 % of spot, nearly every leg row has a usable quote at every time of day and every distance to
   expiry, up to 15:29. Between 3 and 5 % it is 85 to 98 %.
2. **SENSEX is thinner, and it thins faster with distance and with time to expiry.** Within 1 % of spot and up to 3
   days to expiry it matches NIFTY. At 2–3 % it is 75 to 90 %. With 8 or more days to expiry it falls to 44–61 % at
   2–3 % and 9–18 % at 3–5 %.
3. **The first 45 minutes are the weakest part of the ordinary day** in almost every cell.
4. **On expiry day the last ten minutes are much worse** on both indices (54 to 81 % within 3 %). On other days the
   last interval is like the rest of the day. So the late interval is a real part of the session in this period, and
   leaving it out, as the first query did, would have hidden the expiry-day drop.
5. **Far strikes are mostly unusable** on both indices. An instrument more than 5 % from spot cannot be priced from
   this table on most cycles.

## What it does not show

- **Whether a multi-leg structure has a complete path.** A cell at 99 % per leg can still leave a four-leg structure
  incomplete more often. M2 measures that.
- **Missing rows and missing cycles.** This counts rows that exist. A leg with no row, or a cycle with no run, is not
  in the denominator.
- **Executable prices.** A usable quote is a quote that passed a spread rule in a snapshot. The rule allows up to
  four ticks, which is a large share of a low-priced option.
- **Calls and puts apart, or in-the-money and out-of-the-money apart.** Distance is unsigned here.
- **The reserved period.** Nothing from 27 Nov (NIFTY) or 1 Dec (SENSEX) onward was read.

## Effect on the design

- **SC-3 on indicative quotes looks workable for NIFTY within 5 % of spot, and for SENSEX within about 2 % and up to
  a week to expiry.** That is a statement about single legs. It is not yet a readiness verdict; the verdict waits
  for M2.
- **Operator-named instruments (v0.3):** the engine should warn at selection when the named instrument sits in a cell
  with low coverage (for example SENSEX beyond 3 %, or the next-but-one expiry), using this table.
- **The M2 fixtures** (1 % out-of-the-money spreads 2 steps wide; an at-the-money fly with wings 4 steps out) sit in
  cells that are well covered per leg on NIFTY and, for the front expiry, on SENSEX. The following expiry on SENSEX
  (8 or more days) is where a shortfall is most likely to appear. This is noted before M2 runs and changes nothing
  in the frozen specification.
