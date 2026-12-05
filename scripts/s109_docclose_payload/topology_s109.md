
## §S109 — Session 109 (2026-11-30 → 12-05): the crontab for the market's new timings; where the runner logs; two outages and what they cost; the box tree

Additive. Nothing above is edited.

**Deploy tree.** `/home/ssm-user/meridian-engine` is at **`c5ec3c7`** (PR #17), pulled Sat 5 Dec about 10:12 IST.
Pulls in the session: `0d6b64b` and `3722841` (4 Dec 07:21 IST), `30b6b71`, `6e6d266`, `f32463b` (4 Dec, 09:02 to
09:48 IST), `a5ad99d` (4 Dec evening), `c5ec3c7`. Board tree `~/meridian-connect` at `8062101`.

**Crontab (72 lines from Fri 4 Dec 17:11 IST; rollback `~/crontab_backup_20261204T013932Z.txt`, 70 lines).**

| Line | Was | Is | Why |
|---|---|---|---|
| 35 | `50 10 * * 1-5 … capture_cas_close.py` | the same line behind `# S109 HOLD from 2026-12-07 (auction moved to 15:30-15:40): ` | the 15:29 bar is an ordinary trading bar from 7 Dec; the writer would store it as the settled close |
| 37 | `20 03 * * 1-5 … backfill_cas_close_from_daily.py … --auto-correct` | the same without `--auto-correct` | it would overwrite a real trading bar; it now reports only |
| 71–72 | — | a comment and `0 10 * * 1-5 … capture_spot_1m_v2.py >> cron.log` | a run at 15:30 IST to request the 15:29 bar |

`docs/registers/aws_crontab.txt` is **not** updated by this close (the file on the box is the record until the next
transcription; the three changes above are exact).

**The market's timings from Mon 2026-12-07** (as the expiry lane read the exchange's notice for NSE; BSE taken as the
same by ruling): cash and index trade to 15:30; closing auction 15:30–15:40; index derivatives to 15:45; a contract
on its expiry day stops at 15:30. The runner's last cycle is still 15:40 IST (crontab line 69). Friday 4 Dec was the
last day of the old regime; its settled close was captured before the hold went in (NIFTY 25,698.90, SENSEX
83,796.94).

**Where the runner logs** (read 30 Nov; AR §D.64.1). Cron lines 13 and 69 run `run_merdian_shadow_runner_aws.py`
(every 5 minutes 08:30–15:25 IST, then 15:30, 15:35, 15:40: 87 cycles). Its output goes to `logs/orchestrator.log`,
rotated at 00:00 UTC; `log_message` also appends each line to the repo-root `shadow_runner.log`. A step's stdout is
logged; its stderr only when the step fails. The gamma script's `gamma_v2_status=` line is on stdout.

**Outages.**

| When (IST) | What | Cost | Record |
|---|---|---|---|
| Thu 3 Dec 08:20–08:42 | The scheduled Dhan mint failed (`Invalid TOTP` twice); hand mint at about 08:42 | three pre-open chain cycles | TD-S109-NEW-1 |
| Fri 4 Dec 08:30–about 09:05 | The volatility step timed out for both symbols on every cycle (the VIX website refused; the fallback read was broken) | ATM IV and what reads `volatility_snapshots` stale until the hotfix; gamma and the chain unaffected | TD-S109-NEW-4, AR §D.64.2 |
| Fri 4 Dec 09:25 | Two HTTP 429 from Dhan when a hand run met the cycle | one cycle's VIX on the fallback | TD-S109-NEW-5 |

**Still owed:** the box measurement in a live session (`free -m; uptime; ps … --sort=-rss | head -8`), Mon 7 Dec,
10:00–15:00 IST, for the second ruling under S108-J.
