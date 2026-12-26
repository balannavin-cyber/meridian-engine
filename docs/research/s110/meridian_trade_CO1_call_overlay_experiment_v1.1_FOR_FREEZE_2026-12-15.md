# MERIDIAN TRADE — CO-1 v1.1: call overlay on an open put spread (FOR FREEZE)

**Written:** 15 Dec 2026, 06:42 IST (engine lane, S110). **Status:** design for freeze. Not built, not run. Rule id `OVERLAY-1`.

**Supersedes** `claude/meridian_trade_CO1_call_overlay_experiment_FOR_FREEZE_2026-12-15.md` (05:30 IST). Changes from it, all from the consultant's second review: §4 and §5 (what happens when the call is not eligible), §6 (second call sale only in P2 while the put is open; P3 has one call entry), §7 (two-sided margin shown as NOT MEASURED), §9 (paths measured at one common time, from the action cycle), §10 (four paired differences on trigger-qualified opportunities), §13 (ledger not tied to one put and one call spread). Sections 1–3, 8, 11 and 12 are unchanged except where marked.

**Standing limits.** Exploratory on used weeks; never a validation. No number below moves after a result exists. No live trading or capital deployment follows. Q1-R is untouched: only 26 Aug–26 Nov 2026 is read. A call credit spread collects premium and adds upside risk; it is not downside protection.

## 1. The question

When a put credit spread is losing, does selling a call spread improve the whole campaign's profit and drawdown compared with simply closing the puts — and what happens when the market reverses?

## 2. Positions

The put spreads of PA-1b, unchanged: both indices, the same 13 weekly cycles, methods WALL and DELTA-0.30, entry at 10:00 with 4, 3, 2 and 1 sessions left, one lot, width 1 % of spot, charges and one tick as in the existing ledger. Model `BLACK76-FWD-UNDISC-1`. Quotes under rule UQ-1; grid under rule G-1.

## 3. Trigger (a mechanical benchmark, not market intelligence)

- **Cost to close** of the put spread = short put ask − long put bid.
- **Trigger:** cost to close ≥ 1.5 × the entry credit on two consecutive grid cycles that have a run and usable quotes. A cycle without them resets the count.
- **Action** is taken at the next cycle with a run (the **action cycle**).
- **Sensitivity:** spot at or below the short put strike on two consecutive cycles, same action rule.

**Precedence.** At every cycle the put spread's own risk exit (cost ≥ 2 × credit) is evaluated first. If it has exited before the action cycle, nothing further is done and the campaign equals P0 (**stopped first**). A position that reaches an action cycle with its put spread still open is a **trigger-qualified opportunity**.

## 4. Policies

| Policy | At the action cycle | If the call spread is not eligible | Afterwards |
|---|---|---|---|
| P0 | nothing | — | put spread under its risk exit (2 × credit) and the planned exit, 14:30 on expiry day |
| P1 | close the put spread | — (closes regardless) | flat |
| P2 | keep the put spread; sell one call spread | keep the put spread under its rules; no call entry | each spread under its own rules |
| P3 | close the put spread; sell one call spread | close the put spread; stay flat | the call spread under its own rules |

Every close needs a usable, executable quote. If the put spread cannot be closed at the action cycle, it is closed at the first later cycle that has one; no fill is invented. P3 is a research arm, not a reversal rule.

## 5. The call spread

- Same expiry, one lot. Never opened on expiry day.
- **Short call:** the listed strike above the forward whose own absolute call delta, N(d1), is nearest 0.30. A tie goes to the higher strike.
- **Long call:** short strike plus the width, by the put side's width rule, on spot at the call entry.
- **Eligible** only if both legs have usable quotes, the credit (short bid − long ask) is positive, and credit ÷ (width − credit) ≥ 10 %. Every result is also shown without the 10 % floor.
- A refused entry is counted with its reason. It is never silently dropped.
- **Crossing.** If the short call strike is at or below the short put strike, the entry is flagged CROSSED. Contractual risk is always computed from the explicit combined payoff over every listed strike, never from a condor formula.
- **Managing it:** harvest when its cost to close ≤ 0.5 × its credit; risk exit when ≥ 2 × its credit; closed at 14:30 on expiry day.
- Call premium collected is not profit. Profit is counted only when the spread is closed, or as a mark at cost to close.

## 6. Selling calls again

- **P3: one call entry only.**
- **P2: a second call spread** is allowed only if all hold:
  1. the first call spread ended by harvest (not by its risk exit);
  2. the original put spread is **still open**;
  3. after that harvest the trigger of §3 forms again from zero on the open put spread;
  4. the new call spread passes §5 by itself, on the quotes of its own entry cycle.
- At most two call entries per campaign. Never two call spreads open together.

Repeated call selling after the puts are closed belongs to a later study of a continuing fall, with its own qualification rule.

## 7. The campaign ledger

Per campaign, at every cycle: realised profit, unrealised profit (at cost to close), their sum; net delta of all open legs by the own-delta model; contractual risk from the explicit payoff. Per campaign at the end: final profit after charges, lowest value reached and when, peak contractual risk, number of orders and charges, call credit collected, call profit realised.

**Margin.** The December 2026 single-spread snapshot stays in its own labelled column with the standing note ("rough, not measured"). While a put spread and a call spread are open together, combined exchange margin is shown as **NOT MEASURED**. The one-spread figure is not substituted.

## 8. What is recorded at the trigger and at every call entry and exit

V2 net gamma sign and R; put wall strike, whether stable, distance from spot; corridor (inside or outside) where a stored value exists; front ATM implied volatility and its change against the same time one session earlier; futures readings where stored; sessions left; spot move since the put entry in expected moves; the put spread's cost-to-credit.

These are recorded as known at that time, with no vote and no part in the trigger. A conditional read by state follows the mechanical result and is descriptive. SENSEX readings built on open interest carry the label QUARANTINED until the open-interest audit closes.

## 9. Paths (fixed now, one common time for every policy)

For each trigger-qualified opportunity, with S0 the spot and EM the expected move to expiry **at the action cycle**, and S1 the spot at the **expiry-day 14:30 observation** (if that cycle has no run, the last cycle with a run before it):

- **A, continued down:** S1 ≤ S0 − 0.5 × EM
- **B, rebound:** S1 ≥ S0 + 0.5 × EM
- **C, oscillation:** anything between

The path belongs to the opportunity, not to a policy, so all four policies are judged on the same label. Every path-B opportunity is listed.

## 10. Reported

**Full cohort:** totals per index, method and policy, with and without the floor.

**On the trigger-qualified opportunities only**, the four paired differences, each as a total, a count of opportunities improved and worsened, and split by path:

| Difference | What it isolates |
|---|---|
| P2 − P0 | adding the call overlay while keeping the puts |
| P3 − P1 | selling calls after leaving the puts |
| P2 − P3 | continuing to hold the original puts |
| P1 − P0 | leaving the deteriorating put position |

**Counts:** positions; stopped first; trigger-qualified; call entries taken; refused, by reason; CROSSED; second entries taken and refused.

**Risk:** lowest campaign value and peak contractual risk per policy.

The positions overlap (up to four entries into one expiry). These are 13 weeks per index, not independent trials.

## 11. Expectations, stated before any run (engine; unchanged from the 05:30 text)

1. Among positions that end in the risk exit under P0, the overlay is executable before the stop in **fewer than half**.
2. **P1 beats P2** in total in at least 3 of the 4 index-and-method rows.
3. **At least a quarter** of first call spreads end in a loss.
4. The 10 % floor refuses **fewer than 10 %** of proposed call entries.

## 12. Not tested here

Selling calls after the put spread has already been stopped; repeated call selling once the puts are closed; naked calls; more than one lot; any trigger built from MERIDIAN readings. Each would be a new registered rule.

## 13. Build notes

- The campaign ledger holds **any number of spreads of either side**, opened and closed at different times. It is not written for one put spread and one call spread.
- The loader keeps calls far enough above spot for both call legs and stays under the 700 MB cap (the PA-1b run peaked at 550 MB on NIFTY, so the load is cut by strike band on both sides).
- Before the replay: a counts-only check of usable call quotes at the strikes this study needs.
