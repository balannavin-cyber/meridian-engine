# Operator-supplied study: the parity target's author — market read, positions and product (Mar–Oct 2026)

> Source: operator's PDF `parity_target_analysis_Mar-Oct2026.pdf` (10 pp, dated 2026-10-02), text extracted verbatim with `pdftotext -layout`.
> **Edits made, and only these:** every occurrence of the product's name replaced with "the parity target" (standing rule); page footers and repeated running headers removed.
> P&L figures are the author's own self-reported numbers, not audited. Post numbers (#nnn) refer to the operator's spreadsheet of 612 posts.

```text
The parity target's author — market read, positions and the parity target (Mar–Oct 2026)


The parity target's author — market read, positions
and the parity target (Mar–Oct 2026)
  ​Oct 2, 2026       · ​@Navin Balan

Read from all 612 the parity target's account posts (2 Mar – 2 Oct 2026) and all 310 images in them.
Post numbers (#) match the spreadsheet; image references (e.g. 449_1) match the files in
the zip. P&L is his own reported figures, not audited.

     His method changed, and so did his P&L. In Mar–Apr he traded price action and gap-
     proofed payoffs, and two gaps cost him over ₹1.5 Cr. After building a dealer-gamma
     dashboard in April, he reported ~₹65L+ in July, ₹1.64 Cr in August (6.56% on ₹25 Cr)
     and ~₹1.52 Cr in September (~6%).
     Core trade: sell premium where dealer gamma is most positive and concentrated,
     centred on the pinning strike, sized by how locked the pin is. Dispersed or negative
     gamma → defined-risk or ratio structures.
     Three-layer book: a long-dated base, a monthly "reference" carrying the view, and
     weekly/expiry shorts that collect premium and reshape delta.
     the parity target is a pin-and-concentration terminal. Its signature pieces — HHI
     concentration, a four-state pin model with a time multiplier, a "pressure" ranking, and
     today's-flow-vs-standing-book delta — are all outside MERDIAN's L1–L14 list.


How his approach evolved
He moved from price action to dealer-gamma positioning over April–July, and his reported
results improved after the switch.


  Period                       What he was doing                         Tooling             Result he reported

  March                        Price action (FVG,                        AlgoTest payoffs,   Discretionary +₹1.47 Cr
                               liquidity sweeps),                        TradingView         (#077); algo book
                               market profile, gap-                                          −3.8% on ₹2.4 Cr
                               proofed overnight                                             (#079)
                               payoffs ("payoff
                               engineering"). No
                               gamma at all.


  Period                       What he was doing                         Tooling                  Result he reported

  April                        Bearish; hit by two gaps                  AlgoTest + his v1        April series +₹34.6L,
                               (8-Apr −47L, 13-Apr −                     dashboard                negative after charges
                               ₹1.10 Cr). Spent three                                             (#171)
                               weeks building a
                               gamma dashboard, first
                               shown 27-Apr (#169).

  May                          Positive-gamma regime;                    Dashboard with           Monthly figures don't
                               pin-centred iron flies;                   Cockpit / OI / Flows /   reconcile across his
                               publishes his GEX                         Vol tabs                 posts
                               method (#246).

  June                         Back to market profile                    Vtrender footprints,     No monthly total
                               and order flow; explains                  AlgoTest                 stated
                               why he quit 0DTE back
                               in April ("RV > IV since
                               2024"); moves to
                               longer-dated books.
                               Runs a Telegram
                               channel with live calls.

  July–August                  the parity target beta (live 7-                   the parity target                Jul ~₹65L+ (#387); Aug
                               Aug for Zerodha API                                                ₹1.64 Cr on ₹25 Cr
                               users, #412). Trades off                                           (#432)
                               HHI and pin state.

  September–                   Monthly reference +                       the parity target (Delta,        Sep ~₹1.52 Cr gross,
  October                      weekly shorts; "flow vs                   Flows, Key Levels)       ~6% (#572, text only)
                               book" delta signal; sizes
                               0DTE straddles by pin
                               rank.


FY25-26 (to March): 47.5% ROI, ₹6.34 Cr net on ₹13.34 Cr average margin (#077).


His read of the market
His pin-and-gamma reads near expiry worked far more often than his directional calls, and
even his strongest pin state failed once (29-Sep).

What he believes about the market now

     Realized vol has run above implied since 2024. Gaps are bigger and 0DTE premium
     selling no longer pays; he stopped 0DTE in April except a 1DTE fly with a defined loss
     (#263, #328, #332).


     Dealer hedging drives expiry prices. Positive gamma: dealers sell rallies and buy dips,
     so price pins. Negative gamma: hedging runs with the move (#359, #361, #499).
     The 3:15 PM closing auction is a hazard on expiry days. He blamed it for 13-Aug (+8.8L
     at 3:20 → −3.12L at 3:30) and 10-Sep, and commented on SEBI's consultation paper
     (#422, #467, #476).
     Macro-bearish on India's relative performance (STT, capital-gains tax, weak INR),
     while holding long-dated bullish books and buying stocks in drawdowns (#033, #286,
     #296).

Calls that worked


  Date               Read                                                Outcome

  1-Oct              SENSEX 0DTE straddles at the top-5                  +16.5L for the day, after switching
                     pin strikes                                         directional and back (#582, #586,
                                                                         #590)

  22-Sep             Put wall 23,300 ≈ flip 23,311 → buy                 56.75 → 110+, +18.7L (#512, #513, #517)
                     23300 CE

  24–25              1DTE compression bet, net GEX hugely                Booked 57L (#430, #432)
  Aug                positive

  11-Aug             HHI up to 0.20, 34% of gamma at                     Booked 40L+ (#418, #419)
                     24,500 → full size on the pin

  13–14 Jul          24,200 iron fly, re-centred lower as                Booked 58.7L (#354, #356)
                     market fell

  14-May             Strong positive gamma, dampening at                 Closed 19-May weekly +39.1L (#212,
                     23,500                                              #222)

  30-Apr             Spot below flip, pin zone 24,000 →                  +27.9L at ~1:20 R:R (#185, #186)
                     reversion


Calls that failed


  Date               Read                                                Outcome

  28–29              the parity target pin LOCKED at 22,900                      Settled ~22,716 on a negative-gamma
  Sep                                                                    day; he still made +38.9L by flipping
                                                                         intraday (#557, #572)

  15-Sep             Bullish from 24,200                                 NIFTY fell 1,000+ pts; weekly shorts
                                                                         more than offset it, book +60.7L
                                                                         (#479)


  Date               Read                                                Outcome

  27–31              "Very aggressive bullish" monthly put               About −20L on the put legs by 31-Aug
  Aug                spread, then doubled                                (#434, #436, #445)

  17-Jul             "Ultra short" (net short calls + put                Rally hit first; −33.5L by 2:20 PM (#364,
                     calendar) before Reliance results                   #366)

  1–3 Jun            "Nifty is long"                                     Booked −11.5L on 3-Jun (#260, #265)

  13-Apr             Expected a flat open after US–Iran                  Opened −₹1.8 Cr, closed −₹1.10 Cr
                     talks                                               (#120, #129)

  18-Mar             Vol crush expected                                  Gap down next day (#044, #046)


How he thinks
Regime and concentration decide whether and how he sells; direction comes second.

Reading positioning

 1. Four questions (#382): where is dealer positioning concentrated, what is vol pricing,
     will gamma suppress or amplify, who is forced to buy or sell.
 2. Regime decides the structure, not the view. He claims a NIFTY short straddle sold
    only in positive gamma with a sustained pin score won 74% of days over 2025, and that
     unfiltered it likely loses (#202). His June research bucketed straddle decay by gamma
     regime over 5 years, including a "skip low-gamma days" filter test (315_1).
 3. Concentration matters as much as the net. Low HHI (dispersed) means a weak pin
     and fast repricing, so ratio spreads or defined risk. High HHI or a locked pin means a
     full-size fly or condor centred on the pin (#385, #392, #418).
 4. The pin moves. A leader is not a locked leader; re-centre when the pin migrates (#416,
     #433, #447).
 5. Read GEX on two bases. Standing OI and today's ΔOI can disagree; "negative on
     standing, positive today" means moves get dampened (#456, #480).
 6. Today's flow vs the standing book is the signal he now ranks highest. Opposite signs
    mean the day is pushing against the position: covering or exhaustion, not fresh selling
     (#522, #525, #596).
 7. The flip is the regime line. Put wall on the flip = strong support. Put wall moving lower =
     short calls harder (#512, #554).
 8. GEX is a model, not a fact. Never trade it alone (#388). He admitted early on that his
     sign convention may be wrong for India (#172).


 9. Distrust the first 30–45 minutes. Flow classification "is running on almost nothing"
     before ~10:00 (#533).

Risk

     Overnight risk must work for you. He stress-tests a 2.5% gap with IV +20% before
     carrying (#003, #006).
     Watch vega when hedged. Hedges lag in a gap and negative vega does the damage
     (#131, the −₹1.10 Cr day).
     Stops: 1% of deployed margin per trade (#347, 336_2) or a fixed amount, e.g. 7.5L
     against a 24L max profit (#426); about 2% of capital as the worst day (#563); on a
     compression bet, give back all open profit (#430).
     Don't average losers; scale into winners (#429, #540). He broke this himself,
     martingaling an October straddle to −12.6L (#472).
     Buy hedges late: sell gamma at the open, buy wings after premiums collapse or at end
     of day (#102, #538).
     Costs are a real line item: charges took ~30% of March gains (#044) and ~20L in April
     (#147). He backtests with bid/ask plus 0.15% slippage (#299).


Positions and weekly management
He runs a three-layer book and does almost all his adjusting in the weekly layer, sizing up
at 1DTE when the pin firms.

The three-layer book (stated in #537; visible in screenshots from June onward)


  Layer                       Example from the                           Purpose               How he manages it
                              screenshots

  Base                        Short Dec 23000                            Vega and theta over   Rarely touched; rolled
  (Sep/Dec                    straddle ×50 lots,                         weeks                 when spot moves a
  expiry)                     rolled to 22500 on 29-                                           strike or more
                              Sep (529_1, 572_2); Dec
                              put ratio + short call,
                              breakevens −10% /
                              +16.6% (#296)

  Reference                   Buy 29-Sep 24000 PE                        Carries the           Held through
  (monthly)                   ×1200 / sell 24500 PE                      directional view      drawdown, doubled on
                              ×1000 (449_1); Oct                                               conviction; source of
                              22500 PE short ×100                                              most of his big losses
                              (539_1)


  Layer                       Example from the                           Purpose                 How he manages it
                              screenshots

  Weekly /                    Short calls and puts at                    Collects premium and    Adjusted daily: rolled
  expiry                      the walls; iron flies at                   reshapes delta          with price, re-centred
                              the pin                                    against the reference   on pin migration, added
                                                                                                 on strength or
                                                                                                 compression


The expiry-week routine

 1. Early week (T−5 to T−2): set the weekly layer around the walls — short calls above the
     call wall or short puts below the put wall, 100–500 lots against the reference. Example:
     15–18 Sep, put shorts rolled up from 22,600/22,800 to 22,900–23,500 as the market
     bounced (479_1 → 486_2 → 493_2).
 2. Day before expiry (1DTE): size up — "Charm starts doing the heavy lifting… This is the
     regime where I like to get aggressive" (#553). If HHI is balanced or compressed and the
     pin is STABLE or LOCKED, he centres a fly or condor on the pin; margin ~₹8–19 Cr, theta
     ~₹12–34L a day (24-Aug, 21-Sep, 28-Sep: #430, #503, #553).
 3. Expiry morning: book part of the profit at the open; on 26-May he took 50%, partly
     because exchange extreme-loss margin rises on expiry day (#238, #239). If the pin has
     moved, re-centre the shorts, e.g. on 24,600 on 10-Aug (416_2).
 4. Expiry afternoon: exit before 3:15 PM to avoid the closing auction (#426). When the
    put wall sits on the flip, take an intraday long-call reversion trade with a 30-pt stop
     (#517).
 5. 0DTE sizing by pin rank: 1-Oct SENSEX straddles were 100/70/50/35/10 lots across the
     top-5 pin strikes, with 250-lot wings each side (582_2/3). Size steps down by rank, not
     in proportion to the pressure score.

Typical sizes

     NIFTY weekly legs: 250–2,000 lots (lot size 65). SENSEX: 10–2,000 lots per leg (lot size
     20).
     Expiry iron flies: 1,000–2,500 lots, ₹8–18 Cr margin. SENSEX 11-Jun fly: 1,500 lots, max
     profit 91L, max loss 28L (#300, legs in 305_1). NIFTY 26-May fly: max profit ₹1.62 Cr,
     max loss ~90K (234_1).
     He says he deploys only ~40% of capital and keeps the rest to defend or average
     (#297).


the parity target: product clues
His most-used signals — HHI, pin state with time boost, pressure ranking and flow vs book
— are all outside MERDIAN's fourteen parity layers; IV term structure and surface
(L9/L10), which are on the list, barely appear in his posts.

What the product is

     Pitch (landing page, 350_1): "Where options pin the market" — maps where dealer
     hedging concentrates for NIFTY, SENSEX and BANKNIFTY. Version 2 adds five indices
     and a full-session replay scrubber (#597).
     Timeline: dashboard first shown 27-Apr after three weeks of building (#169) →
     roadmap announces beta on 1-Aug (360_1) → live 7-Aug for Zerodha API users (#412) →
     45 customers by late September (#560).
     Price: ₹4,999/month (#432, #484), ₹166/day (#433) or ₹133/day on a 6-month plan
     (#447); ₹34,999 one-time mentorship (484_1). Community needs a ₹30–50L book
     (#458, 382_1).
     Engine: IV and gamma re-solved every minute, so GEX moves even when OI doesn't
     (#595). Data via broker APIs (#394). Claude MCP connector, read-only with no order
     access (#477, #480), and a "Claude connection" setting (523_1). Public methodology
     page with 49 metrics (#484).
     Method (#246): classic GEX assuming dealers short every option
     (SqueezeMetrics/SpotGamma convention), per 1% move; plus an "India ΔOI" engine
     that classifies each contract as long buildup, short buildup, short covering or long
     unwinding from OI change vs price change since the previous close (#596). The put-
     GEX sign in the UI changed between 15-Jul and 21-Jul (359_1 vs 376_1).
     Layout: status bar with regime, net GEX, pin, flip, spot. Tabs F1 Overview, F2 Pin, F3
     Gamma, F4 OI, F5 Flows ("coming soon"), F6 IV on 31-Aug (447_1); by 16-Sep a Delta tab
     had appeared and Flows was no longer marked coming soon (485_1).

Feature map against MERDIAN's parity list


  the parity target feature                                 What it shows                           MERDIAN layer

  HHI concentration page                            HHI with dispersed / balanced /         Not on list
                                                    compressed labels (thresholds ~0.10
                                                    and ~0.25), 30-session history,
                                                    percentile, top-5 strike shares, call
                                                    and put HHI separately


  the parity target feature                                 What it shows                               MERDIAN layer

  Expiry Magnet (pin)                               Pin strike; state NO PIN → SHIFTING         L1, L2, L12; time boost
                                                    → STABLE → LOCKED with "held for"           not on list
                                                    time; conviction; runner-up margin; Γ
                                                    at pin; distance as % of σ to expiry;
                                                    time boost (1.13× at 5 DTE → 3.70× at
                                                    the 1DTE close; 525_3, 557_1)

  Pressure ranking                                  Top-5 strikes ranked on "pressure",         Not on list
                                                    not gamma ("the two invert"); leader
                                                    = 1.000; net Γ tagged LONG/SHORT.
                                                    Formula undisclosed (#558)

  Delta tab                                         Net delta of standing book vs today's       Not on list
                                                    flow, SAME/OPPOSITE SIGN badge,
                                                    zero-delta level

  Projected hedging flow                            Dealer buy/sell in ₹ Cr for ±0.5/1/2%       Not on list
  (May)                                             spot moves (198_2)

  Realized/implied ratio                            15-min realized vol vs ATM IV; >1.2         Not on list
  (May)                                             favours buyers, <0.85 sellers (198_3)

  Selling gate (April v1)                           Red "SELLING BLOCKED" checklist             Not on list (near L12
                                                    driven by pin, flip distance, regime        as a gate)
                                                    (169_1)

  GEX by strike ("Gamma                             Call/put/net gamma, call and put            L3, L4, L5, L6, L7, L8
  Battlefield")                                     walls, flip, spot; gamma/vanna/charm
                                                    amplify-dampen bars

  Key Levels card                                   Put wall, flip, spot, pin, call wall with   L1, L3, L4, L5
                                                    distances

  Radar                                             Polar plot of strikes around spot           L11, L12
                                                    sized by net gamma, scored pin
                                                    candidates

  Charm and vanna views                             Net charm and vanna by strike, vanna        L7, L8
                                                    flip, Δ per 1% IV

  OI views                                          OI by strike/expiry, top OI movers,         L13
                                                    minute-by-minute Streaming OI

  Net GEX intraday                                  Net vs day-wise GEX since open, flip        L3, L6, L14
                                                    over time, flip crossings


  the parity target feature                                 What it shows                             MERDIAN layer

  Daily close card                                  Standing delta vs today's flow, flip vs   L3–L5 + flow vs book
                                                    close, walls; emailed to customers


What this means for the S/R premium-selling experiment
These are my suggestions drawn from his practice, not his advice. The biggest one: put a
gamma-regime gate in front of every S/R sell.

     Gate entries on regime. His most consistent edge claim (#202) is that the same short
     straddle works in positive gamma with a sustained pin and loses otherwise. Require
     positive net GEX, or the strike inside the positive-gamma band, before selling.
     Treat put wall ≈ flip as high-quality support and the call wall as resistance. Selling puts
     below a put wall sitting on the flip is your "bounce from support" with a positioning
     reason behind it.
     Let concentration choose the structure: dispersed gamma (low HHI) → defined risk or
     ratio spreads; concentrated and stable → wider-winged or naked shorts centred on the
     pin.
     Scale by conviction tier. Start partial as you planned and add when the pin state firms;
     cut when it starts SHIFTING.
     When to sell the opposite side: in his practice it is pin-driven — once the pin is STABLE
     or LOCKED near spot at 1–2 days to expiry, both sides go on as a fly centred on the pin.
     Before that, the second side stays a hedge, not a full short.
     Design for two hazards: the 3:15–3:30 PM closing auction on expiry days (exit before
     3:15), and pin failure — even LOCKED broke on 29-Sep. His backstop is a stop near 1%
     of margin, or giving back the day's open profit.
     Your 70–80% exit by day 3–4 matches his habit. He books 50% at the open on expiry
     and won't "wait 2 hours for 4 pts decay" (348_2).


Caveats
     All P&L is self-reported; his April and May monthly figures don't add up across his own
     posts, and some screenshot numbers are approximate where text was small.
     He changed his GEX sign convention at least once, so older screenshot readings may
     not compare directly with MERDIAN's.
     Pressure, conviction and time-boost formulas are undisclosed; only their inputs and
     labels are visible.
     Videos in #123, #417, #419, #477 and #609 could not be viewed.


     Every claim was cross-checked against the source posts and images by a separate
     review pass; corrections from it are applied.


Sources
     the parity target's account on X — 612 posts, 2 Mar – 2 Oct 2026, captured 2 Oct 2026
     [parity-target site]
     Spreadsheet parity_target_posts_Mar-Oct2026.xlsx and image archive
     parity_target_images_Mar-Oct2026.zip (post # and image file names used
     throughout)
```
