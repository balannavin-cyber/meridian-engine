<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_q1r_access_record_2026-12-05.md -->
# Engine lane: accesses to Q1-R sample days, 1 to 5 Dec 2026 (for the expiry lane's register)

**Written:** Sat 2026-12-05 about 05:35 IST, engine session S109 (the first copy carried 05:45, a stamp written ahead of the clock; corrected 05:41). **Why:** the frozen Q1-R pre-registration (`claude/expiry/expiry_q1r_prereg_FROZEN_2026-12-03.md`, section 7) allows no interim read of any kind. The engine chat read sample days this week without checking that rule first. This lists every such read the engine can identify, what was asked and what came back. Whether any day's eligibility changes is the expiry lane's to record; the engine changes nothing in the frozen text.

**Which days are in the sample** (from the frozen text, section 3: expiry days from 2026-12-01, and as controls the two sessions before each expiry day with the same front expiry):

| Day | NIFTY | SENSEX |
|---|---|---|
| Tue 1 Dec | expiry day (confirmatory) | control for 3 Dec |
| Wed 2 Dec | not in sample | control for 3 Dec |
| Thu 3 Dec | not in sample | expiry day (confirmatory) |
| Fri 4 Dec | control for 8 Dec | not in sample |

## 1. Reads of option quotes (the study's own source, `option_chain_snapshots`)

These are the two the consultant's ruling names. No price, gamma, pin or outcome was returned by either.

**1.1 Sat 5 Dec 05:15 IST. NIFTY, Tue 1 Dec (expiry day).** Run by the operator in the SQL editor at the engine's request.

```sql
with legs as (
  select run_id, ts, spot, strike, option_type, bid, ask,
         (bid > 0 and ask >= bid and ((ask - bid) <= 0.05 * (ask + bid) / 2 or (ask - bid) <= 4 * 0.05)) as usable
    from public.option_chain_snapshots
   where symbol = 'NIFTY' and expiry_date = date '2026-12-01'
     and ts >= '2026-12-01 09:15+05:30' and ts < '2026-12-01 15:45+05:30'
), atm as (
  select distinct on (run_id) run_id, ts, strike
    from legs order by run_id, abs(strike - spot), strike
), r as (
  select a.run_id, a.ts,
         bool_or(l.usable) filter (where l.option_type = 'CE') as ce_ok,
         bool_or(l.usable) filter (where l.option_type = 'PE') as pe_ok
    from atm a join legs l on l.run_id = a.run_id and l.strike = a.strike
   group by 1, 2
)
select count(*) as runs,
       count(*) filter (where ce_ok and pe_ok) as runs_both_atm_legs_usable,
       count(*) filter (where (ts at time zone 'Asia/Kolkata')::time >= time '15:00') as runs_from_1500,
       count(*) filter (where ce_ok and pe_ok and (ts at time zone 'Asia/Kolkata')::time >= time '15:00') as usable_from_1500,
       min((ts at time zone 'Asia/Kolkata')::time) as first_ist, max((ts at time zone 'Asia/Kolkata')::time) as last_ist
from r;
```

Returned, in full: `runs 78, runs_both_atm_legs_usable 76, runs_from_1500 9, usable_from_1500 7, first_ist 09:15:04.681019, last_ist 15:40:05.686575`.

What this discloses: on that expiry day, how many runs had a usable two-sided quote on both legs at the strike nearest spot, under the study's own quote filter. That is a quantity of the kind Q1-R reports in its filter table (section 4), for one strike per run. It was since repeated in the note to the consultant (`claude/engine_note_consultant_h1b_2026-12-05.md`, section 4.2).

**1.2 Sat 5 Dec 05:12 IST. NIFTY, the latest stored run, which is Fri 4 Dec 15:40 IST (a control day).**

```sql
with lr as (select run_id from public.option_chain_snapshots where symbol = 'NIFTY' order by ts desc limit 1)
select count(*) as leg_rows, count(distinct o.ts) as distinct_ts, count(distinct o.created_at) as distinct_created_at,
       count(*) filter (where o.bid > 0 and o.ask >= o.bid) as rows_with_quote,
       (select array_agg(k order by k) from (select distinct jsonb_object_keys(o2.raw) as k
          from public.option_chain_snapshots o2 where o2.run_id = (select run_id from lr)) x) as raw_keys
from public.option_chain_snapshots o where o.run_id = (select run_id from lr);
```

Returned, in full: `leg_rows 516, distinct_ts 1, distinct_created_at 1, rows_with_quote 268`, and the key names inside `raw` (average_price, greeks, implied_volatility, last_price, oi, previous_close_price, previous_oi, previous_volume, security_id, top_ask_price, top_ask_quantity, top_bid_price, top_bid_quantity, volume). Key names only; no values.

**1.3 Not completed.** A wider count over every expiry day from 1 Sep (same table, runs and rows with a quote per day) was sent at 05:12 and timed out upstream. It returned nothing. Had it run it would have covered 1 and 3 Dec.

**1.4 Not an access.** `select min(ts)` per symbol on the same table returned 2026-08-24 10:00:05 UTC for both.

## 2. Other engine reads of sample days (not the study's source; counts, hashes and timings)

The frozen text already notes that the engine's run lists read 1 Dec "for counts, view hashes, checker pass and fail counts and timings only". The same kind of read was repeated and extended. None returns a price, gamma or pin.

| When (IST) | What | Days touched |
|---|---|---|
| 1 to 4 Dec | Gamma V2 status counts from the runner log; V1 and V2 run counts per symbol per day | 1, 2, 3 Dec |
| 4 Dec | `tape_live_*` rows per 5-minute mark (min, median, max per symbol) | 30 Nov to 4 Dec |
| 5 Dec 04:40 | V1 and V2 run counts; V1 checker rows by status and day; V2 checker sweep and its pass counts; gamma step duration percentiles | 2 Dec, and 23 Nov to 4 Dec for the checker |
| 5 Dec 04:52 | `gex_strike_v2`: runs, and strikes per run (min, median, max), expiries per run | 1 to 4 Dec |
| 4 to 5 Dec | Contract monitor, print-only, at the 4 Dec 15:05 IST check point: product names and OK or not | 4 Dec |

## 3. Board values seen by the engine chat (vendor-gamma figures at the 4 Dec 15:40 run)

Of the same kind as the one Board screenshot the frozen text lists as "seen, disclosed, not excluded". 4 Dec is a NIFTY control day; SENSEX on 4 Dec is not in the sample.

- **4 Dec, about 18:00 IST,** operator's paste of the four pin views' latest rows: NIFTY pin strike 25,700 (`v_gex_pin_gross`), band peak 26,000 (`v_gex_strike_pin_zone`), max pain 25,700, net-peak strike 26,000 (`v_pin_board`); the SENSEX equivalents (83,500; 84,500; 83,800; 83,200).
- **4 Dec 19:02 to 5 Dec 04:16 IST,** the engine opened the Board on staging and on live to check the H1-A build. Seen for NIFTY: spot 25,698.9, pin 25,700 at 11.3 % of band gross, runner-up 25,800 at 9.7 %, lead 1.6 pts, corridor 25,500 to 26,000, flip 25,712, max pain 25,700, net gamma, the per-strike net gamma ladder, front IV 12.7 and straddle ±281. Seen for SENSEX: the same items.

These are vendor-gamma Board figures for one run of a control day. No own-solved gamma was computed or seen.

## 4. What the engine will do from here

- H1-B's replay acceptance uses days to **30 Nov** only.
- The new H1-B view will execute on 8 Dec (NIFTY, shadow) and 10 Dec (SENSEX). On 8 Dec the engine checks only that it executes: no error, a row per symbol, its duration. It does not read the figure, the status, the stability result or the walls for that day unless the expiry lane first records the day's treatment.
- 10 Dec is a SENSEX confirmatory day. If the operator switches the new corridor on, he will see that day's corridor and its status on the Board. That is the operator's use of the Board, of the kind section 3 above describes; it is listed here so the lane can record it in advance.
- Any further engine read of a day from 1 Dec is checked against section 7 of the frozen text first, and is added to this record.
