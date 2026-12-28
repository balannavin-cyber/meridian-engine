#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
seed_trading_calendar.py  (S55, TD-S54-NEW-4)

Pre-populates the Supabase `trading_calendar` table for the next N calendar
days, so every trading morning the authoritative gate row already exists --
fully populated -- before the 03:45 UTC open. Ends the daily manual insert.

Source of truth: trading_calendar.py (the V18E rule engine). For each date we
call get_session_config_for_date(); only OPEN days get a row (weekends and NSE
holidays need none -- a missing row is correctly read as "closed", matching the
module doctrine). Every seeded row carries the full session schema the module
computes: open_time, close_time, final_eod_ltp_time, is_special_session,
holiday_name, notes.

Idempotent: upsert on trade_date (Prefer: resolution=merge-duplicates). Safe to
run daily; re-affirms existing rows and repairs any row with a NULL close_time
(e.g. the hand-inserted 2026-06-15 / 06-16 rows).

House convention: raw HTTP against /rest/v1 with SUPABASE_SERVICE_ROLE_KEY.

Usage:
  python3 seed_trading_calendar.py                 # seed next 14 days
  python3 seed_trading_calendar.py --days 30
  python3 seed_trading_calendar.py --dry-run       # print plan, write nothing
"""

from __future__ import annotations

import os
import sys
import json
from datetime import timedelta

import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from trading_calendar import now_ist, get_session_config_for_date

TABLE = "trading_calendar"
DEFAULT_DAYS = 14


def _env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        print(f"[ERROR] missing env var {name}", file=sys.stderr)
        sys.exit(2)
    return val


def _arg_int(flag: str, default: int) -> int:
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            try:
                return int(sys.argv[i + 1])
            except ValueError:
                print(f"[ERROR] {flag} needs an integer", file=sys.stderr)
                sys.exit(2)
    return default


def main() -> int:
    dry_run = "--dry-run" in sys.argv
    days = _arg_int("--days", DEFAULT_DAYS)

    supabase_url = _env("SUPABASE_URL").rstrip("/")
    service_key = _env("SUPABASE_SERVICE_ROLE_KEY")

    today = now_ist().date()
    rows = []
    skipped = []
    closed_rows = []  # S90_SEED_CLOSED_DAYS (ADR-020 belt, ADR-031 D5, R0.8)
    for offset in range(days):
        d = today + timedelta(days=offset)
        date_str = d.strftime("%Y-%m-%d")
        cfg = get_session_config_for_date(date_str)
        if not cfg.is_open:
            skipped.append((date_str, cfg.notes))
            # S90_SEED_CLOSED_DAYS: a closed day is written as a row, never left absent -- absence
            # read as OPEN by inline gates is what ran the 2026-10-02 frozen ingest.
            closed_rows.append({"trade_date": date_str, "is_open": False, "open_time": None,
                                "holiday_name": cfg.notes, "notes": f"closed (seeder, {cfg.notes})"})
            continue
        rows.append({
            "trade_date": date_str,
            "is_open": True,
            "is_special_session": cfg.special_session,
            "open_time": cfg.open_time.strftime("%H:%M:%S"),
            "close_time": cfg.close_time.strftime("%H:%M:%S"),
            "final_eod_ltp_time": cfg.final_eod_ltp_time.strftime("%H:%M:%S"),
            "holiday_name": None,
            "notes": cfg.notes,
        })

    print(f"[PLAN] window: {today} .. {today + timedelta(days=days - 1)} ({days} days)")
    print(f"[PLAN] {len(rows)} open day(s) to upsert; {len(skipped)} closed day(s) skipped")
    for date_str, note in skipped:
        print(f"        skip {date_str}  ({note})")
    for r in rows:
        print(f"        seed {r['trade_date']}  open={r['open_time']} close={r['close_time']}"
              f" eod={r['final_eod_ltp_time']} special={r['is_special_session']} | {r['notes']}")

    if dry_run:
        print("[DRY-RUN] no writes performed.")
        return 0

    patch_failed = []   # closed days whose open row could not be closed; the run exits 1 after the upsert
    if closed_rows:
        # S90_SEED_CLOSED_DAYS: ignore-duplicates, so an existing row (an operator-set special
        # session, or a belt row) is never overwritten by this pass.
        cresp = requests.post(
            f"{supabase_url}/rest/v1/{TABLE}?on_conflict=trade_date",
            headers={"apikey": service_key, "Authorization": f"Bearer {service_key}",
                     "Content-Type": "application/json",
                     "Prefer": "resolution=ignore-duplicates,return=representation"},
            data=json.dumps(closed_rows), timeout=30)
        if cresp.status_code not in (200, 201):
            print(f"[ERROR] closed-day insert failed: HTTP {cresp.status_code} | {cresp.text[:500]}",
                  file=sys.stderr)
            return 1
        cw = cresp.json() if cresp.text else []
        print(f"[OK] closed days: {len(cw) if isinstance(cw, list) else 0} new of {len(closed_rows)}.")
        # FIX1 (FX-04 follow-up, 28 Dec 2026): a day the json now reads closed may already hold an OPEN row (seeded
        # before the holiday was added: 25 Dec 2026 needed a hand UPDATE). Close it here, per date, with the same
        # fields as a closed row. Never an operator-set special session (is_special_session true, e.g. Muhurat).
        closed_ok = 0
        for cr in closed_rows:
            presp = requests.patch(
                f"{supabase_url}/rest/v1/{TABLE}?trade_date=eq.{cr['trade_date']}"
                f"&is_open=eq.true&is_special_session=not.is.true",
                headers={"apikey": service_key, "Authorization": f"Bearer {service_key}",
                         "Content-Type": "application/json", "Prefer": "return=representation"},
                data=json.dumps({"is_open": False, "open_time": None, "close_time": None,
                                 "final_eod_ltp_time": None, "holiday_name": cr["holiday_name"],
                                 "notes": cr["notes"] + " (was open; closed by the seeder)"}),
                timeout=30)
            if presp.status_code not in (200, 204):
                # engine note (a), 28 Dec: record it and go on, so the open-day upsert below still runs; exit 1 at the end
                print(f"[ERROR] closing an open row for {cr['trade_date']} failed: HTTP {presp.status_code} | "
                      f"{presp.text[:500]}", file=sys.stderr)
                patch_failed.append(cr["trade_date"])
                continue
            pw = presp.json() if presp.text else []
            if isinstance(pw, list) and pw:
                closed_ok += len(pw)
                print(f"[OK] {cr['trade_date']}: an open row was closed ({cr['holiday_name']}).")
        print(f"[OK] open rows closed for closed days: {closed_ok}.")

    if not rows:
        print("[OK] nothing to seed (all days in window are closed).")
        return _end(patch_failed)

    url = f"{supabase_url}/rest/v1/{TABLE}?on_conflict=trade_date"
    headers = {
        "apikey": service_key,
        "Authorization": f"Bearer {service_key}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates,return=representation",
    }
    resp = requests.post(url, headers=headers, data=json.dumps(rows), timeout=30)
    if resp.status_code not in (200, 201):
        print(f"[ERROR] upsert failed: HTTP {resp.status_code} | {resp.text[:500]}",
              file=sys.stderr)
        return 1

    written = resp.json() if resp.text else []
    print(f"[OK] upserted {len(written) if isinstance(written, list) else len(rows)} row(s) "
          f"into {TABLE}.")
    return _end(patch_failed)


def _end(patch_failed) -> int:
    if patch_failed:
        print(f"[ERROR] {len(patch_failed)} closed day(s) still hold an open row: {', '.join(patch_failed)} "
              f"(the open-day upsert ran)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
