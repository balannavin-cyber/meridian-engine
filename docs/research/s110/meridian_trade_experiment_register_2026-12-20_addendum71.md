# MERIDIAN TRADE experiment register — addendum 71 (Sun 20 Dec 2026, 17:44 IST, read from the clock)

**PM-1 stage 1 part 1: candles are built to 15:15, on the operator's word. Code v1.2. A third run is needed.**

1. **Second run** (08:20 IST, `c28953e`, PR #88): exit 1 on the new candle check, as it should. Reason printed: "no 09:15
   or no 15:25 bar" for 73 NIFTY and 76 SENSEX sessions. The engine's guess of addendum 70 (off-hours points) was wrong.
   Board readings and section 4 E were identical to the first run.
2. **Measured cause** (read of 08:28 IST, clock times and day counts only): from 24 Aug to 26 Nov the one-minute
   snapshots run 09:11 to 15:14 or 15:15 on 62 of 66 days for each index; one day each starts at 09:16; three days each
   hold a single stray point. **Nothing is stored for 15:15 to 15:30.**
3. **Operator, 17:42 IST, on the engine's proposal: "yes. Remember we need to backfill this".** So, as a departure from
   the frozen text's section 4 F, stated here before the run: the day's candle is 09:15 to 15:15; the last "75-minute"
   candle is 14:15 to 15:15 (60 minutes); a session needs its 09:15 and 15:10 bars and at least 69 of its 72 bars. A
   high or low of the last fifteen minutes is not seen; this touches "previous day's candle" and "last 75-minute candle"
   for moments before 10:30 the next morning. Each candle reading carries `day_ends: 15:15`.
4. Code: `run_pm1_stage1a.py` v1.2; test 6 cells, 21 planted faults.
5. **Backfill owed (operator's instruction).** Index spot for 15:15 to 15:30 of every session is to be backfilled, and
   the capture extended to the close. Related and already recorded: `hist_spot_bars_5m` stops in early June 2026
   (addendum 64). Both go to the fix lane's register as data items, with the standing backfill tool as the vehicle; the
   candle readings are to be rebuilt to 15:30 once the data exists. Not started.
