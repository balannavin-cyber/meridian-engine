# FUTOI gap register: live futures OI not captured (as of 2026-12-08 03:00 IST)

**Purpose:** the exact target list for the futures-OI stage of the standing backfill tool (engine item, S110 order: history rows, then vendor checks, then futures OI after the vendor decision). Nothing here is backfilled yet.

## Session hours behind the gaps

- F&O traded until 15:30 before 3 Aug 2026; until **15:40** from 3 Aug; until **15:45** from **7 Dec 2026** (expiring index contracts stop at 15:30 on expiry days).
- The writer's grid was built for 15:30: 09:15–15:30 every minute plus 15:40 (377 points), fixed in code. Fix G2f (09:15–15:45 plus 15:55, 392 points) is being built on 8 Dec.

## Gaps

| Day | Minutes not captured (IST) | Contracts | Cause |
|---|---|---|---|
| 30 Oct – 27 Nov | all | all | no source (Fyers table ends 27/29 Oct; live capture began 30 Nov) |
| 30 Nov | before 12:53 except what ran 09:15–11:02; 15:31–15:39 | all | exit 2 at 09:06 (scrip-master read), latch 11:02–12:53 (connect stop-tier, hotfix 2); grid stopped at 15:30 while F&O traded to 15:40 |
| 30 Nov | all day | NIFTY FEB, SENSEX FEB | not in the scrip master until 1 Dec |
| 1, 2, 3, 4 Dec | 15:31–15:39 | all 6 | grid stopped at 15:30; F&O traded to 15:40 (the 15:40:30 read was the first post-close read) |
| 7 Dec | 15:30 | all 6 | Dhan returned OK with no quote blocks (b = 6); cause not established |
| 7 Dec | 15:41–15:45; no post-close read | all 6 | grid stopped at 15:40; F&O traded to 15:45 from 7 Dec |
| 8 Dec | 15:41–15:45 and the post-close read, **only if G2f is not deployed before 09:10** | all 6 | as 7 Dec |

The 30 Nov morning gap needs exact minutes from that day's counters file before any backfill: `~/futoi-1m/2026-11-30/counters.json` (attempted bitmaps).

## Constraints on any backfill

1. **The live writer cannot backfill.** `futoi_w` may insert only rows whose `trading_day` is today (RLS on `futures_oi_1m`), and the live quote cannot be replayed. A backfill needs its own role or policy: an engine DDL decision.
2. **A historical source gives a different measure.** Minute bars carry the OI at the bar's close. Our rows are quote snapshots at second :30. Backfilled rows must carry their own `source` value and must not be presented as the same measure without a comparison on overlapping minutes.
3. **The source is undecided.** Fyers: the probe (`fyers_live_oi_probe.py`) has not been run yet. Dhan historical intraday with OI: not checked. Kite: not checked. This is the S110 vendor decision.
4. **Day-to-day OI comes from the official NSE/BSE end-of-day files** (record `claude/futoi/futoi_close_oi_check_record_2026-12-04.md`). Missing close-of-day values are therefore recoverable for every day from those files, independent of the vendor.
