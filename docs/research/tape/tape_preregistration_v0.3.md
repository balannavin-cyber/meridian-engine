# Tape pre-registration v0.3 — H-A (sign on the book) and H-B (early warning)

Written Wed 2026-11-04 (evening, after the close) for the operator. Hashed and committed **before any tape row is joined
to chain, spot or `gex_strike_snapshots` data**. Companion to `claude/tape_design_v0.1.md` (§6 skeleton).
**Supersedes v0.2** (sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`), which stays on record,
as does v0.1 (staging commit `c6c5cea`, sha256 `286374121339b80d9bc90c0ee3b6975f0f4909faa71f4c53bfa7bcfefcb1e873`).

**What v0.3 changes, in one paragraph.** The three days recorded so far (2026-11-02, 2026-11-03, 2026-11-04) are
declared an **exploration set**. They may be analysed freely — tape against chain, against `gex_strike_snapshots`, against
spot — to check clock alignment, to read the premise on real data and to tighten definitions. In exchange they are
**excluded from scoring for ever**, and the expiry / day counts for the scoring trigger restart at the first
confirmatory day, **Thu 2026-11-05**. Any definition tightened from the exploration is written into v0.4, hashed before the
scoring run and before any confirmatory day is joined. H-A and H-B are otherwise unchanged from v0.2 (§§1–5 below are
v0.2 verbatim except where marked **v0.3**).

## 0. Discipline (binding)

1. **Allowed looks before scoring** — on **confirmatory days**: data-quality only: completeness, gaps, tick counts,
   classified share, a qualitative read of the operator page. **Forbidden until the scoring run:** any join of
   confirmatory-day tape rows with chain events, spot outcomes, or `gex_strike_snapshots`; any computation of agreement,
   lead time, or range-by-group on confirmatory days. (**v0.3:** the exploration set is exempt; see §0a.)
2. **Scoring code** (`services/tape_scoring/`, sha256 recorded in the ledger) implements the definitions below literally.
   (**v0.3:** if the exploration changes a definition, the scoring code changes with it and is re-hashed as part of v0.4;
   until then the hashed code stands.)
3. **One scoring run**, at the earlier of (a) 6 expiries per index recorded **on confirmatory days** or (b) 30 confirmatory
   trading days. No interim peeks at results. One re-run is allowed only to correct a defect in the code, with the defect
   and reason recorded.
4. **Quarantine** (decided from tape data quality only, never from outcomes): a day is excluded if feed completeness
   < 95 % of session minutes, or classified share < 50 % of volume after 10:00, or the runner restarted mid-session
   for a token failure. Excluded days are listed, not scored.
5. **Exclusions by clock:** the first 45 minutes (09:15–10:00) are excluded from both hypotheses; cycles after 14:45
   are excluded from H-A (outcome window must end by 15:15).
6. **Sign only.** Both hypotheses use signs, ratios and ranks, never absolute Γ magnitudes, so the ADR-032 Γ-unit
   work does not affect them.
7. **Outcome of either hypothesis may be NO** and is then recorded DECLINED-ON-EVIDENCE.

## 0a. Exploration set (new in v0.3)

- **Members:** trading days 2026-11-02, 2026-11-03, 2026-11-04, both symbols. The list is closed: no later day joins it.
- **Status:** never scored, never counted towards the trigger in §0.3, never used in a null distribution or a bootstrap.
  The NIFTY expiry of 2026-11-03 therefore does not count as a recorded expiry.
- **Allowed on these days:** everything §0.1 forbids elsewhere — joins with chain events, `gex_strike_snapshots`, spot
  (`market_spot_snapshots`, `hist_spot_bars_1m`), agreement rates, lead times, range-by-group, plots, and any new
  statistic. Results are written to `docs/tape/exploration_2026-11-02_04.md` and kept.
- **What the exploration may change:** definitions in §§1 and 3 (alignment conventions, event thresholds, matching
  rules, bin edges) and the H-A outcome window. **What it may not change:** the decision thresholds in §5 (Δ ≥ 0.10,
  p ≤ 0.10, n ≥ 20 days, ≥ 300 events over ≥ 15 days, lead YES ≥ 10 / NO ≤ 5, coverage ≥ 50 %) and the one-run rule.
  Thresholds chosen after seeing data would be fitted, not pre-registered.
- **How a change takes effect:** a v0.4 restating this file with the change, its reason and the exploration figure that
  motivated it, hashed and committed before any confirmatory day is joined. If nothing changes, v0.3 is the scoring
  pre-registration and no v0.4 is written.
- **Confirmatory days** are every trading day from 2026-11-05 inclusive. Special sessions (Muhurat 2026-11-08) are
  neither exploratory nor confirmatory; T1a marks them `NOT EVALUATED (special session)`.
- **Cost, stated:** NIFTY's expiry count starts from 2026-11-09 (the holiday-shifted weekly expiry), SENSEX's from
  2026-11-05; the scoring trigger moves by about one week relative to v0.2.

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

**Clock alignment (v0.3, to be fixed by the exploration).** "Up to T" means tape minutes whose minute-start is ≤ T,
stamped by exchange time; the chain run at T is the snapshot whose `ts` = T. If the exploration finds that the run's
snapshot is taken materially before or after T, v0.4 states the offset and the convention; until then this is the
convention.

## 2. H-A — sign on the book

**Question.** Does the day's tape-implied sign add information about the next 30 minutes beyond the unsigned sign?

**Population.** Cycles 10:00–14:45 IST, per symbol, non-quarantined **confirmatory** days, S defined. Stratify by U.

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

**Merging.** Chain events of the same kind (E1; E2-call; E2-put) at the same strike K within 15 minutes of the previous
*counted* event are merged into it: only the first counts. All counts, coverage and leads below use merged events.

**Tape events** (computed per subscribed strike from 5-minute aggressor bins, within-day standardisation — no prior-day data):
- **T1 WALL_HIT:** at the current call-wall strike (call leg) or put-wall strike (put leg), the aggressor quantity in a
  5-minute bin has z ≥ 3 versus that strike-leg's own session-to-date 5-minute bins (≥ 12 bins of history required), for 2
  consecutive bins.
- **T2 RUNNERUP_CONC:** the same z ≥ 3 for 2 consecutive bins at the runner-up strike by |`gex_cr`|, either leg.
- **T3 WALL_THIN:** passive-side depth (5 levels) at the wall strike's leg falls to ≤ 50 % of its trailing-30-minute median and stays
  there for ≥ 2 consecutive minutes.
Matching: E1 at K ↔ T2 at K or T1 at K; E2 at K ↔ T1 or T3 at K.

**Lead.** For each merged chain event with a window-strike K, find the **nearest (most recent)** matching tape event at K
in (T−60 min, T]. Lead = T − that tape event's time, in minutes. Events with no match are **uncovered**.

**Null.** For each merged chain event, draw 100 strikes uniformly from the subscribed window at the same T; for each draw
compute whether a matching-kind tape event exists in the same 60-minute window and its nearest-preceding lead. A day-block
bootstrap over **confirmatory** days gives the null distribution of (a) coverage and (b) median lead of covered events;
their 95th percentiles are the comparison thresholds.

**Decision rule, per symbol** (n = merged events in non-quarantined confirmatory days):
- **INSUFFICIENT** if n < 300 merged events or fewer than 15 non-quarantined days at the scoring run.
- **YES (early warning)** if coverage ≥ 50 % AND median lead ≥ 10 minutes AND real coverage exceeds the null's 95th
  percentile AND real median lead exceeds the null's 95th-percentile median lead.
- **NO** if median lead ≤ 5 minutes OR coverage < 50 % OR coverage does not exceed the null OR median lead does not
  exceed the null.
- A median lead strictly between 5 and 10 minutes with none of the other NO conditions is **MARGINAL**: recorded as
  confirmation-grade, not early warning.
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
| MIXED / INSUFFICIENT | No promotion; record is extended, new pre-registration if the design changes |

Retail is unaffected by any outcome: retail tape conviction, if ever, is computed per user from the user's own broker
session (design §7).

## 5. Parameters fixed here (operator reviewed before hashing)

Δ threshold 0.10 · p ≤ 0.10 one-sided · ≥ 20 qualifying days (H-A) · ≥ 300 merged events over ≥ 15 days (H-B) ·
15-minute event merge window · nearest-preceding lead · lead null (95th percentile) · lead YES ≥ 10 min, NO ≤ 5 min ·
coverage ≥ 50 % · z ≥ 3 for 2 bins · depth ≤ 50 % for 2 minutes · E2 OI move ≥ 5 % · classified share ≥ 50 % ·
completeness ≥ 95 % · exclusions 09:15–10:00 and after 14:45 (H-A) · scoring at 6 expiries per index or 30 trading days,
**counted from 2026-11-05 (v0.3)** · **exploration set 2026-11-02/03/04, never scored (v0.3)**.
Unchanged from v0.2 except the two bold items. The exploration may not move any threshold in this section (§0a).

## 6. Record

- sha256 of this file: recorded in the ledger on commit.
- Scoring code sha256: already recorded (hashed 2026-11-03, before any tape-vs-outcome query); re-recorded with v0.4 if
  a definition changes.
- Deviations: none permitted without v0.4.

## 7. Why v0.3

After three recorded days and the first `/tape` page read (G4, 2026-11-04), the operator asked for a look at tape against
the board's strike constituents and spot on those days, to understand how the premise behaves at the board's 5-minute
resolution before more is built on it. v0.2 forbids that join on any recorded day. Two honest options existed: refuse the
look and keep all three days, or spend the three days as an exploration set and keep the test clean on everything after.
The operator chose the second (2026-11-04 ~18:10 IST). The price is one NIFTY expiry (2026-11-03) and about a week on
the scoring date; the gain is that definitions can be checked against real alignment before 20-plus days are committed
to them. No exploration result has been seen at the time of writing; no definition or threshold in this file was chosen
after seeing tape-vs-outcome data.
