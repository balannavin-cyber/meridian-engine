# 95_diff — Phase 2: this sweep vs `study_for_diff.md` (Parts A + B)

Inputs: my Phase-1 output in this folder (engine `8f9d466`, board `6f14a92`) against Part A
(S102 inventory, engine `3abb83f`, board `27c0e17`) and Part B (S103 §5/§6 impact study, engine
`c11b564`, board `6f14a92`). An object in **either** part counts as in the study.
Still read-only; the only new access was `bin/roq.sh` SELECTs and `git grep`.

**The SHA gap matters and is used below:** my HEAD `8f9d466` = Part B's `c11b564` + three commits,
one of which is `8b58e54` *"ADR-032 S1: unit COMMENTs on the eight Gamma columns (D4); SQL as
applied"*. Several apparent disagreements are that commit.

---

## 1. MISSING FROM THE STUDY — found by me, in neither part

### 1.1 `insert_option_chain_batch` writes a scale-D value into `gamma_metrics.net_gex`
The study flags this function twice as unresolved: Part B §1 scale D *"target table not read"*,
and §8 *"its source `c` and target table remain unconfirmed"*. **Both are now settled**, by reading
`prosrc` as `merdian_ro`:
- source: `select c.net_gex, c.gamma_concentration … from public.compute_gamma_metrics_for_run(v_run_id) c`
  — the study's guess was right.
- target: `insert into public.gamma_metrics (…)` at **prosrc line 78** (a placeholder row), then
  `update public.gamma_metrics g … set net_gex = v_net_gex, gamma_concentration = v_gamma_concentration
  where g.run_id = v_run_id` at **prosrc line 121**.

So this is a **fourth writer to `gamma_metrics.net_gex`**, and it writes **scale D**
(`sum(gamma_call - gamma_put)`, bare Σγ — no OI, no S², no `/1e7`) into the same column the live
writer fills at **scale A**. No caller in either repo (§3.11 below), so nothing exercises it today
— but it is a live function against a live table, and the study's own ruling 5 keeps it out of D2.

### 1.2 `v_gex_greeks_l2_strike_1pct` converts only 2 of its 4 Γ columns
Measured from the live body. The wrapper applies `× 0.01` to `gex_drift_time_cr_per_day` and
`gex_drift_iv_cr_per_volpt`, and **re-selects `gross_gex_drift_iv` and `gross_gex_drift_time`
unconverted** — they have no `_1pct` sibling in the view's column list (confirmed: 12 Γ columns on
`v_gex_greeks_l2_strike_1pct`, only the two `*_cr_per_*` have a `_1pct` form).
Its sibling `v_gex_greeks_l2_net_1pct` **does** convert its gross pair
(`gross_strike_gex_drift_iv → …_1pct`, `gross_strike_gex_drift_time → …_1pct`).
The study treats `v_gex_greeks_l2_*` as one unit (W7, §4, A7/A8 "net / gross") and does not record
the asymmetry. Relevant because `Board.tsx:538,541` renders the **net** wrapper's converted gross.

### 1.3 A golden query at a fourth convention — `× 0.01` AND `× lot`
`tests/golden/2026-10-01_SENSEX/queries/ladder_replay_1001.sql:8` (stated formula), `:63,72,73,74`:
```
--  gamma_load(strike) = sum over CE+PE of gamma * oi * lot * spot^2 * 0.01 / 1e7
       sum(gex_abs) AS gamma_load,
       gamma_load / nullif(max(gamma_load) OVER (PARTITION BY ts), 0) AS pct_of_leader,
```
Already per-1 % **and** multiplied by `lot`, which no live Γ path applies — the study's own §1
evidence line says OI is lot-inclusive already. Names used: **`gamma_load`**, **`gex_abs`**.
Study W6 lists the two test formula copies (`test_p3a_invariants.py:38`, `test_dex_recompute.py:174`)
but not this one, and it sits in the same golden directory as `gex_strike.csv.gz` (scale A, no lot).

### 1.4 The step-25 mutant that stops firing precisely when D2 step 2 lands
`tests/test_merdian_compute_contract.py:264`:
```python
("M1 Crore divisor", "gamma.py", "(spot ** 2) / 1e7", "(spot ** 2) / 1.0000001e7", "net_gex"),
```
M1 is a **source-text substitution** anchored on the literal string `(spot ** 2) / 1e7`, i.e. the
exact text of `merdian_compute/gamma.py:54`. The study names step 25 as W1's test. But W1's change
is *"one factor: `/1e7` → `* 0.01 / 1e7`"* — which **rewrites that anchor**, so the substitution
matches nothing, the mutated copy equals the original, and M1 no longer tests the divisor. The
same fragility applies to M2 and M5 (`:269-270`). Step 12's I2 (`:38`) is sound by contrast: it
recomputes from the raw chain rather than matching source text.

### 1.5 Three copies of one magnitude-dependent unit word, at `|v| >= 1e5`
| file:line | formatter | branch |
|---|---|---|
| `connect/src/pages/Board.tsx:27` | `crLakh` | `>= 1e5 ? "<v/1e5>L Cr" : "<v> Cr"` |
| `connect/src/pages/Board.tsx:197` | `lad` | `>= 1e5 ? "<v/1e5>L" : "<v>"` |
| `connect/src/components/board/GammaRiver.tsx:7` | `lak` | `>= 1e5 ? "<v/1e5>L" : "<v>"` |

The study covers the **surfaces** (A1 "L Cr / Cr", A3 readout, A5 axis "…L (no Cr)", A6 "…L") but
names none of the three functions and does not record that they share one threshold or that
crossing it changes the unit **word**. `fmtCr` (`Board.tsx:444`) is a fourth name for `crLakh`.

### 1.6 Γ-size base-table columns the study does not name
Measured: 19 Γ-ish columns on base tables. Beyond the eight D4 targets and the three copy tables
the study names in W5, these carry a Γ size and appear nowhere in either part:
`signal_snapshots_shadow.net_gex`, `signal_snapshots_replay.net_gex`,
`structural_divergence_snapshots_replay.net_gex`, `market_state_snapshots_shadow.gamma_features`,
`market_state_snapshots_replay.gamma_features`, and the Γ columns of the two study tables the
study lists only by name and row count — **`study_recon_pin.total_pin_gex_cr`** and
**`study_recon_accel.total_accel_gex_cr`**.

### 1.7 The `/ 1e7` grep gate the study proposes cannot catch two of its own W6 entries
Study W6's test is *"grep gate: no `/ 1e7` outside `merdian_compute`"*. As worded it is a literal
string match, so it cannot fire on the two module-constant divisors in W6's own list —
`backfill_hist_greeks.py:56` `CR_SCALE = 1e7` → `:164 / CR_SCALE`, and
`tests/test_dex_recompute.py:174` `CR = 1e7` → `:351 / CR`. (The study names both files; the gate
as specified would pass them.) It would also currently fail on the 7 literal copies, which is the
intent, and on `docs/research/**` and `sql/**` copies, which may not be.

### 1.8 RLS on the two tables holding the stored Γ sizes
Not in either part. `gamma_metrics` and `gex_strike_snapshots` each carry **two duplicate
`anon`-SELECT policies**, all `qual = true` (`"anon read"` / `"anon read gamma_metrics"`;
`"anon read gex_strike_snapshots"` / `"gex_strike_snapshots_anon_read"`), plus `merdian_ro_select`
on four relations — 9 policies against 78 in `public`. Not a unit matter; recorded because the
stored Γ columns are anon-readable with an unconditional qual.

### 1.9 The suite cannot detect a uniform rescale
Study M6 has the P3a tolerance and W6 has the recompute copies. Neither part states the general
property: **every Γ assertion in all 30 suite steps is scale-invariant** — `sum == net` (I1),
`recompute == stored` (I2), `concentration == top-1 share` (I4), `rel/abs 1e-9` field equality
(step 25). All hold under any consistent multiplication. So the offline suite is not a control for
D2; only the tolerances (M6) and the formula copies (W6) carry the scale, which is what the study
says about those two items individually but not about the suite as a whole.

### 1.10 Framing additions (objects already in the study, mechanism not)
- **`generate_pine_overlay.py` renames at the boundary**: `:235` `total_pin_gex_cr → "total_gex_cr"`,
  `:236` `peak_pin_gex_cr → "peak_gex_cr"`, `:257` `total_accel_gex_cr → "total_gex_cr"` (**the same
  dict key as the pin side**), `:258` `trough_gex_cr`. The study has the site and its magnitudes
  (M3) but not the rename, which is why a search by column name reaches `:236` and never `:334`.
- **`net_gex` / `gex_cr` name collision in the board at `6f14a92`**: `queries.ts:43,210,392` alias
  `*_1pct` → the scale-A names (study ruling 1 has this), while `board.ts:137` `useSpotPocket` still
  reads raw `gex_strike_snapshots.gex_cr` at scale A (Part A §2 and §3C have this site and
  correctly call it sign-only). Neither part states that the two coexist, so the field name
  `gex_cr` carries both scales in one application.

---

## 2. MISSING FROM THE SWEEP — in the study, not found by me, with why the pattern missed it

### 2.1 `market_state_snapshots.gamma_features` jsonb holds a `net_gex` key — my most substantive miss
Study Part A §2 and Part B W5 both name it. **My Phase-1 output does not contain it as a storage
site.** Measured now:
```
market_state_snapshots.gamma_features  jsonb   keys (latest rows):
  flip_distance, flip_distance_canonical, flip_distance_canonical_unit, flip_distance_pct,
  flip_distance_points, flip_level, gamma_concentration, gamma_regime, net_gex,
  raw_ref_ts, source_table, straddle_atm, straddle_slope
```
Also on `market_state_snapshots_shadow` and `_replay` (3 tables, jsonb each).

**Why I missed it.** My DB inventory matched column **names** against a Γ-size regex;
`gamma_features` is not a Γ-size name, and no catalog query surfaces JSON keys. Worse, my repo
sweep *did* capture the reader — `build_trade_signal_local.py:541`
`net_gex = to_float(gamma_features.get("net_gex"))` is a row in `10_hits.tsv` classified
`reader / sign` — and I never followed it back to the column it reads from. I had the thread and
did not pull it.

**The pattern needs widening**, and this is the exact shape prompt §2 named ("JSON keys inside
`raw`"): for every `json`/`jsonb` column on a Γ-adjacent relation, enumerate
`jsonb_object_keys(col)` on recent rows and match the **keys** against the Γ-size token list. I ran
that; it also settles `gamma_metrics.raw` (§2.2).

**And it is load-bearing, not incidental.** The chain is
`gamma_metrics.net_gex` → `build_market_state_snapshot_local.py:191` →
`market_state_snapshots.gamma_features->net_gex` → `build_trade_signal_local.py:541` →
`:880 "net_gex": net_gex` → `signal_snapshots.net_gex`. So `signal_snapshots.net_gex` — one of the
eight D4 targets — is fed **through the jsonb column**, not directly from `gamma_metrics`.

### 2.2 `gamma_metrics.raw` keys — checked by the study, not by me
Part B §1 states `raw` carries no Γ size (keys `builder`, `builder_version`, `gamma_zone_policy`,
`otm_oi_snapshot`). I never looked. **Independently verified, study correct**, verbatim on the two
latest rows: `builder, builder_version, gamma_zone_policy, otm_oi_snapshot`. Same widening as 2.1.

### 2.3 Live readers outside both repos — I cannot see them at all
Part B §3 reports, from the operator's `pg_stat_statements` read: `wcb_signal_validation_v2` at
632 / 490 / 236 calls in three shapes and `latest_signal_snapshots` at 100, all as role
`service_role`; one call each for the other legacy views, `study_recon_*`, `latest_atm_neighborhood`,
`latest_gamma_walls`; and `supabase_admin` one-call DDL consistent with a restore after
2026-08-18.

**Why I missed it: permission, not pattern.** Re-run in Phase 2 exactly as in Phase 1:
```
SELECT count(*) FROM pg_stat_statements;
ERROR:  relation "pg_stat_statements" does not exist
```
The extension **is** installed (`pg_extension` lists `pg_stat_statements`); the relation is not
granted to `merdian_ro`. This cannot be widened from this role — it needs the SQL editor under
`postgres`, as CLAUDE.md's data-access rule says for `cron.job`. **The study's reader list is
strictly larger than mine here, and I can neither verify nor refute any of it.** My Phase-1
report stated this as a bound (§5.1); the study shows what the bound was hiding.

### 2.4 `compute_flip_level_v3` / `compute_gamma_metrics_for_run` are a distinct SCALE, not just "no literal"
Part B scale D. My `40_db_findings.md` §7 reported these as *"no scale literal in `prosrc`"* —
literally true and substantively misleading. Read now:
- `compute_gamma_metrics_for_run`: `sum(gamma_call - gamma_put) as net_gex` — **bare Σγ**, and
  `max(abs(...)) / sum(abs(...)) as gamma_concentration`.
- `compute_flip_level_v3`: `case when option_type in ('CE','CALL') then gamma * oi … else -gamma*oi end
  as net_gex_strike`, then `sum(...) over (order by strike_n) as cum_gex` — **γ·OI**, no S², no `/1e7`.

So the study's scale D is real and is **two** proxy scales (its own wording, "γ·OI or Σγ", already
says so). I found the same quantity in `latest_net_gamma_by_strike.net_gamma` (my §4.9) but framed
it as one view's naming trap rather than as a scale family spanning four views and four functions.
**The study is right and more general here.** My pattern gap: I tested `prosrc` for a scale
*literal* instead of reading what each body computes.

### 2.5 `regime_sign(eps=2.5e5)` is a magnitude cut-off — I classified it `sign`
Part B M4. Both lines are in `10_hits.tsv` (`backfill_hist_greeks.py:200`,
`validate_hist_greeks_flat_r.py:7`) classified **`use = sign`**. Read now:
```python
def regime_sign(net_gex, flip, eps=2.5e5):
    if flip is not None: return "LONG_GAMMA" if net_gex >= 0 else "SHORT_GAMMA"
    if net_gex >=  eps: return "LONG_GAMMA"
    if net_gex <= -eps: return "SHORT_GAMMA"
    return "NO_FLIP"
```
When `flip is None` this is a **±2.5e5 dead-band in stored units** returning `NO_FLIP` inside it.
**Study right, my classification wrong.** Why: my `use` rule saw `net_gex >= 0` on an adjacent line
of the same function and assigned `sign`, so a function holding *both* a sign test and a magnitude
cut was scored by whichever my rule matched first. `2.5e5` is the literal prompt §3 item 6 names as
an example, and my main token list did not contain it; the supplementary pass did, but its
`not GTOK.search(line)` guard excluded this line because `net_gex` is on it.

### 2.6 `public/help/manual.json` — swept but not reported
Part A §3D. The file **is** in `10_hits.tsv` (24 rows, `connect/public/help/manual.json:29,34,35,…`).
It is absent from my `30_ts_findings.md` because I scoped that file's UI-string census to `src/**`
and the manual lives under `public/`. **A gap in a sub-sweep's scope, not in the token list.**
Measured now at board `6f14a92`: **8** `L Cr`, **16** `per 1 % move`, **2** `unit definition pending`.
Part A (board `27c0e17`) says 12 `L Cr` and 3 `unit definition pending` — consistent with Part B M2
*"already restated ÷100 (v0.5)"*; the manual moved on between the two reads.

### 2.7 The retail contract's unit sentence — listed but never read
Part B M7 cites `docs/interfaces/retail_compute_contract.md` §2 lines 65–66. My `80_documents.md`
lists the file and never quoted it. Verified verbatim at `8f9d466`:
```
- Per row `gex = gamma × oi × spot² / 1e7` (**₹ crore**), **CE positive, PE negative**; `net_gex`, the
  exposure map and `gex_cr` use that unit and sign. Positive = dealers long γ (dampening).
```
**Study right.** This is a second machine-checkable statement of the unit outside the eight
COMMENTs, which my §9 claim — *"the only machine-readable statement of the unit anywhere"* — did
not account for; that claim was scoped to the database and should have said so.

### 2.8 Dead code: three items I missed, and one of them hosts a finding of mine
Part A §3E lists `NarrativeModal.tsx`, `AmbientTrajectory.tsx`, `mockData.ts`, `pages/Index.tsx`,
`useDealerFlow`. I found only `NarrativeModal` and `mockData`. Verified all five now:
`AmbientTrajectory.tsx` — self-reference only; `pages/Index.tsx` — tracked, exists, and **not in
`App.tsx`'s 17 routes**; `useDealerFlow` — defined at `queries.ts:272`, imported nowhere.

**This corrects one of my own Phase-1 items.** My `30_ts_findings.md` §1 and the hand-reviewed row
for `queries.ts:289` present the `select("*")` on `v_dealer_flow_sim` — scale-A `net_gex` beside
derived-B `flow_cr` — as a live mixing site. It is inside `useDealerFlow`, which nothing imports.
The mixing in the **view** is real (my `40_db_findings.md` §4); the board-side read of it is dead.
Why I missed it: I checked dead-ness only for components I happened to open, with no systematic
import-graph pass.

### 2.9 Measurements I simply did not take
Part B §5 (row counts, sizes, index count), §1 (NIFTY `net_gex` median by month; the
`hist_gamma_metrics` ≥1e9 split), §1 (first/last `ts` per symbol). I measured none in Phase 1.
Re-run in Phase 2 — see §3.4/§3.5. Not re-run: the by-month medians and the scale split, which
need the magnitude scans the study already published.

### 2.10 Surface enumeration
The study enumerates 10 named board surfaces (A1–A10) with source and what is shown, plus B/C/D/E
buckets. My Phase 1 produced the relation→`select` mapping, the alias layer and the formatters, but
never enumerated rendered surfaces. **Not a pattern gap — a different unit of analysis.** The
study's A-list is the more useful artefact for a board change; my relation list is the more useful
one for a database change. Neither substitutes.

---

## 3. DISAGREEMENTS — same object, different reading

### 3.1 All 19 view md5s differ — RESOLVED, and it is a form problem, not a content one
Part B §4 publishes 19 `pg_get_viewdef` md5s. **Every one differs from mine.** Settled by computing
both forms in one read:

| view | study §4 | my `40_db_findings.md` §2 | `md5(pg_get_viewdef(oid))` | `md5(pg_get_viewdef(oid,true))` |
|---|---|---|---|---|
| `v_gex_abs_exposure` | `3ae144c7…` | `2787513e…` | **`3ae144c73e4191f4c906709aa7b5d5a0`** | **`2787513ebf09dd0106ad723a8d5a47da`** |
| `v_dealer_flow_sim` | `166948d6…` | `781e40e1…` | **`166948d6c7429d5c8765bf48c8f58d3d`** | **`781e40e126944f2736b93f22e1558c6f`** |
| `v_gex_strike_rank` | `9cc07f97…` | `0ab189a4…` | **`9cc07f97e0b7862e265d5422439d304c`** | **`0ab189a40cd648e8cc0e8f77b55cc5f6`** |

…and so on for all 19: **19/19 of the study's values are the no-flag form; 19/19 of mine are the
pretty-printed form.** Lengths differ by the same whitespace (e.g. `v_gex_abs_exposure` 1402 vs
1378; `v_gex_greeks_l2_leg` 9954 vs 9656). **No view changed between the two reads.** Both
documents are internally consistent and describe the same objects.

**But the two are not interchangeable, and CLAUDE.md rule 25 names one of them.** Rule 25 specifies
`pg_get_viewdef('public.<view>'::regclass, true)`. The study's §4 table is in the other form, so a
later rebuild check written to rule 25 and compared against that table would report a mismatch on
**all 19 views with nothing wrong** — the inverse of the failure rule 25 exists to prevent. Whose
number is "right" is not the question; which serialization a captured md5 is in has to travel with it.

### 3.2 `v_gex_repriced_flip.total_gex` — the study is right, I overstated
My `90_report.md` §4.3 says `total_gex` is *"published as `total_gex`"*. Study W6 says
*"`v_gex_repriced_flip` (sign-crossing only)"*. Measured: the view has **18 output columns** —
`symbol, ts, spot, front_expiry, t_days, r_sess, r_p10, r_p90, n_r_rows, atm_iv, sigma_1d, flip,
flip_direction, flip_minus_spot, flip_sigma, n_cross_within_2sigma, n_cross_full_grid, status` —
and **none is `total_gex`**. The `/1e7` Γ expression is CTE-internal and consumed only to locate
sign crossings. **My claim was wrong; the study's reading is correct.** What survives from my §4.3
is narrower: the view contains a third independent Γ-formula implementation, which W6 also records.

### 3.3 D4 COMMENT state — not a disagreement, a SHA gap, and D4 is now live
Part B §6 step 1 (corrected 08:57 IST) concludes only `gex_strike_snapshots.gex_cr` carried a
comment and *"the other seven carry none"*. I measure **all eight carrying ADR-032 unit comments**.
Resolution: commit `8b58e54` is in my `8f9d466` and not in the study's `c11b564`. The study
describes the pre-apply state correctly; **D4's eight COMMENTs are live as of my read**, on
`gamma_metrics.net_gex`, `gex_cycle_history.{net_gex, gamma_at_pin}`,
`gex_pin_maxpain_history.peak_pin_gex_cr`, `gex_strike_snapshots.gex_cr`,
`hist_gamma_metrics.net_gex`, `signal_snapshots.net_gex`,
`structural_divergence_snapshots.net_gex`. The study's requirement that the `gex_cr` original text
be kept verbatim **holds**: the live comment ends
*"Sign note (pre-existing text, kept verbatim): Signed Cr. Positive=dampening (dealer long). Negative=amplifying (dealer short)."*

### 3.4 `study_recon_pin` row count — a real conflict, unresolved
Study ruling 5: *"`study_recon_pin` (141 rows)"* and *"`study_recone_accel` (not sized)"*.
I measure **`study_recon_pin` 134 rows / 24 kB** and **`study_recon_accel` 134 rows / 24 kB**.
Both parties read a static study table, so this is not writer drift. I cannot tell which read is
wrong; `n_live_tup` is a statistics estimate, which is the likeliest explanation on my side.
Flagged, not resolved. (The study's "not sized" for `study_recon_accel` is filled in: 134 / 24 kB.)

### 3.5 `gex_strike_snapshots` row count — NOT a disagreement, by construction
Study §5: 2,102,679 rows / 824 MB / 8 indexes. I measure **2,179,534 / 824 MB / 8 indexes**.
The delta is +76,855 on a table the live writer inserts into every 5 minutes between the two
reads. Size and index count agree exactly. This is CLAUDE.md's own settled lesson about
latest-run-scoped counts: two counts taken at different moments are not comparable, so the
difference is evidence of nothing. The study's D3 conclusion (only this table is large) is
corroborated independently.

### 3.6 Study §1's citation for lot-inclusive OI points at prose
Part B §1 cites `sql/2026-10-09_s93_v_dex_standing_book.sql:418` for *"OI is lot-inclusive quantity
(shares)"*. At `8f9d466`, line 418 is `COMMENT ON VIEW public.v_dex_standing_book IS` — the opening
of the comment string, not a formula. The **claim is supported** by that comment's body and, more
directly, by `:333-336` (*"contracts x lot, lot already inside it -- so no multiplier: measured
100 % divisibility at 20 (SENSEX) and 65 (NIFTY) … `public.instruments.lot_size`"*). So: right
claim, drifted line. This is the §D.40.6 shape CLAUDE.md records — a line citation into a file that
was edited above the cited line.

### 3.7 Agreements worth recording, because they were reached independently
- **One production origin**: `merdian_compute/gamma.py:54`. Both.
- **`v_dealer_flow_sim.flow_cr` is the only object already applying the 0.01**, as `−net_gex × pct`,
  and must not be rescaled. Both; I add that the view also exposes raw `net_gex` at scale A.
- **Delta-type (`oi·S/1e7`) is out of scope.** Both.
- **No decision reads the magnitude** — regime/flip/pin-risk on sign, concentration/HHI/shares/τ on
  ratios. Both, independently, from the same code.
- **`hist_gamma_metrics` is one scale throughout (C, ≈1e7 × A)**. Study measured the ≥1e9 split
  (182,430 of 182,461); I read the same numbers off the live COMMENT, which the study's own S1
  rehearsal wrote. **Not independent** — my source is their measurement, and I should not have
  presented it in `40_db_findings.md` §5 as if the COMMENT were a primary observation.
- **`gex_strike_snapshots.run_id` COMMENT** states the invariant *"SUM(gex_cr) per run_id ==
  gamma_metrics.net_gex ±0.01 Cr"*. Study M6 names it; I captured it in my raw output and failed
  to report it in `40_db_findings.md` §1, which named only the eight ADR-032 comments.
- **9 pass-through `net_gex` views with no repo reader**: `latest_gamma_metrics(+_v2)`,
  `latest_signal_inputs(+_v2)`, `latest_signal_snapshots`, `signal_outcome_research_v1/_v2`,
  `wcb_signal_validation_v1/_v2`. Counted 9 both ways.
- **8 indexes on `gex_strike_snapshots`, none on `gex_cr`**, including the duplicate pair
  `idx_gss_symbol_ts` = `ix_gex_strike_snap_sym_ts` (TD-S72-NEW-4). Both.
- **`.rpc(` names**: engine `get_hocs_distinct_expiries` (+ one indirect `function_name=function_name`),
  board `update_parameter`. Re-ran the study's search; **matches exactly**, so its basis for "no
  code calls the legacy SQL functions" holds. The indirect call site means the grep is necessary
  but not sufficient.
- **W5 copy writers** verified line by line at `8f9d466`: `build_market_state_snapshot_local.py:191`,
  `build_trade_signal_local.py:541` and `:880`, `compute_structural_divergence_local.py:330`,
  `backfill_market_state.py:67` and `:259`, plus `merdian_compute/cycle.py:81`
  (`out["gamma_at_pin"] = r1.get("gex_cr")`) and `detect_structural_manipulation.py:491`
  (`if net_gex <= 0`). All eight cite correctly.

---

## 4. Net position after both passes

The study is the better document on **four** axes I did not cover: the rendered-surface
enumeration (A1–A10), the out-of-repo readers via `pg_stat_statements` (which I am not permitted
to see), the history volume/scale measurements, and scale D as a family. It is also right and I am
wrong on two specific objects — `v_gex_repriced_flip.total_gex` and `regime_sign`'s `eps`.

This sweep adds **one settled unknown** (`insert_option_chain_batch` writes a scale-D `net_gex`
into `gamma_metrics`), **one wrapper asymmetry** (`v_gex_greeks_l2_strike_1pct`'s unconverted
gross pair), **one test that stops testing exactly when D2 step 2 lands** (M1's source-text
anchor), **a fourth convention in a golden query**, **six unnamed Γ-carrying base-table columns**,
and the **md5-serialization mismatch** that would otherwise have fired on all 19 views for no
reason.

The one miss I would not have found without this diff is **§2.1**: a Γ size living as a **jsonb
key**, on the path that feeds a D4 target. My sweep held the reader line and never followed it to
the column, and no catalog query I ran could have surfaced it. Prompt §2 named that shape and my
pattern set did not implement it.

---

## 5. sha256 of this file

```
7f19a264294ec2776abc83589d824a409a40c5a4be50f3b42b6434db78c8c9ff  95_diff.md
```

This hash is of the file as it stood immediately before the hash line was appended
(`sha256sum 95_diff.md` run on the content above this section), the same convention as `90_report.md`.
