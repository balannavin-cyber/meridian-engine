# Futures OI (FUTOI): brief for the view designer

**Date:** 2026-12-08 (v3, 05:45 IST) · **From:** operator (MERIDIAN) · **Status:** brief for design. Nothing here authorises a build or a subscriber release.

**v3 changes (8 Dec):** session hours changed by SEBI on 7 Dec (§3, new §3a); the capture grid now runs to 15:45 with a post-close read at 15:55, and an expiring contract stops at 15:30 on its expiry day; the NIFTY near-month intraday drift is measured and the intraday OI direction for that contract is held back (§4a); basis after 15:30 is flagged (§5); §7 time-axis note rewritten. Evidence: `claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md`, `claude/futoi/futoi_gap_register_2026-12-08.md`.

**v2 changes (4 Dec):** the live close is not the official close (new §4a); day-to-day quantities use the exchange's official end-of-day file (§5, §6); §7 time-axis note and §8 point 1 corrected.

## 1. What this is, in one paragraph

MERIDIAN already shows the **options** side of NIFTY and SENSEX: where open interest sits by strike, gamma, walls and pin. It cannot show what is happening in the **futures** market. FUTOI fills that gap. Every minute of the trading day it records the open interest (OI), the last price and the volume of each live NIFTY and SENSEX index future. OI is the number of open positions. Comparing how OI moves against how price moves answers a single question: **is the current move backed by traders opening new positions, or by traders closing old ones?** For example, a rise with OI rising means new longs are coming in. A rise with OI falling means shorts are covering. The options chain cannot tell these two apart.

**What it is not.** It is not a signal. Two research tests found no confirmed predictive edge in futures OI (the next-session test, C1, was not confirmed; nor was the 30-minute continuation test, Stage 1). The view must therefore describe **positioning**, never forecast. A fixed label goes beside it: **"Positioning, not a forecast."**

## 2. A short primer on futures OI

- **An index future** is a contract to buy or sell the index at a fixed price on its expiry date. Each index has **monthly** futures, and three are live at any time: near (this month), next and far.
- **Open interest (OI)** is the number of futures still open. OI goes up when a new buyer and a new seller open a contract. It goes down when both sides close.
- **Roll:** before the near contract expires, traders move positions into the next month. Near OI falls and next OI rises, but total positioning has barely changed. For that reason the headline number is **F = near + next + far OI**, which is unaffected by the roll.
- **The four classic readings**, from the direction of price (P) and OI (F) over a window:

| Price | OI | Reading |
|---|---|---|
| ↑ | ↑ | Long build-up (new buyers) |
| ↑ | ↓ | Short covering (sellers closing) |
| ↓ | ↑ | Short build-up (new sellers) |
| ↓ | ↓ | Long unwinding (buyers closing) |

"Flat" applies when either move is negligible. "Strong" applies when both moves are larger than usual for that time of day.

## 3. What is ingested, and at what resolution

| Item | Detail |
|---|---|
| Indices | NIFTY and SENSEX, both shown |
| Contracts | the near, next and far monthly futures for each index (currently 3 + 3 = 6 contracts) |
| Source | the broker's (Dhan) market-quote API, one request per minute for all 6 contracts |
| Cadence | **once a minute**, at second :30, every minute **09:15 to 15:45 IST**, plus one post-close read at **15:55**: 392 time points per contract. On a contract's **own expiry day** it is read 09:15 to 15:30 plus one post-close read at 15:40: 377 points (§3a). In force from 8 Dec 2026; before that the grid was 09:15–15:30 plus 15:40. |
| Rows per day | 392 × 6 = **2,352**; on a day when one contract expires, 377 + 5 × 392 = **2,337**. Under the old grid: 2,262 a day, passed 1–4 Dec; 7 Dec passed at 2,256 (one minute, 15:30, returned no data). |
| Fields per contract per minute | last traded price (LTP), open interest, volume |
| Writer health | the writer runs every weekday at 09:10 IST, and each day ends with a pass/fail verdict on completeness |

**Data history:**
- **Live** capture begins on **30 Nov 2026**. The first day was partial; complete days start on 1 Dec.
- **Fyers backfill** (a separate table, **`fyers_futures_bars_1m`**) runs to **27 Oct 2026 (NIFTY)** and **29 Oct 2026 (SENSEX)**.
- **Gap:** between 30 Oct and 29 Nov there is **no futures OI from any source**. Any history view, such as "the last 20 sessions", has to show that gap as a gap (§7).
- **Minutes the old grid missed:** 15:31–15:39 on 30 Nov–4 Dec (F&O traded to 15:40 then), and 15:30 plus 15:41–15:45 on 7 Dec. Listed in `claude/futoi/futoi_gap_register_2026-12-08.md`; drawn as gaps.

## 3a. Session hours (SEBI circular of 15 Oct 2026, in force 7 Dec 2026)

- **Index futures and options trade until 15:45 IST on all days.** On an expiry day, the **expiring** index contracts stop at **15:30**; the others trade to 15:45.
- Index futures are monthly, so this touches **one contract on its own expiry day**: next are NIFTY DEC on 29 Dec and SENSEX DEC on 31 Dec 2026.
- **The cash market runs a closing auction (CAS) from 15:30 to 15:40,** then a post-close session 15:50–16:00 at the closing price. The spot index is not continuously trading after 15:30 (see Basis, §5).
- **The expiring index future settles** at the index value computed from constituents' VWAP over the last 30 minutes of continuous trading (15:00–15:30).

For the view: after 15:30 on its expiry day, the expiring contract is shown as **closed** (a named state), and its OI stays at its last value until it drops out of the contract list the next morning. F (near + next + far) during 15:31–15:45 on an expiry day therefore includes a closed contract; label it so.

## 4. What is stored

Table **`public.futures_oi_1m`**. One row = one contract × one minute.

| Column | Meaning | Designer note |
|---|---|---|
| `symbol` | NIFTY or SENSEX | |
| `expiry_date` | the contract's expiry | |
| `expiry_rank` | 1 = near, 2 = next, 3 = far, as at that day | changes after each expiry (the roll) |
| `ts` | the IST minute the row belongs to, stored in true UTC (09:15 IST = 03:45Z) | **the time axis**: always group and join on `ts` |
| `trading_day` | IST date of `ts` | |
| `ltp` | last traded price of the future | |
| `oi` | open interest **in index units, not contracts** | contracts = `oi / lot_size` |
| `volume` | traded volume, in index units | **not yet established** whether this is the day's running total or the volume for that minute; confirm before charting |
| `lot_size` | units per contract, **for that contract** | differs between contracts of the same index (SENSEX DEC = 20, JAN = 25; NIFTY = 65) |
| `security_id`, `last_trade_time_raw`, `captured_at`, `source` | provenance | not for display; `last_trade_time_raw` has an unverified time zone |

**Units:**
- Show OI in **contracts** (`oi / lot_size`) or as a **%** change.
- Raw OI must never be summed across contracts with different lot sizes as if it were contracts. To get F in contracts, convert each contract first, then add.
- Moves are better compared across the two indices in %, not in absolute numbers.

**Not in the table, needed from elsewhere:**
- **Spot index price**, for basis (futures minus spot). It comes from the existing spot snapshots.
- **Derived quantities.** Nothing derived is stored yet: no F, no changes, no classes, no roll share. A compute view still has to be built (Stage 3). That view is part of this design work, and its definitions are listed in §5.

## 4a. Live close vs official close (measured 30 Nov–3 Dec 2026)

Our 15:40 row was compared with the exchanges' official end-of-day OI (NSE and BSE UDiFF bhavcopy) for each contract and day.

- **SENSEX, all three contracts:** within 0–4 contracts on every day; exact on 3 Dec.
- **NIFTY next and far:** within 1–31 contracts.
- **NIFTY near month (DEC): ours is higher than official every day, by 1.3 % to 4.8 %** (2,467 to 9,018 contracts). The gap changes size day to day.
- **The day-to-day change can flip sign.** NIFTY DEC, ours vs official: 30 Nov→1 Dec **+2,623 vs −2,592**; 2→3 Dec **−1,716 vs +923** contracts.

Consequences for the view:
1. Every **day-to-day** quantity (change since previous close, day class, history) uses the **official** end-of-day OI, which would be loaded daily after the files are published (NSE about 15:30–16:00; BSE after 16:45). That load does not exist yet.
2. **Within the day,** changes come from the live feed.
3. The board must never place a live number and an official number side by side as if they were the same measure. Each carries its own label.
4. **The NIFTY near-month live OI drifts upward during the day and is reset overnight.** Each morning (1–4 Dec) the live OI at 09:15 equalled the previous day's official figure within ±165 contracts. During the day it rose every day, even when the official day change was negative: 09:15 → 15:40, **+6,261 / +3,938 / +3,412** contracts on 1 / 2 / 3 Dec, against official day changes of **−2,592 / −1,118 / +923**. Why is not established; the overstatement is not a stable share of the day's volume, so no correction exists.
5. **Until the drift is understood, the NIFTY near-month intraday OI direction stays out of the Read and the classes.** It can be laid out, marked provisional. SENSEX and the NIFTY next and far contracts matched the official close and are not held back.

## 5. Quantities the view would show (to be computed, not stored today)

| Quantity | Definition |
|---|---|
| **F** | total OI across near + next + far, in contracts; **F1** (near only) shown beside it |
| **ΔF** | change since the previous **official** close (exchange file, §4a); since today's open (live); over the last 15, 30 and 60 minutes (live) (contracts and %) |
| **ΔP** | price change over the same windows (near-contract LTP) |
| **Class** | the four-way reading from §2, for each window, plus "flat" and "strong" |
| **Day class** | close-to-close class for the previous session, from **official** OI and official close price only (§4a); context before the open |
| **Roll share** | next OI ÷ (near + next), shown only in roll week; outside it, the row shows a named state |
| **Basis** | near-future LTP minus spot, in points. **From 15:31 to 15:45 the spot index is in the cash closing auction (§3a), not continuous trading:** basis in that window is flagged, not shown as a normal value |

The thresholds for "flat" and "strong" (time-of-slot medians) need measured values. Until they exist, the view says "threshold not yet measured" and does not use made-up cut-offs.

## 6. The view: the board's three-layer pattern

A **separate Futures tile**, shown for both indices. It follows the same pattern as the rest of the board.

**Layer 1 — Read.** One sentence per index, descriptive and past tense, for example: *"NIFTY futures: rally on short covering since 11:30; positions down 1.2 % since the open."* It is built from the current 30-minute class, when that class started, and ΔF since the open. The label **"Positioning, not a forecast."** sits beside it.

**Layer 2 — Changes.** Numbered rows:
1. F now; its change since the open (live); its change since the previous **official** close, labelled as such (contracts and %).
2. Class now, over 15, 30 and 60 minutes ("strong" where it applies).
3. Price change since the open.
4. Roll share (roll week), or a named state.
5. Basis (points).

**Layer 3 — Deep dive.**
- **Class strip:** the session's 15-minute classes as a coloured row, NIFTY above SENSEX.
- **F and price** through the session on one chart, shaded by class.
- **Near, next and far OI** through the session. This shows the roll.
- **Futures-implied forward** beside the option-implied forward.
- **History:** day classes over recent sessions, from official end-of-day figures (§4a), with the October–November gap drawn as a gap.
- **Operator only, labelled exploratory:** OI change at the nearest put-wall strike when spot is within 0.15 % of it. This is an unconfirmed observation from about 24 cases, and the label must say so.

**Subscriber version (later, only by operator ruling):** Layers 1 and 2 only, with the same label and no exploratory item.

## 7. Board rules the design must follow

- **Gaps are drawn as gaps, never as zero.** A missed minute, a missing contract or the Oct–Nov hole shows as a break or a named absence, not as 0.
- **Colour carries sign only.** Cool (blue) means OI added; warm (orange) means OI removed. Not green/red, and not good/bad. Size is shown by length, not colour strength. Signs are always written out (+ / −).
- **Wording:** descriptive, past tense, no predictive verbs. The text passes the board's existing wording lint.
- **Time axis:** IST minutes from `ts`, 09:15 to 15:45, then the post-close point 15:55. The 15:55 point is the live feed's read after the close. It is **not** the settled or official close (§4a) and is not a 15:46 continuation. Do not label it "close". On a contract's expiry day its own session ends 15:30 and its post-close point is 15:40. Rows dated before 8 Dec end at 15:30 plus 15:40.
- **Operator first:** the tile is operator-only until the operator has used it for about two weeks and made a ruling.

## 8. Open points for the designer to raise, not to decide

1. **Validation is partly done.** The close check against the official exchange files (30 Nov–3 Dec) is recorded (§4a). The intraday check against a second live source (Fyers) is pending: a probe first establishes whether Fyers returns OI for live contracts. The old wording ("five sessions against Fyers") could not be met, because the stored Fyers data ends 27/29 Oct and live capture starts 30 Nov.
2. **The table is labelled operator-only, with no board surface.** Wiring a board view to it needs an engine-lane ruling and a change to that label.
3. **Volume meaning** (day running total, or per-minute volume) must be confirmed before volume is charted.
4. **The roll** on the day after each monthly expiry should be checked by hand on the first occurrence (NIFTY's next monthly expiry is end of December).
5. **Thresholds** for "flat" and "strong" need a measurement pass. Until then the view uses named states.
