# Engine Q1-R access record — addendum 12 (15 Dec 2026)

**Written:** 15 Dec 2026, 08:24 IST (engine lane, S110), **before** any read below is run. Today NIFTY (expiry) and SENSEX are both reserved index-days.

## Reads entered for 15 Dec 2026 (all run by the operator; engine sees the pasted result)

| # | When (IST) | Read | Returns | Does not return |
|---|---|---|---|---|
| 1 | about 09:20 | `public.cycle_health`, cycles from 09:00 today: the `v_gex_pin_gross` cards, and every product whose status is not OK | product name, cycle clock time, status, checker version | reason text, the `checks` detail, any price, strike, level or figure |
| 2 | about 09:30 | `switch_day_read_NIFTY.sql` on `public.gex_cycle_history` (NIFTY, expiry 15 Dec) | wall-window kind, wall-move status, counts of cycles, counts of null or zero walls, first and last cycle clock time | any strike, wall, pin, price or spot |
| 3 | after 16:30 | read 2 again, for the whole day | as read 2 | as read 2 |
| 4 | after 15:55 | end-of-day checker summary on `public.cycle_health` for today | product, status, counts of cycles | reason text, `checks`, any figure |

## Operator's own looks (not engine reads)

Board corridor label at 15:05 and 15:35: label text only is reported, never a strike.

## Purpose

Read 1: first proof of the checker fix (PR #53). Reads 2 and 3: the NIFTY expiry-day wall-window switch (ON since 14 Dec 16:43 IST). Read 4: daily health.
