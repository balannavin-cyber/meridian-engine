"""FX-70 C3 (FIX1; engine ruling 2 Jan 2027 05:13 IST): a previous close counts only if it was loaded today.

equity_intraday_last holds one previous close per stock, upserted by refresh_equity_intraday_last.py (09:05 IST, and
from FX-70 C1 every 5 minutes until it has succeeded). Its ts moves on every upsert (S59), so the IST date of ts says
on which day the close was loaded. On Fri 1 Jan 2027 the 09:05 load failed and breadth from 11:25 to 13:23 IST was
measured against the closes loaded on 31 Dec: wrong, not late. So the breadth writers read a close only when its ts
falls on today's IST date, and when none does they write nothing and alert once a day.

The alert goes through bin/eod_alert.sh (which sources the engine .env itself; nothing here reads it). One stamp a
day, runtime/breadth_stale_alerted_<YYYY-MM-DD>, created with O_EXCL, so concurrent runs send it once. No alert before
ALERT_NOT_BEFORE: until the 09:05 load has run, yesterday's closes are expected.
"""
from __future__ import annotations

import os
import subprocess
from datetime import datetime, time, timezone
from pathlib import Path
from typing import Callable, Optional
from zoneinfo import ZoneInfo

from core.ts_parse import parse_pg_ts

IST = ZoneInfo("Asia/Kolkata")
REPO = Path(__file__).resolve().parents[1]
RUNTIME = REPO / "runtime"
ALERT_NOT_BEFORE = time(9, 15)


def _parse(ts: object) -> Optional[datetime]:
    """A stored time -> aware UTC datetime, or None. Through core.ts_parse.parse_pg_ts: the database drops trailing
    zeros from the fraction of a second and Python 3.10's fromisoformat takes only 0, 3 or 6 digits, so a bare
    fromisoformat refused every close of a load on about one day in ten (engine 2 Jan 2027 08:43 IST). A naive time
    is UTC, as before; garbage is None, as before."""
    if ts is None:
        return None
    return parse_pg_ts(str(ts).strip())


def loaded_today(ts: object, now: datetime) -> bool:
    """True when ts (a stored timestamp) falls on the IST date of now. An unparseable ts is not today."""
    d = _parse(ts)
    return d is not None and d.astimezone(IST).date() == now.astimezone(IST).date()


def today_start_utc(now: datetime) -> datetime:
    """00:00 IST of now's IST date, as an aware UTC datetime."""
    n = now.astimezone(IST)
    return n.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(timezone.utc)


def alert_once(script: str, detail: str, now: datetime, stamp_dir: Path = RUNTIME,
               run: Callable = subprocess.run) -> bool:
    """Send one alert a day through bin/eod_alert.sh. Returns True when this call sent it."""
    n = now.astimezone(IST)
    if n.time() < ALERT_NOT_BEFORE:
        return False
    stamp_dir = Path(stamp_dir)
    stamp_dir.mkdir(parents=True, exist_ok=True)
    stamp = stamp_dir / f"breadth_stale_alerted_{n.date().isoformat()}"
    try:
        fd = os.open(stamp, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w") as f:
        f.write(f"{n.isoformat(timespec='seconds')} {script}\n")
    msg = (f"{script}: previous closes not loaded today ({n.strftime('%H:%M')} IST); breadth NOT written. "
           f"{detail} Check refresh_equity_intraday_last.py and the Kite login (FX-70).")
    run([str(REPO / "bin" / "eod_alert.sh"), msg], timeout=30, check=False)
    return True
