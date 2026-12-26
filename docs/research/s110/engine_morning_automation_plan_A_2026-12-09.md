<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_morning_automation_plan_A_2026-12-09.md -->
# Morning routine automation, plan A: one Kite login by hand, everything else automatic (v2, APPROVED)

**Written** Wed 2026-12-09 09:32 IST, engine S110 (hub); v2 09:40 IST.

**Decision trail:**
- **Asked by** the operator 09:12 IST ("a lot to remember").
- **Option A chosen** 09:30 IST ("Proceed with planning A").
- **APPROVED** 09:34 IST ("yes to all": D1–D4 as recommended), with one change by the operator: **everything after the
  login runs on the login itself, and no reminder fires before 08:00** (D5). He may log in at any time from 06:01 to
  08:00.

## 0. Why A, and the facts it rests on

- **SEBI's retail algo framework** (in force 1 Apr 2026) requires OAuth, 2FA and a fresh API session each trading day.
- **Dhan** provides an official TOTP endpoint for minting tokens, so our 08:20 Dhan mint is sanctioned automation.
- **Zerodha** offers only its browser login and recommends against automating it. Doing so would put the Kite password,
  PIN and TOTP secret on a server.
- **The operator's choice (A):** keep the Kite login by hand; automate every step after it.

**Already in place, and reused:**
- **Engine → retail drop:** `dhan_drop.py` sends over ssh as `retaildrop@16.4.29.153`, host key pinned, content on
  stdin. On the retail box an inbox and adopter take it in (`broker-feed-adopt.service`). The adopter already knows a
  drop named `kite`, accepted 06:15–08:45 IST.
- **The re-homing step is already written down.** The retail Kite release checklist (21 Nov) has, under "Later
  (engine lane)": re-home the Kite refresh onto the engine box and retire MALPHA, which needs `engine` allowed to
  write `kite`. This plan is that step.
- **Telegram:** `telegram_utils.send_alert` on the engine box.

**Replaced:**
- MALPHA's 06:15 IST cron push into the engine `.env` (the four weaknesses of TD-S106-NEW-3);
- the operator's hand copies to the engine and retail boxes.

## 1. What the operator's morning becomes

| Today (by hand) | After plan A |
|---|---|
| 1. Log in to Kite, copy `request_token`, paste it into the MALPHA script | **Any time 06:01–08:00: tap a bookmark, log in to Kite (password and TOTP). The page shows green or red.** |
| 1b/2. Copy the token and `sed` it into the engine `.env` | automatic, on the login |
| 3. Verify the engine with `profile()` | automatic, on the login |
| 4. Paste into the retail box `/etc/tape/kite_token.env` | automatic, on the login (retail adopter) |
| 5. Verify the retail box with `profile()` as `tape` | automatic, on the login |
| 6. 08:52 tape arming check | automatic, Telegram only on failure |
| 7. 08:25 FOI Dhan check | automatic, Telegram only on failure |
| — | new: if no Kite login by 08:00, a reminder at 08:00, 08:15 and 08:30 (the retail adopter window closes 08:45) |
| — | new: a 09:25 first-cycle check and a 09:30 summary |

## 2. Components and owners

**B1. Engine: Kite callback (`services/kite_callback/`).** The engine builds it.
- **Process:** standard library plus `kiteconnect` (already on the box), listening on 127.0.0.1:8765. Systemd unit
  `kite-callback.service`, run as `ssm-user` because it must update `~/meridian-engine/.env`.
- **Route:** nginx `location = /kite/callback` inside the existing `marketview.meridianalpha.in` server block, so the
  existing Google sign-in (`auth_request`) covers it. A second check refuses any `$email` other than the operator's
  (rule 26 pattern).
- **Flow, in order, on the login itself (D5), with nothing written until step 4:**
  1. Check `status=success` and a well-formed `request_token`. Take a single-flight lock.
  2. Run `generate_session(request_token, api_secret)` in memory.
  3. Call `profile()` with the new token. Its `user_id` must equal the expected one.
  4. Write the engine `.env` atomically:
     - replace the `ZERODHA_ACCESS_TOKEN` line, plus the alias if present;
     - write a temp file in the same folder, fsync, then rename;
     - mode 600 kept, every other line byte-identical;
     - stamp `~/meridian-engine/runtime/kite_minted_at` (time only).
  5. Send a `kite` drop to the retail box (B3). Content: `broker=kite`, `api_key`, `access_token`, `user_id`,
     `expires` (next 06:00 IST), `minted_at`. Never the API secret. Same refusals as `dhan_drop.py`.
  6. MALPHA: not sent (D3).
  7. Telegram: one message, green or naming the failed step.
  8. Result page: a tick or cross per step, plus what to do on a cross. **Never the token.**
- **Retail adoption:** the result is reported by the retail box through the drop channel and folded into the 08:52
  check (D2). For a login before 06:15, the adopter takes the drop when its window opens at 06:15; the retail lane
  confirms this.
- **Guards:**
  - **Market-hours guard (D1):** a login between 08:45 and 15:45 IST shows a confirm page first. A new Kite login ends
    the session the recorder and the feed hold.
  - **Secret hygiene:** no token, secret or `request_token` in any log, page or Telegram text.
- **New secret on the engine box (D4):** `ZERODHA_API_SECRET` in `.env`, typed at a hidden prompt by the operator.
- **One-time console change:** in the Kite developer console the redirect URL becomes
  `https://marketview.meridianalpha.in/kite/callback`. **This is the cutover switch.** Changing it back to
  `http://127.0.0.1/callback` is the rollback.

**B2. Engine: Kite drop helper.**
- Generalise `dhan_drop._ssh_put` into a shared sender.
- Add `send_kite_drop(...)` with the same refusal rules and tests. The Dhan path must stay byte-identical in
  behaviour.

**B3. Retail box: the retail lane, with the OFL lane checking.**
1. Allow sender `engine` to write `kite`. The `malpha` sender line stays until cutover plus 5 mornings, then is removed
   with its security-group rule.
2. The Kite adopter also writes `/etc/tape/kite_token.env` (`tape:tape`, 600, exactly one line) and checks `profile()`
   as user `tape`. The OFL lane confirms the recorder reads that file unchanged.
3. The adopter's result goes back to the engine through the drop channel (D2). The retail lane proposes the
   mechanism; no Telegram key goes on the retail box.

**A1. Engine: morning readiness checks (`morning_readiness.py`).** The engine builds them.

| When (IST) | Check | Telegram |
|---|---|---|
| **On the login (event)** | Run by the callback: engine `profile()`, `.env` written, `kite` drop sent | One message: green, or the failed step |
| 08:00, 08:15, 08:30 | Only if no successful mint is stamped today: "log in to Kite now" | Reminder. Nothing before 08:00 |
| 08:25 | Dhan token: profile HTTP 200 (the FOI lane's check, moved here) | Failure only |
| 08:52 | Tape armed: service active, heartbeat fresh, no KILL or latch. Also retail Kite adoption reported | Failure only |
| 09:25 | First cycle: every 09:15 job in `script_execution_log` ended cleanly; chain spot source not a fallback | Failure only |
| 09:30 | Morning summary: one line per check | Always: one green message, or the list of red items |

**Silence is failure.** Each scheduled run stamps a file and checks the previous one's stamp, so a run that never
started is reported by the next one (08:00 → 08:25 → 08:52 → 09:25 → 09:30).

## 3. Harness (every component; gates before any install)

| Component | Tests (red first) | Mutants (each caught by a named test) |
|---|---|---|
| B1 callback | success path; Kite exchange error (nothing written, page red); wrong `user_id` (nothing written); missing or garbage `request_token` (400); `status` not success; two requests at once (one runs); market-hours confirm; `.env` other lines byte-identical and mode 600; a drop failure leaves the engine updated and the page amber; the token never appears in logs, the page or Telegram text (search over captured output) | write before verify; skip `profile()`; non-atomic write; token in a log line; API secret in the drop; no market-hours guard |
| B2 drop | the `dhan_drop` cell set applied to `kite`, plus "Dhan unchanged" | secret key allowed; empty token sent; Dhan field changed |
| A1 checks | per check: a pass fixture, a fail fixture for each reason, a stale-stamp fixture, Telegram down; **no reminder before 08:00 and none once minted** | inverted condition; stale stamp ignored; Telegram failure swallowed; reminder sent before 08:00 |

- **Dry-run mode:** `--dry-run` on every piece. The callback has a test mode with a fake Kite client and a temp
  `.env`.
- **Box install:** 16:30–07:45 IST only. Run the test suite on the box. A dry run through nginx: open
  `/kite/callback?status=test` and get the test-mode page.

## 4. Order

1. **A1 (checks):** engine build, then install after 16:30. Read-only, low risk.
2. **B2 and B1:** engine build, gates, box install, with the console not yet changed (so dormant).
3. **B3:** retail lane build and install; OFL lane confirms the recorder side.
4. **Cutover morning:**
   - the operator changes the console redirect URL the evening before;
   - logs in via the bookmark between 06:01 and 08:00;
   - acceptance: page all green, Telegram summary, retail `feed_adopted` for `kite`, the tape file updated, recorder
     starts 08:50 as usual.
   - **Fallback on any red:** change the redirect URL back and run the old steps.
5. **After 5 clean mornings:** retire the MALPHA 06:15 push and the MALPHA sender line (closes TD-S106-NEW-3), and the
   hand steps.

## 5. Decisions (all RULED 2026-12-09 09:34 IST, "yes to all")

- **D1. Market-hours guard on the callback** (08:45–15:45, confirm page first): **yes**.
- **D2. Retail-side alerting:** the retail box reports through the drop channel and the engine sends every Telegram
  message; **no bot token on the retail box**.
- **D3. MALPHA:** left out of the new flow until its lane builds a receiver (its daily run is down, its G-24). After
  cutover MALPHA gets no Kite token.
- **D4. Engine box holds `ZERODHA_API_SECRET`:** **yes**.
- **D5 (operator, 09:34). Event first, clock second.** The steps that follow a Kite login run on the login. Fixed-time
  jobs are only for things the login does not cause (Dhan 08:25, tape 08:52, first cycle 09:25, summary 09:30) and for
  the reminder, which starts at 08:00.

## 6. Not in this plan

- Plan B (an automatic Kite login).
- Plan C (moving the data feeds from Kite to Dhan). Recorded as a later option.
- Any change to the 08:20 Dhan mint.
