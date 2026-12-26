# MERIDIAN TRADE — CO-1: call overlay on an open put spread (FOR FREEZE)

**Written:** 15 Dec 2026, 05:30 IST (engine lane, S110). **Status:** design for freeze. Not built, not run. Rule id `OVERLAY-1`.

**Origin:** the operator's question of 15 Dec ("if we are in a Sell PE position have we tried selling CE to hedge… and if it continues down then continue selling calls and harvesting the other way") and the consultant's review with five amendments (A–E), all taken in below.

**Standing limits.** Exploratory on used weeks; never a validation. No number below moves after a result exists. No live trading or capital deployment follows. Q1-R is untouched: only 26 Aug–26 Nov 2026 is read. A call credit spread collects premium and adds upside risk; it is not downside protection.

## 1. The question

When an open put credit spread turns against us, is it better to hold it, close it, keep it and sell a call spread, or close it and sell a call spread — and under which MERIDIAN readings?

## 2. Positions

The put spreads of PA-1b, unchanged: both indices, the same 13 weekly cycles, methods WALL and DELTA-0.30, entry at 10:00 with 4, 3, 2 and 1 sessions left, one lot, width 1 % of spot, charges and one tick as in the existing ledger. Model `BLACK76-FWD-UNDISC-1`. Quotes under rule UQ-1; grid under rule G-1.

## 3. Trigger (a mechanical benchmark, not market intelligence)

- **Cost to close** of the put spread = short put ask − long put bid.
- **Trigger:** cost to close ≥ 1.5 × the entry credit on two consecutive grid cycles that have a run and usable quotes. A cycle without them resets the count.
- **Action** is taken at the next cycle with a run.
- **Sensitivity:** spot at or below the short put strike on two consecutive cycles, same action rule.

**Precedence (amendment B).** At every cycle the put spread's own risk exit (cost ≥ 2 × credit) is evaluated first. If it has exited before the action cycle, the overlay is **not executed** and the campaign equals P0. The count of positions where this happened is reported beside the count where the overlay was executable.

## 4. Policies

| Policy | At the action cycle | Afterwards |
|---|---|---|
| P0 | nothing | put spread under its risk exit (2 × credit) and the planned exit, 14:30 on expiry day |
| P1 | close the put spread | nothing |
| P2 | keep the put spread; sell one call spread | each spread under its own rules |
| P3 | close the put spread; sell one call spread | the call spread under its own rules |

P3 is a research arm. It is not a reversal rule.

## 5. The call spread

- Same expiry, one lot. Never opened on expiry day.
- **Short call:** the listed strike above the forward whose own absolute call delta, N(d1), is nearest 0.30. A tie goes to the higher strike.
- **Long call:** short strike plus the width, by the put side's width rule, on spot at the call entry.
- **Eligible (amendment C)** only if both legs have usable quotes, the credit (short bid − long ask) is positive, and credit ÷ (width − credit) ≥ 10 %. Every result is also shown without the 10 % floor.
- If not eligible at the action cycle, no entry; the trigger must form again from zero.
- **Crossing.** If the short call strike is at or below the short put strike, the entry is flagged CROSSED. Contractual risk is always computed from the explicit combined payoff over every listed strike, never from a condor formula.
- **Managing it:** harvest when its cost to close ≤ 0.5 × its credit; risk exit when ≥ 2 × its credit; closed at 14:30 on expiry day.

## 6. Selling calls again (amendment D)

No automatic resale. A second call spread is allowed only if all hold:

1. The first call spread ended by harvest (not by its risk exit).
2. After that harvest, the trigger qualifies afresh: the original put strikes, priced from the chain whether or not the put spread is still held, cost ≥ 1.5 × the original credit on two consecutive cycles.
3. The new call spread passes section 5 by itself, on the quotes of its own entry cycle.

At most two call entries per campaign. Never two call spreads open together.

## 7. The campaign ledger (amendment E)

Per campaign, at every cycle: realised profit, unrealised profit (at cost to close), their sum; net delta of all open legs by the own-delta model; contractual risk from the explicit payoff. Per campaign at the end: final profit after charges, lowest value reached and when, peak contractual risk, number of orders and charges, call credit collected, call profit realised, and whether the campaign beat P0 and P1.

**Margin** is the December 2026 snapshot for one spread, with the standing note ("rough, not measured"). A two-sided margin figure has not been measured; while both sides are open the one-spread figure is shown and marked as such.

## 8. What is recorded at the trigger and at every call entry and exit (amendment A)

V2 net gamma sign and R; put wall strike, whether stable, distance from spot; corridor (inside or outside) where a stored value exists; front ATM implied volatility and its change against the same time one session earlier; futures readings where stored; sessions left; spot move since the put entry in expected moves; the put spread's cost-to-credit.

These are **recorded, with no vote and no part in the trigger.** A conditional read by state follows the mechanical result and is descriptive. SENSEX readings built on open interest carry the label QUARANTINED until the open-interest audit closes.

## 9. Paths after the first call entry (fixed now)

With S0 the spot and EM the expected move to expiry at the call entry, and S1 the spot at the campaign's last close:

- **A, continued down:** S1 ≤ S0 − 0.5 × EM
- **B, rebound:** S1 ≥ S0 + 0.5 × EM
- **C, oscillation:** anything between

Every result is split by path, and every path-B campaign is listed.

## 10. Reported

Totals per index, method and policy, with and without the floor; executable count against stopped-first count; call premium harvested; put loss offset, net of costs; lowest campaign value against P0 and P1; peak contractual risk; second entries taken and refused, with reasons; CROSSED entries; the path split.

The positions overlap (up to four entries into one expiry). These are 13 weeks per index, not independent trials.

## 11. Expectations, stated before any run (engine)

1. Among positions that end in the risk exit under P0, the overlay is executable before the stop in **fewer than half**.
2. **P1 beats P2** in total in at least 3 of the 4 index-and-method rows.
3. **At least a quarter** of first call spreads end in a loss.
4. The 10 % floor refuses **fewer than 10 %** of proposed call entries. (This corrects my caution of 15 Dec that call credit would be thin after a fall: PA-1a found the ratio follows delta, so at a fixed 0.30 delta it should rarely bind.)

## 12. Not tested here

Selling calls after the put spread has already been stopped (for example after an overnight gap); naked calls; more than one lot; any trigger built from MERIDIAN readings. Each would be a new registered rule.

## 13. Build notes

The ledger must hold several spreads per campaign; the loader must keep calls far enough above spot for both call legs while staying under the 700 MB cap (the PA-1b run peaked at 550 MB on NIFTY, so the load is cut by strike band on both sides). Before the replay, a counts-only check of usable call quotes at the strikes this study needs.
