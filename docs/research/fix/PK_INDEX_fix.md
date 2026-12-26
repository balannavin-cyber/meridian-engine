<!-- pk: lane=fix; git=meridian-engine:docs/research/fix/PK_INDEX_fix.md -->

# Fix lane (MR-FIX): pointer (what is in project knowledge, and where everything else is)

One file, replaced in place (PK Protocol v1.2, H5). Last sweep: Sat 26 Dec 2026, checked against `origin/main` `24b5ad2`.

Repository: `https://github.com/balannavin-cyber/meridian-engine`. Read a moved file with `git show origin/main:<path>`.

## 1. The rule

A fix-lane file `claude/fix/<name>` lives in git at `docs/research/fix/<name>`, with the same file name. The row-by-row ledger is at `docs/operational/pk_ledger/fix.md`. There are no exceptions.

## 2. What has left project knowledge

| File | In git at | Left | Why it could go |
|---|---|---|---|
| `fix_lane_register_v0.1_2026-12-19.md` | `docs/research/fix/` (the engine's original, 19 Dec, `fa5d7ad`) | After this sweep's docs patch is on `origin` | Superseded by v0.2. On 26 Dec, v0.2 took over v0.1's P3 and P4 rows (FX-40 to FX-50, FX-60 to FX-63) and its sections 6 and 7, where it had only pointed back to them (H4). The project copy differed from git only in the header line and a "copied from" line. |

Code and SQL for every fix are in git as merged commits (PRs #107, #109, #110, #111, #112, #113). They were never project files.

## 3. Held in project knowledge now, and what lets each go

| File | Why it is held | Leaves when |
|---|---|---|
| `MR_FIX1_brief_and_session_prompt_2026-12-19.md` | The session's binding rules (secrets, Q1-R, box hours, git routine) | FIX1 closes and FIX2's prompt exists |
| `fix_lane_register_v0.2_2026-12-23.md` | The working register: every item's state, evidence, patches, engine reviews and what is owed. It is the lane's digest (H2) | Replaced by the close inputs at FIX1's close |
| `FIX1_checking_pass_2026-12-19.md` | The evidence the register cites for states read on 19 to 23 Dec | Its content is carried into the close inputs at FIX1's close |
| `PK_INDEX_fix.md` (this file) | The pointer | Never; replaced in place |

## 4. Digests

None needed yet. No fix-lane record has passed ten files: the register is one file, updated in place.
