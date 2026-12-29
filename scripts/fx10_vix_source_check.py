#!/usr/bin/env python3
"""FX-10 step 2 (fix lane, FIX1; engine ruling 29 Dec 2026, 2a): is Dhan's daily India VIX close the official close?

READ-ONLY. One Dhan call (POST /v2/charts/historical, IDX_I security 21, daily, 11 Mar to 26 Nov 2026) and one
read of public.india_vix_history for the same dates. Nothing is written.

The bar, stated before the run (ruling 2a, as in register addendum 17): on every day from 12 Mar to 26 Nov 2026
that both hold, |Dhan close - stored close| < 0.05. The stored rows of those dates are the Fyers pull loaded on
16 Dec (S110-16-1). The check is also FAILED when Dhan lacks a day the table holds, or holds none at all: a check
that passes on no common day would assert nothing (CLAUDE.md rule 0). A stored WEEKEND date that Dhan lacks (a
special session such as Muhurat, Sun 8 Nov 2026) is listed and is not a FAIL; a stored weekday that Dhan lacks is.
11 Mar is reported on its own line (the flagged row; ruling 2f leaves it as it is) and is not part of the bar.

Prints dates, counts and differences only; never a VIX value. The request names 27 Nov 2026 as its toDate because
Dhan leaves the end date out (the CAS-close job asks the same way), so the last day it can return is 26 Nov. Any
candle dated after 26 Nov is dropped before anything is counted, compared or printed, so no Q1-R reserved day is
used. Refused Mon-Fri 08:30-15:55 IST.

Run on the production box, as the engine user, from a checkout's root, after 15:55 IST:
  ( ulimit -v 700000; python3 -B scripts/fx10_vix_source_check.py )
Exit: 0 PASS, 1 FAIL, 2 refused or could not read.
"""
from __future__ import annotations

import os
import sys
from datetime import date, datetime, time as dtime, timedelta
from pathlib import Path
from typing import Callable, Optional
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
REPO = Path(__file__).resolve().parents[1]
FROM, TO = date(2026, 3, 12), date(2026, 11, 26)
FLAGGED = date(2026, 3, 11)
BAR = 0.05
DHAN_URL = "https://api.dhan.co/v2/charts/historical"
PAYLOAD = {"securityId": "21", "exchangeSegment": "IDX_I", "instrument": "INDEX",
           "fromDate": str(FLAGGED), "toDate": str(TO + timedelta(days=1))}


def market_hours_now(now: Optional[datetime] = None) -> bool:
    n = (now or datetime.now(IST)).astimezone(IST)
    return n.weekday() < 5 and dtime(8, 30) <= n.time() < dtime(15, 55)


def dhan_daily(post: Callable, token: str, client_id: str) -> tuple[dict[date, float], str]:
    """One call. Returns ({IST date: close}, status line). Raises on a non-200 with status and Dhan's code."""
    r = post(DHAN_URL, json=PAYLOAD, timeout=30,
             headers={"Accept": "application/json", "Content-Type": "application/json",
                      "access-token": token, "client-id": client_id})
    if r.status_code != 200:
        code = ""
        try:
            body = r.json()
            code = body.get("errorCode") or body.get("code") or ""
        except Exception:  # noqa: BLE001
            pass
        raise RuntimeError(f"Dhan /charts/historical HTTP {r.status_code} code={code or '-'}")
    body = r.json()
    out = {datetime.fromtimestamp(t, IST).date(): float(c)
           for t, c in zip(body.get("timestamp", []), body.get("close", []))}
    out = {d: v for d, v in out.items() if d <= TO}     # toDate is exclusive at Dhan; nothing after 26 Nov is used
    return out, f"Dhan HTTP 200, {len(out)} daily candles"


def stored_closes(get: Callable, url: str, key: str) -> dict[date, float]:
    r = get(f"{url}/rest/v1/india_vix_history", timeout=30,
            headers={"apikey": key, "Authorization": f"Bearer {key}"},
            params=[("select", "trade_date,vix_value"), ("trade_date", f"gte.{FLAGGED}"),
                    ("trade_date", f"lte.{TO}"), ("order", "trade_date.asc"), ("limit", "1000")])
    if r.status_code != 200:
        raise RuntimeError(f"india_vix_history read HTTP {r.status_code}")
    return {date.fromisoformat(str(x["trade_date"])[:10]): float(x["vix_value"])
            for x in r.json() if x.get("vix_value") is not None}


def compare(dhan: dict[date, float], stored: dict[date, float], out: Callable[[str], None]) -> bool:
    s = {d: v for d, v in stored.items() if FROM <= d <= TO}
    dh = {d: v for d, v in dhan.items() if FROM <= d <= TO}
    both = sorted(set(s) & set(dh))
    missing_at_dhan = sorted(set(s) - set(dh))
    # A stored weekend date is a special session (Muhurat, a Saturday budget session): listed, not a FAIL.
    weekend_only = [d for d in missing_at_dhan if d.weekday() >= 5]
    stored_only = [d for d in missing_at_dhan if d.weekday() < 5]
    dhan_only = sorted(set(dh) - set(s))
    diffs = {d: abs(dh[d] - s[d]) for d in both}
    over = [d for d in both if diffs[d] >= BAR]
    largest = max(diffs.values()) if diffs else None
    out(f"window {FROM}..{TO}: stored days {len(s)}, Dhan days {len(dh)}, both {len(both)}, "
        f"stored only {len(stored_only)}, Dhan only {len(dhan_only)}")
    if weekend_only:
        out("  stored only, weekend: " + ", ".join(str(d) for d in weekend_only) + " (special sessions; not in the bar)")
    if stored_only:
        out("  stored only: " + ", ".join(str(d) for d in stored_only[:20]) + (" ..." if len(stored_only) > 20 else ""))
    if dhan_only:
        out("  Dhan only: " + ", ".join(str(d) for d in dhan_only[:20]) + (" ..." if len(dhan_only) > 20 else ""))
    out(f"bar |difference| < {BAR}: days over the bar {len(over)}"
        + (f" ({', '.join(str(d) for d in over[:20])})" if over else "")
        + (f"; largest difference {largest:.4f} on {max(diffs, key=diffs.get)}" if largest is not None else "; no common day"))
    if FLAGGED in stored and FLAGGED in dhan:
        out(f"11 Mar 2026 (flagged row, not in the bar): difference Dhan - stored {abs(dhan[FLAGGED] - stored[FLAGGED]):.4f}")
    else:
        out(f"11 Mar 2026 (flagged row, not in the bar): stored {'yes' if FLAGGED in stored else 'no'}, "
            f"Dhan {'yes' if FLAGGED in dhan else 'no'}")
    return bool(both) and not stored_only and not over


def main(argv=None, post=None, get=None, now=None, out: Callable[[str], None] = print) -> int:
    if market_hours_now(now):
        out("FX-10 SOURCE CHECK REFUSED: Mon-Fri 08:30-15:55 IST"); return 2
    if post is None or get is None:
        import requests
        from dotenv import load_dotenv
        load_dotenv(REPO / ".env")
        post, get = requests.post, requests.get
    url = os.getenv("SUPABASE_URL", "").strip().strip('"').strip("'").rstrip("/")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip().strip('"').strip("'")
    token = os.getenv("DHAN_API_TOKEN", "").strip()
    cid = os.getenv("DHAN_CLIENT_ID", "").strip()
    if not (url and key and token and cid):
        out("FX-10 SOURCE CHECK REFUSED: a credential is not set (names only: SUPABASE_URL, "
            "SUPABASE_SERVICE_ROLE_KEY, DHAN_API_TOKEN, DHAN_CLIENT_ID)"); return 2
    try:
        dhan, status = dhan_daily(post, token, cid)
        out(status)
        stored = stored_closes(get, url, key)
    except Exception as e:  # noqa: BLE001
        out(f"FX-10 SOURCE CHECK COULD NOT READ: {type(e).__name__}: {str(e)[:120]}"); return 2
    ok = compare(dhan, stored, out)
    out("FX-10 SOURCE CHECK " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
