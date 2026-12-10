#!/usr/bin/env python3
"""Step 3 — ONE POST /v2/marketfeed/quote for the two far-month contracts that
are present in the Dhan source CSV and absent from public.dhan_scripmaster.

Same credential load, same headers, same clock guard and same key-name scan as
futoi_dhan_quote_probe_fields.py — imported from it, not re-implemented.
ONE request. NO retry, whatever the result. No database write.

Run as
  ( ulimit -v 700000; nice -n 10 python3 docs/research/futoi/stage0/farmonth_quote_probe.py )
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "futoi_probe", HERE / "futoi_dhan_quote_probe_fields.py")
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)

# Absent from dhan_scripmaster; present in the 2026-11-28 source CSV.
FAR = [
    {"symbol": "NIFTY",  "segment": "NSE_FNO", "security_id": 67118,
     "expiry": "2027-02-23", "display_name": "NIFTY FEB FUT",   "lot_size": 65},
    {"symbol": "SENSEX", "segment": "BSE_FNO", "security_id": 838045,
     "expiry": "2027-02-25", "display_name": "SENSEX FEB  FUT", "lot_size": 25},
]
OUT_JSON = HERE / "farmonth_quote_sample.json"
FIELDS = ("last_price", "oi", "volume", "last_trade_time", "average_price")


def main() -> int:
    print("=" * 72)
    print("futoi far-month check — ONE POST /v2/marketfeed/quote, no retry")
    print("=" * 72)
    probe.clock_guard()
    client_id, api_token = probe.load_credentials()

    body: dict[str, list[int]] = {}
    for c in FAR:
        body.setdefault(c["segment"], []).append(int(c["security_id"]))
    print(f"[BODY] {body}  instruments={sum(len(v) for v in body.values())}")

    recv = probe.utc_now_iso_ms()
    status, text = probe.post_quote(body, client_id, api_token)
    print(f"[REQ 1/1] status={status} recv={recv} body_bytes={len(text.encode('utf-8'))}")

    if status in (429, 401, 403):
        probe.write_stopped(f"HTTP {status} — stop condition, no retry", status, text)
        return 0
    for code in ("DH-904", "DH-901"):
        if code in text:
            probe.write_stopped(f"body contains {code} — stop condition, no retry", status, text)
            return 0
    if status != 200:
        print(f"[ERROR] HTTP {status} | body[:200]={text[:200]!r}")
        return 1

    payload = json.loads(text)
    hits = probe.bad_key_names(payload)
    if hits:
        print(f"[REFUSE] response key names contain {probe.FORBIDDEN_KEY_SUBSTRINGS}: {hits}"
              f" — {OUT_JSON.name} NOT written.")
    else:
        OUT_JSON.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        print(f"[WRITE] {OUT_JSON.name} ({OUT_JSON.stat().st_size} bytes) — key-name scan clean")

    for c in FAR:
        blk = probe.instrument_block(payload, c["segment"], int(c["security_id"]))
        if blk is None:
            print(f"[{c['symbol']}] security_id={c['security_id']} — NO instrument block returned")
            continue
        vals = {f: ("" if f not in blk else blk[f]) for f in FIELDS}
        oi = blk.get("oi")
        mod = "" if not isinstance(oi, int) else oi % c["lot_size"]
        print(f"[{c['symbol']}] id={c['security_id']} expiry={c['expiry']} keys={len(blk)} "
              f"last_price={vals['last_price']} oi={vals['oi']} volume={vals['volume']} "
              f"last_trade_time={vals['last_trade_time']} average_price={vals['average_price']} "
              f"oi_mod_lot({c['lot_size']})={mod}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
