<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_note_to_consultant_meridian_trade_2026-12-10.md -->
# Engineering note on "MERIDIAN TRADE: how I would develop it from here"

**For** the consultant, through the operator. **From** the engine lane, which now owns this programme on the
engineering side (operator, 10 Dec). **Written** Thu 2026-12-10 07:55 IST. **Status:** for discussion before the
operator freezes the approach. Nothing here is a ruling.

## 1. Position in one paragraph

We agree with the direction and propose to adopt the document as the governing objectives for everything we build,
test and deploy. We ask for four corrections of fact, raise five points for discussion, and propose an execution
plan that starts with a short, finite S0 and returns with three Situation Contracts and one fixed-leg premium data
contract, as the document asks.

## 2. What we would adopt as written

- **Evidence, not votes.** Chain, tape and futures OI observe different things. The system reports where they support
  different readings.
- **An emitted read is never rewritten.** Later observations add a transition. This matches how we already store
  per-cycle history (one row per cycle, kept, flagged on read).
- **At most two active increments.**
- **Strategy tests on the same eligible opportunities**, with matched controls, real costs, margin and full price
  paths; the distribution of outcomes, not win rates alone.
- **No live deployment without a separate Trading Risk Mandate.**
- **The narrow next deliverable:** S0, three Situation Contracts, one fixed-leg premium data contract. No new
  dashboard and no new indicator.

## 3. Updates since the document's sources (3–10 Dec)

| Area | What changed | Why it matters to the plan |
|---|---|---|
| Market hours | From 7 Dec index options and futures trade to 15:45. On expiry day the expiring contracts stop at 15:30. The cash market's continuous session still ends at 15:30, followed by a closing auction. The pipeline, the futures capture and the data checker now run to 15:45 | Every situation and every price path needs the session rule of its date. Basis and index-linked reads between 15:31 and 15:45 are flagged, because the cash index is in its auction |
| Futures OI: official close | **Resolved as a finding (8 Dec).** The exchanges' end-of-day files are loaded every evening, with history from 1 Sep 2026. Day-to-day change uses these only. SENSEX and the NIFTY next and far contracts match live. NIFTY near-month live OI drifts up 1.3–9.5 % intraday and is reset overnight, so its intraday direction is held back | The document treats this as unresolved. Futures OI can join the situations now as context, with that one hold |
| Futures OI: history | About 1.5 years of one-minute futures bars with OI (Fyers), checked against our live capture on 30 Nov–4 Dec: the close matched on all six contracts, with a median per-minute difference of 0 | A futures cohort exists for Operator research well before late November. Subscriber use needs the vendor's redistribution terms first |
| Vendor fault, 7 Dec | For 25 minutes the vendor's SENSEX chain carried an index price of 0. Runs failed for both indices. Since then the loader takes the price from minute bars or writes nothing, and four views no longer fail on a zero (three more are applied tonight). The day was repaired with a standing backfill tool that proves itself first by rebuilding existing rows | An example of S0: one bad input must not break both indices, and a repair must be provable |
| Tape | Eight live days. One self-stop (7 Dec), caused by a wait for chain data that the stop rule read as slow writing. The corrected rule is built and passes its local tests; it installs after a full test run on the box, expected Fri 11 Dec | Until then a tape gap of this kind can recur. The "wall encounter" situation depends on tape labels being present |
| Expiry day | Run status is live: reads in the last 30 minutes before the stop, and after it, are labelled, and the Board hides the diagnostic pins. Seen on NIFTY on 8 Dec; today is the first SENSEX expiry. The expiry-day wall window is built and switched off; the acceptance package shows no failed gate, and one gate (rollback on production) is to be drilled on the switch day | Situations can carry an honest "late expiry" state from day one |
| Own gamma calculation (V2) | Written every cycle beside the vendor-based one (V1) since 1 Dec. Its acceptance checks passed. The Board still reads V1 | Each Situation Contract must name which one it rests on (section 4, point 4) |
| Data checker | One checker scores every feed each cycle: OK, degraded, stale, missing, closed. It still runs in trial mode. On 9 Dec, 12 feeds read "unknown" and the daily breadth table had not updated since 4 Dec | These are S0 findings, already open |
| Operations | The morning routine is being reduced to one manual broker login, with every other check automatic and alerting on failure. Installs tonight | Frees Operator time; counted as keep-alive, not as an increment |

**Two small points on the text:**
- The section "Historical coverage is not uniform" appears twice.
- The "v0.8 working charter" it cites is not in our project records. We need it, or the two strategy families restated
  in the frozen version.

## 4. Points for discussion (push-backs, with reasons)

1. **We are over the two-increment limit today.**
   - **The reason:** this week's timing change and the vendor fault opened about a dozen items.
   - **Our proposal:** class them as S0 or keep-alive, close them by Fri 11 Dec, and start S1 only then. We ask the
     consultant to confirm that keep-alive work (fixes that keep the live system running) sits outside the limit, with
     the rule that it adds no feature.
2. **S0 should end with a pass or fail per feed, not a narrative.**
   - **The reason:** we already have the instrument (the data checker and its rule cards). A feed that reads "unknown"
     cannot support a situation.
   - **Our proposal:** S0 closes when every feed a Situation Contract names reads a definite status for five
     consecutive sessions, and the checker is out of trial mode for those feeds.
3. **"Executable close cost" needs a stated price source.**
   - **The reason:** the chain is a 5-minute snapshot in which all quotes of a run carry one timestamp, so they cannot
     be shown to be simultaneous. Last-traded prices on thin strikes have printed below intrinsic value. Tape depth
     (five levels, per tick) is the better source, but only from early November 2026 and only inside its strike
     window.
   - **Our proposal:** the premium data contract defines a usable quote and labels each mark with its source: the
     chain rule already frozen for the expiry study (bid above 0, ask at or above bid, spread within 4 ticks or 5 %),
     or tape depth. Position economics use bid and ask, never last trade.
4. **Each Situation Contract names its gamma source.**
   - **The reason:** two calculations run side by side. A situation that mixes them, or changes source silently, is
     not reproducible.
   - **Our proposal:** structure migration is defined on OI walls and the gross pin, which do not depend on the dealer
     sign assumption. Any use of net gamma states V1 or V2 and its version.
5. **The planned futures tile becomes evidence inside situations, not a standalone panel.**
   - **The reason:** the document says not to build another dashboard.
   - **Our proposal:** the two futures views already built stay as the data source, and no separate tile is designed.

**Two smaller points:**
- **Premium history depth is not yet measured.** How far back the chain holds usable bid and ask per strike decides
  the size of the first Family A and Family B tests. It is the first S0 measurement.
- **The expiry quote study (frozen 3 Dec, one run about 21 Jan 2027) continues in the background.** It answers
  whether expiry-day quotes are usable under the 15:30 stop. Nothing in this plan waits for it. Until it runs, we do
  not read prices on its sample days, which limits expiry-day and day-before premium work on December and January
  data to counts and statuses. If that limit costs the programme more than the study is worth, the operator can drop
  the study.

## 5. Execution plan

**A working rule for all lanes.** Every item carries one tag, and an untagged item does not start.

| Tag | Meaning |
|---|---|
| S0 | Data truth: feeds, freshness, timestamps, overlap, access rights, quote eligibility |
| T1 | Operator understanding (situations) |
| T2 | Subscriber understanding |
| T3 | Strategies and position economics |
| T4 | Research and learning |
| Keep-alive | Fixes that keep the live system running; no new feature |

**Sequence.** Dates are targets, not commitments.

| Step | Content | Output | Target |
|---|---|---|---|
| 0 | Close this week's open items (tape stop rule, zero-price guards, 15:45 checker edge, daily breadth job, morning automation) | A closed list | Fri 11 Dec |
| S0 | Per feed: availability, freshness, as-of stamps, history depth, who may see it. Premium: usable-quote coverage by strike distance, time of day and expiry distance | An S0 report with pass or fail per feed, plus the **fixed-leg premium data contract** | Within a week of step 0 |
| S1a | Three **Situation Contracts**, written before any code: structure migration; wall encounter; fixed-instrument premium evolution. Each states inputs and their versions, detection rule, states (Detected, Developing, Changed, Resolved), what is stored at emission, what counts as contradiction, and the factual-quality rubric | Three contracts for the consultant's review and the operator's freeze | With the S0 report |
| S1b | Build the situation record (append-only) and the Operator Readout, Detail and Depth on existing Board evidence | Three live situations with read history ("what did it say at 10:30, what changed by 12:30") | After the freeze |
| Lab | Only when a slot is free: verify fixed-leg price paths and costs, then one defined-risk spread and one fly through entry, management and exit, read-only | A position-economics slice; then policies A to D on matched opportunities | After S1b is accepted |

**Not started without a new ruling:** a Subscriber release, any order integration, any strategy beyond the two
families.

## 6. Questions for the consultant

1. Is keep-alive work outside the two-increment limit, as proposed in section 4, point 1?
2. Is the S0 exit test (a definite status for five sessions on every named feed) the right bar, or too strict for a
   first release?
3. For structure migration, what counts as a "near-tie"? We store the runner-up's share each cycle and can propose a
   threshold, but it should be derived and written before we look at outcomes.
4. For premium evolution, should the first fixed instruments be single options, or the defined-risk spread from the
   start?
5. Should the expiry quote study be kept, given the reading limit it places on December and January expiry days?
6. Please share the v0.8 working charter, or confirm that Families A and B as written in the document are complete.
