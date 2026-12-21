<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum101.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 101 (Mon 21 Dec 2026, 14:24 IST, read from the clock)

**OPEN-1G: the operator's freeze is on record, and the run of 11:08 is confirmed against the hashes recorded before it. The MIXED result of addendum 97 stands as the result of a frozen test.**

## 1. The word

Operator, 13:59 IST, in answer to the engine's question about OPEN-1G: "freeze". He added that he was not sure his merge and run had stood, and asked the engine to check. The word came after the run (11:08), not before it; that order is recorded and not hidden.

## 2. The check (Local, PowerShell, pasted 14:22 to 14:24 IST)

| Check | Result |
|---|---|
| Local on `main` at `5110a57` (PR #103), same as `origin/main` | Yes |
| The OPEN-1G merge `51e06af` is an ancestor of `main` | Yes (`git merge-base --is-ancestor`, exit 0) |
| Any commit after `51e06af` touching the text, `run_open1g.py` or `tests/test_open1g.py` | None |
| sha256 of the committed text at `51e06af` | `f8a56dad51a5dedfb5f4a015a25cda54af5338f8289a575a7a6b39882b2a8c75`: matches the text as written at 10:47 (addenda 95, 96) |
| sha256 of the committed `run_open1g.py` | `ee85ca3b74e133f377d7b4910071e61ea1277fd351c5ff623104a03b7577d754`: matches addendum 96 |
| sha256 of the committed `tests/test_open1g.py` | `e7597284dca60d5e1b2d563b71aac5f4f732cfd93f930640f43e8c1cec93f874`: matches addendum 96 |

The same three files hashed from the Windows working tree gave three different values. Local has `core.autocrlf` set to `true`, so Windows rewrites line endings on checkout. The box (Linux) ran the committed bytes, which are the ones checked above. The script also refuses to start unless the text's hash matches, and the 11:08 run ended with exit 0 and all 14 checks YES (addendum 97).

## 3. Standing

OPEN-1G is a frozen test with verdict **MIXED** (addendum 97). The line is closed as a separate line; gamma returns only as one family of a read on new data. No gamma strength, regime label or flip-distance variant is to be tried on these periods under this text.

## 4. For the close

- Assumption Register candidate: a hash check made on Windows hashes the committed object (`git show <sha>:<path>`), not the working-tree file, because `core.autocrlf=true` rewrites line endings.
- Close-inputs clean-up item: Local holds about 40 untracked items (old S110 patch files including two copies of T22b, `stage*` scripts and output folders, `probe_schema.py`, `scripts/fetch_india_vix_dhan.py`, the last possibly tied to the India VIX writer item).
