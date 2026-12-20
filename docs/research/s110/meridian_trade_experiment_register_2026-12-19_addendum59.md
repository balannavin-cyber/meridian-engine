<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum59.md -->

# MERIDIAN TRADE experiment register, addendum 59: the operator's questions after PM-1 stage 0; additions to the stage 1 draft; RE-1 registered

Engine lane, Sat 19 Dec 2026, written 17:47 IST. Nothing is run or read by this record.

## 1. What the operator established by asking (16:57 to 17:46 IST)

| Question | The engine's answer, as given |
|---|---|
| Why were positions closed; was it a change in the Board's read? | No. Every close in every test was mechanical: the 2 x stop, or 13:30 on expiry day. No Marketview reading closed anything |
| Was it one direction only? | Each position is one spread, put or call, unchanged from entry to close. The baseline sold both sides at every entry; ENTRY-1 chose one side or none, once, at 09:50 |
| One position held through the week? | No: up to four entry days a week (4, 3, 2, 1 sessions left), a put and a call spread at each, each run alone to its own stop or expiry. Never managed as a book |
| How was the side chosen? | Baseline: not chosen. ENTRY-1: price trend and range, futures with basis, and breadth; two of three agreeing. Net gamma was a warning only; walls, corridor, pin and tape had no vote |

So what has been measured is the static trade. Closing on a change in the Board, treating a week's positions as a book, and re-entering have not been tested.

## 2. The operator's corrections and views

- **"Beyond the wall" as the strike:** not known to be available; the wall may already be beyond the 0.30-delta strike, and below 0.30 delta there is hardly any premium with VIX at 10 to 13. **Accepted.** The strike stays set by delta for the premium; the wall is a check on whether that strike is covered, not a way of choosing it.
- **Closing on a wall being taken down, ahead of the premium stop:** "Fair to test."
- **The pin as the week's centre of gravity:** asked. The engine's estimate: only with positive net gamma, a pin stable across closes, and concentrated gamma; stronger in the last two sessions; its drift may matter more than its level. Untested.
- **Re-entry:** why not use the same entry criteria to start another position during the week, closer or from the other side. The engine's correction: the entry criteria are frozen for testing, not settled (RAND-1 could not tell them from random across both indices). The point itself is accepted: it is a gap in the work.

## 3. Done on the operator's "yes" (17:46 IST)

`meridian_trade_PM1_stages1-2_v0.3_DRAFT_2026-12-19.md`: the stage 1 read list gains the wall's cover of the sold strike and that wall's change since entry; the corridor against the expected move; the pin as the week's centre (distance, stability, concentration, drift, with the sign of net gamma); a continuous index series; and the frozen ENTRY-1 read formed at each P50, P75 and end-of-session moment. The engine's stage 2 expectation that position economics would out-separate the Board is withdrawn in the light of stage 0.

**RE-1 (re-entry under the same criteria)** is registered by name with an outline. It simulates new positions and needs their quote paths, a larger read than stage 1's; it gets its own definition, freeze and authorisation.

No database access is authorised by any of this.
