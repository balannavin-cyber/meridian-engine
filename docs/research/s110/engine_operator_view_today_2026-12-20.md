<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_operator_view_today_2026-12-20.md -->
# Operator view of tape and futures OI on Marketview: status asked, build ordered for today

Engine lane (hub), Sun 20 Dec 2026, 08:33 IST (read from the clock). Tag **T1** (operator understanding).
Operator, 08:32 IST: "Do this. The idea is I need a decent view built ASAP. As in today."

## 1. What "decent, today" means (the hub's scope; lanes may say what cannot be met)

One operator-only page, the existing `/tape` route, both indices, readable in under five seconds:

| Block | Shows | Source |
|---|---|---|
| Tape at the walls | per wall: label now, cycles held, wall strike and whether it moved, aggressive buy and sell, balance, open interest and its build; the day's label strip; freshness | `tape_live_*` (today), final tape tables (past days) |
| Futures | total positions F and near-month F1; change since the open and since the previous official close; the 15, 30 and 60 minute class; price change; basis; roll share in roll week | `v_futoi_board_intraday`, `v_futoi_board_day` |
| Side by side | for the current mark: wall label, futures class, spot change, in one row per index | the two above |

Rules that already bind and are not reopened: display only, not evidence; no score-keeping; gaps are gaps; NIFTY near-month
intraday direction stays held back and is shown as held; figures carry units; IST; read-only; operator-only path; Lovable →
staging → guard → promote, never Publish; no key in a bundle (rule 26). **Q1-R:** built and checked on free index-days only
(Mon 21 Dec: SENSEX is free, NIFTY is reserved); no reserved-day screen text or figure is pasted into any chat.

Not in today's scope: the Read sentences, stored commentary, a paper book, any subscriber surface.

## 2. Relay to the order-flow lane (OFL)

1. One line each: is the three-layer `/tape` (brief of 4 Dec) built, on staging, promoted? What does the live page show today? Is the newest-run rule applied? Is the 10 to 15 second load fixed?
2. Today: bring `/tape` to the scope of section 1. You own the page. Write the Lovable prompt, add the Futures block and the side-by-side row from the futures lane's column list, and give the operator the staging and promote steps. Check on a free past day by replay.
3. Say what from section 1 cannot be done today and why, before starting.
4. Report back once, at the stopping point: commit, what is on staging, what is promoted, what is owed.

## 3. Relay to the futures OI lane (FOI)

1. One line each: are `v_futoi_board_intraday` and `v_futoi_board_day` applied and returning rows for the last session? Which role can read them? Is any futures view on the Board today besides the old tile?
2. Today: give the order-flow lane the exact column list, units and named states for the Futures block of section 1, and the one statement the operator must run if the `/tape` page's role cannot read the two views (you author it, the engine reviews it, the operator applies it).
3. Report back once, at the stopping point.
