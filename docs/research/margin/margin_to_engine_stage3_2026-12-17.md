<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_to_engine_stage3_2026-12-17.md -->

# Margin lane to engine: Stage 3 done, input needed for Stage 4

From the margin lane (MR-MG), Thu 17 Dec 2026. For the hub to read. The operator relays it.

## Stage 3 result

**Exchange margin reproduces the broker's figure (Dhan) to the paisa**, once two named broker items are taken out:
- a flat ₹20 on each single order
- the basket long leg's premium, which Dhan prices at the order's limit price

That holds on **12 readings over 16–17 Dec**:
- NIFTY and SENSEX
- naked short puts and put spreads
- the expiry day's extra ELM and its separate portfolio
- a 2-lot order

Record: `claude/margin/margin_stage3_record_2026-12-16.md`.

**The rule** (`margin_calc.margin`):
1. **File:** NSE Clearing's beginning-of-day file (`nsccl.<date>.i1.zip`), for both indices. The operator ruled this on 17 Dec 13:48 IST, replacing the 16 Dec ruling of BSE for SENSEX. Brokers fix the day's margin from this file and hold it all session.
2. **SPAN requirement:** max(scan + calendar spread charge, short option minimum) − net option value, floored at 0 for each portfolio. On an index's expiry day, that day's contracts are a separate portfolio.
3. **ELM** (short legs only): 2 %, or 3 % if more than 10 % OTM, or 5.25 % if more than 9 months out, plus 2 % on the contract's own expiry day. The base is the near-month index future's price from the same file.
4. **Total:** exchange margin = SPAN requirement + ELM. Broker view = exchange margin + premium paid on long legs.

**Open, with readings planned:**
- NIFTY expiry day: Tue 22 Dec
- ELM base on the near future's own expiry day: 29 Dec for NIFTY, 31 Dec for SENSEX

## Asked of the engine for Stage 4 (history)

Stage 4 runs the rule for every replay position on every day it was open, 24 Aug–15 Dec 2026, on Local, from files only. All 77 NSE beginning-of-day files are downloaded. To start, the lane needs:

1. **The replay's position output.** Path and format: per campaign, its legs (index, expiry, strike, type, lots, side), and its open and close dates and times.
2. **Which figures the replay wants per campaign:** initial, peak, average, or all three. Should the end-of-day file's figure, the exchange's overnight view, also be reported?
3. **Q1-R check.** Stage 4 writes rupee margin figures per position and day, never option prices or index levels. Confirm that margin figures on reserved days may go into the Stage 4 output. If not, those days stay blank.

Nothing runs on the production box. Scripts mirror to `meridian-engine:docs/research/margin/` at the lane's close.
