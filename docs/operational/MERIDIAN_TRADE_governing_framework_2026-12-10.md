<!-- pk: lane=engine; git=meridian-engine:docs/operational/MERIDIAN_TRADE_governing_framework_2026-12-10.md -->
# MERIDIAN TRADE: governing framework (FROZEN v1)

**FROZEN Thu 2026-12-10 08:16 IST by the operator's word "Freeze".** Owner: the engine lane (hub). It changes only by
a dated amendment at the end of this file, on the operator's word.

**Sources:**
- the consultant's "MERIDIAN TRADE: how I would develop it from here";
- the engine's note `claude/engine_note_to_consultant_meridian_trade_2026-12-10.md`;
- the consultant's S110 consultation reply (pasted by the operator 07:59 IST), whose refinements are all taken.

No earlier charter is cited: a "v0.8" draft exists in no project record and was never approved.

**What the freeze covers:** planning and the order of work. It approves no deployment. Every deployment still needs
its own word from the operator.

## 1. The rule

Everything any lane develops, tests or deploys serves one of the four objectives below and carries one tag. **An
untagged item does not start.**

**The governing principle** (the consultant's): MERIDIAN first produces trustworthy, time-aligned, reproducible
accounts of what the market did. It then tests whether those accounts improve the economic performance of defined
strategies.

## 2. The four objectives

| Tier | Objective | Next completion milestone |
|---|---|---|
| T1 | **Operator understanding:** observe, interpret and explain evolving market situations | Three governed, evolving situations with evidence and read history |
| T2 | **Subscriber understanding:** the same factual records, in a simpler, permissioned explanation, with no Operator trade hypotheses or recommendations | Plain-language versions of the three situations, tested for comprehension and cleared for distribution (legal, exchange-data and entitlement reviews) |
| T3 | **Strategies and position management** | One defined-risk spread and one fly, modelled through entry, management and exit |
| T4 | **Research and learning** | Reproducible situation studies and a matched-control strategy test pack |

There is one intelligence engine, not one per audience. No live trading follows from research without a separate,
approved Trading Risk Mandate.

## 3. Principles that bind every build

1. **Evidence, not votes.** Chain, tape and futures OI observe different things. A read states where they support
   different interpretations and what remains uncertain.
2. **An emitted read is never rewritten.** Later observations add a transition: Detected → Developing → Changed →
   Resolved. A strategy result never rewrites the market observation it was tested on.
3. **Versioned inputs.** Every situation names its inputs and their versions. Any use of net gamma states V1 or V2.
4. **Abstain, do not pretend:**
   - a situation is ready when its **essential** inputs are ready;
   - missing optional evidence is stated in the read;
   - a claim is not made on a stale or missing input. For example, no tape-based absorption claim is made when tape is
     stale.
5. **Session rules are date-specific and contract-specific:**
   - from 2026-12-07 index derivatives trade to 15:45, and expiring contracts stop at 15:30;
   - the cash index is in its closing auction after 15:30, so basis comparisons there are flagged.
6. **Different historical cohorts, visibly labelled.** Research is not limited to the shortest common dataset, and no
   source is assumed to have existed before it did.
7. **Structure migration reports facts first:**
   - the current leader, the previous leader and the runner-up;
   - their unrounded shares, and the lead in percentage points;
   - whether the leader changed or the eligibility window moved; the two are kept apart.

   There is no percentage near-tie threshold. A label such as `NEAR_TIE` or `LEADER_UNRESOLVED` is introduced only
   after a ranking-stability rule is derived from the source data and frozen before any outcome is inspected.
8. **Three grades of price, never mixed:**
   - **indicative quote cost:** a short opens at the bid and is bought back at the ask;
   - **depth-supported estimated execution cost;**
   - **realised fill.**

   Last-traded prices are not used for entry or close cost. A multi-leg price accounts for each leg's side, depth,
   quantity, timestamp and costs.
9. **Instrument identity is fixed.** A premium path follows the same option or the same defined spread. A new
   at-the-money strike is a new instrument. This is mandatory before any historical strategy P&L is produced.

## 4. Capacity and tags

- **At most two active increments.**
- **Keep-alive is outside the limit and strict:** it restores or maintains existing production behaviour and adds no
  new capability. A fix that introduces an independent new capability is scheduled as an increment.
- **Every item has a scope, an owner and a completion test.**

| Tag | Meaning |
|---|---|
| S0 | Data truth: feed readiness, timing, lineage, units, history depth, access rights, quote eligibility |
| T1, T2, T3, T4 | The four objectives |
| KA | Keep-alive |

## 5. The order of work

| Step | Content | Output |
|---|---|---|
| 0 | Production stabilisation: tape stop rule, zero-price guards, market-hours edges, daily breadth, morning operation | A closed list |
| S0 | Feed readiness, price-path coverage, permitted cohorts, data access. **A finite evidence gate, not a waiting period** | A short readiness matrix with a verdict **per feed** and **per Situation Contract dependency**, plus the **fixed-leg premium data contract** |
| S1a | Three Situation Contracts: **Structure Migration, Wall Encounter, Premium Evolution**. Each states triggers, versioned inputs, contradictions, abstentions, state transitions and the immutable emitted record. Drafted alongside S0; frozen after the necessary evidence checks | Three contracts |
| S1b | Append-only situation history, and Readout → Detail → Depth on the existing Board. Futures OI contributes as context where source-qualified; no standalone tile is required | Three live Operator situations |
| Lab | When capacity permits: one complete, read-only defined-risk position lifecycle (single options first for data validation; a defined-risk spread for the first economic test; a fly after). Then predeclared harvesting and staging policies on matched opportunities, with costs and capital | A position-economics slice; then the test pack |

**Feed readiness (S0):** a feed is ready for a use when four things hold:
1. its source, timing, lineage and units are known;
2. its checker produces defined states;
3. its ordinary operation is verified over one complete representative live session;
4. its failure states produce an abstention.

Five consecutive sessions is monitoring evidence, not a gate. "Unknown" is never read as healthy.

**The engine's next return to the operator and the consultant, and nothing else:** three Situation Contracts and one
fixed-leg premium data contract, with the S0 readiness matrix. No new dashboard, recommender or broad backtester.

## 6. Strategy families (proposals, not protocols)

- **Family A:** pin-centred butterflies and iron flies. The pin input is reproducible, not predictive; a matched
  non-pin control is required.
- **Family B:** staged, defined-risk premium selling and harvesting. Four policies are compared on the same eligible
  opportunities:
  - A: enter and hold or exit by a fixed rule;
  - B: the same entry, with a precommitted harvest;
  - C: staged entry plus harvest;
  - D: redeploy after closing only if a new position qualifies independently, otherwise stay flat.

Entry, adjustment, exit, control and acceptance rules are written and frozen before any test.

## 7. The expiry quote study (Q1-R)

- **Kept, provisionally; not a shipping gate.** Owner: the engine lane (operator, 10 Dec 07:47 IST). One run, when
  eight expiry days per index exist from 2026-12-01 (about 21 Jan 2027; the window ends 2027-01-29).
- **Until the run:** its no-interim-read rule stands. Reserved observations are kept apart from development tests,
  which use unreserved history.
- **Opening reserved days** is done only on an explicit trade-off put to the operator: which data would be opened,
  which independent claims would be forfeited, which studies remain valid.

## 8. State at the freeze (10 Dec 2026)

| Item | Tag | Owner | Completion test | State |
|---|---|---|---|---|
| **Increment 1:** morning automation (timed checks with alerts; one manual Kite login, the rest automatic) | Operations increment | Engine; retail lane (retail-box part); OFL lane (review) | Five clean mornings after switch-over; the old manual steps and the MALPHA push retired | Engine code merged; box install tonight; retail part in build (operator, 08:16: "finish it") |
| **Increment 2:** S0 readiness matrix, three Situation Contracts, the premium data contract | S0 / T1 / T3 | Engine | The four design deliverables returned and frozen | Starts now (drafting) |
| Tape stop rule (item 7a) | KA | OFL lane | Full box suite PASS; installed; pin approved | Suite tonight; install Fri 11 Dec about 07:00 on a PASS |
| Zero-price guard on three more views | KA | Engine; operator applies | Read-back md5s equal the rehearsed ones | SQL ready; apply after 15:40 |
| Bar timestamp parse fix | KA | Engine | On the box; test passes there | Merged; box tonight |
| Data checker: the 15:45 cycle is not judged; tape tables alert at 15:40 | KA | Engine | 15:45 judged; no false tape alert | Open |
| Daily breadth table not updated since 4 Dec | KA | Engine | Table current; cause recorded | Open |
| Vendor zero price of 7 Dec (cause) | KA | Engine | Cause recorded, or closed as unexplained with the guard evidence | Open; no zero-price run written since the guard |
| Expiry run status: first SENSEX expiry | KA (verification) | Operator looks | Two Board looks, 15:05 and 15:35 today | Today |
| Expiry-day wall window (built, switched off) | T1 capability | Operator's ruling | — | **Held; ruling pending** |
| V2 views (step 12); Board futures tile; the 105 skipped expiry sessions; `p3b2` job; Mumbai move | — | — | — | **Not started.** Decided inside the Situation Contracts, or by a later ruling |
| ADR-034 (expiry-day rules) | Paper | Operator | "Accept" | Proposed |

## Amendments

None.
