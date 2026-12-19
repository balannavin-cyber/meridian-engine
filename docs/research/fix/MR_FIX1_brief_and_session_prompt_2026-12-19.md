<!-- pk: lane=engine; git=meridian-engine:docs/research/fix/MR_FIX1_brief_and_session_prompt_2026-12-19.md -->

# Fix lane (MR-FIX): brief, and the prompt for session FIX1

Engine lane (project manager), Sat 19 Dec 2026, 13:16 IST. Asked for by the operator on 18 Dec 16:27 IST: "a new lane to run these to completion with the engine lane being the project manager". Opened on the operator's word; until then this is a prepared brief.

## 1. What the lane is for

To take the known defects in `docs/research/fix/fix_lane_register_v0.1_2026-12-19.md` to closure, one at a time, each closed on pasted evidence. It adds no capability (every item is tag KA). It does no research and changes no frozen rule.

## 2. How it works with the engine

- The engine sets the order and accepts each closure. The lane executes and reports. One overall report per stopping point, not a stream.
- The lane proposes; the engine reviews; the operator applies. The lane changes no engine-owned object itself: SQL, grants, crontab, units and merges to `main` go through the engine, and the operator runs all SQL and all git.
- Code goes as `git format-patch` files with a sha256, applied on Local, merged by a pull request with "Create a merge commit". Tests come with every patch and must be able to fail for the reason they name (CLAUDE.md rule 0).
- IDs: register items keep their `FX-nn`. New findings are `TD-FIX<n>-NEW-k`. The engine mints any ADR or ENH.
- An item owned by another lane (OFL, FOI, retail) is not fixed here: the lane writes the finding and the engine passes it on.

## 3. Rules that bind the lane

- **Q1-R (frozen; no interim read of any kind until the look in early February 2027).** Reserved index-days are each expiry day from 1 Dec 2026 to 29 Jan 2027 and the two sessions before it with the same front expiry (in an ordinary week NIFTY Fri, Mon, Tue; SENSEX Tue, Wed, Thu). On a reserved index-day a check may return counts, times, statuses and flags only: never a price, quote, gamma, pin, wall strike, index level or rupee figure. Every such read is sent to the engine first, to be entered in the access register before it runs. Check the data's front expiry before treating a day as free. The Board is not opened on a reserved index-day's index, and its text is not pasted.
- **Frozen research is not touched:** ENTRY-1 principles and code (hashes in register addendum 47), RAND-1, Q1-R, the tape pre-registration. A fix that would change what those read is raised with the engine before any work.
- **Secrets:** none in chat or git. Never `cat`, `grep` or trace an env file. Never ask for a column that can hold a secret (on 19 Dec a job table's command column did). Tokens, login codes and browser address bars are never pasted.
- **Box:** jobs under `ulimit -v 700000`; nothing that reads the database heavily 08:30 to 15:55 IST on trading days; capture-path changes only 16:30 to 07:45 or at weekends; one session per tree; never rooted in `~/meridian-engine`.
- **Commands** are given complete, numbered, with the machine and shell named; box steps start with `whoami; hostname; date`. No placeholder that looks runnable. A "stop if this does not pass" line stands alone before any push. The SQL editor shows only the last statement's result: one statement per run.
- **Figures and dates** are read or computed, never recalled. A check closes only on pasted evidence. Approvals are the operator's own words.
- **Never** name the reference product; never `nginx restart`; never Publish in Lovable.
- Speak simple English to the operator. Lead with the answer. Session close is when the operator says; never suggest ending or pausing.

## 4. Session FIX1: the checking pass

**Goal (one concern):** replace every "not re-checked" and "open" state of the P0 to P2 items with a dated, evidenced state, and propose a fix plan for each. **No fix is applied in FIX1**, with one exception: FX-01 is designed in full, because of its date.

Steps:

1. Open: PK Protocol P5; read `STREAMS.md`, the register, this brief, and `claude/engine_not_behaving_as_built_list_2026-12-18.md`.
2. For each item FX-01 to FX-35: read the code and records first; then list the read-only checks needed, each with the machine, the exact command or statement, and what it would show. Mark any check that touches a reserved index-day and send those to the engine before anything runs.
3. Give the operator the checks in batches by machine. Record each result.
4. For FX-01: the rule (what "closed day" reads from: the shared trading-day gate, `core/trading_calendar_gate.py`, per CLAUDE.md rule 18), where it goes, the test, and the fallback for 25 Dec if it cannot be in force in time.
5. Output, in the lane's folder and in git: register v0.2 with the new states; a fix plan per item (cause, change, test, risk, who applies); a proposed order; anything found that is not on the list.

**Done when:** every P0 to P2 item has a dated state with its evidence or is marked "could not be checked, because"; the engine has accepted the report.

## 5. Records

PK (binding, `claude/MERDIAN_PK_Protocol_v1.md`): lane=fix; PK folder `claude/fix/`; git mirror `meridian-engine:docs/research/fix/` on `main`. Write only in your folder; new files carry the P2.2 header; each record is written to git first; no reference-product name. At close: P4 steps 1 to 7 and the "PK delta" section. Project knowledge is near its limit (about 87 % on 18 Dec): keep records short and few.
