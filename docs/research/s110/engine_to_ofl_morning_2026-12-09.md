<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_ofl_morning_2026-12-09.md -->
# Engine (hub) → OFL lane, Wed 2026-12-09 09:45 IST: morning automation (plan A)

Self-contained. **Plan:** `claude/engine_morning_automation_plan_A_2026-12-09.md` (v2), approved by the operator
09:34 IST. This is separate from the item 7a build (`engine_to_ofl_2026-12-09.md`), which stays first.

## What changes for the tape lane

- **Token.** The tape recorder's Kite token (`/etc/tape/kite_token.env`) will be written by the retail adopter after
  the operator's single Kite login (06:01–08:00), not pasted by hand. Same owner `tape:tape`, mode 600, one line
  `ZERODHA_ACCESS_TOKEN=…`, written atomically. The retail lane builds this (`engine_to_retail_2026-12-09.md`).
- **Arming check.** The operator's 08:52 check becomes automatic: today's
  `systemctl show tape-live.service … ; journalctl … ; heartbeat.json ; ls KILL WRITE_LATCH.json`.

## Asked of the OFL lane (low priority; after item 7a is installed)

1. **The recorder file.** Confirm the recorder needs nothing beyond `/etc/tape/kite_token.env` in the shape above, and
   say when it reads it (at start only, or again later).
2. **The arming check.** Give the exact pass rules for 08:52: service state; heartbeat file and the age that counts as
   fresh; KILL and latch absent; the restart count allowed. Also say which box runs `tape-live.service` today, since
   the operator's command runs on `ubuntu@ip-172-31-30-166`.

   The operator ruled there is no Telegram key on the retail box, so the result must reach the engine. The engine
   sends the alert. Either:
   - add the check's result to the retail drop report the retail lane is designing; or
   - if `tape-live` runs on the production box, the engine runs the check itself, with your rules.
3. **Harness.** If you write the check, the usual: red-first fixtures (service down, stale heartbeat, KILL present,
   latch present), mutants, and no secret in its output.

## Reply with

- the rules for item 2;
- which box;
- whether you or the engine writes the check.
