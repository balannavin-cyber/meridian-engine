# MERIDIAN TRADE experiment register — addendum 77 (Sun 20 Dec 2026, 20:05 IST, read from the clock)

**PM-1 stage 1, part 2b: built, not yet run. Coverage only; no outcome joined.** Operator, 19:57 IST: "Go ahead. Keep"
(part 2b; the candle question stays in the stage 2 draft).

## 1. What `run_pm1_stage1c.py` v1 builds (frozen text v0.5, sections 4 B, C and D)

| Reading | How |
|---|---|
| Fresh 0.30-delta put spread and call spread at each moment | the baseline's own picking code on the moment's quote run; credit is the short's bid less the long's ask, over the width |
| Premium test, and the rules' final answer | `run_entry_apply.premium_test`, unchanged, against the stored sheet's entries strictly before the moment with the same sessions left (of the moment's day). It can only turn part 2a's PUT or CALL into NO TRADE |
| The answer against the open position | SAME SIDE, OTHER SIDE, NO TRADE; not applied on the expiry day |
| Open interest and implied volatility at each wall | at the wall strikes of part 1's Board reading, on the quote run; volatility by the engine's own solve |
| The position-side wall since entry | open interest and volatility at today's wall strike, now against the entry run: UP, DOWN, SAME |
| Skew on the threatened side | sold strike's volatility less the at-the-money one; now, and its change since the entry run, the session's first run and 30 minutes earlier |
| Concentration and exposure by expiry (V2) | `gex_run_v2`: the top strike's share of gross gamma; front gross over front plus next. On the gamma run part 2a found known |

## 2. The rule for time

As addendum 75: quotes are stored within a minute, so the quote run is the checkpoint's own run unless stored after
T + 5 min, then up to three steps back. A reference run counts only if stored by T + 5 min.

## 3. Checks the run makes on itself (each can fail)

Run on the baseline's own entry runs, this code must pick the baseline's strikes and quote the baseline's stored
credit; sessions left by the calendar must equal the baseline's on every entry; the premium test may only narrow part
2a's answer; no answer on the expiry day. Test: 4 cells, 21 planted faults, all caught.

## 4. Stated plainly

- "Since entry" is the position's entry run (10:00), as in part 1, not the 09:50 read the frozen text names.
- The four views are formed for skew. For the walls only "since entry" is formed, as section 4 C asks. The state
  readings of parts 1 and 2a are "now" only, apart from part 1's wall, peak and flip views.
- The next expiry's V2 row is taken as known when the front's is; its storing time is not separately checked.
- Moments on defect days are marked LEFT OUT, as in part 2a.

## 5. Expectations before the run

1. The quote run is the checkpoint's own run (age 0) at more than nine moments in ten.
2. The strike and credit parity checks pass on every entry. If they do not, the check stands failed and is not loosened.
3. The premium test turns fewer than half of part 2a's PUT and CALL candidates into NO TRADE.

Q1-R access register addendum 22 entered before the run.
