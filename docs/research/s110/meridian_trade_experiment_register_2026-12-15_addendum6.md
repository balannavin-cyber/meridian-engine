# MERIDIAN TRADE — Experiment register, addendum 6 (15 Dec 2026)

**Written:** 15 Dec 2026, 06:44 IST (engine lane, S110). Adds to addendum 5.

## CO-1 — call overlay on an open put spread

| Field | Entry |
|---|---|
| Id / rule | CO-1 / `OVERLAY-1` |
| Frozen text | `claude/meridian_trade_CO1_call_overlay_experiment_v1.1_FOR_FREEZE_2026-12-15.md`, frozen by the operator 15 Dec 06:44 IST (ruling S110-15-1) |
| Question | When a put spread is losing, does selling a call spread improve the whole campaign against simply closing the puts, and what happens on a reversal? |
| Data | 26 Aug–26 Nov 2026, both indices, the PA-1b put spreads. Used weeks: exploratory. No Q1-R reserved day. |
| Policies | P0 hold, P1 exit, P2 keep puts and sell a call spread, P3 exit puts and sell a call spread |
| Fixed numbers | trigger 1.5 × credit on two cycles; put stop 2 × first; call short at own delta 0.30, width 1 %; floor 10 % (also without); call harvest 0.5 ×, call stop 2 ×; P2 at most two call entries, P3 one; paths at ± 0.5 expected move from the action cycle to expiry-day 14:30 |
| Expectations (before any run) | 1. overlay executable before the stop in fewer than half of the P0 risk-exit positions. 2. P1 beats P2 in total in at least 3 of 4 rows. 3. at least a quarter of first call spreads lose. 4. the floor refuses fewer than 10 % of call entries. |
| State | Registered. Not built. Not run. |

## Open, not an experiment

SENSEX open-interest integrity audit (ruling S110-15-3). Step 1 reads issued 15 Dec 05:20 IST; not yet run.
