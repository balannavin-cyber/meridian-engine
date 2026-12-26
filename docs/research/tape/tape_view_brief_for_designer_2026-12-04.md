<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_view_brief_for_designer_2026-12-04.md -->
# Tape (order flow): brief for the view designer

**Date:** 2026-12-04 · **From:** operator (MERIDIAN) · **Status:** brief for design. Nothing here authorises a build. The view is **operator-only**; there is no subscriber version.

## 1. What this is, in one paragraph

MERIDIAN's Board shows the **stock** of positioning in NIFTY and SENSEX options: how much open interest sits at each strike, where the largest call and put positions are (the "walls"), and the pin. It is rebuilt every 5 minutes from the option chain. It cannot show what is **happening at** those strikes between and during those rebuilds. The Tape fills that gap. It records, about once a second, every trade and the resting buy and sell orders in each option near the money, and works out for each trade whether the **buyer or the seller was the aggressor**. Set against the Board, it answers one question: **when price or flow reaches a wall, is the wall holding or giving way?** A wall that takes heavy aggressive buying while sell orders keep refilling is holding. A wall where the resting sell orders are draining is giving way.

**What it is not, yet.** It is not a proven signal. A pre-registered test of whether the tape leads the chain is scored once, in December 2026, and has not been run. Until then the tape's value is a second, independent read beside the Board. Because the view is for the operator alone, its wording **may** say what the operator should expect (section 6). That is a deliberate difference from the Futures tile.

## 2. A short primer on order flow

- **The book** is the list of resting orders: bids (buyers waiting) and offers or asks (sellers waiting). The feed gives the best **5 levels** on each side.
- **A trade** happens when someone crosses the spread. If the trade prints at the offer, the **buyer was the aggressor**; at the bid, the seller was. Inside the spread, the side nearer the trade price decides. A trade that cannot be placed is counted as **unclassified**, never dropped.
- **Flow** is the aggressive buying and selling over a period. **Balance** = (buy − sell) ÷ (buy + sell): +1 is all aggressive buying, −1 all aggressive selling.
- **Resting imbalance** = (bids − offers) ÷ (bids + offers) across the 5 levels: positive means more buyers waiting than sellers.
- **A wall** comes from the Board, not the tape: the **call wall** is the strike with the most call open interest, the **put wall** the strike with the most put open interest. The tape is read **at** those two strikes (call option at the call wall, put option at the put wall).
- **Two tape events**, detected at every recorded strike:

| Event | Plain meaning | Rule |
|---|---|---|
| **CONC** (concentrated flow) | an unusual burst of aggressive trading at this strike | aggressive quantity in a 5-minute bin at least 3 standard deviations above this strike's own earlier bins that day, for 2 bins in a row; needs 12 earlier bins |
| **THIN** (book thinning) | resting orders on one side have drained | depth on that side at or below half its trailing-30-minute median for 2 minutes in a row; needs 20 minutes of history |

- **The label** at each wall, every 5 minutes, combines them:

| Label | Meaning |
|---|---|
| **HIT** | concentrated flow **and** offers thinning: the wall is being hit and is giving way |
| **ABSORBED** | concentrated flow, offers **not** thinning: the wall took the flow and held |
| **THINNING** | offers thinning without concentrated flow |
| **QUIET** | both were measurable and neither happened |
| **NO_READ** | cannot be judged, with a stated reason (too early in the day, wall outside the recorded strikes, no chain run, untraded strike) |

## 3. What is ingested, and at what resolution

| Item | Detail |
|---|---|
| Indices | NIFTY and SENSEX |
| Instruments | the **front (nearest) weekly expiry** options, calls and puts, around the money: 20 strikes each side for NIFTY, 25 for SENSEX at the open. The set only grows: when spot moves more than 12 strikes, more are added and none removed. Plus the front monthly future and the index itself. About 150 to 175 instruments in all. |
| Source | the broker's (Zerodha Kite) live websocket, full mode |
| Resolution in | **about one snapshot a second per instrument**, not one record per trade. Each snapshot has last price, last traded quantity, cumulative volume, open interest, 5 bid and 5 offer levels, and the exchange time. Traded quantity is the change in cumulative volume between snapshots, so several trades can sit inside one step. |
| Volume | about 2.2 million snapshots per index per day |
| Session | recorder starts 08:50 IST, options from 09:00, stops 15:40 |
| Share of volume given a side | about 99.8 % on both indices on the days measured |
| Resolution stored | **1 minute** (end of day only) and **5 minutes** (live and end of day). Nothing finer than one minute is in the database. The raw snapshots are kept as files. |
| How fresh "live" is | one update every 5 minutes, landing about **45 to 80 seconds after the 5-minute mark**. Once on some days a full recompute makes one update about 2.5 to 3 minutes late. It is **not** tick-live. |

**History:** raw recording and end-of-day tables from **2 Nov 2026**. Live tables from **30 Nov 2026**, four sessions so far, all complete.

## 4. What is stored

**Live tables (today's session, written every 5 minutes):**

| Table | One row is | Fields the view can use |
|---|---|---|
| `tape_live_cycle` | one option (strike, call or put) × one 5-minute mark | `buy_5`, `sell_5`, `uncl_5` (aggressive buy, sell, unclassified quantity in the bin); `balance_5`; `resting_imb`; `classified_share_5`; `buy_cum`, `sell_cum` (since the open); `oi_last`, `oi_delta_5` (open interest and its change); `trades_5`; `minutes_present_5` (0 to 5, data completeness) |
| `tape_live_events` | one CONC or THIN event | `kind`, `strike`, `leg`, `ts_ist`, `side` (bid or ask, for THIN), `magnitude` |
| `tape_live_wall` | one index × one 5-minute mark | `call_wall`, `put_wall` (strikes, from the Board's chain run) |
| `tape_live_label` | one wall × one 5-minute mark | `label`, `strike`, `leg`, `partial`, `reason`, `rule_version` |

- The time axis is `ts_ist`, the 5-minute mark, stored in true UTC (09:20 IST = 03:50Z). Labels run from **09:20 to 15:30 IST: 75 marks, two walls, 150 label slots per index per day**.
- **Labels are a permanent as-seen record.** A label is written once and never changed. It is what the system said at that moment.
- **The other three tables can be revised.** When the system recomputes an index's day (a "new epoch"), it re-sends every row with a new run id (`live_run_id`). Old rows stay in the table. **The view must show only the rows of the newest run for each index and day** (the run of the row with the latest `as_of`). Labels are exempt.
- The column list above is what the present page reads. The tables may hold more (15- and 30-minute windows); the exact list should be read from the database before design is fixed.
- Quantities are in the feed's units. Whether to show lots should be confirmed before any quantity is charted.

**End-of-day tables (past days, loaded after the close):** `tape_minute` (each instrument × each minute: buy, sell, unclassified quantity, trades, average price, bid and offer depth, open interest), `tape_strike_cycle`, `tape_events`, `tape_chain_runs` (walls and leader strike per chain run), `tape_chain_events`, `tape_daily_report`. A past day is drawn from these, and from `tape_live_label` for what was said at the time.

**From the Board, read alongside:** `gex_cycle_history` gives the pin strike, its sign (dampening or amplifying), its state, spot and days to expiry at each chain run.

**Not stored yet:** any written commentary. A table for it (`tape_live_read`) is proposed and not built (section 8).

## 5. What a normal day looks like (the design must work for this)

Most of the day says "nothing". On the days counted, of 150 label slots per index: QUIET 62 to 118, THINNING 1 to 30, NO_READ 24 to 87, and **HIT or ABSORBED zero on most days** (one SENSEX day had 7 and 5). The first hour is mostly NO_READ because the rules need history. NIFTY's wall is often outside the recorded strikes for long stretches. A view built around HIT and ABSORBED alone would be empty most of the time; the design has to make QUIET, THINNING and "cannot read, because…" informative.

## 6. The view: the Board's three-layer pattern

A **Tape tile** for both indices, operator-only.

**Layer 1: Read.** One or two sentences per index. Because only the operator sees it, it may state an expectation, for example: *"NIFTY: the 24,500 call wall has absorbed buying for three cycles and offers are still resting. Expect it to hold while spot is below it. Put wall 24,300 quiet."* The numbers behind the sentence sit directly under it. A draft set of sentence templates exists (`operator_read_spec_v0.1_DRAFT_2026-11-28.md`) and is **not yet ruled**.

**Layer 2: Changes.** Numbered rows of what changed since the last 5-minute mark:
1. Label at each wall, and how many cycles it has held.
2. Wall moved (from which strike).
3. New CONC or THIN events at the walls.
4. Pin: strike, sign, state, and whether it sits on a wall.
5. Freshness: time of the newest update, and whether today's data has been recomputed.

**Layer 3: Deep dive.**
- **Label strip:** the day's 75 marks per wall as a row, NO_READ drawn as a gap with its reason on hover.
- **Wall cards:** label, strike, the two event flags, and the numbers (balance, resting imbalance, aggressive buy and sell, open interest and its build, trades).
- **Pin card:** the tape label at the pin strike, compared with the pin's sign.
- **Flow by strike:** balance and open-interest change across the recorded strikes for the current mark.
- **Replay:** any past day through the same view, with the as-seen labels beside the recomputed ones and a marker where they differ.

An earlier `/tape` page already has the label strip, the two wall cards and replay. This brief is for the three-layer version that replaces it.

## 7. Rules the design must follow

- **Gaps are gaps, never zero.** NO_READ, a missing mark or a strike outside the recorded set is drawn as a break or a named absence.
- **Colour:** neutral, distinct tones per label; never red and green; NO_READ hatched.
- **A fixed notice: "Display only, not evidence."** Nothing on the view feeds the December test.
- **No score-keeping.** The view never tallies how often a label or a Read turned out right. That comparison is reserved for the test.
- **Freshness is shown.** A LIVE mark only when the newest update is under about 7 minutes old; otherwise "No new cycle since hh:mm".
- **Every figure carries its unit. Time is IST, 24-hour.**
- **Read-only.** The page reads through the existing operator-only path; it writes nothing.

## 8. Open points for the designer to raise, not to decide

1. **The Read is not ruled.** Sentence wording, when each sentence fires, and whether a summary appears every cycle are with the operator (six questions in the read spec).
2. **Commentary is not stored yet.** If the Read is to be replayable later, the `tape_live_read` table has to be built first.
3. **The present page has not been checked against live rows**, and it does not yet apply the newest-run rule of section 4.
4. **"Between chain runs" is not available live.** The live path is 5-minute; 1-minute data exists only after the close.
5. **Which pin.** The Board's "Pin" changed definition on 26 Nov; which one the Tape tile anchors to is an open operator decision.
6. **Wall outside the recorded strikes** is common on NIFTY. Widening the recorded set is a recorder decision, not a design one; the view needs a clear state for it.
7. **Load time:** the present page takes 10 to 15 seconds to fill on a full day. The design should not need every row of the day for Layers 1 and 2.
