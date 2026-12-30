"""Name a Dhan refusal in an alert (TD-S110-NEW-10 part 2; fix lane FIX1, engine GO 30 Dec 2026).

On 28 Dec 2026 every chain ingest from 08:30:04 to 09:10:05 IST ended SUBSCRIPTION_LAPSED, HTTP 401 on
/v2/optionchain/expirylist, in script_execution_log, from the first cycle. No alert read it: the runner's CRITICAL
said only "Orchestrator FAILED: exit_code=1" and the contract check only that no chain had come.

This module holds:
  * classify_dhan_failure(status, text) -- the ledger reason for a Dhan HTTP failure. Its subscription test is the
    same pattern as ingest_option_chain_local._DHAN_SUBSCRIPTION_RE (S100-M); tests/test_dhan_refusal_alerts.py A1
    asserts the two agree.
  * refusal_cause(rows, now) -- one line for an alert, from ledger rows: HTTP status and Dhan path (by regex from
    error_message), the ledger reason, since when (IST) and how many failed runs. Never the message text itself, so
    no response body (which can carry a client id) and no address reaches an alert.
  * fetch_refusal_rows(...) -- today's ledger rows whose exit_reason is SUBSCRIPTION_LAPSED or TOKEN_EXPIRED,
    NEWEST first, at most FETCH_LIMIT (engine review 30 Dec: an ascending read keeps the oldest rows and loses the
    outage in progress once a day passes the limit).
A cause is reported only while the newest refusal is at most ACTIVE_MIN minutes old. "since" and the count are the
CURRENT run's: walking back from the newest refusal, a gap of more than ACTIVE_MIN minutes ends the run, so an
earlier outage the same day is not counted (engine review 30 Dec). If the run reaches the oldest row read and the
read was full, the line says "since before" and "at least" -- it does not state a start or a count it did not see.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Iterable, Optional
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
REFUSAL_REASONS = ("SUBSCRIPTION_LAPSED", "TOKEN_EXPIRED")
ACTIVE_MIN = 10                   # a 5-minute cycle plus margin: the outage is current
FETCH_LIMIT = 500
_SUBSCRIPTION = re.compile(r"(?<![\d.])806(?![\d.])|DH-902|not subscribed", re.IGNORECASE)
_STATUS = re.compile(r"status=(\d{3})")
_PATH = re.compile(r"path=(/[A-Za-z0-9/_-]+)")


def classify_dhan_failure(status_code: int, text: str = "") -> str:
    """SUBSCRIPTION_LAPSED (806 / DH-902 / 'not subscribed', which arrives as HTTP 401 too), TOKEN_EXPIRED (any
    other 401), else DATA_ERROR."""
    if _SUBSCRIPTION.search(str(text or "")):
        return "SUBSCRIPTION_LAPSED"
    if int(status_code) == 401:
        return "TOKEN_EXPIRED"
    return "DATA_ERROR"


def _ts(v: Any) -> Optional[datetime]:
    try:
        d = datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError:
        s = str(v).replace("Z", "+00:00")
        m = re.match(r"^(.*\.\d+)(.*)$", s)          # pad a trimmed fraction (Python 3.10)
        if not m:
            return None
        head, tail = m.group(1), m.group(2)
        whole, frac = head.split(".")
        d = datetime.fromisoformat(f"{whole}.{(frac + '000000')[:6]}{tail}")
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def refusal_cause(rows: Iterable[dict], now: datetime) -> Optional[str]:
    rows = [r for r in rows if r.get("exit_reason") in REFUSAL_REASONS and _ts(r.get("created_at"))]
    if not rows:
        return None
    rows.sort(key=lambda r: _ts(r["created_at"]))
    newest = rows[-1]
    if (now - _ts(newest["created_at"])) > timedelta(minutes=ACTIVE_MIN):
        return None
    start = len(rows) - 1                       # walk back to the start of the current run
    while start > 0 and (_ts(rows[start]["created_at"]) - _ts(rows[start - 1]["created_at"])
                         <= timedelta(minutes=ACTIVE_MIN)):
        start -= 1
    cut = start == 0 and len(rows) >= FETCH_LIMIT
    total = len(rows)
    rows = rows[start:]
    first = rows[0]
    msg = str(newest.get("error_message") or "")
    status = (_STATUS.search(msg) or [None, "?"])[1]
    path = (_PATH.search(msg) or [None, "an unknown path"])[1]
    scripts = Counter(r.get("script_name") or "?" for r in rows)
    who = ", ".join(f"{n} x{c}" for n, c in sorted(scripts.items()))
    since = _ts(first["created_at"]).astimezone(IST).strftime("%H:%M")
    if cut:
        return (f"Dhan refused: HTTP {status} on {path} ({newest['exit_reason']}) since before {since} IST, "
                f"at least {total} failed runs ({who})")
    return (f"Dhan refused: HTTP {status} on {path} ({newest['exit_reason']}) since {since} IST, "
            f"{len(rows)} failed runs ({who})")


def fetch_refusal_rows(url: str, headers: dict, now: datetime, get: Callable, timeout: int = 5) -> list:
    """Today's (UTC date) refusal rows from the ledger. Raises on a failed read; callers treat that as 'no cause'."""
    day0 = now.astimezone(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None).isoformat()
    resp = get(f"{url}/rest/v1/script_execution_log", headers=headers, timeout=timeout,
               params=[("select", "script_name,exit_reason,error_message,created_at"),
                       ("exit_reason", "in.(SUBSCRIPTION_LAPSED,TOKEN_EXPIRED)"),
                       ("created_at", f"gte.{day0}"), ("order", "created_at.desc"), ("limit", str(FETCH_LIMIT))])
    if resp.status_code != 200:
        raise RuntimeError(f"script_execution_log read HTTP {resp.status_code}")
    return resp.json() or []
