<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_kite_cutover_checklist_2026-12-11.md -->
# Kite one-login flow (plan A): install record and cutover checklist

**Written** Fri 2026-12-11 about 20:20 IST by the engine lane (hub), after the operator's test page showed green at
20:18 IST. Plan: `claude/engine_morning_automation_plan_A_2026-12-09.md`. Tag: operations increment (increment 1).

## 1. What is installed (production box `ssm-user@ip-172-31-35-90`, operator-run, 11 Dec 20:04 to 20:18 IST)

| Part | State | Evidence |
|---|---|---|
| Code | `main` at `a7dd3be` (PR #38) | `KITE CALLBACK PASS (13/13 cells; mutants caught 12/12)`; `KITE ROUTE INSTALL PASS (5/5 cells; mutants caught 4/4)`, both on the box |
| Three settings in the engine `.env` | Written at hidden prompts: API secret (32 characters), expected Kite user id (6), operator email (20, after one correction) | The tool's own lines; no value shown |
| `kite-callback.service` | Enabled, active, listening on 127.0.0.1:8765 only | `systemctl is-active`; `ss -ltn` |
| nginx route `location = /kite/callback` | Inserted after the `$email` line of the Board's 443 server block; `nginx -t` ok; reloaded (not restarted) | Installer output; backup `marketview.PRE_S110_KITECB_20261211_1439` |
| Sign-in cover | An unsigned request gets the sign-in page (0 mentions of the test page) | Operator's read, 20:13 IST |
| Operator-only check | A wrong address gets 403; the operator's signed-in browser gets "Test page: nothing was changed" | 20:09 and 20:18 IST |
| Engine checks of the retail side | `retail_adopt` 08:32 and `retail_verify` 08:43, installed and switched off (PR #37) | Dry run `SKIP`; live call answered `rc 2, reason missing` |
| Retail side | Installed by the retail lane 11 Dec 16:27 IST | `claude/retail/retail_to_engine_ked_install_2026-12-11.md` |

**One correction made during the install:** the operator email was first typed as a different address from the
Google account the Board signs in with. The service refused it (`email_not_allowed`), as designed. The address the
sign-in holds was read at `/oauth2/userinfo`, and the setting was retyped.

**Still dormant.** The Kite developer console still redirects logins to the old address, so no login reaches the
callback, and nothing about token flow has changed.

**Not yet proven by any run:** the exchange of a real login code (it needs the API secret to be right), the user-id
check against a real profile, the `.env` write on the box, and the `kite` drop being adopted on the retail box.

## 2. Cutover: three switches, all the operator's

| # | Switch | Where | Undo |
|---|---|---|---|
| 1 | Redirect URL becomes `https://marketview.meridianalpha.in/kite/callback` | Kite developer console, the app's settings | Put the old value back (plan A records it as `http://127.0.0.1/callback`; **read and note the current value before changing it**) |
| 2 | Flag file: `touch ~/meridian-engine/runtime/morning_readiness/kite_callback.live` | Production box | `rm` the same file |
| 3 | Log in through the Kite login link in a browser already signed in to the Board | Phone or laptop | — |

Switch 2 turns on the two retail checks and changes the 08:00 reminder's wording to "log in".

## 3. The first morning

1. **Log in between 06:20 and 08:00 IST.** Not before 06:20 on the first mornings: MALPHA's old 06:15 push into the
   engine `.env` has not been retired, and whether it still writes is not verified. A login after it cannot be
   overwritten by it.
2. **The result page** shows a tick or a cross per step: login code, profile and user id, engine `.env`, retail drop.
   It never shows the token. One Telegram message says the same.
3. **Automatic after that:** retail adoption from 06:15; the tape token file; 08:25 Dhan; 08:32 retail adopted;
   08:40 retail verify; 08:43 engine reads it; 08:50 recorder and tape runner; 08:52 tape check; 09:25 first cycle;
   09:30 summary.
4. **A login between 08:45 and 16:00 on a trading day** shows a confirm page first, because a new Kite login ends the
   session the recorder holds.

## 4. Fallback, on any cross or alert before 08:30

1. Put the redirect URL back to its old value.
2. Remove the flag file.
3. Do the manual token steps on both boxes, as on 11 Dec. The retail box accepts a token until 08:45; the recorder
   reads its file at 08:50.

Manual placement stays the fallback until one clean morning. After five clean mornings the manual steps, MALPHA's
06:15 push and its sender line on the retail box are retired (plan A, section 4).

## 5. Proposed: a rehearsal on a non-trading morning before Monday

A real login on Sunday 13 Dec, between 06:20 and 08:00, with switch 1 made first, would prove the four unproven
parts of section 1 with nothing at stake: no engine cycle, no recorder and no tape runner is running. It needs two
answers first:
- **Retail lane:** does the adopter take a `kite` drop on a Sunday, and is a token written to `/etc/tape` then
  harmless?
- **OFL lane:** does a token write on Sunday morning disturb the recorder install or its rehearsal?

If either says no, the rehearsal covers the engine side only (login code, profile, `.env`, the put itself), which is
still most of the risk. Without any rehearsal, Monday is the first real run, with the manual fallback ready.
