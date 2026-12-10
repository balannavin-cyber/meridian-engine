#!/usr/bin/env python3
"""
MERIDIAN / futoi lane - STAGE 0a FIELD PROBE (read-only, no database write).

What it does
  Sends EXACTLY 3 POSTs to https://api.dhan.co/v2/marketfeed/quote, 10 s apart,
  each carrying ALL Stage-0 contracts grouped by exchange segment, and records
  which fields the vendor returns per instrument.

What it does NOT do
  No database write. No Supabase call. No retry. No credential is printed,
  logged or written - neither the values nor any request header.

Credentials
  Loaded at run time, in this process, by the SAME mechanism as
  capture_index_futures_snapshot_local.py (python-dotenv load_dotenv() +
  os.getenv), under the SAME variable names: DHAN_CLIENT_ID, DHAN_API_TOKEN.
  This tree has no .env of its own, so the engine tree's .env is named
  explicitly (read only, in-process; nothing in that tree is cd'd into,
  edited or executed).

Clock guard
  Refuses to send anything Mon-Fri between 08:30 and 15:40 IST.

Stop conditions (no retry, ever)
  HTTP 429 / 401 / 403, or a response body containing DH-904 or DH-901.
  On any of those: write STOPPED.md and exit.

Run as
  ( ulimit -v 700000; nice -n 10 python3 docs/research/futoi/stage0/futoi_dhan_quote_probe_fields.py )

Standard library only.
"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, time as dtime, timedelta, timezone
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover
    load_dotenv = None

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------
QUOTE_URL = "https://api.dhan.co/v2/marketfeed/quote"
REQUEST_TIMEOUT_SECONDS = 30
N_REQUESTS = 3
SPACING_SECONDS = 10

IST = timezone(timedelta(hours=5, minutes=30))
BLACKOUT_START = dtime(8, 30)
BLACKOUT_END = dtime(15, 40)

STAGE0_DIR = Path(__file__).resolve().parent
SAMPLE_JSON = STAGE0_DIR / "sample_response_fields.json"
SAMPLES_CSV = STAGE0_DIR / "probe_fields_samples.csv"
KEYS_JSON   = STAGE0_DIR / "probe_fields_keys.json"
STOPPED_MD  = STAGE0_DIR / "STOPPED.md"

# Env file named explicitly: this tree carries no .env (see module docstring).
ENGINE_ENV = Path("/home/ssm-user/meridian-engine/.env")

# Stage 1b resolution, from public.dhan_scripmaster via bin/roq.sh as merdian_ro:
#   UNDERLYING_SYMBOL in (NIFTY, SENSEX), INSTRUMENT = 'FUTIDX',
#   SM_EXPIRY_DATE >= 2026-11-28, ordered by SM_EXPIRY_DATE asc.
# The table holds TWO non-expired FUTIDX rows per symbol, not three.
CONTRACTS = [
    {"symbol": "NIFTY",  "rank": 1, "segment": "NSE_FNO", "security_id": 58875,
     "expiry": "2026-12-29", "display_name": "NIFTY DEC FUT",   "lot_size": 65},
    {"symbol": "NIFTY",  "rank": 2, "segment": "NSE_FNO", "security_id": 54749,
     "expiry": "2027-01-25", "display_name": "NIFTY JAN FUT",   "lot_size": 65},
    {"symbol": "SENSEX", "rank": 1, "segment": "BSE_FNO", "security_id": 1145756,
     "expiry": "2026-12-31", "display_name": "SENSEX DEC  FUT", "lot_size": 20},
    {"symbol": "SENSEX", "rank": 2, "segment": "BSE_FNO", "security_id": 1172959,
     "expiry": "2027-01-28", "display_name": "SENSEX JAN  FUT", "lot_size": 25},
]

CSV_COLUMNS = [
    "recv_utc_iso_ms", "symbol", "rank", "expiry", "security_id",
    "last_price", "oi", "volume", "last_trade_time",
    "oi_day_high", "oi_day_low", "average_price",
]

FORBIDDEN_KEY_SUBSTRINGS = ("token", "client")


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def utc_now_iso_ms() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def clock_guard() -> None:
    """Refuse Mon-Fri 08:30-15:40 IST. Prints the decision, never a credential."""
    now_ist = datetime.now(IST)
    weekday = now_ist.weekday()  # Mon=0 .. Sun=6
    in_window = BLACKOUT_START <= now_ist.time() <= BLACKOUT_END
    print(f"[CLOCK] now_ist={now_ist.strftime('%Y-%m-%d %H:%M:%S')} "
          f"weekday={now_ist.strftime('%a')} market_window={in_window}")
    if weekday <= 4 and in_window:
        print("[REFUSE] Mon-Fri 08:30-15:40 IST: this probe does not send. Exiting.")
        raise SystemExit(3)
    print("[CLOCK] outside the refusal window - proceeding.")


def load_credentials() -> tuple[str, str]:
    """Same mechanism and same NAMES as capture_index_futures_snapshot_local.py."""
    if load_dotenv is not None and ENGINE_ENV.is_file():
        load_dotenv(str(ENGINE_ENV))
    client_id = os.getenv("DHAN_CLIENT_ID", "").strip()
    api_token = os.getenv("DHAN_API_TOKEN", "").strip()
    missing = [n for n, v in (("DHAN_CLIENT_ID", client_id), ("DHAN_API_TOKEN", api_token)) if not v]
    if missing:
        print(f"[ERROR] missing environment variable(s): {', '.join(missing)}")
        raise SystemExit(2)
    print("[CRED] DHAN_CLIENT_ID set=True | DHAN_API_TOKEN set=True  (values never printed)")
    return client_id, api_token


def build_body() -> dict[str, list[int]]:
    body: dict[str, list[int]] = {}
    for c in CONTRACTS:
        body.setdefault(c["segment"], []).append(int(c["security_id"]))
    return body


def write_stopped(reason: str, status: object, body_head: str) -> None:
    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST)
    text = (
        "# STAGE 0a PROBE STOPPED\n\n"
        f"- reason: {reason}\n"
        f"- http_status: {status}\n"
        f"- stopped_at_utc: {now_utc.strftime('%Y-%m-%d %H:%M:%S')}Z\n"
        f"- stopped_at_ist: {now_ist.strftime('%Y-%m-%d %H:%M:%S')} IST\n"
        f"- body_first_200_chars: {body_head[:200]!r}\n\n"
        "No retry was attempted. No further request will be sent by this script.\n"
    )
    STOPPED_MD.write_text(text, encoding="utf-8")
    print("-" * 72)
    print(text)


def bad_key_names(obj: object, path: str = "") -> list[str]:
    """Return every key path whose key NAME contains 'token' or 'client'."""
    hits: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            kl = str(k).lower()
            here = f"{path}.{k}" if path else str(k)
            if any(s in kl for s in FORBIDDEN_KEY_SUBSTRINGS):
                hits.append(here)
            hits.extend(bad_key_names(v, here))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(bad_key_names(v, f"{path}[{i}]"))
    return hits


def instrument_block(payload: object, segment: str, security_id: int) -> dict | None:
    if not isinstance(payload, dict):
        return None
    data = payload.get("data")
    if not isinstance(data, dict):
        return None
    seg = data.get(segment)
    if not isinstance(seg, dict):
        return None
    for key in (str(security_id), security_id):
        blk = seg.get(key)
        if isinstance(blk, dict):
            return blk
    return None


def post_quote(body: dict, client_id: str, api_token: str) -> tuple[int, str]:
    """Returns (http_status, body_text). Credentials go into headers only."""
    req = urllib.request.Request(
        QUOTE_URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "access-token": api_token,
            "client-id": client_id,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
            return int(resp.status), resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace") if exc.fp is not None else ""
        return int(exc.code), raw


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main() -> int:
    print("=" * 72)
    print("MERIDIAN futoi - Stage 0a field probe | POST /v2/marketfeed/quote")
    print("=" * 72)

    clock_guard()
    client_id, api_token = load_credentials()

    body = build_body()
    print(f"[BODY] segments={ {k: v for k, v in body.items()} }  "
          f"instruments={sum(len(v) for v in body.values())}")

    csv_rows: list[dict[str, object]] = []
    keys_record: list[dict[str, object]] = []
    statuses: list[dict[str, object]] = []
    first_saved = False

    for n in range(1, N_REQUESTS + 1):
        if n > 1:
            print(f"[WAIT] {SPACING_SECONDS}s before request {n}/{N_REQUESTS}")
            time.sleep(SPACING_SECONDS)

        recv = utc_now_iso_ms()
        status, text = post_quote(body, client_id, api_token)
        statuses.append({"request": n, "recv_utc_iso_ms": recv, "http_status": status,
                         "body_bytes": len(text.encode("utf-8"))})
        print(f"[REQ {n}/{N_REQUESTS}] status={status} recv={recv} body_bytes={len(text.encode('utf-8'))}")

        if status in (429, 401, 403):
            write_stopped(f"HTTP {status} - stop condition, no retry", status, text)
            break
        if "DH-904" in text or "DH-901" in text:
            code = "DH-904" if "DH-904" in text else "DH-901"
            write_stopped(f"response body contains {code} - stop condition, no retry", status, text)
            break
        if status != 200:
            print(f"[ERROR] HTTP {status} | body[:200]={text[:200]!r}")
            break

        try:
            payload = json.loads(text)
        except Exception as exc:
            print(f"[ERROR] response {n} is not JSON: {exc} | body[:200]={text[:200]!r}")
            break

        if not first_saved:
            hits = bad_key_names(payload)
            if hits:
                print(f"[REFUSE] response key names contain {FORBIDDEN_KEY_SUBSTRINGS}: {hits} "
                      f"- sample_response_fields.json NOT written.")
            else:
                SAMPLE_JSON.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
                print(f"[WRITE] {SAMPLE_JSON.name} ({SAMPLE_JSON.stat().st_size} bytes) "
                      f"- key-name scan clean (no 'token', no 'client')")
            first_saved = True

        for c in CONTRACTS:
            blk = instrument_block(payload, c["segment"], int(c["security_id"]))
            keys_record.append({
                "request": n,
                "symbol": c["symbol"],
                "rank": c["rank"],
                "security_id": c["security_id"],
                "block_present": blk is not None,
                "keys": sorted(blk.keys()) if isinstance(blk, dict) else [],
            })
            row: dict[str, object] = {
                "recv_utc_iso_ms": recv,
                "symbol": c["symbol"],
                "rank": c["rank"],
                "expiry": c["expiry"],
                "security_id": c["security_id"],
            }
            for field in ("last_price", "oi", "volume", "last_trade_time",
                          "oi_day_high", "oi_day_low", "average_price"):
                # Absent key -> empty cell, never 0.
                row[field] = "" if (blk is None or field not in blk) else blk[field]
            csv_rows.append(row)

    with open(SAMPLES_CSV, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(csv_rows)
    print(f"[WRITE] {SAMPLES_CSV.name} ({SAMPLES_CSV.stat().st_size} bytes, {len(csv_rows)} data rows)")

    KEYS_JSON.write_text(json.dumps({"statuses": statuses, "instruments": keys_record},
                                    indent=2, sort_keys=True), encoding="utf-8")
    print(f"[WRITE] {KEYS_JSON.name} ({KEYS_JSON.stat().st_size} bytes)")

    print("-" * 72)
    print(f"requests_sent={len(statuses)}/{N_REQUESTS} | "
          f"statuses={[s['http_status'] for s in statuses]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
