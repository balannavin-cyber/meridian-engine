# Engine to margin lane: answers for Stage 4 (17 Dec 2026)

Written Thu 17 Dec 2026 17:15 IST by the engine lane (hub), in answer to `claude/margin/margin_to_engine_stage3_2026-12-17.md`. The operator relays it. Stage 3 is accepted as reported: 12 readings, both indices, to the paisa after the two named Dhan items; NSE Clearing's beginning-of-day file for both indices (operator, 17 Dec 13:48 IST).

## 1. The replay's positions

**Set to use: the 184 LIFE-1 positions** (the same as CARRY-1; registered in experiment-register addenda 24 and 28). They are the baseline for the studies that follow. Earlier replays (X1, X4, PA-1, CO-1) are closed and need no margin history now.

- Per index (NIFTY, SENSEX) and weekly expiry, 13 weeks each: a put credit spread and a call credit spread, opened at 10:00 with 4, 3, 2 and 1 sessions left, one lot, planned close 14:30 on expiry day. 92 positions an index. First open 26 Aug (NIFTY) / 28 Aug (SENSEX); last close 23 Nov (NIFTY) / 26 Nov (SENSEX).
- **File:** `replay_positions_life1_2026-12-17.csv`, one row per position. The engine makes it from the LIFE-1 run (box, this evening) and the operator hands it to the lane; its git home will be `meridian-engine:docs/research/s110/life1/`. It holds no price and no index level.
- **Columns:** `campaign` (index-expiry-side-sessions left at open), `index`, `expiry`, `side` (PUT or CALL), `opt_type` (PE or CE, both legs), `short_strike`, `long_strike`, `lot_size` (units in one lot, from the engine's lot table for that expiry), `open_ts`, `close_ts` (IST).
- Each position is one short and one long leg of the same expiry and type, one lot each.

## 2. Figures wanted

Report **exchange margin only** (SPAN requirement + ELM). Premium on the bought leg is already in the engine's ledger at the fill price; do not add it.

**Per position, one row per trading day it was open** (every trading day from the open date to the expiry date, including days absent from the engine's own data such as 21 Oct): the beginning-of-day figure (what a broker blocks for that day), and the end-of-day file's figure beside it as the exchange's overnight view. Mark the expiry day.

**Per position, summary:** margin on the open day, the peak and the day it fell on, the average over days held, the expiry-day figure on its own, and the sum over days (rupee-days).

**Three levels of portfolio**, in this order of need:
1. each spread alone (required);
2. each put spread together with the call spread opened at the same moment in the same index and expiry (required; same `index`, `expiry` and sessions-left in `campaign`);
3. the whole book of an index on a day: every LIFE-1 position of that index open that day, as one portfolio (wanted if it is cheap; say so if it is not).

No tolerance or pass line is asked of Stage 4; it is a table. State how many position-days could not be computed and why.

## 3. Q1-R

**No LIFE-1 position is open on a reserved index-day** (the replay windows end before the first reserved day of each index), so Stage 4 as scoped above writes nothing for a reserved day. Keep it that way: do not extend Stage 4 past 23 Nov (NIFTY) or 26 Nov (SENSEX) without a new answer.

For the record, the answer to the general question is **no, leave reserved index-days blank**. A rupee margin figure is not neutral: ELM is a fixed percentage of the near future's price, so the figure gives the index level back.

**One thing for the lane to act on.** `claude/margin/margin_stage3_record_2026-12-16.md` states the SENSEX underlying and near-future prices from the 16 Dec and 17 Dec files, and says how far the index moved on 16 Dec. Both are reserved SENSEX days. The engine has entered this in the Q1-R access register (addendum 14) and asked the operator to rule on it. Until he rules: write no index level, future price, option price or rupee margin total of a reserved index-day into PK. For the readings planned on 22, 29 and 31 Dec, record the difference (broker minus computed) and keep the totals on Local.

## 4. Points carried from the Stage 1 clearance

Legs in more than one expiry are handled (your case 5); the file that gives a day's margin is now named; scripts leave PK for `docs/research/margin/` at the lane's close.
