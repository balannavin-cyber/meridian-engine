# H3: after-close readings on missed days — report (9 Dec 2026)

**Lane:** FOI · **Asked by:** `claude/engine_to_futoi_2026-12-09.md` §H3 · **No build.** For the engine's ruling: close as "not needed", or plan.

## 1. What the after-close reading is

The writer reads each contract once more about ten minutes after the close: at **15:40** on the old grid (30 Nov – 7 Dec) and at **15:55** on the new grid (from 8 Dec). On its own expiry day a contract's read is at 15:40. The reading was designed (Stage 1, Nov) as "the settled close". The 4 Dec close check showed it is **not** the official close: it is the exchange's live figure after trading stops. The official reconciled figure arrives in the evening files, which E4 now loads.

## 2. Which days lack it (live era, from 30 Nov)

| Day | After-close reading | Why |
|---|---|---|
| 30 Nov | present for 4 contracts; **missing for NIFTY FEB and SENSEX FEB** | the FEB contracts were not in the scrip master until 1 Dec, so there was no capture at all that day |
| 1–4 Dec | present, all 6 (15:40:30) | F&O closed at 15:40, so the 15:40 read came 30 s after the close |
| **7 Dec** | **missing, all 6** | first day of the 15:45 close; the old grid's 15:40 read fell **inside** the session, and no read came after 15:45 |
| 8 Dec onward | present, all 6 (15:55) | verified on 8 Dec: 6 rows at 15:55 |

Before 30 Nov there was no live capture, so there was no after-close reading to miss.

**Total missing: 7 Dec (6 contracts) and 30 Nov (2 FEB contracts).**

## 3. Can anything stand in for it?

| Candidate | Same measure? | Verdict |
|---|---|---|
| **Fyers bars** (`fyers_futures_bars_1m`) | No. Bars exist only for traded minutes, so the last bar of a day is the OI at the **last trade** (15:44 on 7 Dec), not after the close. | It stands in for the **last session minute**, not for the after-close read |
| **Official day-end file** (`futures_oi_eod`) | No. It is the exchange's **reconciled** OI, which for the NIFTY near month differed from the live after-close figure by 1.3–9.5 % on 30 Nov – 4 Dec | It replaces the after-close read **for every day-to-day use**; it is the better figure |
| **The last live session minute** (15:45 from 8 Dec; 15:39 before) | Close, if the live OI does not move after the close | to be measured (section 5) |

## 4. Does anything need it?

- **The Board: no.** The minute view shows 15:55 only as a `post_close` point, with no windows and no classes. All day-to-day figures (ΔF against the previous close, the day class, the 25-session history) come from the official file (`v_futoi_board_day`).
- **Research: only one question, which the existing data can answer.** Does the exchange's live OI keep changing after trading stops, and how far is it from the official figure? The 8 Dec+ data (15:45 and 15:55 both present) answers the first part; E4's official file answers the second. Neither needs the two missing days filled.
- **The E4 close check:** compared the after-close read with the official file on 30 Nov – 4 Dec. That record is complete and does not need 7 Dec.

## 5. One measurement, to settle whether the reading is worth keeping at all

On 8 Dec, both 15:45 (the last session minute) and 15:55 (after the close) exist. If they are equal on every contract over a few days, the after-close read adds nothing over the last session minute. Read-only, SQL editor:

```sql
select trading_day, symbol, expiry_date,
       max(oi) filter (where (ts at time zone 'Asia/Kolkata')::time = '15:45') as oi_1545,
       max(oi) filter (where (ts at time zone 'Asia/Kolkata')::time = '15:55') as oi_1555,
       max(oi) filter (where (ts at time zone 'Asia/Kolkata')::time = '15:55')
     - max(oi) filter (where (ts at time zone 'Asia/Kolkata')::time = '15:45') as post_close_move
from public.futures_oi_1m
where trading_day >= '2026-12-08'
group by 1, 2, 3 order by 1, 2, 3;
```

With E4 loaded, the official comparison is one join further (`futures_oi_eod` on `trade_date = trading_day`, same symbol and expiry). The lane will run it as part of the close-check record once a week of data exists.

## 6. Recommendation

**Close as "not needed".**
- The two missing readings (7 Dec, all contracts; 30 Nov, FEB) have no stand-in of the same measure, but nothing on the Board or in planned research depends on them.
- The official file supersedes the after-close read for every day-to-day use.

**Keep the 15:55 read in the writer** until section 5 has about five days of data. If the post-close movement is zero on every contract, a later writer change may drop it, which would need its own gate. If it is not zero, it stays as a research measurement of post-close behaviour.
