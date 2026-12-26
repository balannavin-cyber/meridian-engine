# Parity dovetail and post-parity line-up (S89 prep, 2026-10-03)

**Status: PROPOSAL.** Nothing here is a ruling, a build authorisation or a pre-registration in force. It writes up the operator's decision of 2026-10-03 — **finish the parity build first; the target-read tests become a post-parity replay and paper-trading exercise** — and lines up the work under that decision.

> **UPDATE — 2026-10-04 (S89 doc-close).** The rulings this file proposed (D-1…D-6 in §1.5, plus L11 and the E-D items in §2 P0) **have now been ruled.** Canonical record: `docs/research/s89_rulings/rulings_s89.md`. Their dispositions are annotated in the dated section at the foot of this file ("S89 doc-close dispositions"). This file stays a PROPOSAL for its sequencing (§2) and test design (§3); only the ruling status has changed.

The product is not named here, per the standing rule.

Inputs:
- `claude/target_read_Mar-Oct2026.md` (the operator's study, 612 posts);
- `claude/target_read_implications_S88.md`;
- `claude/post_parity_candidates_S89.md`;
- `ADR-025` (with Amendments A and B);
- `claude/parity_board_design.md` (§A–G approved 2026-10-01 with R1–R4; §H not yet written);
- `MERDIAN_Parity_Target_Spec.md`.

---

## 1. Dovetailing the target read into the parity exercise

### 1.1 The rule that decides what fits

ADR-025 sets three constraints:
- **D1:** parity means the fourteen layers carry a disposition.
- **D3:** the parity target binds definitions, and any deviation needs a stated reason in the layer's ENH entry.
- **D5:** a layer outside the fourteen does not count, and files to the spec's §2.5 as an extension.

So the target read enters the build in only two ways:
- **(a) as definition detail for layers already among the fourteen**, which D3 makes binding; or
- **(b) as presentation inside the approved board.**

Everything else waits until after parity.

### 1.2 What the study tells us about each of the fourteen layers

| Target-read element | Belongs to | What it changes in the build | Route |
|---|---|---|---|
| HHI with band words (≈0.10 / ≈0.25), 30-session history, percentile, top-5 strike shares, call-γ HHI vs put-γ HHI | **L12** pin conviction (HHI leg, ENH-122) | Adds call/put HHI split, top-5 shares and a history/percentile leg. Band words need **our measured bands** (ADR-016); show his thresholds only as "reference", or record a deviation | ENH-122 amendment + design amendment |
| Pressure ranking: top-5 candidates, leader = 1.000, runner-up margin, "ranked on pressure, not gamma" | **L12** (ranked leg, ENH-125) | Ranking key must be pressure-like (proximity-weighted). **Formula undisclosed**: read his public methodology page first, else record a D3 deviation | ENH-125 amendment |
| Pin state NO PIN / SHIFTING / STABLE / LOCKED, "held for", conviction, time boost, distance as % of σ to expiry | **L2** pin zone + **L12** | State machine needs per-cycle history (below). σ needs the canonical σ (E-2). Time boost formula undisclosed | design amendment; depends on ENH-133 and E-2 |
| Strike ladder with net Γ marked LONG/SHORT, bars relative to the leader, a "spot trades here" divider | **L1** + **L6** | Fits the approved shared ladder (A.5). Add a leader-relative bar mode and a long/short tag | design amendment (small) |
| Flip as the regime line; put wall on the flip read as support | **L3** + **L4/L5** | No new compute. A "put wall ≈ flip" relationship row on Overview | design amendment (small) |
| Net GEX through the session, day-wise since open, flip over time, flip crossings | **L6** + **L14** + **L3** | Intraday history, not just the daily river. Needs per-cycle aggregates (ENH-133) | depends on ENH-133 |
| Today's flow vs standing book (classified ΔOI: long/short buildup, covering, unwinding; delta-summed; SAME/OPPOSITE badge) | **L7/L8 prerequisite** and **L13** | The parity study says his vanna and charm reprice **today's classified OI only**. The classification engine is therefore part of L7/L8 parity, not an extra. Live leg via L13 | fold into ENH-98 scope (L7/L8) |
| Daily close card (standing delta vs today's flow, flip vs close, walls) | L3–L5 + flow vs book | Composition | post-parity (§2.5 extension) |
| Projected hedging flow per ±0.5/1/2 % | Flows tab (already in A.6) | None | already designed |
| Realised/implied ratio; "selling blocked" gate; MTF leverage | none of the fourteen | — | §2.5 extension, post-parity |

### 1.3 The read itself: what changes in the board

The approved design already reserves **"the read"** (D.4): one sentence on Home and atop every tab. The study gives that sentence a fixed order, the order in which he asks the questions:

1. **Regime.** Absorbing or accelerating; net γ and its trend through the day.
2. **Edges.** Flip, put wall, call wall; is the put wall on the flip?
3. **Pin.** Leader, runner-up margin, pin state and how long it has held.
4. **Concentration.** HHI against its own history and time of day.
5. **Flow vs book.** Same or opposite sign, once L7/L8 lands.
6. **Trigger.** The level whose break flips hedging from absorbing to chasing.
7. **Clock caveats.** Before 10:00, flow is thin; after 15:15, the closing auction.

The read stays **descriptive**. It ends in a structure reading ("pin-centred conditions" / "defined-risk conditions"), never a trade instruction (ADR-017 P1). Every state word in it needs a measured band (ADR-016).

### 1.4 One dependency moves into the parity build: per-cycle layer history (ENH-133)

Three elements above need a time series that the latest-only views (11 of 12, S88 §5.1) cannot give:
- pin state with "held for";
- HHI history and percentile;
- intraday net GEX and flip crossings.

The parity target's v2 stores a full-session replay, so **history is part of what parity means**.

**Proposal:** pull ENH-133 (aggregates only — one row per symbol per cycle, plus pin state) into the parity build, ahead of §H phase 2.

Two side effects:
- It starts accumulating the history the post-parity replay tests will need, so every week of build time becomes test data.
- Post-parity Candidate A (the 1-minute pass) is designed to write into the same aggregates.

### 1.5 Rulings this needs (none chosen here)

> **Ruled at S89 — see "S89 doc-close dispositions" at the foot of this file.**

| # | Ruling |
|---|---|
| D-1 | Adopt §1.2's mapping. The target-read elements enter only as definition detail for L2/L6/L12/L1/L3–L5/L13 and the L7/L8 scope; the rest is a §2.5 extension |
| D-2 | Design-doc amendment: the ordered read (§1.3), ladder leader-relative mode and long/short tag, pin-state block, "put wall ≈ flip" row. A–G were approved, so this is a **re-approval**, not a silent change |
| D-3 | Pull ENH-133 into parity scope ahead of §H phase 2 |
| D-4 | Fold flow-vs-book classification into ENH-98 (L7/L8) scope |
| D-5 | Read the parity target's public methodology page for the pressure, conviction and time-boost formulas. If not obtainable, record D3 deviations in ENH-125/122 |
| D-6 | Band policy: our measured bands only; his thresholds shown as reference or not at all |

---

## 2. Development line-up (sequence with gates; no dates promised)

Effort figures are **indicative only**. The spec's ~5 working days covered compute. Render iterations run through the Lovable → GitHub → AWS pipeline and were excluded from it.

### Stage P0 — rulings and dated items (now)

**Dated:**
- Sat 10-03: ADR-029 #13/#14.
- Before 10-07: TD-S86-NEW-9 ruling.
- Tue 10-06: NIFTY L9 stage-1 arm.
- Wed 10-07, 10:15:59: A4 re-run (decides L7/L8 T1).

**Rulings:**
- L11 (decline or pending);
- E-D1…E-D8;
- D-1…D-6 above.

**Retention check (urgent, see §3.4):** confirm whether pg_cron jobid 19 is active. If it is, `option_chain_snapshots` is thinned to one row a day after 14 days, and the September weeks the replay tests want disappear around 10-07 → 10-13.

### Stage P1 — repair (allowed now under ADR-025 B2)

TD-S88-NEW-1, the Marketview header previous close. Single-run anon check first, then the drafted Lovable prompt.

### Stage P2 — history substrate

- **ENH-133:** per-cycle aggregates table (if D-3 is ruled).
- **ENH-134:** as-of functions for the existing window, committed with `part5_parityC.out` as the test.

Starting P2 early is cheap and maximises history for post-parity.

### Stage P3 — §H phase 1

Shell, strip (with R1–R4), the read (ordered per §1.3, if D-2 is ruled), Overview, Gamma, OI. The ladder gets the leader-relative mode and the long/short tag.

### Stage P4 — §H phase 2

Pin (state machine, held for, runner-up, time boost once E-2 is settled) and IV. Needs P2.

### Stage P5 — §H phase 3

- Flows;
- L7/L8 with flow-vs-book classification, if A4 / T1 permits;
- Context;
- Structure.

If L7/L8 is refused, it closes as **BLOCKED-ON-DECISION or DECLINED-ON-EVIDENCE**, which D4 counts as complete.

### Stage P6 — parity close

- Every layer carries a final disposition.
- An ADR-025 closing amendment.
- The board renders every BUILT layer (D2 clause 3 back in force).

**This is the gate for everything in §3.**

### After parity: three tracks

| Track | What | Depends on | Order |
|---|---|---|---|
| **Q1** | Replay and paper-trading tests (§3) | P6; history from P2 | **first.** It answers whether the read pays on our markets |
| **Q2** | Candidate A — 1-minute re-pricing pass (`post_parity_candidates_S89.md`) | Preconditions: runner selector race fixed, TD-081 freshness gate, TD-080 call spacing, `gex_strike_snapshots` retention. Its Q2 test needs a pre-registered rule, which Q1 supplies | after Q1 has at least one stamped rule |
| **Q3** | Candidate B — MTF leverage context | Independent of the board; ADR-018 scrape governance; H1–H3 pre-registered | **can run in parallel with Q1** as research only; display-only until a holdout passes |

At the S89 doc-close: mint ENH IDs for Candidates A and B, status PROPOSED, gate "post-parity". Check ENH-51 for overlap with A and ENH-115/116 for overlap with B, as that file says.

---

## 3. Post-parity: replay and paper-trading tests

### 3.1 Method (applies to every test)

1. **Rules first.** Every test is a fixed, written rule set, stamped before any price is read (ADR-009). His trading is discretionary, "a bias with no attachment", so we test our **codification** of his routine and name it as ours.
2. **Replay, then paper.**
   - **Replay** runs the stamped rules over stored history.
   - **Paper forward** runs the same rules live on following expiry weeks, with no rule changes between.
   - A week whose outcome is already known can **demonstrate** a rule set; it cannot **test** one.
3. **Costs:** bid/ask plus 0.15 % slippage (his own backtest assumption, #299), in points per lot. Rupee sizing is out of scope.
4. **Scope:** only his weekly/expiry layer. The monthly "reference" and long-dated base carry his view and are not reproducible.
5. **Pass bars:** set per test by operator ruling, before the run. Any later live use as a gate needs N ≥ 30 live-cohort validation (ADR-009, D.13.1).

### 3.2 The tests, in proposed order

| # | Test | Rule sketch (rulings owed) | Needs |
|---|---|---|---|
| **R1** | **#202 straddle gate**, his central claim | Short ATM straddle entered when net γ > 0 and the pin is sustained, vs the same straddle unconditionally. NIFTY and SENSEX separately. Rulings R1–R7 in `target_read_implications_S88.md` §4 | L6, L12 ranked, pin state (P2) |
| **R2** | **1DTE pin fly** | Iron fly centred on the pin at 1DTE when HHI is balanced or better and the pin is STABLE/LOCKED, vs unconditional | L12, pin state, chain prices |
| **R3** | **Weekly wall shorts (T−5 to T−2)** | Short calls one strike beyond the call wall and puts beyond the put wall; roll when a wall moves or spot comes a strike closer | L4/L5, chain prices |
| **R4** | **Full expiry-week playbook** | R3 → R2 → expiry rules (book 50 % at the 10:15 read; re-centre if the pin moved; flat by 15:10). 0DTE straddles across top-5 pin strikes sized by rank (100/70/50/35/10) | all of the above |
| **R5** | **Leader-break conditional** | Leader unlocked and short γ beyond it: after a break of the leader strike, does the move extend vs a matched non-break? | L1/L6, L12, ladder sign |
| **R6** | **Expiry HHI at 15:00** ("0.20+ by 3 PM" is his stated norm) | Low expiry-day HHI at 15:00 vs range, on our own time-of-day norm | L12 history |
| **R7** | **Flow vs book sign** | Opposite sign (today vs book) vs next-session move or exhaustion | L7/L8 classification |
| **R8** | **OI tilt at spot** (S88 lead) | Fixed-strike call add / put withdrawal around spot vs subsequent move | gex_strike_snapshots |

### 3.3 Calibration weeks named on 2026-10-02

- **NIFTY 23 Sep → 29 Sep (monthly expiry).** A demonstration of R4, with a built-in reference: his posts say pin LOCKED at 22,900 on 28–29 Sep and a settle near 22,716 on a negative-γ day. First check: does our pin read the same?
- **NIFTY 30 Sep → 6 Oct.** Was to be half-replay, half-forward. Under the parity-first decision it becomes **replay only**, so it is also a demonstration, not a test.
- **The first true forward week** is the first expiry week after parity close with the rules stamped beforehand.

### 3.4 Data retention — the line-up's one time-critical risk

From `build_readiness_2026-09-09.md` §4: pg_cron jobid 19 (`cleanup_gamma_engine_data`) runs as follows.

| Table | What it does |
|---|---|
| `option_chain_snapshots` | Hard-deletes after 90 days. Between 14 and 90 days, keeps **only one 15:30 IST row per day** |
| `gamma_metrics` | Hard-deletes after 90 days |
| `gex_strike_snapshots` | **Not purged** |

The spec's L13 row says the job is currently DISABLED (TD-S76-NEW-2). **Confirm in the SQL editor.**

- **If it is active:** option prices for every replay week vanish into one row a day within 14 days, and `gamma_metrics` within 90. The parity build will outlast both.
- **Options, operator's call:**
  - (i) keep it disabled;
  - (ii) export the weeks needed to files now (read-only, through CC);
  - (iii) widen the retention window.
  - (ii) is the only one that needs no production change.
- **ENH-133's aggregates table** must be created outside jobid 19's targets, with its own stated retention.

---

## 4. What happens next session

1. Rulings D-1…D-6, L11 and E-D1…E-D8.
2. The jobid 19 status check (SQL editor), and an export decision for the 23 Sep → 6 Oct NIFTY and SENSEX weeks.
3. P1: anon check, then the TD-S88-NEW-1 Lovable prompt.
4. If D-3 is ruled: ENH-133 schema proposal.
5. At the S89 doc-close: ENH IDs for Candidates A and B; this file referenced from the S90 starter's build queue.

---

## S89 doc-close dispositions (2026-10-04)

Added at the S89 doc-close. Canonical record is `docs/research/s89_rulings/rulings_s89.md`; this section annotates the §1.5 proposals and the §2 P0 ruling list with how they were decided, so the planning body above is not mistaken for still-open.

| Ruling | Disposition (S89) |
|---|---|
| **D-1** — adopt §1.2 mapping | **RULED: adopted.** Target-read elements enter only as definition detail for the named layers; the rest files §2.5 post-parity. |
| **D-2** — design-doc re-approval (ordered read, ladder modes, pin-state block, put-wall≈flip row) | **RULED: re-approved** as an amendment, not a silent change. |
| **D-3** — pull ENH-133 into parity scope | **RULED: pulled in.** ENH-133 (per-cycle layer history, `gex_cycle_history`) designed and **coded this session, authored-not-applied** (commit `0d0fb3f`); applies on the Monday engine window with its writer, reconciler and `core/pin_state.py`. |
| **D-4** — fold flow-vs-book classification into ENH-98 (L7/L8) scope | **RULED: folded in** as an L7/L8 parity prerequisite. **Not yet built:** the classification needs a previous-close ΔOI baseline that current L13 (`v_oi_rotation_since_open`, since-open) does not carry. Parked by the operator as **PPC-1** ("L13 refinement: prev-close-anchored ΔOI") in `docs/research/post_parity_candidates.md`. So L7/L8 remain **incomplete against D-4** even once the greek views apply. |
| **D-5** — read the target methodology for pressure / conviction / time-boost formulas, else record D3 deviations | **RULED (D-5a/b/c).** The pressure-ranking leg was built as a proxy and **measured over 12 runs: DECLINED-ON-EVIDENCE** — net/gross inverts at chance, no directional signal (`docs/research/s89_rulings/pressure_leg_decline_S89.md`). Conviction and time-boost ship **provisional under ENH-133**, owing D-6 calibration. |
| **D-6** — band policy: our measured bands only | **RULED: our measured bands only;** the target's thresholds appear as reference or not at all. |

**Related S89 rulings, for completeness:**
- **L11** — **DECLINED-ON-EVIDENCE** (commit `d9a804a`; ADR-025 both L11 tables restamped). The §2 P0 "L11 (decline or pending)" item is settled: declined.
- **ENH-98 / L7 + L8** — **authored, not applied** (commit `7efdbd9`): two analytic-Black-Scholes second-order views (`v_gex_greeks_l2_strike` / `_net`), bound spec, DDL, ENH-98 register block (splice-ready). Parity disposition **PENDING** — D2 clauses 1/2/4 met at apply, clause 3 suspended under Amendment B, and D-4 unmet (above). **PROVISIONAL — T1 pending the 10-07 SENSEX dte-1 arm;** pre-committed kill (DROP both views) if 10-07 refuses T1.
- **TD-S86-NEW-9** — ruled: the ≥3×SE precondition gates offset/`r_eff` reading only; gamma reads on ATM rows ≥ 10, prospective from 10-07.
- The **E-D unit items** (E-D1 abs-γ unit, etc.) and the **L7/L8 formal disposition** remain owed at the 10-07 arm, per `rulings_s89.md`.
