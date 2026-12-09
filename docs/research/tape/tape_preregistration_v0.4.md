# Tape pre-registration v0.4 — H-A (sign on the book) and H-B (early warning)

Written Thu 2026-11-05 (morning, before any confirmatory-day tape row is joined to chain, spot or `gex_strike_snapshots`
data) for the operator. **Supersedes v0.3** (sha256 `5bb20731394b77311ff2d23915ec31d4de66982dc8b1b5c48e2c294d363c4252`,
staging `main` `072aa38`), which stays on record, as do v0.2 (sha256
`71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`) and v0.1 (staging commit `c6c5cea`, sha256
`286374121339b80d9bc90c0ee3b6975f0f4909faa71f4c53bfa7bcfefcb1e873`). Companion to `claude/tape_design_v0.1.md` (§6 skeleton).

**What v0.4 changes, in one paragraph.** v0.3 §0a allowed the exploration set (2026-11-02/03/04) to tighten definitions
in §§1 and 3 and the H-A outcome window, and required any change to be restated here with its reason and the exploration
figure that motivated it. Six candidate changes came out of the exploration (`docs/tape/exploration_2026-11-02_04/REPORT.md`,
"Candidate changes for v0.4", staging `tape/exploration` `9cf1fcb`). v0.4 adopts four as definition changes (clock
alignment; tape sign over a trailing 30-minute window; spot source wording; H-B per-label reporting), adopts one as reporting
only (subscribed-window coverage), and records one as a descriptive secondary rather than an H-B input (tape OI event).
It also records a defect in the hashed scoring code (`score.py:285-290`, R(T) one bar late) and the fix. **No threshold in
§5 changes; the one-run rule does not change.** §§0, 0a, 2 and 4 are v0.3 verbatim except where marked **v0.4**.

## 0. Discipline (binding)

1. **Allowed looks before scoring** — on **confirmatory days**: data-quality only: completeness, gaps, tick counts,
   classified share, a qualitative read of the operator page. **Forbidden until the scoring run:** any join of
   confirmatory-day tape rows with chain events, spot outcomes, or `gex_strike_snapshots`; any computation of agreement,
   lead time, or range-by-group on confirmatory days. (The exploration set is exempt; see §0a.)
2. **Scoring code** (`services/tape_scoring/`, sha256 recorded in the ledger) implements the definitions below literally.
   (**v0.4:** the code changes with §§1 and 3 below and with the defect fix in §6; the new sha256s are recorded in the
   ledger beside this file's hash before any confirmatory day is joined. Until that ledger entry exists, no scoring code
   is hashed for the run.)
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

## 0a. Exploration set (v0.3; closed)

- **Members:** trading days 2026-11-02, 2026-11-03, 2026-11-04, both symbols. The list is closed: no later day joins it.
- **Status:** never scored, never counted towards the trigger in §0.3, never used in a null distribution or a bootstrap.
  The NIFTY expiry of 2026-11-03 therefore does not count as a recorded expiry.
- **Allowed on these days:** everything §0.1 forbids elsewhere. Results are in `docs/tape/exploration_2026-11-02_04/`
  (REPORT.md, tables, cards, plots, `run_all.py`, `SHA256SUMS`) on staging `tape/exploration`, head `9cf1fcb`, and are kept.
- **What the exploration could change:** definitions in §§1 and 3 and the H-A outcome window. **What it could not change:**
  the decision thresholds in §5 and the one-run rule. **v0.4:** the changes made are listed in §6 with their evidence. The
  exploration set is now spent: no further definition change may cite it, and no later v0.x may change a definition
  except to correct a defect in the code's implementation of this file (§0.3).
- **Confirmatory days** are every trading day from 2026-11-05 inclusive. Special sessions (Muhurat 2026-11-08) are
  neither exploratory nor confirmatory; T1a marks them `NOT EVALUATED (special session)`.
- **Cost, stated:** NIFTY's expiry count starts from 2026-11-09, SENSEX's from 2026-11-05.

## 1. Definitions

**Cycle.** One γ run of `gex_strike_snapshots` for a symbol at timestamp T (5-minute clock), front expiry only.

**Subscribed window.** Strikes the recorder subscribed at T (grow-only; `subscriptions.json` per day). All strike-level
statements are restricted to this window. Chain events outside it are excluded and their count is reported.
**v0.4 (reporting only, no population change):** per cycle the scorer reports whether the call wall and the put wall are
inside the window, and the share of the run's Σ|`gex_cr`| that lies inside it; per symbol-day it reports the medians of
both. Motivation: REPORT.md B.5 — on the exploration set the SENSEX call wall was outside the window in 44 of 87 runs on
2026-11-02, and a median 11–33 % of |`gex_cr`| lay outside per day. The recorder's SENSEX band is a configuration ruling
by the operator (see §6, "Recorder band"); a band change is recorded with its effective date and does not alter any
definition here.

**Unsigned sign (U).** sign of Σ `gex_cr` over the symbol's run (CE positive, PE negative; open-interest arithmetic).
Positive = the board's *dampening*; negative = *amplifying*.

**Tape sign (S). v0.4 — trailing 30-minute window replaces cumulative-since-open.** Over the subscribed window, over the
tape bins covering [T−30 min, T) — the six `tape_strike_cycle` 5-minute bins stamped T−25, T−20, …, T (a bin stamped t
covers [t−5, t)) — for each strike and leg
D₃₀(T) = −( γ_call × (BuyQty_call − SellQty_call) + γ_put × (BuyQty_put − SellQty_put) ) summed over strikes, where
Buy/Sell are aggressor-classified quantities (design §2.3) summed over the six bins and γ is the run's per-strike gamma at T.
S = sign(D₃₀). Reading: customers buying options leaves the other side short gamma, so D₃₀ < 0 means the last 30 minutes
of flow have pushed the book towards *amplifying*. UNCLASSIFIED volume is excluded from D₃₀ and its share is reported;
a cycle with classified share < 50 % of that cycle's [T−30, T) window volume has **S undefined** and is dropped from H-A.
A cycle with D₃₀ = 0 has S undefined and is dropped and counted. Strikes with no `tape_strike_cycle` row at any of the six
bins contribute their present bins only.
*Why (exploration evidence, counts only):* with S cumulative since 09:15, 1 of 12 symbol-day-strata on the exploration
set had ≥ 3 cycles in each of agree and disagree (the §2 qualifying rule); with the trailing 30-minute sign, 5 of 12
(`tables/E3_candidate_S30_counts.csv`). The cumulative sign barely changes within a day, so H-A would have been
INSUFFICIENT by construction. *Why 30 minutes:* the group-count study over windows 15/30/60/90 min
(`tables/E3_candidate_S_window_counts.csv`, below) — at 60 and 90 the sign never changes within the 10:00–14:45 clock on
the median symbol-day (the sign is the day's drift); at 15 it changes a median 7.5 times a day (flip-rate noise); 30 is the
only window with within-day sign structure and few flips. The operator ruled 30 as the single window on Thu 2026-11-05
08:14 IST. **No R, Δ or outcome was computed for any trailing-window sign on any day**; the choice rests on group counts.

| window (min) | strata qualifying (≥ 3 agree and ≥ 3 disagree) of 12 | median sign changes per symbol-day, 10:00–14:45 |
|---|---|---|
| 15 | 6 | 7.5 |
| **30** | **5** | **2.5** |
| 60 | 3 | 0 |
| 90 | 2 | 0 |

(Exploration set, n = 3 days, both symbols; 3 of the 12 strata are empty at every window because those symbol-days had no
U < 0 cycle. The qualifying count mechanically favours shorter windows, so 6 vs 5 is not evidence for 15 over 30.)

**Realised range ratio R(T).** (max − min of 1-minute spot over [T, T+30 min)) ÷ priced move, where priced move is the
run's `straddle_atm`. Ratio, so index level and the day's IV cancel. **v0.4 (spot source, wording):** spot is
`hist_spot_bars_1m`; its bar label is the **minute start** (REPORT.md B.2, `tables/B2_bar_label.csv`), so the window is
the 30 bars labelled T, T+1, …, T+29, using each bar's high and low; a cycle with fewer than 25 of the 30 bars present is
excluded and counted. The 15:29 closing-auction bar is excluded from every range. Bars 15:15–15:28 are absent from the
table (B.3); since cycles after 14:45 are already excluded from H-A, no H-A range reaches them. (The v0.3 wording
"(T, T+30]" named the same intended window on a close-labelled clock; v0.4 states it on the minute-start clock the data
uses. See §6 for the scoring-code defect this exposed.)

**Clock alignment (v0.4, fixed by the exploration).** The chain run at T is the snapshot whose `ts` = T; its spot is the
close of the bar labelled T−1 (REPORT.md B.1, B.2). Tape "up to T" means the bins whose minute labels are < T, i.e. the
`tape_strike_cycle` row stamped T covers [T−5, T): tape content is strictly before the run. A run with no tape row at its
grid point is excluded and counted. Exchange time (`exch_ts`) stamps tape minutes; the measured ~0.7 s median receive
skew is below the minute grain and no offset is applied.

## 2. H-A — sign on the book

**Question.** Does the tape-implied sign over the last 30 minutes add information about the next 30 minutes beyond the
unsigned sign?

**Population.** Cycles 10:00–14:45 IST, per symbol, non-quarantined **confirmatory** days, S defined. Stratify by U.

**Primary test (stratum U > 0, "dampening").** Per day, take the median R over cycles with S > 0 (agree) and the median R
over cycles with S < 0 (disagree); a day qualifies only with ≥ 3 cycles in each group. Compute the per-day difference
Δ = median R(disagree) − median R(agree). The prediction is Δ > 0: when the tape says recent flow has pushed towards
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
**v0.4:** per symbol-day, the number of S sign changes in the 10:00–14:45 clock, reported beside the exploration's
median of 2.5, so the window's behaviour on confirmatory days is on record (descriptive; no threshold).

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

**v0.4 — per-label reporting.** The exploration found T1/T2-grade bursts rare under z ≥ 3 for 2 bins (66 CONC candidates
over 3 days across all strikes before wall/runner-up filtering; `tables/E4_HB_counts.csv`), so H-B will in practice be
carried by T3. The scorer reports, per symbol, coverage and median lead **by matching label** (T1, T2, T3) beside the
pooled figures the decision rule uses. The z ≥ 3 / 2-bin and depth ≤ 50 % / 2-minute parameters are §5 and do not change.

**v0.4 — tape OI event, recorded as descriptive, not an H-B input.** The exploration (E.2, `tables/E2_board_blind.csv`,
`E2_tape_oi_lead.csv`) found that a ≥ 5 % move in Kite OI at a wall strike-leg within a cycle was confirmed by the next
run's E2 88 % (call) / 93 % (put) of the time against base rates 14 % / 9 %, with a median head start of 1.1 min
(range 0.1–3.1). It is the same exchange OI the board reads (correlation ≈ 0.95), one cycle sooner. It is **not** added
to the T1/T2/T3 matching set: under the nearest-preceding lead rule it would become the nearest match for nearly every
E2 and set the median lead near 1 minute, which is ≤ 5 and NO by construction — the test would then measure the chain's
own publication lag, not the tape. Instead the scorer reports, as a secondary with no decision: **T4 OI_MOVE** — Kite OI
at the wall strike-leg moving ≥ 5 % (the E2 threshold) within a cycle — with its coverage of E2 events at K and its
nearest-preceding lead, separately from the H-B figures.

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

## 5. Parameters fixed here (operator reviewed before hashing; unchanged from v0.3)

Δ threshold 0.10 · p ≤ 0.10 one-sided · ≥ 20 qualifying days (H-A) · ≥ 300 merged events over ≥ 15 days (H-B) ·
15-minute event merge window · nearest-preceding lead · lead null (95th percentile) · lead YES ≥ 10 min, NO ≤ 5 min ·
coverage ≥ 50 % · z ≥ 3 for 2 bins · depth ≤ 50 % for 2 minutes · E2 OI move ≥ 5 % · classified share ≥ 50 % ·
completeness ≥ 95 % · exclusions 09:15–10:00 and after 14:45 (H-A) · scoring at 6 expiries per index or 30 trading days,
counted from 2026-11-05 · exploration set 2026-11-02/03/04, never scored.
**No item in this section changed in v0.4.** The tape-sign window (30 min) and the R(T) horizon (30 min) are §1
definitions, not §5 thresholds; the window was chosen from group counts with no outcome computed (§1).

## 6. Record

**Changes from v0.3, each with its evidence (all from the exploration set; nothing scored):**

| # | Change | Section | Evidence (REPORT.md `9cf1fcb`) |
|---|---|---|---|
| 1 | Clock alignment stated on the minute-start clock; R(T) = bars labelled T…T+29 | §1 | B.1, B.2 (`tables/B2_bar_label.csv`) |
| 2 | S over trailing [T−30, T) instead of cumulative since open; window 30 ruled from 15/30/60/90 counts | §1, §2 | E.3 (`tables/E3_candidate_S30_counts.csv`, `tables/E3_candidate_S_window_counts.csv`) |
| 3 | Subscribed-window coverage reported per cycle (walls in window; share of |gex_cr| inside); no population change | §1 | B.5 |
| 4 | Tape OI event recorded as descriptive T4, not an H-B matching input | §3 | E.2 (`tables/E2_board_blind.csv`, `E2_tape_oi_lead.csv`) |
| 5 | H-B coverage and lead reported per label T1/T2/T3 | §3 | E.4 (`tables/E4_HB_counts.csv`) |
| 6 | Spot source named; minute-start labels; 15:29 CAS bar excluded; 15:15–15:28 absence noted | §1 | B.3 |

**Scoring-code defect (recorded under §0.3; fixed with this version, before any run).** `services/tape_scoring/score.py`,
`spot_range`, lines 285–290 at the hashed version: `m0 = hm(t_dt) + 1`, so R(T) was computed over bars labelled
T+1 … T+30. The scoring plan (§1.3) had pinned "minute label m in (T, T+30]" before the exploration established that
`hist_spot_bars_1m` labels are minute-start; on that clock the pinned labels are one bar late relative to the intended
window [T, T+30). Effect: every R(T) would have omitted the bar beginning at T and included the bar beginning at T+30.
No scoring run had used the code, so no result is affected. Fix: `m0 = hm(t_dt)`; the `r_horizon_min` (30) and
`r_min_bars` (25) parameters are unchanged. The fix ships with the S-window change (§1), the reporting additions
(§§1–3), a guard for each (`ha-r-window`: planted bars where the T and T+30 bars carry the extreme values, so the
one-bar-late mutant fails; `ha-s-window`: S equals the planted trailing-30 sign and differs from the planted cumulative
sign; `hb-per-label`; `hb-t4-separate`: T4 never enters the H-B match set), and the three files are re-hashed.

**Recorder band.** The SENSEX subscribed band is a recorder configuration. The operator's ruling (±20 or ±25 strikes)
and its effective date are entered in the ledger when made; 2026-11-05 is a confirmatory day on the band in force that
morning. The band affects which strikes are subscribed (§1 "Subscribed window"), not any definition or threshold.

**Hashes.**
- sha256 of this file: recorded in the ledger on commit to `meridian-tape-staging` `main`.
- Scoring code sha256 (`scoring_extract.sql`, `score.py`, `wilcoxon.py`): re-recorded in `docs/tape/scoring_hashes.md`
  with the v0.4 hash, head sha and the sentence "no tape-vs-outcome query has run on a confirmatory day before this hash".
- Deviations: none permitted without a v0.5, and a v0.5 may only correct the code's implementation of this file (§0a).

## 7. Why v0.4

v0.3 bought a look at three days in exchange for never scoring them, on the condition that anything learned was written
down and hashed before the test began on the days after. This is that write-down. Two of the six candidates would have
changed what the test measures rather than how it is defined — adding the OI event to H-B would have made the lead test
report the chain's publication lag, and requiring window coverage would have added a population rule — so they are
recorded as reports, not rules. The trailing-window tape sign is the one change that alters H-A's population; it was
chosen on group counts alone, with the window fixed by the operator before any outcome for it was computed, and the
exploration set that motivated it is spent. The scoring-code defect was found by the same clock work and is fixed before
the code has ever run on real data. Confirmatory counting is unchanged: from 2026-11-05.
