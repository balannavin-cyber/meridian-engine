# Muhurat Sun 2026-11-08 — recorder checklist (T0.1 installed `0b29f9e7d14c`; written MR-OFL2, Tue 2026-11-03 22:20 IST)

Session per NSE/FAOP/76940 (confirmed in the PDF, 2026-11-03): pre-open 14:05–14:20, **normal market 14:20–15:40**, trade modification to 15:50. Recorder calendar entry: open 14:20, close 15:40 → start 13:55, closed-check 14:25, stop 15:50; watchdog armed 14:20–15:40; install guard refuses 13:20–16:10 that day. Timer `tape-runner-special-2026-11-08.timer`: `OnCalendar=2026-11-08 13:55:00 Asia/Kolkata`, `Persistent=false` (verified installed Tue 21:40 IST). Boxes: retail `ubuntu@ip-172-31-30-166` (bash, clock UTC: 13:55 IST = 08:25 UTC); Local `PS C:\GammaEnginePython>`.

**The one way this session is lost:** a token that is not valid on Sunday. T0.1 does not refresh tokens; a stale token exits 78 with no restart. Everything below 13:55 exists to prevent that.

| IST | Where | Do | PASS |
|---|---|---|---|
| by 13:00 | Local / MALPHA | Kite login and token refresh the same way as on weekdays (MALPHA → engine). Kite tokens expire daily, so Saturday's token is dead. | New token obtained |
| by 13:30 | retail box | Write the token to `/etc/tape/kite_token.env` exactly as you did on Mon 2 Nov and Tue 3 Nov (owner `tape`, mode 600). Then the name-only check: `sudo sed -n 's/=.*//p' /etc/tape/kite_token.env` | prints `ZERODHA_ACCESS_TOKEN` and nothing else |
| by 13:40 | retail box | The profile check you ran at 06:41 on Tue (the one that printed `PROFILE OK`) | `PROFILE OK` |
| 13:45 | retail box | `systemctl list-timers 'tape-runner*' --no-pager` | the special timer shows `NEXT Sun 2026-11-08 08:25:00 UTC` |
| 13:57 | retail box | `systemctl is-active tape-runner.service; journalctl -u tape-runner --since "2026-11-08 08:20" --no-pager \| grep -E 'TAPE (START\|SESSION\|TOKEN_FAIL\|FATAL)'` | `active`; one `TAPE START … day=2026-11-08`; one `TAPE SESSION kind=special label=Muhurat … open=14:20 close=15:40 start=13:55 closed_check=14:25 stop=15:50`; no `TOKEN_FAIL`/`FATAL` |
| 14:00 | retail box | `sudo -u tape cat /var/lib/tape/heartbeat.json` | `state` is `WAITING`/`RECORDING` (not `TOKEN_FAIL`), `connected: true`, `n_subscribed` 4 (indexes + futures) |
| 14:30 | retail box | heartbeat again; `journalctl … \| grep -E 'TAPE (RESOLVED\|CLOSED_CHECK\|SUBSCRIBE)' \| tail -5` | `n_subscribed` ≈ 148 and `packets_last_min` > 0 for both symbols; `CLOSED_CHECK verdict=OPEN` at 14:25 (or `special_open_forced` if no witness — both are PASS) |
| 15:00 | retail box | heartbeat | `watchdog_trips` present (0 is fine; a trip is logged, not a fail), `frame_errors` 0, `upload_queue` ≤ 2 |
| after 15:52 | retail box | `systemctl is-active tape-runner.service; journalctl … \| grep -E 'TAPE (STOP\|FATAL)'` | `inactive`; `TAPE STOP state=DONE`; no `FATAL` |
| after 15:55 | Local | `aws s3 ls s3://meridian-tape-raw/session/2026-11-08/` and the two symbol prefixes | `daily_report_2026-11-08.json`, `MANIFEST.sha256`, subscriptions files; ~17 segments per symbol (13:55–15:50 at 5 min) |
| then | Local | `aws s3 sync` the three prefixes to `C:\tape_data\2026-11-08\{NIFTY,SENSEX,session}\2026-11-08\`; `python services\tape_offline\process_day.py C:\tape_data\2026-11-08 --day 2026-11-08 --out C:\tape_data\out_2026-11-08 --verify-manifest` (engine `main` ≥ `0b29f9e`) | verdict `NOT EVALUATED (special session)` for both symbols, exit 0, manifest verified, invariants OK |
| then | Local | the daily report fields: `reconnects`, `disconnects`, `close_at_stop`, `watchdog_trips`, `frame_errors`, uploads, skew | paste to the next tape session; day counts toward nothing in the pre-registration (special session) but is recorded |

**If the token was written after 13:55** (process already started with the old one): `sudo systemctl restart tape-runner.service` — the unit re-reads `kite_token.env` on start; then redo the 13:57 and 14:00 checks. A `TOKEN_FAIL` at 13:57 means the same thing: fix the token, restart the service.

**If anything else is wrong before 14:20:** the fix is the token or nothing. Do not run `install.sh` (guard refuses 13:20–16:10), do not run the smoke (it opens a third websocket on the token), do not touch `/var/lib/tape/app/current`.

**Not covered by any rehearsal (first live measurement on Sunday):** whether Kite sends packets dated 2026-11-08 before 14:05; heartbeat cadence in the pre-open; the real backoff sequence if the watchdog trips.
