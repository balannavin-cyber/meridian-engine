# Q1-R access register — addendum 14 (an exposure recorded after the fact)

Written Thu 17 Dec 2026 17:15 IST by the engine lane. This entry could not be made before the read, which is the breach it records.

## What happened

At about 17:14 IST the engine read `claude/margin/margin_stage3_record_2026-12-16.md` (margin lane), on the operator's relay asking it to read the lane's Stage 3 hand-over. The record's first line says it states no index level and no option price. Sections added on 17 Dec do state them.

## What the engine saw of reserved index-days

| Index-day | Seen |
|---|---|
| SENSEX 16 Dec (reserved) | the underlying price and the near-future price in that day's beginning-of-day clearing file; the statement that the index fell about 1 % in the session; one implied option price; rupee margin totals for named strikes |
| SENSEX 17 Dec (reserved, expiry day) | the underlying price and the near-future price in that day's beginning-of-day file; rupee margin totals for named strikes; premium figures for long legs |

Also seen, status not checked: the NIFTY near-future price in the 17 Dec file (NIFTY 17 Dec is not on the engine's reserved list as last written; the data's front expiry was not checked).

Not seen: any gamma, pin, wall, Board reading or MERIDIAN output for those days. The beginning-of-day file prices are the previous session's closing values.

## What was done with it

Nothing. No engine computation, design choice or document other than this one uses those values. They are not repeated here.

## Asked of the operator (ruling owed)

1. Whether this exposure touches the frozen Q1-R sample, and whether SENSEX 16 and 17 Dec stay in it.
2. Whether the margin lane's record is to be cut back in PK to differences only.
3. Whether margin readings on coming reserved days (planned: 22, 29, 31 Dec) are recorded in PK as differences only, with totals kept on Local. The engine has asked the lane to work that way until the ruling (`claude/engine_to_margin_stage4_2026-12-17.md` §3).

## Rule going forward

The engine does not open another lane's record that covers a reserved index-day until the lane confirms it holds no level, price or rupee total for that day.
