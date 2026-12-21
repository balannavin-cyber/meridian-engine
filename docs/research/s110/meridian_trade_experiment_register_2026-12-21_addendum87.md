# MERIDIAN TRADE experiment register — addendum 87 (Mon 21 Dec 2026, 08:33 IST, read from the clock)

**OPEN-1R: where the OPEN-1 result sits. Description only, files only. Registered before it is run.**

Operator, 08:32 IST: "lets try and get more done" before the open. This reads only `runtime/s1/OPEN1-entries.json` (sha256 `3aa041fe…7a23a020`, checked by the script) and prints OPEN-SIDE, MIRROR and their gap in rupees:

- by expiry week, by sessions left at entry, by side sold, by month of entry;
- with any one expiry week left out (the range of the gap and of OPEN-SIDE's total);
- with the two best weeks left out; and the number of weeks with a positive gap.

It adds no rule, no threshold and no new split to OPEN-1; it cannot change OPEN-1's frozen judgement. Its use is to see whether the result rests on one or two weeks, one side or one month.

## Expectations, written before the run

1. The gap stays positive on both indices with any one week left out.
2. With the two best weeks left out the gap stays positive on NIFTY and may not on SENSEX.
3. OPEN-SIDE's total stays positive on NIFTY with any one week left out; on SENSEX it turns negative when its best week is left out.
4. The gap is positive at three or more of the four sessions-left groups on each index.
5. The gap is positive on both the put side and the call side on each index.
