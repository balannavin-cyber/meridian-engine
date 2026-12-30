#!/usr/bin/env python3
"""TD-S110-NEW-10 part 2 (fix lane, FIX1; engine GO 30 Dec 2026): the alerts name a Dhan refusal.

Measured 28 Dec 2026 (job-log read, access record): every chain ingest 08:30:04 to 09:10:05 IST ended
SUBSCRIPTION_LAPSED, exit 1, HTTP 401 on /v2/optionchain/expirylist (18 rows); the runner ended SKIPPED_NO_INPUT
exit 1 nine times with "S##_CYCLE_WAIT no chain run ..." and never named Dhan; the CAS-close job met the same
refusal and recorded only DATA_ERROR. The ledger had the cause from the first cycle; no alert read it.

Offline: no database, no network, no Telegram (credentials blanked before import; every send is a stub).

What each cell would catch (CLAUDE.md rule 0):
  A1 the shared classifier: 401 with DH-902 / 806 / "not subscribed" -> SUBSCRIPTION_LAPSED; other 401 ->
     TOKEN_EXPIRED; 500 -> DATA_ERROR; and it agrees with ingest_option_chain_local's own is_dhan_subscription_error
     on every sample (a parity claim asserted by a test, rule 0)                                    -- red on main
  A2 refusal_cause() on 28 Dec-shaped ledger rows names HTTP 401, the path, SUBSCRIPTION_LAPSED, "since 08:30 IST"
     and the failed-run count; prints nothing of the response body (a client id there) ; None when the newest
     refusal is older than the active window or there is none                                        -- red on main
  A3 the monitor: with the runner failing and refusal rows present, the ONE CRITICAL sent names the cause; the
     next ticks inside the dedupe send nothing; after the hold-down a RECOVERED is sent. Without refusal rows the
     CRITICAL is the old text, unchanged                                                              -- red on main
  A4 the contract check's chain-stale warning carries the cause when refusal rows exist, and is the old text when
     none do                                                                                         -- red on main
  A5 the CAS-close job: a 401 with DH-902 from /charts/historical ends SUBSCRIPTION_LAPSED (not DATA_ERROR) with
     error_message "Dhan HTTP error | status=401 | path=/v2/charts/historical", no response body     -- red on main
  A6 (engine review 30 Dec, a) fetch_refusal_rows reads NEWEST first: against a fake ledger that applies order and
     limit as PostgREST does, a full day of refusals (more rows than the read limit) still yields a cause at the end
     of the outage. An ascending read keeps the oldest 500 and loses it                            -- red on c189a01
  A7 (engine review 30 Dec, b) "since" and the count belong to the CURRENT run of refusals: after an outage that
     ended, a second one the same day reads its own start and count; a gap of more than ACTIVE_MIN minutes between
     two refusals starts a new run                                                                  -- red on c189a01
  A8 when the read limit cuts into the current run, the line says so ("since before", "at least") rather than
     state a start and a count it did not see                                                       -- red on c189a01
Run: python3 tests/test_dhan_refusal_alerts.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['TELEGRAM_BOT_TOKEN'] = ''
os.environ['TELEGRAM_CHAT_ID'] = ''
os.environ.setdefault('SUPABASE_URL', 'https://offline.invalid')
os.environ.setdefault('SUPABASE_SERVICE_ROLE_KEY', 'offline-dummy-not-a-credential')
os.environ.setdefault('DHAN_CLIENT_ID', 'offline-cid')
os.environ.setdefault('DHAN_API_TOKEN', 'offline-token')

UTC = timezone.utc
fails: list[str] = []


def cell(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""))
    if not ok:
        fails.append(name)


try:
    import core.dhan_refusal as R
except Exception as e:  # noqa: BLE001
    R = None
    print(f"core.dhan_refusal not importable: {type(e).__name__}")

BODY = '{"errorType":"Data_Error","errorCode":"DH-902","errorMessage":"not subscribed","dhanClientId":"1100123456"}'


def ledger_28dec():
    rows = []
    t = datetime(2026, 12, 28, 3, 0, 4, tzinfo=UTC)          # 08:30:04 IST
    for i in range(18):
        rows.append({'script_name': 'ingest_option_chain_local.py', 'exit_reason': 'SUBSCRIPTION_LAPSED',
                     'error_message': ('get_expiry_list failed: Dhan HTTP error | status=401 | '
                                       f'path=/v2/optionchain/expirylist | response={BODY}'),
                     'created_at': (t + timedelta(minutes=5 * (i // 2))).isoformat()})
    rows.append({'script_name': 'preopen_probe.py', 'exit_reason': 'SUBSCRIPTION_LAPSED',
                 'error_message': ('Dhan option chain (expiry list): SUBSCRIPTION: Dhan HTTP error | status=401 | '
                                   f'path=/v2/optionchain/expirylist | response={BODY}'),
                 'created_at': datetime(2026, 12, 28, 3, 39, 3, tzinfo=UTC).isoformat()})
    return sorted(rows, key=lambda r: r['created_at'])


# ---- A1 ------------------------------------------------------------------------------------------------------------
if R is None:
    cell("A1 classifier", False, "module missing")
else:
    import ingest_option_chain_local as ING
    samples = [(401, BODY), (401, '{"errorCode":"DH-902"}'), (401, '{"errorCode":"DH-901","errorMessage":"invalid token"}'), (401, 'code 806'),
               (401, 'You are not subscribed to Data APIs'), (500, '{"errorCode":"DH-908"}'), (429, '')]
    got = [R.classify_dhan_failure(s, b) for s, b in samples]
    want = ['SUBSCRIPTION_LAPSED', 'SUBSCRIPTION_LAPSED', 'TOKEN_EXPIRED', 'SUBSCRIPTION_LAPSED', 'SUBSCRIPTION_LAPSED', 'DATA_ERROR',
            'DATA_ERROR']
    parity = all((R.classify_dhan_failure(401, b) == 'SUBSCRIPTION_LAPSED') == ING.is_dhan_subscription_error(b)
                 for _, b in samples)
    cell("A1 classifier and parity with the ingest", got == want and parity, f"{got} parity={parity}")

# ---- A2 ------------------------------------------------------------------------------------------------------------
NOW = datetime(2026, 12, 28, 3, 42, 0, tzinfo=UTC)          # 09:12 IST
if R is None:
    cell("A2 refusal_cause", False, "module missing")
else:
    c = R.refusal_cause(ledger_28dec(), NOW)
    ok = bool(c) and all(x in c for x in ("HTTP 401", "/v2/optionchain/expirylist", "SUBSCRIPTION_LAPSED",
                                          "since 08:30 IST", "19 failed runs"))
    ok = ok and "1100123456" not in c and "response" not in c and "errorType" not in c
    stale = R.refusal_cause(ledger_28dec(), NOW + timedelta(minutes=30))
    cell("A2 refusal_cause names the refusal, no body; None when old or empty",
         ok and stale is None and R.refusal_cause([], NOW) is None, f"{c!r} / stale={stale!r}")

# ---- A3 monitor ----------------------------------------------------------------------------------------------------
import monitor_orchestrator_health as H  # noqa: E402

CRON = ('*/5 03-09 * * 1-5 cd /home/ssm-user/meridian-engine && source .env && '
        'python3 run_merdian_shadow_runner_aws.py >> logs/orchestrator.log 2>&1\n')
WINDOW = H.parse_orchestrator_window(CRON)
BAD = [{'exit_code': 1, 'duration_ms': 900, 'created_at': '2026-12-28T03:40:05', 'finished_at': '2026-12-28T03:41:00'}]
OK = [{'exit_code': 0, 'duration_ms': 900, 'created_at': '2026-12-28T03:45:05', 'finished_at': '2026-12-28T03:46:00'}]


def monitor_ticks(refusals_on: bool):
    state = Path(tempfile.mkdtemp(prefix='dhanref_')) / 'state.json'
    sent = []
    t0 = datetime(2026, 12, 28, 3, 42, 0, tzinfo=UTC)
    kinds = ['BAD'] * 5 + ['OK'] * (H.HOLDDOWN_TICKS + 1)
    for i, k in enumerate(kinds):
        now = t0 + timedelta(minutes=i)
        kw = dict(now_utc=now, send=lambda lv, m, c: sent.append((lv, m)) or True, is_trading_day=lambda: True,
                  window=WINDOW, state_path=state, fetch_rows=(lambda k=k: BAD if k == 'BAD' else OK))
        try:
            mon = H.HealthMonitor(fetch_refusals=(lambda: ledger_28dec() if refusals_on else []), **kw)
        except TypeError:
            mon = H.HealthMonitor(**kw)
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            mon.run()
    return sent


s_on = monitor_ticks(True)
s_off = monitor_ticks(False)
crit = [m for lv, m in s_on if lv == 'CRITICAL']
rec = [m for lv, m in s_on if lv == 'INFO' and m.startswith('RECOVERED')]
cell("A3 the monitor's CRITICAL names the refusal once, then RECOVERED",
     len(crit) == 1 and "Dhan refused" in crit[0] and "SUBSCRIPTION_LAPSED" in crit[0] and len(rec) == 1,
     f"sent={s_on}")
crit_off = [m for lv, m in s_off if lv == 'CRITICAL']
cell("A3b without refusal rows the CRITICAL text is unchanged",
     len(crit_off) == 1 and crit_off[0] == "Orchestrator FAILED: exit_code=1, duration=900ms", f"{crit_off}")

# ---- A4 contract check ---------------------------------------------------------------------------------------------
import unittest.mock as mock  # noqa: E402
import validate_compute_contracts as V  # noqa: E402


class _Resp:
    def __init__(self, rows, status=200):
        self.status_code, self._rows = status, rows

    def json(self):
        return self._rows


def run_chain(refusals):
    sent = []

    def fake_get(url, headers=None, timeout=None, params=None):
        if 'script_execution_log' in url:
            return _Resp(refusals)
        return _Resp([])                                      # no chain row in the last 5 minutes

    tmp = Path(tempfile.mkdtemp(prefix='dhanref_c_')) / 'contract_alert_state.json'
    with mock.patch.object(V.requests, 'get', side_effect=fake_get), \
            mock.patch.object(V, 'send_warning', side_effect=lambda m, *a, **k: sent.append(m) or True), \
            mock.patch.object(V, '_STATE_PATH', tmp):
        v = V.ContractValidator()
        v.ts = datetime(2026, 12, 28, 3, 42, 0)
        import io, contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            v.check_option_chain_fresh()
    return sent


w_on = run_chain(ledger_28dec())
w_off = run_chain([])
cell("A4 the chain-stale warning carries the refusal; unchanged without",
     len(w_on) == 1 and "Dhan refused" in w_on[0] and "HTTP 401" in w_on[0]
     and w_off == ["Contract VIOLATED: no option_chain data in last 5 minutes"], f"on={w_on} off={w_off}")

# ---- A5 CAS-close job ----------------------------------------------------------------------------------------------
import backfill_cas_close_from_daily as C  # noqa: E402


class _PR:
    status_code = 401
    text = BODY

    def json(self):
        import json
        return json.loads(BODY)


err = None
with mock.patch.object(C.requests, 'post', return_value=_PR()):
    try:
        C.fetch_daily_closes('NIFTY', datetime(2026, 12, 24).date(), datetime(2026, 12, 28).date())
    except Exception as e:  # noqa: BLE001
        err = e
reason = getattr(err, 'reason', None)
msg = str(err) if err else ''
cell("A5 the CAS-close job classifies a Dhan refusal",
     reason == 'SUBSCRIPTION_LAPSED' and 'status=401' in msg and 'path=/v2/charts/historical' in msg
     and '1100123456' not in msg and 'errorType' not in msg, f"reason={reason} msg={msg[:120]!r}")

# ---- A6 / A7 / A8 (engine review 30 Dec) -------------------------------------------------------------------------
def refusal(t, script='ingest_option_chain_local.py'):
    return {'script_name': script, 'exit_reason': 'SUBSCRIPTION_LAPSED',
            'error_message': ('get_expiry_list failed: Dhan HTTP error | status=401 | '
                              'path=/v2/optionchain/expirylist'), 'created_at': t.isoformat()}


class _Ledger:
    """PostgREST stand-in: applies order (created_at asc|desc) and limit, as the server does."""

    def __init__(self, rows):
        self.rows = rows

    def __call__(self, url, headers=None, timeout=None, params=None):
        q = dict(params)
        rows = sorted(self.rows, key=lambda r: r['created_at'], reverse=q.get('order', '').endswith('.desc'))
        return _Resp(rows[:int(q.get('limit', 10 ** 9))])


day = datetime(2026, 12, 28, 3, 0, 4, tzinfo=UTC)                  # 08:30:04 IST
full = [refusal(day + timedelta(minutes=m)) for m in range(0, 375)]  # one a minute, 08:30 to 14:44 IST
full += [refusal(day + timedelta(minutes=m, seconds=30), 'preopen_probe.py') for m in range(0, 375)]
end = day + timedelta(minutes=375)                                  # 14:45 IST, outage still on
if R is None:
    cell("A6 newest-first read", False, "module missing")
    cell("A7 current run only", False, "module missing")
    cell("A8 a cut run says so", False, "module missing")
else:
    rows6 = R.fetch_refusal_rows('https://x.invalid', {}, end, _Ledger(full))
    c6 = R.refusal_cause(rows6, end)
    cell("A6 a full day of refusals (750 rows) still names the outage at its end", bool(c6), f"cause={c6!r}")

    first = [refusal(day + timedelta(minutes=5 * i)) for i in range(9)]          # 08:30 to 09:10 IST
    t2 = datetime(2026, 12, 28, 7, 30, 4, tzinfo=UTC)                           # 13:00:04 IST
    second = [refusal(t2 + timedelta(minutes=5 * i)) for i in range(3)]          # 13:00 to 13:10 IST
    c7 = R.refusal_cause(first + second, t2 + timedelta(minutes=12))
    edge = [refusal(day), refusal(day + timedelta(minutes=10)), refusal(day + timedelta(minutes=20))]  # gaps of exactly 10
    c7b = R.refusal_cause(edge, day + timedelta(minutes=21))
    over = [refusal(day), refusal(day + timedelta(minutes=10, seconds=1))]                                # a gap of 10:01
    c7c = R.refusal_cause(over, day + timedelta(minutes=11))
    cell("A7 since and count are the current run's; a gap of exactly ACTIVE_MIN joins, a longer one starts a new run",
         bool(c7) and "since 13:00 IST" in c7 and "3 failed runs" in c7
         and bool(c7b) and "since 08:30 IST" in c7b and "3 failed runs" in c7b
         and bool(c7c) and "since 08:40 IST" in c7c and "1 failed runs" in c7c, f"{c7!r} / {c7b!r} / {c7c!r}")

    c8 = R.refusal_cause(rows6, end)
    cell("A8 when the read limit cuts the current run, the line says 'since before' and 'at least'",
         bool(c8) and "since before" in c8 and "at least 500 failed runs" in c8, f"{c8!r}")

print("DHAN REFUSAL ALERTS PASS (9/9)" if not fails else f"DHAN REFUSAL ALERTS FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
