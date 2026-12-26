# The parity target's author: what his read means for MERDIAN (S88, 2026-10-02)

Companion to `claude/target_read_Mar-Oct2026.md`, the operator's study of 612 posts. This note is **proposal-only**: nothing in it is a ruling, a pre-registration in force, or a build authorisation. The product is not named here, per the standing rule.

## 1. How he reads, condensed

- **Regime and concentration decide the structure; direction comes second.**
  - Positive gamma plus a stable or locked pin plus balanced or compressed HHI: a fly or straddle centred on the pin, sized by pin rank.
  - Dispersed or negative gamma: defined risk or ratio spreads.
- **His bias is held loosely, in layers.**
  - A long-dated base layer, rarely touched.
  - A monthly "reference" layer that carries the view.
  - A weekly/expiry layer that does almost all the adapting: rolled with price, re-centred when the pin migrates, added to on strength.
  - Most of his large losses came from the reference layer, the one place he holds conviction (doubling down).
- **The order of the week (his routine):**
  - **T−5 to T−2:** weekly shorts set beyond the walls (calls above the call wall, puts below the put wall), against the reference.
  - **1DTE:** size up when HHI is balanced or compressed and the pin is STABLE or LOCKED; centre a fly or condor on the pin.
  - **Expiry morning:** book part of the profit at the open; re-centre if the pin moved.
  - **Expiry afternoon:** exit before 15:15 (closing-auction hazard). If the put wall sits on the flip, take a reversion long call with a tight stop.
  - **0DTE, when he trades it:** straddles across the top-5 pin strikes, sized down by rank (1 Oct: 100/70/50/35/10 lots).
- **Signals he ranks highest now:**
  1. Today's flow vs the standing book (classified ΔOI, delta-summed, compared by sign).
  2. Pin state and how long it has held.
  3. HHI against its own history.
  4. The flip as the regime line, with the put wall on the flip read as strong support.
- **Caveats he states himself:**
  - Distrust the first 30–45 minutes; flow classification is thin before about 10:00.
  - GEX is a model, not a fact; never trade it alone.
  - His put-GEX sign convention changed in mid-July.
  - LOCKED failed once (29 Sep, on a negative-gamma day).

## 2. Corrections to the S88 in-chat reading

- **1 Oct.** He did not call the fall. He sold SENSEX 0DTE straddles at the top-5 pin strikes, switched directional intraday and back, and ended positive. "Trap door below 72,400" was our reading of his 11:51 screen, not his.
- **Long gamma above spot and short below is largely the default shape** under the convention he uses (calls counted dealer-long, puts dealer-short). It is not a day-specific signal. What carries information:
  - the depth of short gamma below spot;
  - where net gamma crosses zero (the flip);
  - whether the leader strike is net positive and anchoring;
  - the runner-up margin (82% on 1 Oct means the pin was not locked).

## 3. Consequences for the parity exercise

1. **The L1–L14 list misses his core signals.** HHI with history and percentile, the four-state pin with time boost and "held for", the pressure ranking, and flow vs book are all outside the list. L9/L10, which we built, barely appear in his posts. **Proposal:** add these four as parity layers, ahead of the L9/L10 refinements.
2. **History is part of parity.** His v2 has a full-session replay scrubber. This is ENH-133 (per-cycle layer history), and pin "held for", HHI percentile and time-of-day norms all depend on it.
3. **A "read panel" above the layers** that answers his questions in order and ends in a structure choice, not a directional call:
   1. regime;
   2. flip and walls;
   3. pin state, held for, runner-up margin;
   4. HHI against its norm;
   5. flow vs book;
   6. trigger level;
   7. time-of-day caveats (before 10:00; after 15:15).

   **Proposal**, as a design-doc amendment for operator ruling.
4. **Formulas still undisclosed:** pressure, conviction and time boost. His public methodology page (49 metrics) is the next source to read.

## 4. Test of his central claim: #202 — DRAFT, NOT STAMPED

**Claim, as reported:** a NIFTY short straddle, sold only in positive gamma with a sustained pin, won 74% of days over 2025; unfiltered it likely loses.

**Proposed hypothesis:** on MERDIAN data, a short ATM straddle entered when net GEX > 0 and the pin is sustained has a higher win rate and a higher mean P&L, after costs, than the same straddle entered unconditionally.

**Operator rulings owed before stamping. None is chosen here.**

| # | Decision | Options seen in his practice |
|---|---|---|
| R1 | DTE scope | every session; expiry-week days; 1DTE only (where he now sizes up); 0DTE (which he says stopped paying in April) |
| R2 | Entry time | ≥ 10:00, per his own distrust of the first 30–45 min; or a fixed time such as 10:15 |
| R3 | Exit | session close; 15:15 (his auction rule); or expiry |
| R4 | "Sustained pin" definition | the same leader strike for ≥ N consecutive cycles before entry; and/or leader runner-up margin ≥ M; and/or HHI ≥ 0.10. His exact definition is not public, so ours must be fixed in advance and named as ours |
| R5 | Win definition and costs | P&L > 0 after bid/ask plus 0.15% slippage (the assumption he states for his own backtests) |
| R6 | Symbols and sample | NIFTY (his claim) and SENSEX separately; the sample is whatever per-cycle history exists. **Measure the depth first.** gamma_metrics SENSEX history starts 2026-06-10; NIFTY depth is unmeasured here |
| R7 | Pass bar | a minimum n per arm; the win-rate and mean-P&L difference required to call it supported; how a result below that bar is reported |

**Known limits, stated in advance:**
- The sample will be months, not his year, so a null result is weak evidence against him.
- "Positive gamma" uses MERDIAN's sign convention, which must be checked against his, using the 1 Oct 11:51 ladder (leader-relative %, unit-free), before any comparison.
- Regime near zero is unstable cycle to cycle (S88: 11 flips in 18 cycles). The gate must say how a near-zero reading is treated.

**Companion test (his week routine, 1DTE leg):** a short fly centred on the pin at 1DTE when HHI is balanced or compressed and the pin state is STABLE or LOCKED, against the same fly entered unconditionally. Pin state needs history (ENH-133) or an as-of rebuild.

## 5. For the S/R premium-selling experiment

The study's own suggestion: put a gamma-regime gate in front of every S/R sell.
- Treat a put wall sitting on the flip as support with a positioning reason behind it.
- Let concentration pick the structure.
- Design for two hazards: the 15:15–15:30 auction, and pin failure.

The #202 test above is the evidence for or against that gate.
