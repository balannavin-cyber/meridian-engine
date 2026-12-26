# MERIDIAN TRADE — Strategy Architecture v1.4, amendment A1

**Written:** Mon 14 Dec 2026, 07:15 IST (engine lane, S110).
**Read with:** `claude/meridian_trade_strategy_architecture_v1.4_FOR_FREEZE_2026-12-14.md`. The text to be frozen is v1.4 as amended here.
**Source:** the consultant's ruling on v1.4 (14 Dec, relayed by the operator 07:15 IST): removal of the flip approved; V2 net gamma approved for the gamma-sign condition; 0.05 recommended; two clarifications; one technical distinction.
**Status:** awaiting the operator's freeze. The consultant's review does not stand in for it.

## A1.1 Section 4, repriced flip (technical distinction)

Replace the standing of the repriced flip with: "Spot above the repriced flip" duplicates the sign of **its own repriced gamma calculation** at spot. It is not established that it duplicates the sign of V2 net gamma; the two are different calculations. It is recorded as descriptive and has no independent vote.

## A1.2 Section 4, consequence 2 (near-zero rule, stated in full)

R = |V2 net gamma| ÷ sum of |strike-level net gamma|.

| Condition | Classification |
|---|---|
| R < 0.05 | UNKNOWN: insufficient net dominance |
| R ≥ 0.05, net positive | Positive |
| R ≥ 0.05, net negative | Negative |
| missing inputs, or a zero denominator | UNKNOWN |

0.05 is a measurement convention taken from the guard study of 29 Nov 2026, adopted before any E4 result exists. It is not a predictive threshold. **The number of observations excluded by this rule is reported in every result. The cut is not moved afterwards.** Operator's acceptance of 0.05: pending.

## A1.3 Section 4, consequence 5 (historical V2)

Every use of V2 before its live writer is labelled **"historically reconstructed; not emitted as V2 at that time"**. It may be used for exploratory research where every input row was stored by the historical decision time. The counts-only provenance check in the registration of E4 establishes this; no further study is required.

## A1.4 Sections 3.2 and 4 (historical flip display)

On a historical entry row the repriced flip is recorded as **UNAVAILABLE** unless a value valid for that decision time can be reconstructed from rows stored by then. No historical row is filled with a flip calculated later. The stored legacy flip is recorded as it was stored, labelled unqualified.

## A1.5 Section 5 (base rule, wording confirmed)

Base rule: V2 net gamma positive (A1.2), with a valid, stable put wall below spot. It marks a candidate environment for selling protected puts. It does not say the market will rise, and it does not say positive gamma guarantees damped movement. The flip stays in MERIDIAN for observation and later investigation.

## A1.6 After the freeze

PA-1 (counts only) → operator sets the minimum credit → E1 to E4 in registered order. V-DRIFT, V-BRD, V-TAPE, the wall rebuild and the margin work proceed separately and do not hold the entry study.
