# CC prompt: futures hedge-footprint tests M1 + M2 (read-only; MR-FOI1, written Tue 2026-11-17)

Run on the production box (`ssm-user@ip-172-31-35-90`), plain SSM shell, rooted in `~/meridian-cc`, Opus. **Not before 15:40 IST on a trading day** (S91 ruling: no test or analysis runs on the box 08:30-15:40 IST Mon-Fri). Database only through `bin/roq.sh` as `merdian_ro`. The pre-registration must already be at `docs/research/futoi/futoi_M1_M2_prereg_2026-11-17.md` in `~/meridian-cc` (it reaches the box by pushed commit, Rule 24). Auto mode is acceptable: the run stops itself on any failed control.

Start command (production box, SSM shell):

```
cd ~/meridian-cc && git pull --ff-only && ls -l docs/research/futoi/futoi_M1_M2_prereg_2026-11-17.md && claude
```

Prompt to paste:

```
READ-ONLY RESEARCH RUN. You may create files only under docs/research/futoi/. Make no commit, no push, no branch. Write nothing to the database: every query goes through bin/roq.sh as merdian_ro. Never raise a statement timeout; if a query times out, make it smaller (one session or one expiry per query, aggregate in SQL). One heavy job at a time. Run every Python process under `ulimit -v 700000`. Do not touch ~/meridian-engine.

Task: run the pre-registration docs/research/futoi/futoi_M1_M2_prereg_2026-11-17.md exactly as written. It is binding. Where it and this prompt differ, the pre-registration governs; say so. Do not add, drop or tune any threshold, window, exclusion or test. Anything you would like to change goes in a "proposed amendments" list at the end, unapplied.

Order of work. Do not reorder.

PART 0 - before any outcome is computed
1. Print `git hash-object docs/research/futoi/futoi_M1_M2_prereg_2026-11-17.md` and write it to docs/research/futoi/PREREG_HASH.txt with the UTC time.
2. Read information_schema for hist_future_bars_1m, hist_option_bars_1m, hist_option_greeks_1m, hist_spot_bars_1m, hist_gamma_metrics. Record column names and types. If a column the pre-registration needs is missing or named differently, record the mapping you use.
3. Coverage table per month for NIFTY: sessions in each table; sessions with a solved iv; the option expiry dates; the futures expiry dates (last session of each contract_series 1 run, found from the data, not from a calendar you recall).
4. Write the analysis code (Python 3, standard library plus numpy/scipy only if already installed; state any dependency) and commit nothing. The code must take the outcome-computing steps behind an explicit --score flag.
5. Run controls C1 to C4 from section 5 of the pre-registration. Print each with its measured value and PASS/FAIL.
If any control fails: STOP. Write docs/research/futoi/STOPPED.md with the control, the measurement and your diagnosis. Compute nothing in Part 1.

PART 1 - only if C1 to C4 all pass
6. M1 (section 3): event list with eligibility and the reason for each exclusion; per-event F(E-1), F(E), week median, G(E), N(E); the two tests; h-hat with its interval; the placebo rows; the verdict in the pre-registration's words.
7. M2 (section 4): session and window counts with exclusions; the distribution of g (deciles, share positive); beta0 and beta1 with bootstrap intervals; the two stability tables; the degeneracy gate; the verdict in the pre-registration's words.
8. Section 7 descriptives, each labelled "descriptive, no verdict".

Output, all under docs/research/futoi/:
- futoi_M1_M2_result_2026-11-17.md: verdicts first, then tables. Every figure carries its unit. Every count shows its denominator. State the interval method. List what was not tested.
- the code, the SQL files, and CSVs of the per-event (M1) and per-session (M2) rows.
- SHA256SUMS over the folder.
- a "not verified" list: anything taken from the pre-registration or this prompt that you could not check against the database.
When done, print the first 40 lines of the result doc and the path of every file written.

Standing rules: expected values are computed, not recalled. A parity or agreement claim is made only by a test that compares the two things. A timeout or an empty result is never counted as agreement. Report what you ran, not what you intended. If the result is null, say so in the first line.
```

## Operator notes

- Nothing in this run needs the `fyers_*` tables, so `merdian_ro` needs no new grant. NIFTY futures come from `hist_future_bars_1m`, which matched the Fyers pull on 2026-11-17 (close inputs section 2).
- If CC is later to read the Fyers tables as `merdian_ro`: they have RLS on and one policy each, for `fyers_loader` only. That needs a `grant select` and a select policy first (engine stream authors the SQL, operator applies).
- The pre-registration is hashed by CC before the first outcome query. If it is edited after commit, the edit must land before the run, never after.
