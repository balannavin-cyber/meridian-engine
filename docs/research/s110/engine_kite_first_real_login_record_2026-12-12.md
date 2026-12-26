<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_kite_first_real_login_record_2026-12-12.md -->
# Kite one-login flow (plan A): first real login through the callback

Written Sat 2026-12-12 10:46 IST (read from the clock) by the engine lane. Tag: operations increment (increment 1). Follows `claude/engine_kite_cutover_checklist_2026-12-11.md`.

## What was done (operator, Sat 12 Dec, a non-trading day)

1. Redirect URL in the Kite developer console set to `https://marketview.meridianalpha.in/kite/callback` (the old value noted by the operator first). The flag file `runtime/morning_readiness/kite_callback.live` was already in place from 11 Dec 20:22 IST.
2. One Kite login through the usual link, in the browser signed in to the Board.

## Evidence

**Result page, pasted 10:43 IST:** "Kite token refreshed"; exchange ✓; profile ✓; engine .env: 1 line(s) ✓; retail drop ✓; telegram ✓.

**Journal of `kite-callback.service` on the production box (`ssm-user@ip-172-31-35-90`), pasted 10:46 IST, box clock 05:16:05 UTC:**
- 05:13:07 UTC `KITE CALLBACK step=write_env ok reason=lines=1`
- 05:13:10 UTC `DHAN DROP name=kite bytes=132 ok reason=sent`
- 05:13:10 UTC `KITE CALLBACK step=retail_drop ok`
- 05:13:11 UTC `KITE CALLBACK step=telegram ok`

No token, secret or login code appears in the page text or the journal lines.

## What this proves, and what it does not

| Part (checklist section 1, "not yet proven") | Now |
|---|---|
| Exchange of a real login code (API secret right) | Shown on the result page. **No journal line for this step was in the paste** (four lines today); whether the service logs it is not read |
| User-id check against a real profile | Shown on the result page; same note |
| `.env` write on the box | Page and journal agree (1 line) |
| The `kite` drop put to the retail box | Page and journal agree (132 bytes sent) |
| Telegram | Journal `ok`. **The operator has not yet said the message arrived** |
| **Adoption of the drop on the retail box** | **Not shown.** "Sent" is delivery, not adoption. The retail lane's adopter behaviour on a non-trading day is not known to the engine |
| The trading-morning chain (08:32 `retail_adopt`, 08:43 `retail_verify`, 08:50 recorder and tape runner, 08:52 tape check, 09:25 first cycle) | **Not run.** First run Mon 14 Dec |
| Whether a confirm page appears between 08:45 and 16:00 on a non-trading day | Not reported by the operator |

## State after it

- The redirect URL stays on the callback. Monday 14 Dec is the first real morning: login between 06:20 and 08:00 IST (not before 06:20 while MALPHA's 06:15 push is unretired).
- Manual token placement stays the fallback until one clean morning; the manual steps, MALPHA's push and its sender line are retired after five clean mornings (K9).
- Undo: old redirect URL back in the console; `rm` the flag file.

## Asked of the retail lane

Did the adopter take the `kite` drop of 12 Dec 05:13 UTC, and what did it write? A one-line answer in its next note. If the adopter does not run on a non-trading day, say so; then Monday is the first adoption.
