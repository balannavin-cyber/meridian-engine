<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA_plan_v0.1_2026-12-24.md -->

# Data lane: the plan, v0.1 (Thu 24 Dec 2026)

**For the engine's review. Nothing is built.** Every pass line below was written before any comparison. A failed gate is recorded and not loosened; the build stops there.

## 1. The method in one paragraph

Take the 1-minute bars we hold for 1 Apr 2025 to 28 Aug 2026 and the stored snapshots from 26 Aug 2026, and cut them to one 5-minute chain (front and next expiry). From each leg's **last trade** and its open interest, solve once per run: forward from put-call parity, then volatility, gamma and delta. The solver exists and was checked: the expiry lane's `expiry_solver.py`, used unchanged. Every series below comes from that one pass. Last trades are used throughout, because quotes exist only from 26 Aug; quotes serve to check them.

## 2. Series by series

| Series | Source | Method |
|---|---|---|
| Chain (DX-02) | `hist_option_bars_1m` to 30 Mar 2026; `fyers_chain_bars_1m` to 25 Aug; `option_chain_snapshots` from 26 Aug | Last finished bar at each 5-minute mark, 09:20 to 15:10. A leg with no trade yet keeps its last known OI, with its age stored. Source on every row |
| OI change, walls, corridor, max pain (DX-04) | DX-02 | Board's formulas: largest put and call OI within 1.5 daily moves. OI change from two anchors, kept apart: the previous session's last OI, and 09:20. Expiry days follow ADR-034, with last trades in place of quotes for the straddle |
| Gamma family (DX-06) | DX-02 and the solve | Aggregation by the V2 rule v1.2, imported unchanged; only the gamma's source differs. Same method on every day from 1 Apr 2025, including the days V2 already covers |
| DEX (DX-05) | DX-02 and the solve | Call delta x OI x spot / 1e7; put delta = call delta - 1 |
| Volatility (DX-08) | DX-02 and the solve, both expiries | ATM IV, skew at 2 % each side, front less next, expected move. Clock: exact seconds to the contract's stop in force that day |
| Futures (DX-09) | Held | Count only; basis = near contract less spot |
| Breadth, daily (DX-10) | `equity_eod`; Fyers daily candles before its first day | 10, 20, 40-day averages recomputed for every day |
| Breadth in the day (DX-11) | Fyers 5-minute stock candles, kept as files | Advance or decline against the previous close, with the live 0.05 % band |

## 3. What Fyers allows (its documentation, read 24 Dec)

| Service | Prime plan | Meaning |
|---|---|---|
| Expired options and futures | NSE from 10 Oct 2018, BSE from 7 Aug 2023; 100 days a request; OI optional; IV and greeks optional | Covers the whole target period on both indices, so it can prove the older vendor year and replace any bad part of it. Its greeks are a third opinion only, never a source |
| Stock candles | Inside the day: NSE from 4 Dec 2017 (another page says 3 Jul 2017), 100 days a request. Daily: from 1998, 366 days a request | **Enough history to rebuild breadth from 1 Apr 2025**, once the probe below passes |
| Limits | 10 a second, 500 a minute, 500,000 a day. More than 3 breaches of the minute limit in a day blocks the account for that day | Our loader ran at about 5 a second with no error |

**Not in the documentation:** whether stock candles are adjusted for splits and bonuses, and whether renamed or delisted names still return. A probe of about ten names settles both before the full pull (HDFC Bank's 1:1 bonus of August 2025 is the test case). **A limit that stays:** the list of about 1,381 names is today's list, so names that have since left the market are missing from the past.

**Futures hole:** no pull is needed. It was filled on 8 Dec.

## 4. The proof material: overlap pull (DX-13)

The older periods have no stored walls, DEX or volatility to compare with. So the bar-based method is proven where both exist, and the older vendor is proven against Fyers.

- **Part A:** both indices, 5 to 30 Oct 2026 (18 sessions, free days, outside the hold-out), 12 expiries, about 5,400 calls.
- **Part B:** four weeks an index inside Apr 2025 to Mar 2026, one a quarter, fixed before the pull: the weeks of 16 Jun, 15 Sep and 15 Dec 2025 and 9 Mar 2026; three expiries a week so that front and next exist every day, 24 expiries, about 10,800 calls.
- Together about 54 minutes at 5 calls a second, on the Local PC, into files. **Open:** how the pulled bars reach the box, through the existing loader into `fyers_chain_bars_1m` (rows added, none changed) or cut to 5 minutes and sent as files. The lane brings one proposal after checks S03 and L5 show the room.

## 5. The gates

Compared at each stored run's own time, on October 2026, 09:20 to 15:10, NIFTY first, then SENSEX with its own verdict. Expiry days (NIFTY 6, 13, 19, 27; SENSEX 8, 15, 22, 29) get their own verdict, to 15:00. **Near-tie** = the runner-up holds 98 % or more of the leader (OI) or 95 % or more (gamma); near-ties are counted apart, and over 15 % of them makes the gate inconclusive. **Control on every gate:** the same comparison with the days shifted by one session must fail.

| Gate | Pass lines, all needed | Where the figure comes from |
|---|---|---|
| **G1a** Fyers bars against stored snapshots (Part A) | Sum of leg OI differences / total OI: at most 1.0 % front and 1.5 % next, every day. Total OI a side: median difference at most 0.3 %. Error at the right minute below the error three minutes earlier, every day | 15 Dec: 0.18 to 0.70 % over 8 groups. 17 Nov: medians 0.14 and 0.005 % |
| **G1b** Older vendor against Fyers (Part B) | The same lines; and at the same minute, error in price and OI below that of the minute before and after, every day | Futures OI from the same two vendors was equal at the same minute on 98 % or more of cells |
| **G2** OI and walls | Formula: stored chain through our code gives the Board's wall on 100 % of runs. Bars: same put wall and same call wall on 98 % of runs that are not near-ties. OI change a side: error at most 0.6 % of that side's OI on 95 % of runs. Max pain: same strike on 95 %, never more than one strike away | 17 Nov: largest strikes the same on 8 of 8 snapshots. The 0.6 % is two OI readings, each within 0.3 % |
| **G2b** Pre-open anchor | Previous session's last OI a side within 1 % of the stored pre-open figure. If it fails, only the "since 09:20" change is kept | Same basis; one test, one consequence |
| **G3** Gamma | Formula: stored vendor gamma through our code gives the stored V2 row to 1e-6. Own solve: same gross pin on 95 % of runs that are not near-ties; gross in the 5 % band within 5 % (median) and 10 % (nine runs in ten); same net sign on 95 % of runs where net is 5 % or more of gross; top share within 1 point (median) | 3 Dec: own pin equals the vendor pin on 98 to 100 % of ordinary runs; bars against quotes, gamma 0.8 to 3.0 % apart in 17 of 18 cells |
| **G4** DEX | Against the book rebuilt from stored vendor call deltas (put = call - 1): net difference at most 3 % of gross on 95 % of runs; same sign on 95 % where net is 5 % or more of gross. Ordinary days only: on expiry day the vendor's delta runs on another clock, so no comparison is valid and the series is marked "not externally checked" | Median gap between solved and vendor delta 0.003 to 0.0185 on ordinary days |
| **G5** Volatility | Against the same solve on quote mids: ATM IV within 2 % (median) and 5 % (95 % of runs); skew and front-less-next within 0.5 volatility points (median); expected move within 2 % (median) | Gamma moves as 1 / volatility, so the 0.8 to 3.0 % above applies; two readings of 2 % at IV 12 to 17 give about 0.5 points |
| **G6** Breadth | Stored good days, Sep to 26 Nov 2026: net score (-100 to +100) within 2 points (median) and 5 points (95 % of marks); same regime word on 95 %. Shares above the averages within 2 points on every day | About 5.6 % of names have no live tick; at a 40-point difference that moves the score by 2.2 |
| **G7** Futures | S09: 18 sessions on DEC and SENSEX NOV, 16 on NIFTY NOV (expired 23 Nov), one more each if Muhurat traded; no empty OI. Basis against stored basis: median difference at most 0.02 % of the index | The futures lane measured 3 to 5 points |

`hist_gamma_metrics` is compared with the rebuilt net gamma over the older year and **reported without a pass line**: it is another method.

## 6. Size

| Job | Machine | Size |
|---|---|---|
| Overlap pull | Local | About 16,200 calls, 54 minutes |
| Cut to 5 minutes | Box, after 15:55 | About 407 sessions x 2 indices, one query a day. The expiry lane's like job took about 6 seconds a day-pull: under 2 hours, in parts |
| Solve | Box, `ulimit -v 700000` | About 115,600 solves (407 x 71 x 2 x 2). The expiry lane's check ran 8,501 runs in 59 minutes, each solved about nine times: at that rate about 1.5 hours |
| Stored result | New table, one row a run and expiry: about 115,600 rows. Per-strike rows in files, not the database (it was about 35 GB when last measured) | The table's DDL goes to the engine |
| Breadth pull | Local | About 12,400 calls, 41 minutes; about 42 million 5-minute bars, files only; the result is about 29,000 rows |

## 7. Order

| Step | What | Waits for |
|---|---|---|
| 0 | The read-only checks | Operator |
| 1 | Overlap pull A and B; stock probe | Fyers login; engine's yes to this plan |
| 2 | G1a and G1b | Step 1 |
| 3 | **NIFTY, October 2026:** walls, gamma, DEX, volatility, one gate at a time | G1a; the route in section 4 |
| 4 | The same for SENSEX | Step 3 accepted |
| 5 | NIFTY June 2025, one month, then the older year, both indices | G1b; R2 for expiry days |
| 6 | 26 Aug to 26 Nov 2026, then 30 Mar to 22 May 2026 | Step 5; read grant (R4) |
| 7 | 25 May to 25 Aug 2026 (holds the hold-out) | The engine's separate word (R1) |
| Beside 2 to 6 | Breadth: probe, pull, G6. Local PC only | Step 1 |

Nothing is built after 26 Nov 2026 (NIFTY) or 30 Nov (SENSEX) before the Q1-R look.
