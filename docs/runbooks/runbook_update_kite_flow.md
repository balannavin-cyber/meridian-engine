# RUNBOOK: Update Kite broker flow

> **SUPERSEDED as the daily routine (2026-12-28).** Since 14 Dec 2026 the operator logs in to Kite once, from 06:15 IST, and the callback on the production box does the rest (Topology §S110.A). MALPHA's push was retired on 28 Dec 2026, so **steps that take the token from MALPHA no longer carry it anywhere.** Kept for its account of the token and of the feed restart. Placing a token by hand is the fallback if the callback fails.

> **Status:** FILLED 2026-04-23 (Session 7) — seeded from AppendixV18H_v2 §7.1, Master V19 §5.1, and Session 7 incident response. **UPDATED 2026-05-14 (S29 firefighting)** — Step 2d added after partial-day outage where correctly-propagated token didn't recover because feeder held stale token in memory.

---

| Field | Value |
|---|---|
| Operation | Refresh Zerodha Kite access_token daily AND propagate it to MERIDIAN AWS so the WebSocket feeder can authenticate |
| Frequency | **Every trading day, closer to 06:00 IST.** Zerodha tokens expire at ~06:00 IST daily; doing this immediately after gives ~3hr buffer before 09:05 IST cron cascade starts. |
| Environment | Two hosts: **MeridianAlpha AWS** (token source, semi-manual browser login) → **MERIDIAN AWS** (token consumer, manual SSH+sed propagation). |
| Prerequisites | (1) Browser-accessible machine for Zerodha login. (2) SSH access to MeridianAlpha AWS (`13.51.242.119`, key at `C:\MeridianAlpha\Security\malpha-key.pem`). (3) SSM access to MERIDIAN AWS (`i-0878c118835386ec2` in `eu-north-1`). (4) `refresh_kite_token.py` on MeridianAlpha + `ws_feed_zerodha.py` on MERIDIAN AWS present. |
| Expected duration | ~5 minutes if everything works. Up to 30 min if something in the propagation chain breaks. |
| Who can do this | Navin only — requires Zerodha account credentials. |
| Last verified | 2026-05-14 (Step 2d added after partial-day outage caused by `.env` edit without consumer process restart — feeder held stale token in memory for 6+ hours despite correct .env). Previous: 2026-04-23 (Session 7, Step 2 skipped). |

---

## When to use this runbook

**Every morning before market open — target 06:00 IST or immediately after Zerodha access_tokens expire.**

Downstream consumers that depend on a fresh token in MERIDIAN AWS `.env`:
- `ws_feed_zerodha.py` (AWS cron `44 3 * * 1-5` = 09:14 IST start) — populates `market_ticks`, blocks breadth cascade if auth fails
- `refresh_equity_intraday_last.py` (AWS cron `35 3 * * 1-5` = 09:05 IST) — uses Kite REST `ohlc()` to populate `equity_intraday_last` for breadth reference prices

**If Step 2 is skipped**, both downstream scripts run with the previous day's token, Kite rejects their auth, and you get a silent breadth cascade failure (exactly what happened 2026-04-22 — Step 2 was forgotten that day).

**If Step 2d is skipped** (added 2026-05-14), `.env` is correct but the long-running `ws_feed_zerodha.py` process holds the prior token in memory until manually killed. Symptom is identical to skipping Step 2 (empty `market_ticks` all day). Diagnostic difference: `kite.profile()` returns AUTH OK but `market_ticks` stays empty.

Skip this runbook only on confirmed market holidays (check `trading_calendar`).

---

## Steps

### Step 1 — Refresh Zerodha token on MeridianAlpha AWS (~06:00 IST)

SSH from Local Windows PowerShell:

```bash
ssh -i "C:\MeridianAlpha\Security\malpha-key.pem" ubuntu@13.51.242.119
cd ~/meridian-alpha && source venv/bin/activate && python core/refresh_kite_token.py
```

What to expect:
- Script prints a Kite login URL
- Open URL in a browser, log into Zerodha
- Browser redirects to `http://127.0.0.1/callback?request_token=XXXXXX&...`
- Copy just the `request_token` value (a 32-char string after `request_token=`)
- Paste it when the script prompts `Paste request_token here:`
- Script exchanges it via `kite.generate_session()` and writes the new `ZERODHA_ACCESS_TOKEN` to `~/meridian-alpha/.env`
- Confirmation: `Token refreshed and saved to .env` + truncated access_token preview

### Step 2 — Propagate the new token to MERIDIAN AWS (~06:05 IST) — **MANUAL, HIGH RISK**

This is the step that silently breaks breadth if skipped. **This is what was forgotten on 2026-04-22.**

**2a. Read the new token from MeridianAlpha** (while still SSH'd from Step 1):

```bash
grep ZERODHA_ACCESS_TOKEN ~/meridian-alpha/.env
```

Copy the full value (everything after `ZERODHA_ACCESS_TOKEN=`). This is the new access_token.

**2b. SSM into MERIDIAN AWS** (new PowerShell window on Local):

```powershell
aws ssm start-session --target i-0878c118835386ec2 --region eu-north-1
```

**2c. Patch `.env` on MERIDIAN AWS:**

```bash
cd /home/ssm-user/meridian-engine
cp .env .env.bak_$(date +%Y-%m-%d)
sed -i 's|^ZERODHA_ACCESS_TOKEN=.*|ZERODHA_ACCESS_TOKEN=NEW_TOKEN_HERE|' .env
grep ZERODHA_ACCESS_TOKEN .env | tail -c 20
```

Replace `NEW_TOKEN_HERE` with the actual token from step 2a. The `grep | tail -c 20` prints the last 20 chars as a visual confirmation sed replaced correctly.

**Watch-out:** if the paste introduces any trailing whitespace or a stray newline, sed will silently create a broken `.env` line. Always run the verification step 3.

### Step 2d — Restart consumer processes (~06:08 IST) — **MANDATORY**

`.env` edits only affect processes that **start after** the change. If `ws_feed_zerodha.py` is already running with the old token loaded in memory (e.g., started at yesterday's 09:14 IST cron and never restarted), it will continue to fail auth in a silent reconnect loop regardless of the new token in `.env`. **This was the failure mode on 2026-05-14 — token was correctly propagated at 06:00 IST but the running feeder held the prior token until manually killed at 18:09 IST. Six hours of breadth cascade plus a separate `market_ticks` Supabase write-timeout cascade triggered downstream.**

Still on MERIDIAN AWS:

```bash
# Kill the feeder if it was running before this Step
pkill -9 -f ws_feed_zerodha.py
sleep 2
pgrep -f ws_feed_zerodha.py   # must return nothing

# Restart with the new token loaded fresh
cd /home/ssm-user/meridian-engine
nohup python3 ws_feed_zerodha.py >> logs/ws_feed.log 2>&1 &
disown
```

Skip this step **only** if `pgrep -f ws_feed_zerodha.py` returned nothing before the kill (no prior instance was running — the regular 09:14 IST cron will then start fresh with the new token).

If `refresh_equity_intraday_last.py` (09:05 IST cron) already fired with the broken token before you completed Step 2c, also run it manually now to refresh the breadth-reference layer immediately rather than waiting for tomorrow's cron:

```bash
cd /home/ssm-user/meridian-engine
python3 refresh_equity_intraday_last.py
```

### Step 3 — Verify authentication works on MERIDIAN AWS (~06:10 IST) — **MANDATORY**

Without this check, you won't know Step 2 succeeded until 09:14 IST when the cron fires and fails silently. Today's 04-22 outage happened because Step 3 was never run.

Still on MERIDIAN AWS:

```bash
cd /home/ssm-user/meridian-engine
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()
from kiteconnect import KiteConnect
kite = KiteConnect(api_key=os.environ['ZERODHA_API_KEY'])
kite.set_access_token(os.environ['ZERODHA_ACCESS_TOKEN'])
try:
    p = kite.profile()
    print('AUTH OK user:', p.get('user_name'))
except Exception as e:
    print('AUTH FAILED:', type(e).__name__, '-', e)
"
```

Expected: `AUTH OK user: Navin Balan`.

If `AUTH FAILED: TokenException - Incorrect api_key or access_token.` the token didn't propagate correctly. Most likely: wrong token pasted in step 2c, or MeridianAlpha's refresh hadn't actually written the new token (re-run step 1). Return to Step 2.

---

## Verification (end-to-end)

After the 09:14 IST cron fires, verify within 5 minutes:

```sql
-- Confirm market_ticks is ingesting today
SELECT 
    COUNT(*) AS today_rows,
    (MAX(ts) AT TIME ZONE 'Asia/Kolkata')::timestamp AS latest_tick_ist
FROM public.market_ticks
WHERE ts >= (CURRENT_DATE AT TIME ZONE 'Asia/Kolkata');
```

Expected: `today_rows` growing rapidly (1000s per minute during active session), `latest_tick_ist` within 60s of current time.

If `today_rows = 0` at 09:20 IST the feeder auth failed silently, check `/home/ssm-user/meridian-engine/logs/ws_feed.log` for `Feed error` loop.

---

## Failure modes

| If you see | It probably means | Do this |
|---|---|---|
| Step 1: `Failed: ...` instead of token refreshed | The request_token was consumed twice or is stale | Re-do browser login, get a fresh request_token, retry Step 1 |
| Step 1: Refresh returns same access_token as yesterday | Kite sometimes returns the same token within a session window - fine if it works | Continue to Step 3 and verify; if `profile()` works, token is valid even if unchanged |
| Step 2c: `sed` silently does nothing, grep shows old token | Token format has a special char that broke sed's replacement pattern | Use `nano .env` directly instead of sed; manually replace the line; save with `Ctrl+O`, `Ctrl+X` |
| Step 3: `AUTH FAILED: TokenException - Incorrect api_key or access_token.` | Token in MERIDIAN AWS `.env` doesn't match what Kite expects | Re-read Step 2a token from MeridianAlpha; re-run Step 2c carefully; retry Step 3 |
| Step 3: `AUTH FAILED: NetworkError` | AWS can't reach Kite API | Check instance networking; check if Kite API is down (rare) |
| 09:20 IST: market_ticks zero rows | Feeder started but can't auth - token propagation failed silently | Check `logs/ws_feed.log` for `Feed error` loop; if present, Kite auth broken - redo Steps 2-3 + restart feeder with `pkill -f ws_feed_zerodha.py && nohup python3 ws_feed_zerodha.py >> logs/ws_feed.log 2>&1 &` |
| 09:20 IST: market_ticks zero rows BUT `kite.profile()` returns AUTH OK | Token in `.env` is good but a stale feeder process is running with the old token loaded in memory (Step 2d was skipped) | Run Step 2d. After `pkill && nohup`, verify `pgrep -f ws_feed_zerodha.py` shows a new PID; tail `logs/ws_feed.log` for `Subscribed. Feed live.` followed by tick activity. |
| 09:20 IST: market_ticks zero rows AND `logs/ws_feed.log` shows `Supabase write error 500: ... statement timeout` | Distinct failure — not token. `market_ticks` table is bloated; INSERT exceeds Supabase statement_timeout (TD-NEW-A, 2026-05-14 incident) | TRUNCATE `public.market_ticks`, verify pg_cron retention job (`prune-market-ticks` jobid 46) is active, then restart feeder. |
| `equity_intraday_last` hasn't updated today by 09:10 IST | The `refresh_equity_intraday_last.py` cron (09:05 IST) failed, likely also due to stale token | Same underlying cause - fix token propagation (Steps 2-3), then manually run `python3 refresh_equity_intraday_last.py` on AWS |

---

## Related

**Related runbooks:**
- `runbook_update_dhan_token.md` - sibling daily token flow (Dhan broker, separate Task Scheduler on Local Windows, different propagation mechanism via `pull_token_from_supabase.py`)

**Related code files:**
- `~/meridian-alpha/core/refresh_kite_token.py` (MeridianAlpha) - Step 1 script
- `/home/ssm-user/meridian-engine/.env` (MERIDIAN AWS) - where token lives
- `/home/ssm-user/meridian-engine/ws_feed_zerodha.py` (MERIDIAN AWS) - primary consumer, 09:14 IST cron
- `/home/ssm-user/meridian-engine/refresh_equity_intraday_last.py` (MERIDIAN AWS) - secondary consumer, 09:05 IST cron

**Related tables:**
- `market_ticks` - populated by `ws_feed_zerodha.py`; if this is empty mid-session, token propagation likely failed
- `equity_intraday_last` - populated by `refresh_equity_intraday_last.py`; if this is stale, token propagation likely failed
- `market_breadth_intraday` - downstream of `equity_intraday_last`; will silently produce wrong breadth if reference is stale

**Relationship to Dhan:**
- Dhan (Local Windows, via TOTP -> Task Scheduler) and Zerodha (MeridianAlpha AWS, via browser login -> manual SSH) are **independent** broker flows
- Dhan serves SENSEX options + all spot capture; Zerodha serves NIFTY options chain + full equity breadth ticks via WebSocket
- Both tokens must be fresh daily. Different mechanisms, different failure modes. Don't conflate.

**Architectural known-gap (Session 7 finding, 2026-04-23):**
- Step 2 (MeridianAlpha -> MERIDIAN AWS sync) is fully manual and silently fragile
- Step 3 verification is not automated - today's 04-22 outage happened because Step 2 was skipped and nothing caught it until signals had been running on stale breadth for hours
- **Proposed improvement (Session 9 candidate):** either (a) automate the SSH+sed via a Local Windows post-hook that fires after `refresh_kite_token.py` completes, or (b) add a pre-flight check on MERIDIAN AWS at 09:10 IST that calls `kite.profile()` and alerts via Telegram on failure

**Additional gap surfaced 2026-05-14 (Session 29 incident):**
- Step 2d (consumer restart after `.env` edit) was not previously documented. Failure mode is operationally indistinguishable from skipped Step 2 — `market_ticks` stays empty all day — but root cause is different and `sed`-ing the token again has no effect. Twice today the operator re-ran the entire Step 2 sequence without realizing the feeder process needed killing.
- **Proposed improvement (TD-NEW-7 + TD-NEW-F):** wrap Steps 2c + 2d in a single SSM Run-Document or shell script so they execute atomically. Long-term, the MALPHA→MERIDIAN AWS sync should be Supabase-mediated (mirroring the Dhan flow), eliminating manual sed entirely.

---

## Change history

| Date | Change | Commit |
|---|---|---|
| 2026-04-22 | Stub created (empty template) | prior session |
| 2026-04-23 | First real fill - after Session 7 live incident recovery. All placeholders replaced with observed mechanics. | (this commit) |
| 2026-05-14 | Added **Step 2d** (consumer process restart) + two new Failure-modes rows + Additional gap. Triggered by partial-day breadth outage where correctly-propagated token didn't help because feeder held stale token. Filed as TD-NEW-F. | (S29 close commit) |
