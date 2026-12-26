<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum118.md -->

# MERIDIAN TRADE experiment register, addendum 118 (Thu 24 Dec 2026, 11:29 IST)

**MP-1P and MP-1PM are frozen. The operator has allowed both to run in market hours, with safeguards. Written before either run.**

Operator, 11:28 IST, in reply to the engine's "Write 'freeze' for one or both. If you also want them run now, in market hours, say so": "freeze. Run within market hours with safeguards". He named neither test alone, so the engine reads the word as covering both, and says so to him with the commands.

| Test | Definition (sha256) | Code on `main` `6f3a415` |
|---|---|---|
| MP-1P | `meridian_trade_MP1P_pullback_v0.1_FOR_FREEZE_2026-12-24.md` (`36d80708924d95142b9d01ca03eacb4634942863f155db9bed5c32fa326ddfa8`) | `run_mp1p.py`, PR #114 |
| MP-1PM | `meridian_trade_MP1PM_pullback_at_the_moment_v0.1_FOR_FREEZE_2026-12-24.md` (`802763ab402db4702c377a9834edfa006dafe422e925eaea37465fed0029986d`) | `run_mp1pm.py`, PR #115 |

Nothing in either text, its expectations or its code changes from here. Each script refuses to run on any other text.

**Before the freeze.** The chain store was completed and verified (access addendum 33). No figure of either test had been produced on real data: both were tested on synthetic weeks only.

**The market-hours exception, and its safeguards.** Both runs read files only: no database, no capture path. Each is run under `ulimit -v 700000`, at `nice -n 19` and idle disk priority, with a time limit, one at a time, after a reading of the box (at least 1,000 MB available, load under 1.5). MP-1PM runs in the background with a log, so it can be watched and stopped. The box rule otherwise stands.

Results are to be recorded against each text's expectations in the next addendum.
