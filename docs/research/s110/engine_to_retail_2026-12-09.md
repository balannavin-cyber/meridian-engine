<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_retail_2026-12-09.md -->
# Engine (hub) → retail lane, Wed 2026-12-09 09:45 IST: Kite token re-homed to the engine (plan A, part B3)

Self-contained. **Plan:** `claude/engine_morning_automation_plan_A_2026-12-09.md` (v2), approved by the operator
09:34 IST. This is the "Later (engine lane)" step in your `kite_release_checklist_2026-11-21.md`. Report back to the
engine through the operator. **Updated 10:05 IST with the OFL lane's recorder rules** (section "Recorder report").

## What changes

The operator will log in to Kite once each trading morning, at any time from 06:01 to 08:00, through a callback page on
the engine box. The engine then:
1. mints the token;
2. checks it;
3. sends a `kite` drop to `retaildrop@16.4.29.153`, the same channel and shape as the engine's `dhan` drop.

Content, one `key=value` per line: `broker=kite`, `api_key`, `access_token`, `user_id`, `expires` (next 06:00 IST),
`minted_at` (+05:30). Never the API secret. Sender: `engine`. MALPHA stops sending once 5 clean mornings have passed.

## Asked of the retail lane

1. **Accept `kite` from sender `engine`.** Keep `malpha` until the engine says "retire" (cutover plus 5 mornings),
   then remove its sender line and the security-group rule for `16.192.223.197/32`.
2. **Write the tape recorder's token too.** On adopting a `kite` drop, the adopter also writes
   `/etc/tape/kite_token.env`:
   - owner `tape:tape`, mode 600, exactly one line `ZERODHA_ACCESS_TOKEN=<32 chars>`;
   - written atomically: a temp file in the same folder with the final owner and mode, then rename;
   - refuse anything that isn't 32 characters.

   Then check `profile()` as user `tape`, with the unit's own venv and `/etc/tape/kite_api.env` plus the new file,
   printing only `PROFILE OK`.
   - **Repeat the same check at about 08:45.** The OFL lane reports an early token has sometimes been dead by 09:00.
   - **The recorder reads this file once, at its 08:50 start, and a bad token there costs the recording day.**
3. **Report the result to the engine.** The operator ruled there is no Telegram key on the retail box (D2). The engine
   must learn "adopted + profile OK" (and the 08:45 re-check), or the failure reason, by about 08:47. Propose the
   mechanism; for example, a read-only `get kite_status` on the restricted account. No secret: status, time and reason
   code only.
4. **Window.** Confirm what happens to a drop that arrives before the adopter window opens at 06:15 (the operator may
   log in from 06:01): is it taken at 06:15?
5. **Harness:**
   - red-first tests for the tape-file write (owner, mode, one line, atomic, length refusal);
   - mutants;
   - your usual gates;
   - install 16:30–07:45 IST, outside the recorder window.

## Recorder report (from the OFL lane, `claude/ofl/ofl_to_engine_morning_2026-12-09.md` §2b)

Add these lines to the same report, so the engine can alert on them:

| When (IST) | Rule | PASS |
|---|---|---|
| 08:52 | `systemctl show tape-runner.service -p ActiveState -p SubState -p ExecMainStatus` | `active`, `running`, `0` |
| 08:52 | today's journal | no `TOKEN_FAIL` line |
| 08:52 | newest `TAPE HB` journal line | at most 90 s old |
| 08:52 | heartbeat `state` | `WAITING` |
| 09:02 | heartbeat | `connected` true and `n_subscribed` above 0 |
| 09:16 | heartbeat | `packets_last_min` above 0 for NIFTY and SENSEX |
| any | `/etc/tape/kite_token.env` | owner `tape`, mode 600, 54 bytes |

## Not asked

No change to the Dhan path, the gateways or the recorder itself.

## Reply with

- the commit or PR;
- the gate results;
- the answer to item 4;
- the reporting mechanism for item 3.
