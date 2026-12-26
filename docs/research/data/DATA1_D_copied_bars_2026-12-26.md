<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_D_copied_bars_2026-12-26.md -->

# Question D: Fyers copies the last bar into quiet minutes (Sat 26 Dec 2026)

Source: the raw pull files on the Local PC, all 49 expiries, 16,590,064 bars; run by the operator about 09:43 IST. Close, open interest (OI) and volume only; no database read. Git only.

## 1. Finding

**42.6 % of all pulled bars have no volume, and they are copies.** On such a bar the close and the OI are the same as one minute earlier in 99.3 % of cases or more on every expiry, and in 100.0 % (rounded) on 45 of the 49. So "there is a bar" does not mean "there was a trade".

| Index | Part A, Oct 2026 | Part B, older year | Part C, Sep 2026 |
|---|---|---|---|
| NIFTY, bars with no volume | 39.8 % | 37.8 % | 37.8 % |
| SENSEX, bars with no volume | 45.9 % | 49.9 % | 44.9 % |

By expiry it runs from 23.5 % to 87.4 %. Second cut, 26 Dec, by expiry rank:

| No volume, % of bars | front | next | month-end |
|---|---|---|---|
| NIFTY, Oct 2026 | 36.0 | 38.8 | 49.0 |
| NIFTY, older year (four weeks) | 25.3 | 43.8 | 48.7 |
| NIFTY, 31 Aug to 22 Sep | 24.4 | 41.0 | 50.6 |
| SENSEX, Oct 2026 | 31.5 | 57.4 | 80.6 |
| SENSEX, older year (four weeks) | 36.1 | 63.8 | 85.8 |
| SENSEX, 31 Aug to 22 Sep | 29.3 | 58.5 | 82.7 |

Exact counts, over 7,064,971 bars with no volume that follow another bar that day: open interest changed on 1,427 and the close on 1,682 (0.02 % each). 1,680 of the 1,682 are NIFTY in October 2026; why is not known. The second cut equals the first on all 4,348,953 rows apart from the new column (manifest sha256 `dc4fa1b0b07e216c71115bf76a45180ae3f805f2bd6f5d151d0f51498fb61a4b`).

**Engine, 26 Dec: accepted** (table change, `THIN`, G1b's minute test, the `front only` list, the blank below), with conditions A and B: plan, section 9.

**Also seen:** on minutes with volume, NIFTY's OI is unchanged 17 to 24 % of the time in Aug to Nov 2026, but 64 to 69 % in the older year; SENSEX 54 to 67 % throughout. **Reading, not proven:** in the older year, and on SENSEX, OI was refreshed about every third minute. It matters only at the scale of a few minutes.

## 2. What it changes

1. **The stamp (R5.2).** `bar_ts` proves that a row holds nothing later than its mark, but it is not an age. A new column `trade_ts` holds the last bar with volume that day, finished by the mark; empty if there was none. It is the age of the price and of the OI, because both are copied. `bar_ts` stays. SQL: `DATA1_D_trade_time_PROPOSED.sql`.
2. **`THIN`.** A leg counts as traded in the last 15 minutes only if `trade_ts` falls in them.
3. **G1a stands.** It compares OI values and reads no age. Copied minutes make its minute test harder to pass, not easier.
4. **G1b's price test at the minute is touched.** On a copied minute, the minute before holds the same price, so the leg cannot tell a right clock from a wrong one. Proposed before any comparison: the test at the minute, on price and OI, uses only legs whose Fyers bar at that minute has volume (`trade_ts` = mark less 60 seconds). The leg and side lines use all legs, as in G1a.
5. **The diagnosis of SENSEX next is weaker than it read.** "A bar in the last 5 minutes" held 99.0 % of the OI, but many of those bars are copies. Old readings may therefore explain more of the gap than the 24 % shown. The verdict does not change.

## 3. SENSEX series that lose their next-expiry part (engine ruling 4)

On every rebuilt SENSEX day before 23 Sep 2026 these carry the front expiry only, and each row is marked `front only`:

| Item | Series |
|---|---|
| DX-04 | OI change, put and call walls, corridor, max pain |
| DX-05 | DEX book, DEX flow |
| DX-06 | Gamma per strike, net, gross, sign, pin, lead, concentration |
| DX-07 | Repriced flip |

Not on the list: volatility (DX-08), which uses prices and waits for D and G5; futures; breadth.

**One consequence for the front itself.** On the first session of a new SENSEX front, "the previous session's last OI" was read while that contract was still the next expiry, so ruling 4 covers it. Default: on that session the change from the previous session is left blank and only the change since 09:20 is kept. **For the engine:** the reading in question is taken on expiry day, and SENSEX next passed on all four expiry days of October (8, 15, 22 and 29), so gate G2b could test exactly this reading if the engine wishes. Walls, corridor, max pain, gamma and DEX use the OI of the moment; G1a judged three such sessions (9, 16 and 23 October) and all three passed.

## 4. S18: does the older vendor also copy bars? No (run 26 Dec 2026)

**None of the 188,578 bars read has zero volume**, on both indices and both ranks. The older vendor leaves a quiet minute out instead of copying: a leg has 36 to 87 bars in 105 minutes. The engine's three figures:

1. **Share of zero-volume bars:** 0.0 % in all 16 cells below.
2. **Open interest on a zero-volume bar:** there are none, so none changed.
3. **Stamp:** the time of its last bar already is the time of the last trade, so `trade_ts` = `bar_ts` for this source.

Limit: four days, 09:15 to 10:59.

| Index | Day | Rank | Expiry | Legs | Bars | Bars a leg, of 105 | No volume |
|---|---|---|---|---|---|---|---|
| NIFTY | 2025-06-17 | front | 2025-06-19 | 133 | 11604 | 87.2 | 0.0 % |
| NIFTY | 2025-06-17 | next | 2025-06-26 | 224 | 12615 | 56.3 | 0.0 % |
| NIFTY | 2025-09-16 | front | 2025-09-16 | 138 | 11257 | 81.6 | 0.0 % |
| NIFTY | 2025-09-16 | next | 2025-09-23 | 134 | 9374 | 70.0 | 0.0 % |
| NIFTY | 2025-12-16 | front | 2025-12-16 | 131 | 10937 | 83.5 | 0.0 % |
| NIFTY | 2025-12-16 | next | 2025-12-23 | 126 | 9461 | 75.1 | 0.0 % |
| NIFTY | 2026-03-10 | front | 2026-03-10 | 204 | 16734 | 82.0 | 0.0 % |
| NIFTY | 2026-03-10 | next | 2026-03-17 | 195 | 14724 | 75.5 | 0.0 % |
| SENSEX | 2025-06-17 | front | 2025-06-17 | 233 | 18917 | 81.2 | 0.0 % |
| SENSEX | 2025-06-17 | next | 2025-06-24 | 150 | 7680 | 51.2 | 0.0 % |
| SENSEX | 2025-09-16 | front | 2025-09-18 | 212 | 13942 | 65.8 | 0.0 % |
| SENSEX | 2025-09-16 | next | 2025-09-25 | 104 | 4613 | 44.4 | 0.0 % |
| SENSEX | 2025-12-16 | front | 2025-12-18 | 202 | 13414 | 66.4 | 0.0 % |
| SENSEX | 2025-12-16 | next | 2025-12-24 | 114 | 5129 | 45.0 | 0.0 % |
| SENSEX | 2026-03-10 | front | 2026-03-12 | 303 | 23028 | 76.0 | 0.0 % |
| SENSEX | 2026-03-10 | next | 2026-03-19 | 144 | 5149 | 35.8 | 0.0 % |

The statement:

Four free days, 09:15 to 10:59. If `bars_per_leg_of_105` is near 105 and `no_volume_pct` is high, the older vendor fills quiet minutes too.

```sql
with days(d) as (values (date '2025-06-17'), (date '2025-09-16'), (date '2025-12-16'), (date '2026-03-10')),
b as (
  select i.symbol, d.d, o.expiry_date, o.strike, o.option_type, o.bar_ts, o.close, o.oi, coalesce(o.volume, 0) as vol,
         dense_rank() over (partition by i.symbol, d.d order by o.expiry_date) as rk
  from days d
  cross join public.instruments i
  join public.hist_option_bars_1m o
    on o.instrument_id = i.id and o.trade_date = d.d and o.expiry_date >= d.d
   and o.bar_ts >= ((d.d + time '09:15:00') at time zone 'UTC')
   and o.bar_ts <= ((d.d + time '10:59:59') at time zone 'UTC')
  where i.symbol in ('NIFTY', 'SENSEX')
), p as (
  select *, lag(close) over w as c0, lag(oi) over w as o0
  from b where rk <= 2
  window w as (partition by symbol, d, expiry_date, strike, option_type order by bar_ts)
)
select symbol, d as day, case rk when 1 then 'front' else 'next' end as expiry_rank, expiry_date,
       count(distinct (strike, option_type)) as legs, count(*) as bars,
       round(count(*)::numeric / count(distinct (strike, option_type)), 1) as bars_per_leg_of_105,
       round(100.0 * count(*) filter (where vol = 0) / count(*), 1) as no_volume_pct,
       count(*) filter (where vol = 0 and c0 is not null and close <> c0) as no_vol_price_changed,
       count(*) filter (where vol = 0 and o0 is not null and oi <> o0) as no_vol_oi_changed
from p group by 1, 2, rk, 4 order by 1, 2, rk;
```

## 5. The table as run

| Part | Index | Expiry | Bars | Bars a leg and day | No volume % | of those, close same % | OI same % | OI same %, bars with volume |
|---|---|---|---|---|---|---|---|---|
| A | NIFTY | 2026-10-06 | 139133 | 360 | 36.2 | 100.0 | 100.0 | 19.8 |
| A | NIFTY | 2026-10-13 | 452514 | 359 | 35.0 | 100.0 | 100.0 | 16.9 |
| A | NIFTY | 2026-10-19 | 572494 | 355 | 39.1 | 100.0 | 100.0 | 17.1 |
| A | NIFTY | 2026-10-27 | 1256945 | 353 | 43.4 | 100.0 | 100.0 | 20.1 |
| A | NIFTY | 2026-11-03 | 480634 | 363 | 32.2 | 99.7 | 99.8 | 17.5 |
| A | NIFTY | 2026-11-09 | 163243 | 358 | 39.3 | 99.3 | 99.5 | 21.7 |
| A | NIFTY | 2026-11-23 | 199897 | 350 | 50.8 | 99.6 | 99.7 | 23.5 |
| A | SENSEX | 2026-10-08 | 296953 | 347 | 32.4 | 100.0 | 100.0 | 62.0 |
| A | SENSEX | 2026-10-15 | 567564 | 347 | 37.2 | 100.0 | 100.0 | 61.6 |
| A | SENSEX | 2026-10-22 | 516388 | 342 | 39.7 | 100.0 | 100.0 | 61.6 |
| A | SENSEX | 2026-10-29 | 985572 | 340 | 54.4 | 100.0 | 100.0 | 60.9 |
| A | SENSEX | 2026-11-05 | 301613 | 335 | 49.7 | 100.0 | 100.0 | 60.1 |
| A | SENSEX | 2026-11-12 | 43289 | 333 | 79.1 | 100.0 | 100.0 | 54.9 |
| A | SENSEX | 2026-11-26 | 31469 | 318 | 87.4 | 100.0 | 100.0 | 53.5 |
| B1 | NIFTY | 2025-06-19 | 210120 | 360 | 23.5 | 100.0 | 100.0 | 69.1 |
| B1 | NIFTY | 2025-06-26 | 407201 | 350 | 41.5 | 100.0 | 100.0 | 64.5 |
| B1 | NIFTY | 2025-07-03 | 47061 | 285 | 35.6 | 100.0 | 100.0 | 64.4 |
| B1 | SENSEX | 2025-06-17 | 175671 | 368 | 31.4 | 100.0 | 100.0 | 66.1 |
| B1 | SENSEX | 2025-06-24 | 341822 | 326 | 38.3 | 100.0 | 99.9 | 65.6 |
| B1 | SENSEX | 2025-07-01 | 105238 | 321 | 79.6 | 100.0 | 100.0 | 60.1 |
| B2 | NIFTY | 2025-09-16 | 103172 | 358 | 27.5 | 100.0 | 100.0 | 66.9 |
| B2 | NIFTY | 2025-09-23 | 256655 | 356 | 30.1 | 100.0 | 100.0 | 65.7 |
| B2 | NIFTY | 2025-09-30 | 316686 | 357 | 50.9 | 100.0 | 100.0 | 63.7 |
| B2 | SENSEX | 2025-09-18 | 307806 | 358 | 38.1 | 100.0 | 100.0 | 66.9 |
| B2 | SENSEX | 2025-09-25 | 244613 | 342 | 52.0 | 100.0 | 100.0 | 65.2 |
| B2 | SENSEX | 2025-10-01 | 30467 | 363 | 73.3 | 100.0 | 100.0 | 62.9 |
| B3 | NIFTY | 2025-12-16 | 101376 | 359 | 27.5 | 100.0 | 100.0 | 66.3 |
| B3 | NIFTY | 2025-12-23 | 250576 | 347 | 30.4 | 100.0 | 100.0 | 65.8 |
| B3 | NIFTY | 2025-12-30 | 328012 | 311 | 51.9 | 100.0 | 100.0 | 64.1 |
| B3 | SENSEX | 2025-12-18 | 320503 | 356 | 39.7 | 100.0 | 100.0 | 67.4 |
| B3 | SENSEX | 2025-12-24 | 278380 | 337 | 54.0 | 100.0 | 100.0 | 66.5 |
| B3 | SENSEX | 2026-01-01 | 27103 | 352 | 68.8 | 100.0 | 100.0 | 58.1 |
| B4 | NIFTY | 2026-03-10 | 151920 | 359 | 23.8 | 100.0 | 100.0 | 66.0 |
| B4 | NIFTY | 2026-03-17 | 367675 | 357 | 27.0 | 100.0 | 100.0 | 65.4 |
| B4 | NIFTY | 2026-03-24 | 192752 | 299 | 46.4 | 100.0 | 100.0 | 63.9 |
| B4 | NIFTY | 2026-03-30 | 395852 | 335 | 45.9 | 100.0 | 100.0 | 63.9 |
| B4 | SENSEX | 2026-03-12 | 469975 | 361 | 36.2 | 100.0 | 100.0 | 66.2 |
| B4 | SENSEX | 2026-03-19 | 343577 | 330 | 54.9 | 100.0 | 100.0 | 63.1 |
| B4 | SENSEX | 2026-03-25 | 377072 | 324 | 83.6 | 100.0 | 100.0 | 58.5 |
| C | NIFTY | 2026-09-01 | 117527 | 356 | 32.4 | 100.0 | 100.0 | 18.5 |
| C | NIFTY | 2026-09-08 | 350883 | 359 | 25.1 | 100.0 | 100.0 | 17.5 |
| C | NIFTY | 2026-09-15 | 444266 | 363 | 28.8 | 100.0 | 100.0 | 18.7 |
| C | NIFTY | 2026-09-22 | 483280 | 359 | 32.0 | 100.0 | 100.0 | 18.5 |
| C | NIFTY | 2026-09-29 | 1045216 | 346 | 49.2 | 100.0 | 100.0 | 22.2 |
| C | SENSEX | 2026-09-03 | 264067 | 363 | 25.1 | 100.0 | 100.0 | 62.4 |
| C | SENSEX | 2026-09-10 | 483331 | 348 | 33.6 | 100.0 | 100.0 | 61.8 |
| C | SENSEX | 2026-09-17 | 495880 | 348 | 42.4 | 100.0 | 100.0 | 61.3 |
| C | SENSEX | 2026-09-24 | 642197 | 330 | 59.5 | 100.0 | 100.0 | 59.5 |
| C | SENSEX | 2026-10-01 | 104424 | 326 | 69.3 | 100.0 | 100.0 | 56.9 |
