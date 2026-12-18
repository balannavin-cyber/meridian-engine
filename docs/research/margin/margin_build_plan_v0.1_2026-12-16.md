<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_build_plan_v0.1_2026-12-16.md -->

# Margin lane: build plan v0.1

Written Wed 16 Dec 2026 by the margin lane. **Stage 0 runs now; every later stage starts only after its gate.** Brief: `claude/engine_to_margin_lane_brief_2026-12-13.md` plus addendum 1.

## Before anything goes into project knowledge

| Blocker | Rule | State |
|---|---|---|
| Project knowledge at 1,890,024 / 2,000,000 (94.5 %) | PK Protocol P7: above 90 %, no lane adds a file until the engine runs the P6 audit and owners prune | **Waived by the operator, 16 Dec 2026 07:53 IST** ("You proceed. I will ask Engine lane to clean up PK"). The margin lane writes only these small files. |
| No `margin` row in STREAMS.md §1 | P9: a lane exists only once its row is written by the engine and approved by the operator | The operator passes the row below to the engine. The operator's instruction to proceed opens the lane in the meantime. |

Proposed STREAMS.md §1 row (for the engine to write):

| Lane | Series | Status | Project folder | Git home | ID prefix |
|---|---|---|---|---|---|
| Margin | MR-MG / **MG1** | live from approval | `claude/margin/` | `meridian-engine` : `docs/research/margin/` on `main` (until it has its own repo) | `TD-MG<n>-NEW-k` |

Engine-owned objects it touches: none in Stages 0 to 3. In Stage 4 it reads position definitions from the replay's output, not from the database. Boxes: **Local only.** Nothing runs on the production box (brief §6).

## Hub reading of Task 1 (engine lane, relayed by the operator 16 Dec 2026 11:31 IST)

Task 1 accepted; Stage 1 may start (Local only). Four points, and how this plan meets them:

1. **NSE files downloaded and kept first.** `margin_fetch_nse.py` saves the overnight (`i1`) and end-of-day (`s`) files for 77 days into `margin_data\nse\`.
2. **Several expiries from the start.** The function takes legs in any number of expiries. Stage 1 parses the calendar spread (intra-commodity) charge tiers, and the Stage 2 tests include a two-expiry book with a planted spread-charge defect. Addendum 1 cases A3.1, A3.2 and A3.4 already need this.
3. **Which file gives a day's margin: proposal, to be ruled before Stage 2:**
   - **Entry and intraday margin** for a day: that day's **beginning-of-day file** (NSE `i1`, created the evening before; BSE `-00`, about 04:30 IST). This is what a broker uses before the open, and it is the file the Stage 3 broker reading checks against.
   - **Margin carried overnight**: that day's **end-of-day file** (NSE `s`, about 17:30; BSE `FINAL`, about 18:35). This is what the clearing corporation holds against the position at the close.
   - The replay reports both per position and day, and builds initial, peak and average margin from them. The intraday files (NSE i2 onwards, BSE 01 to 04) are not used unless the operator asks.
   - Expiry day: the beginning-of-day file of the expiry day, plus the extra ELM and the calendar offset withdrawn (addendum 1, A1).
5. **Which clearing corporation's file per index. Ruled 16 Dec ("NSE for NIFTY, BSE for SENSEX"); revised by the operator 17 Dec 2026 13:48 IST: NSE Clearing's file for both indices.** The Stage 3 readings fit only NSE's file for SENSEX (record, 17 Dec 13:35). Background: The Stage 1 inventory (26 Aug 2026) shows each file carries both indices under interoperable clearing: NSE's file has SENSEX options, BSE's has NIFTY options, with slightly different parameters (NIFTY calendar spread charge 432 per unit on NSE, 424 to 432 on BSE; SENSEX 1,380 on NSE, 1,356 to 1,380 on BSE). The parser keeps all four; the function takes the choice as an input. Proposal: each index from its home exchange's file (NIFTY from NSE, SENSEX from BSE), unless the operator's broker clears both through one corporation. The Stage 3 broker reading settles which matches.
6. **Lot sizes:** from engine ruling S110-B4 (NIFTY 65 from January 2026 contracts; SENSEX 20), held in a table keyed by expiry, not in code. The reported SENSEX change to 25 for January 2027 expiries is outside this period and stays unverified.
4. **Git home for the scripts:** every margin file in PK mirrors to `meridian-engine:docs/research/margin/` and leaves PK at this lane's close (PK Protocol P4).

The Rs 100 tolerance: ruled by the operator (above).

**Stage 3 outcome (17 Dec 2026).** Point 3 holds for what a broker blocks: Dhan sets the day's margin from the beginning-of-day file and keeps it all session (record, 17 Dec 11:44). ELM is taken on the near-month index future in the same file. Full rule and evidence: `margin_stage3_record_2026-12-16.md`.

## Data on Local

Risk files live in `C:\GammaEnginePython\margin_data\` (operator, 16 Dec 2026 11:31 IST): `bse\` and `nse\` subfolders. The folder is kept out of git by a local exclude, never committed.

## Stages

| Stage | What | Output | Gate to the next stage |
|---|---|---|---|
| **0. Feasibility** | (a) Run `margin_probe_nse.py` on Local: does a public file exist for each weekday from 24 Aug to 15 Dec 2026, per candidate address? (b) The operator downloads the BSE files for three dates by hand from the BSE risk parameter page. (c) The lane reads the formats and the clearing circulars. | `margin_feasibility_<date>.md`: a verdict per exchange (whole period / part / not available), addresses, gaps listed, not estimated | **The hub reads it** (brief §5) |
| **1. Parse** | A parser for one day's file per exchange: contracts, 16-scenario risk arrays, scan ranges, spread charges, ELM percentages. Standard library only. | Parser and tests. Each test day's contract count is checked against the exchange's own count. | Parsed risk arrays for three known contracts match PC-SPAN or the exchange's published values |
| **2. Compute** | A pure function `margin(legs, date, parsed) -> {span, elm, expiry_addition, total, files}`. Portfolio scan over the 16 scenarios, net option value, spread charge, expiry-day separation (A1.2), ELM by contract (A2). | Function, plus tests with deliberate defects that must be caught: a wrong sign on a leg, a missing expiry-day split, the wrong ELM base, a leg summed instead of netted | All tests pass, and every planted defect is caught |
| **3. Accept** | Brief §5 cases plus addendum A3: nine portfolios per exchange. The operator reads the broker calculator; the lane never logs in. | Acceptance record: function total, broker total, difference, cause | The broker figure is read **before 09:00 IST**, so the broker and the lane use the same beginning-of-day file. The function must match the exchange's part to rupee rounding. **Ruled by the operator, 16 Dec 2026 11:31 IST: no more than Rs 100 of unexplained difference per portfolio.** Any larger gap is a defect to find, not a tolerance. Broker add-ons are named separately. |
| **4. History** | Run over the replay's positions, on Local, for every day each was open. | Per position and day: SPAN, ELM, expiry addition, total, file names. A missing file stays a missing row. | The hub takes it into the replay (initial, peak and average margin per campaign) |

## Standing rules (brief §6, repeated)

- **Q1-R:** risk files may be downloaded for any day. No note states an option price or an index level on a reserved day, and MERIDIAN's stored prices for those days are never read.
- No credentials in chat or git. No broker login by the lane.
- Every figure is read or computed, never recalled. Candidate addresses in the probe are hypotheses to be tested, and the feasibility page reports only what the probe found.
