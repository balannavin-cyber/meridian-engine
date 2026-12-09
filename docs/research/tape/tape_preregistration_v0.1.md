# Tape pre-registration v0.1 — H-A (sign on the book) and H-B (early warning)

Written Sun 2026-11-01 for the operator. Hashed and committed **before the first live recording minute (Mon 2026-11-02 09:00 IST)**.
Companion to `claude/tape_design_v0.1.md` (§6 skeleton). Nothing here changes after the hash without a new
pre-registration (v0.2, new hash, the old one kept).

## 0. Discipline (binding)

1. **Allowed looks before scoring** — data-quality only: completeness, gaps, tick counts, classified share, a qualitative
   read of the operator page. **Forbidden until the scoring SQL is hashed:** any join of tape rows with chain events,
   spot outcomes, or `gex_strike_snapshots`; any computation of agreement, lead time, or range-by-group.
2. **Scoring SQL** is written after day 1 raw data exists but before any tape-vs-outcome query is run; its sha256 is
   recorded in the ledger and committed beside this file. The definitions below are fixed; the SQL only implements them.
3. **One scoring run**, at the earlier of (a) 6 expiries per index recorded or (b) 30 trading days recorded. No interim
   peeks at results. One re-run is allowed only to correct a defect in the SQL, with the defect and reason recorded.
4. **Quarantine** (decided from tape data quality only, never from outcomes): a day is excluded if feed completeness
   < 95 % of session minutes, or classified share < 50 % of volume after 10:00, or the runner restarted mid-session
   for a token failure. Excluded days are listed, not scored.
5. **Exclusions by clock:** the first 45 minutes (09:15–10:00) are excluded from both hypotheses; cycles after 14:45
   are excluded from H-A (outcome window must end by 15:15).
6. **Sign only.** Both hypotheses use signs, ratios and ranks, never absolute Γ magnitudes, so the ADR-032 Γ-unit
   work does not affect them.
7. **Outcome of either hypothesis may be NO** and is then recorded DECLINED-ON-EVIDENCE.

## 1. Definitions

**Cycle.** One γ run of `gex_strike_snapshots` for a symbol at timestamp T (5-minute clock), front expiry only.

**Subscribed window.** Strikes the recorder subscribed at T (grow-only; `subscriptions.json` per day). All strike-level
statements are restricted to this window. Chain events outside it are excluded and their count is reported.

**Unsigned sign (U).** sign of Σ `gex_cr` over the symbol's run (CE positive, PE negative; open-interest arithmetic).
Positive = the board's *dampening*; negative = *amplifying*.

**Tape sign (S).** Over the subscribed window, cumulative since the 09:15 open up to T: for each leg
D = −( γ_call × (BuyQty_call − SellQty_call) + γ_put × (BuyQty_put − SellQty_put) ) summed over strikes, where Buy/Sell
are aggressor-classified quantities (design §2.3) and γ is the run's per-strike gamma. S = sign(D). Reading: customers
buying options leaves the other side short gamma, so D < 0 means the day's flow has pushed the book towards
*amplifying*. UNCLASSIFIED volume is excluded from D and its share is reported; a cycle with classified share < 50 % of
that cycle's cumulative window volume has **S undefined** and is dropped from H-A.

**Realised range ratio R(T).** (max − min of 1-minute spot over (T, T+30 min]) ÷ priced move, where priced move is the
run's `straddle_atm`. Ratio, so index level and the day's IV cancel.

## 2. H-A — sign on the book

**Question.** Does the day's tape-implied sign add information about the next 30 minutes beyond the unsigned sign?

**Population.** Cycles 10:00–14:45 IST, per symbol, non-quarantined days, S defined. Stratify by U.

**Primary test (stratum U > 0, "dampening").** Per day, take the median R over cycles with S > 0 (agree) and the median R
over cycles with S < 0 (disagree); a day qualifies only with ≥ 3 cycles in each group. Compute the per-day difference
Δ = median R(disagree) − median R(agree). The prediction is Δ > 0: when the tape says flow has pushed towards
amplifying while the book says dampening, the next 30 minutes are wider than when they agree.

**Decision rule, per symbol** (n = qualifying days):
- **INSUFFICIENT** if n < 20 at the scoring run.
- **YES** if n ≥ 20 AND median Δ ≥ 0.10 AND one-sided Wilcoxon signed-rank on the daily Δ gives p ≤ 0.10.
- **NO** otherwise (n ≥ 20 and effect < 0.10 or p > 0.10).
- Both symbols are reported separately; H-A is **YES overall** only if both are YES, **NO overall** if both are NO,
  otherwise **MIXED** (reported as such, not promoted).

**Secondary (descriptive, no decision):** agreement rate P(S = U) against the independence base rate
p_S·p_U + (1−p_S)(1−p_U); the same Δ in the stratum U < 0 with the prediction reversed; on expiry days only, close-vs-pin
distance by whether S at the pin strike agreed with U at 14:15 — reported with its n (≈ 6–8 per index; never decisive).

## 3. H-B — early warning (lead time)

**Chain events** (from `gex_strike_snapshots` alone, consecutive runs of the same symbol and expiry, ≥ 10:00):
- **E1 leader step:** the strike with the largest |`gex_cr`| differs from the previous run's.
- **E2 wall move:** the call wall (largest `oi_call`) or the put wall (largest `oi_put`) changes strike, or the wall
  strike's own OI changes by ≥ 5 % of its previous-run value.
- E3 (net-sign flip) is **not** part of H-B (no strike) and is only counted.

Event time = the run's `ts`. The event's strike K = the new leader (E1), or the wall strike (E2).

**Tape events** (computed per subscribed strike from 5-minute aggressor bins, within-day standardisation — no prior-day data):
- **T1 WALL_HIT:** at the current call-wall strike (call leg) or put-wall strike (put leg), the aggressor quantity in a
  5-minute bin has z ≥ 3 versus that strike-leg's own session-to-date 5-minute bins (≥ 12 bins of history required), for 2
  consecutive bins.
- **T2 RUNNERUP_CONC:** the same z ≥ 3 for 2 consecutive bins at the runner-up strike by |`gex_cr`|, either leg.
- **T3 WALL_THIN:** passive-side depth (5 levels) at the wall strike's leg falls to ≤ 50 % of its trailing-30-minute median and stays
  there for ≥ 2 consecutive minutes.
Matching: E1 at K ↔ T2 at K or T1 at K; E2 at K ↔ T1 or T3 at K.

**Lead.** For each chain event with a window-strike K, find the earliest matching tape event at K in (T−60 min, T−0].
Lead = T − tape event time (minutes). Events with no match are **uncovered**.

**Null.** For each chain event, draw 100 strikes uniformly from the subscribed window at the same T and compute whether a
matching-kind tape event exists in the same 60-minute window; the null coverage rate is the mean over draws. Report the
real coverage rate against the null's 95th percentile (pooled by day-block bootstrap).

**Decision rule, per symbol** (n = covered + uncovered chain events in non-quarantined days):
- **INSUFFICIENT** if n < 60 events over < 15 days.
- **YES (early warning)** if coverage ≥ 50 % AND median lead ≥ 10 minutes AND real coverage exceeds the null's 95th percentile.
- **NO** if median lead ≤ 5 minutes OR coverage < 50 % OR coverage does not exceed the null.
- A median lead strictly between 5 and 10 minutes is **MARGINAL**: recorded as confirmation-grade, not early warning.
- Overall rule as for H-A (YES both / NO both / MIXED).

Note that chain `ts` is a snapshot time and the chain itself lags the exchange by up to one cycle; a lead of 5 minutes or
less is therefore indistinguishable from simultaneity, which is why ≤ 5 is NO.

## 4. What each outcome changes

| Result | Consequence |
|---|---|
| H-A YES | Tape qualifier on the dampening/amplifying label is a candidate; separate ruling, shown beside never replacing |
| H-A NO | Tape sign not added to the board; stays a research view |
| H-B YES | Tape events become candidate entries to the event grammar via the event study (§8.5); still a separate ruling |
| H-B NO or MARGINAL | Tape is described as confirmation only, on the operator page |
| MIXED / INSUFFICIENT | No promotion; record is extended, new pre-registration v0.2 if the design changes |

Retail is unaffected by any outcome: retail tape conviction, if ever, is computed per user from the user's own broker
session (design §7).

## 5. Parameters fixed here (operator reviewed before hashing)

Δ threshold 0.10 · p ≤ 0.10 one-sided · ≥ 20 qualifying days (H-A) · ≥ 60 events over ≥ 15 days (H-B) · lead YES ≥ 10 min,
NO ≤ 5 min · coverage ≥ 50 % · z ≥ 3 for 2 bins · depth ≤ 50 % for 2 minutes · E2 OI move ≥ 5 % · classified share ≥ 50 %
· completeness ≥ 95 % · exclusions 09:15–10:00 and after 14:45 (H-A) · scoring at 6 expiries per index or 30 trading days.

## 6. Record

- sha256 of this file: recorded in the ledger on commit.
- Scoring SQL sha256: recorded before the first tape-vs-outcome query.
- Deviations: none permitted without v0.2.
