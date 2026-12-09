# MR-FOI2 close inputs (written Thu 2026-11-19 ~08:35 IST on the operator's "EOS document"; series MR-FOI = futures OI dimension; next session MR-FOI3)

MR-FOI2 ran Tue 2026-11-17 evening to Thu 2026-11-19 ~08:35 IST. Read with: `futoi_M1_M2_prereg_2026-11-17.md`, `futoi_fyers_oi_validation_2026-11-18.md`, `futoi_atlas_readout_2026-11-19.md`, `futoi_C1_oi_sign_prereg_DRAFT_2026-11-19.md` (v3, identical in substance to the committed copy), `futoi_C1_result_summary_2026-11-19.md`, `futoi_live_ingest_and_display_design_DRAFT_2026-11-19.md`, `cc_prompt_futoi_atlas.md`, and the engine note `claude/engine_note_pin_basis_and_vendor_greeks_2026-11-18.md`. Figures below were printed by CC or pasted by the operator.

**No ADR, TD, AR or ENH ID was minted. No engine code changed. One commit was made: `ba505cf` on `main` (C1 pre-registration + hashed exports). All result files on the box are uncommitted.**

## 1. Results this session

| Test | Data | Verdict | Where |
|---|---|---|---|
| **M1** hedge ratio at weekly expiry | 2025-04..2026-03, 38 events | **NOT DETECTED** (Wilcoxon p 0.960; median d(E) +0.0062, opposite to hypothesis; Spearman ρ +0.21, p 0.109) | box `docs/research/futoi/futoi_M1_M2_result_2026-11-17.md` |
| **M2** basis response to γ | 182 sessions, 12,376 windows | **NOT OBSERVED** (β1 −0.0601, CI [−0.177, +0.101]; degeneracy gate not tripped, 72.3 %) | same |
| §7 descriptives | same | no verdict; 7.3 PCP-forward β1 −0.0632 [−0.117, −0.009] recorded as descriptive, not a test | same |
| **Atlas** (exploration) | design period, 3,614 testable cells | no verdict; 403 excl. zero vs 181 by chance | box `docs/research/futoi/atlas/`; project `futoi_atlas_readout_2026-11-19.md` |
| **C1** OI sign → next session | test 2026-04-02..08-24, 90 sessions, one look | **NOT CONFIRMED (underpowered against −20 bp)**: E −7.2 bp, 5th/95th −36.0/+27.5; in-sample −39 bp lies below the 5th percentile | box `docs/research/futoi/c1/`; project `futoi_C1_result_summary_2026-11-19.md` |

M1/M2 record: pre-registration `git hash-object` **7006391b52cbbaab451800428fc2205d5f97f6e1** (repo HEAD at recording `8fde9df`, which I mislabelled as the pre-registration hash during the session); change-of-record entries 1–15; `NOT_VERIFIED.md` 10 entries; `SHA256SUMS` 64 entries, 0 failures. Null register in the result doc §10: M1 closed, M2 closed, 7.3 open (forward data only), Stage 1 unknown (weak design).

Atlas candidates: (1) OI-sign → next session (tested as C1, not confirmed); (2) intraday put-wall strike OI rising before an approach → break 57–60 % vs 0 % (~24 approaches; watch item, untested); basis-vs-norm (the parity target's 11-16 claim) **dropped**: it was the Feb–Mar 2026 volatility regime. "Does OI warn of a range break" is **unexplored**.

## 2. Data facts established

- `historical_index_futures_1m.open_interest` is **null on every row**: `archive_market_tape_history.py:153` reads `open_interest`/`oi` from `index_futures_snapshots`, whose rows (written by `capture_index_futures_snapshot_local.py:370-390`) carry no OI. `raw` holds six keys, none OI. Recorded in box `docs/research/futoi/futoi_oi_source_reads_2026-11-18.md` §1–6 (one wording fix owed: §5 says "never requests"; the code shows only that it never stores).
- Fyers tables exist (`fyers_futures_bars_1m`, `fyers_chain_bars_1m`, `fyers_chain_bars_3m`); `merdian_ro` has **no select** on them; reads were done by the operator in the SQL editor.
- `fyers_futures_bars_1m` NIFTY: index-unit OI, **lot by contract** (75 through the 2025-12-30 contract, 65 from 2026-01-27; `neither` 0 on all 19 contracts); close OI equal to the vendor on 246/246; minute alignment offset 0 at 10:00/12:00/14:00/15:29 (rank 1 exact, ranks 2–3 ≥ 98.4 %). Three contracts end 2026-08-25; NIFTY last bar 2026-10-27, SENSEX 2026-10-29. SENSEX has 2,528 `oi = 0` rows (cause not established).
- NIFTY November monthly expiry: **Mon 2026-11-23** (operator confirmed; 24th is a holiday).

## 3. Holdout status (changed this session)

- Spent for C1: 2026-04..2026-08 (F, all three contracts) and to 2026-10 (F1). Any later futures-OI test on those months is not out-of-sample.
- Exposures recorded in the C1 docs: 11 raw test sessions (2026-04-01..04-20) seen in chat before hashing; the K4 control printed the observed E before `--score`. Nothing changed after either.

## 4. Operator rulings this session

- Explore freely on the read year, then pre-register 2–3 candidates and test once (accepted 2026-11-18); atlas window to 2026-03 only.
- C1: test ends 2026-08-25; near-contract read to October, separate; data by download, not by grant; **no cost threshold at this stage** (verdict on sign only); nothing altered after the test data was seen.
- Regimes must come from trailing data known on the day; candidates judged under the lagging label.
- Live futures OI: **build ingest and display** (2026-11-19). SENSEX shown; one-minute cadence; separate tile on the board's three-layer pattern (Read, Changes, Deep dive).
- Vendor greeks fix belongs to the **engine lane**; operator wants a **study first** of how Dhan (and other brokers) compute greeks, before any fix is designed.

## 5. Owed, in order (for MR-FOI3)

1. **Greeks study design** (engine-lane remit, operator wants it first): reverse-engineer Dhan's forward, rate and time-to-expiry convention from stored chain snapshots (prices + vendor IV per leg; solve the forward that reproduces both legs' IVs); check whether Fyers chain data carries greeks and repeat; compare both with the market forward from futures and near-ATM put-call parity. Explain the rate question: take the forward from the market, so no fixed rate and no manual update after RBI policy; a rate is needed only for discounting (small for weeklies).
2. **Live futures OI, Stage 0**: read-only Dhan quote probe for one NIFTY and one SENSEX future — confirm `oi` and `volume` fields and how often OI changes within a minute. Then Stage 1 writer + table (after-hours deploy, S90-J), per the design draft v2.
3. **Commits (operator's call)**: M1/M2 result folder, `futoi_oi_source_reads_2026-11-18.md`, `atlas/`, and `c1/` result files are on the box uncommitted. `.gitignore` blocks `data/` and `.txt`; force-add was needed for C1.
4. **Board background-tab staleness**: Chrome Memory Saver exception added by the operator. The Lovable fix (refetch in background, refetch on visibility, "Refreshing…" instead of the stale warning until fresh data) was given; whether sent is not known. Safari depends on that fix.
5. **Housekeeping carried**: rotate the `fyers_loader` password (exposed in chat in MR-FOI1); clear `$env:FYERS_LOADER_PW`; drop `fyers_chain_bars_3m` if the 1-min table supersedes it (operator's call; ~0.5 GB); disk ~10 GB free on the box (not re-measured).
6. **Not done, low priority**: triangulation on tape confirmatory days from 2026-11-05; the series-name, release-gate, git-home and S99-D items (operator set aside as not relevant to the research question); the 15:30–15:39 bars; SENSEX `oi = 0` rows.
7. **Engine stream, not this lane** (carried from MR-FOI1 §6): AWS Dhan TOTP "Invalid TOTP"; RECOVERED alert.

## 6. Things I got wrong in MR-FOI2 (so they are not repeated)

- I drifted into subscriber release gates and housekeeping when the question was whether futures OI adds information. Stay on the question.
- We tested only our own hedging thesis three times before looking at what a practitioner reads. Explore first, then confirm once.
- Atlas defects found only by review: raw levels of positive-by-construction outcomes counted as effects; signed returns carrying market drift; contrasts mixing price direction into the OI effect; mirrored pairs counted twice; two end-of-run crashes; a hardcoded "exit code: 0". Every effect is a difference against a complement, with the shared dimension held fixed.
- The K4 control printed the real outcome before scoring. A control must never compute the statistic it gates; plant on a shuffled copy.
- I mislabelled the repo HEAD as the pre-registration hash; I called 13 sessions "off-lot" when 12 were; I gave a date-based lot rule when the lot is by contract; I sent placeholders (`A`, `B`) that read as literal file names.
- A copy-paste export route put 11 test-period rows into chat. Test-period files go to the box, never through chat.
- I said "where the index will be" for the forward price; it is cost of carry, not a forecast.

## 7. Binding rules (carry unchanged)

- Operator-only first. Pre-registration before the first outcome query; one look; nothing altered after test data is seen. Rule 0: a check must be able to fail for the reason it names; units on every figure; denominators on every count.
- No secrets in chat, repo or logs. Reads on the box through `bin/roq.sh` as `merdian_ro`; Claude does not run SQL on production — queries go to the operator. Never root CC in `~/meridian-engine`; one CC session per tree; no box analysis 08:30–15:40 IST Mon–Fri; every run under `ulimit -v`.
- Every CC prompt carries its conditions inside it; at a CC permission screen the operator answers with the bare option number.
- Never name the reference product in artifacts. Do not build on the ICT signal stream.
- Session close is when the operator says so; no reminders. Never mention sleep or rest.
- Doc protocol: `claude/futoi/MR_FOIn_close_inputs.md`, `MR_FOIn_session_prompt.md`, pre-registrations and CC prompts in the same folder; update, do not duplicate.
