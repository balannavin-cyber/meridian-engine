# Engine (hub) to a new lane: historical exchange margin for MERIDIAN TRADE

Written Sun 13 Dec 2026, 20:55 IST, by the engine lane, on the operator's instruction of 20:47 IST ("maybe spawn another lane and give them the job"). This is the opening brief for that lane. It is self-contained. The lane does not start until the operator opens it.

Suggested lane name: **margin**. Its folder in project knowledge: `claude/margin/`. It follows `claude/MERDIAN_PK_Protocol_v1.md` like every lane and reports to the engine lane (hub), which sets priorities.

## 1. Why this lane exists

MERIDIAN TRADE now replays option positions over history (put credit spreads so far; hedges, reversals and redeployment next). To say what a position earned on the capital it tied up, the replay needs the margin the exchange would have required on each day the position was open. Today it has only two readings taken from a broker's screen on 13 Dec 2026 (one NIFTY spread-lot Rs 49,359; one SENSEX spread-lot Rs 48,445). The operator has ruled that those two figures are used for now, knowing they differ from the true historical figures, and that the proper calculation is built separately. This lane builds it.

## 2. The job, in one sentence

Given a portfolio of index option legs (symbol, expiry, strike, type, side, lots) and a date, return the exchange margin for that portfolio on that date, split into its parts, from the exchanges' own published risk files, with the source file named.

## 3. What is known so far (from the consultant's reading of the exchange documents; to be verified by the lane, not assumed)

- Both NSE Clearing and ICCL (BSE) use portfolio-based SPAN: sixteen price and volatility scenarios, applied to the whole portfolio, so offsets between legs are recognised. Margin is not the sum of each leg's margin.
- Index price scan range: six standard deviations scaled by the square root of two, with a floor of 9.3 % of the underlying. Volatility scan range: 25 % of annualised EWMA volatility, floor 4 %.
- Extreme loss margin: generally 2 % of notional on short index options, higher for some deep out-of-the-money and long-dated contracts, and an extra 2 % on short index options on expiry day.
- Net option value enters the calculation. Calendar spread charge for index contracts: 1.75 % of the far month.
- The exchanges publish SPAN risk parameter files (NSE: beginning of day, several intraday updates, end of day; ICCL: an equity-derivatives risk parameter file facility) so that members can compute margin themselves.

## 4. First task: can it be done at all? (answer before building anything)

1. Do the historical risk parameter files exist, for free and without a member login, for every trading day from 24 Aug 2026 to today, for NSE index options and for BSE index options? List what was found per exchange, with the date range and the address, and what was not found.
2. What is the file format, and does it carry the risk arrays per contract (so the engine only sums scenario losses), or only the parameters (so the scenario prices must be recomputed)?
3. Where is the extreme loss margin per contract published, per day?
4. What does a broker add on top (the operator's broker shows "SPAN" and "Exposure margin" separately)? Is the exchange figure enough for the research, or must a broker rule be modelled too?

Deliverable for this task: one page, `claude/margin/margin_feasibility_<date>.md`, with a verdict per exchange: usable for the whole period, usable for part of it, or not available. Where a file is missing, say so; do not fill the gap with an estimate.

## 5. Second task, only after the hub has read the first

A small pure function, in the style of `merdian_compute/situations/harvest.py` in the `meridian-engine` repository (standard library only, no network, tests with deliberate defects that must be caught):

- input: the legs of a portfolio, the date, and the parsed risk data for that date;
- output: SPAN, extreme loss margin, any expiry-day addition, the total, and the names of the files used.

Acceptance: for at least three portfolios on a current day (one naked short option, one put credit spread, one iron condor, on each exchange), the function's total matches the figure shown by a broker's margin calculator for the same legs on the same day to within a stated tolerance, and every difference is explained. The operator reads the broker figures; the lane never asks for credentials.

## 6. Rules the lane must keep

- **Q1-R.** A frozen study reserves certain index-days until 29 Jan 2027 (NIFTY 27, 30 Nov, 1, 4, 7, 8, 11, 14 Dec; SENSEX 1, 2, 3, 8, 9, 10 Dec, and later controls). The lane does not read MERIDIAN's stored option prices for those days. Exchange risk files are public reference data and may be downloaded for any day, but nothing derived from them that states an option price or an index level on a reserved day is written into a note.
- No secrets in chat or git. No broker login by the lane.
- Figures and dates are computed or read, never recalled. A missing file is reported as missing.
- No production change. Nothing this lane writes runs on the production box until the hub has asked the operator.
- The lane writes only in `claude/margin/`. It reports to the hub in a file there; the operator relays one overall note, not a stream of small ones.

## 7. What the engine lane does meanwhile

It keeps using the two 13 Dec readings, labelled as approximate in every table, and reports rupees per lot and results as a share of the maximum loss as its main figures. When this lane delivers, the replay takes the margin per position per day from it, and reports initial, peak and average margin for each campaign.
