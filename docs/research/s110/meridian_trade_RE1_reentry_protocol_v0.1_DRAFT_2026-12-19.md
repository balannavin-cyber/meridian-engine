<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_RE1_reentry_protocol_v0.1_DRAFT_2026-12-19.md -->

# RE-1: does redeploying harvested capital add value? Protocol, v0.1 DRAFT

Engine lane, Sat 19 Dec 2026, 17:56 IST. **Draft. Not for freeze, not to be run, and its database read is not authorised, until PM-1 stage 1 has shown the coverage it depends on** (consultant's ruling, 17:54 IST). Written now, independently of any PM-1 stage 2 result. Exploratory, on the used weeks (24 Aug to late Nov 2026). It authorises no trade.

Asked for by the operator, 17:39 IST: with a way to start a position, why not use the same criteria to start another during the week, closer or from the other side, and not blindly.

## 1. Question

When a position has earned half, or three quarters, of its credit: **is it better to hold it, to harvest it and stay flat, or to harvest it and open a fresh position that the unchanged entry rules qualify at that moment?**

PM-1 asks whether the Board helps decide to continue, harvest or exit. RE-1 asks a separate thing: whether redeploying adds money. Neither depends on the other's result.

## 2. Held fixed

- The entry rules: ENTRY-1 principles v0.3, exactly as frozen, formed at the moment as in PM-1 stage 1 section D. Nothing is added to them.
- Every position, first or fresh: 0.30 delta, 1 % wide, one lot, **the 2 x credit stop, and the 13:30 expiry-day close**. No new stop schedule. No automatic addition: a fresh position is opened only in place of a harvested one, never beside an open one.
- Costs: executable quotes, one tick a leg, charges, paid again on every harvest and every fresh position.

## 3. Two studies, apart: the trigger at P50, and the trigger at P75

For each, a **campaign** is one baseline position and whatever replaces it, to the end of that expiry week.

| Arm | What is done at the trigger |
|---|---|
| **HOLD** | Nothing. The baseline position runs to its stop or its 13:30 close. This is the result already on record |
| **HARVEST AND STAY FLAT** | Close at the trigger's checkpoint. Nothing more that week from this campaign |
| **HARVEST AND RE-ENTER** | Close at the trigger's checkpoint. If, and only if, the entry rules at that moment independently give PUT or CALL, open that fresh 0.30-delta spread at the same checkpoint's quotes. **NO TRADE means stay flat: it never reverses or re-opens anything** |

- A fresh position is **same-side** (the rules give the side just harvested; the new strikes are the moment's 0.30-delta strikes, normally closer) or **opposite-side**. The two are reported separately throughout and never summed without also being shown apart.
- **One fresh position a campaign.** A fresh position is not itself harvested and replaced. (A chain of replacements is a further study.)
- A trigger on expiry day has no entry answer (the rules have none there): HARVEST AND RE-ENTER equals HARVEST AND STAY FLAT for it, and it is counted.
- A position that never reaches the trigger is the same in all three arms and is included in every total, so the arms are compared on all 184 campaigns.
- Campaigns whose first position the ENTRY-1 read took (21) are also shown on their own.

## 4. What is reported

Per index, never pooled, for each trigger:

1. **Campaign economics by arm:** rupees after all costs; wins and losses; stops (first and fresh apart); sum of losses; worst expiry week; largest fall from a peak.
2. **Transaction costs by arm:** charges, the one-tick allowance, and the cost of crossing the quotes, each in rupees and as a share of credit taken.
3. **Exposure:** margin-days by arm (each position's own exchange margin by day); the largest number of positions open at once and the largest margin in use at once per index, with the first positions of other campaigns counted; rupees per lakh of margin per day.
4. **Remaining reward against risk at the trigger:** premium still to be earned and room to the stop on the position harvested; credit and room to the stop on the fresh one.
5. **Fresh positions apart:** same-side and opposite-side; by sessions left at the moment; results, stops, and the share stopped.
6. By expiry week, and with each week left out in turn.
7. The checks: HOLD reproduces the recorded totals to the rupee, side by side; every campaign reconciles leg by leg.

## 5. How a result is read (proposed; fixed at the freeze)

An arm is called **better than HOLD** for an index and trigger only if all of these hold: more rupees over all campaigns; a smaller sum of losses or a smaller largest fall; and still more rupees with any one expiry week left out. Otherwise "not better". It is reported per index; "better in both" is said only when it is so in each. Rupees per lakh-day is shown beside it and does not decide the label.

Fresh entries with one session left are shown apart in every table: entries that late lost under ENTRY-1.

## 6. Data

- From PM-1 stage 1's registered evidence file: the triggers and the entry rules' answer at each.
- **New, and not yet authorised:** the quote paths of each fresh spread from its moment to expiry (`option_chain_snapshots`), and its margin by day. Same box, same hours, same dates, same refusal of any Q1-R day as PM-1 stage 1. Margin for the fresh positions needs the margin lane's method (dormant lane; its files and method are on record); whether to compute it or to report exposure in position-days only is decided at the freeze.

RE-1 is frozen only when stage 1 shows: how many P50 and P75 moments have a usable entry answer; how many answer PUT or CALL; and that a fresh 0.30-delta spread can be priced at them.

## 7. Expectations, written now

1. HARVEST AND STAY FLAT at P75 changes each index's total by less than 20,000 either way (stage 0: holding from P75 added 15,352 on NIFTY and 3,208 on SENSEX, before the harvest's own costs).
2. HARVEST AND STAY FLAT at P50 lowers NIFTY's total and raises SENSEX's.
3. The rules answer NO TRADE at more than half the triggers, so HARVEST AND RE-ENTER opens fewer than 40 fresh positions an index at either trigger.
4. Fresh positions opened with one session left lose money in total, in both indices.
5. HARVEST AND RE-ENTER is not "better than HOLD" in both indices at either trigger.

The engine expects redeployment to add little on these weeks, because the entry rules themselves could not be told from random across both indices. If expectation 5 fails, redeployment is worth a forward test.

## 8. Limits

Used weeks; thirteen of them; campaigns of one week move together. The entry rules were written for 09:50 and are applied here at other hours. Fresh positions exist only at 5-minute checkpoints with usable quotes on both legs. A result here cannot show that redeployment would have worked live.
