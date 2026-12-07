#!/usr/bin/env python3
"""S110 one read (engine). Dhan 1-minute index bars 15:20-15:46 IST for ONE symbol and ONE day.
Read only: writes nothing, prints no credential. Usage: s110_vendor_bars_read.py SENSEX 2026-12-07"""
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
import requests
from dotenv import dotenv_values

IST = ZoneInfo("Asia/Kolkata")
SEC = {"NIFTY": "13", "SENSEX": "51"}
sym, day = sys.argv[1], sys.argv[2]
env = dotenv_values("/home/ssm-user/meridian-engine/.env")
cid = (env.get("DHAN_CLIENT_ID") or "").strip()
tok = (env.get("DHAN_API_TOKEN") or "").strip()
print("creds", "set" if cid and tok else "MISSING")
payload = {"securityId": SEC[sym], "exchangeSegment": "IDX_I", "instrument": "INDEX", "interval": "1",
           "oi": False, "fromDate": f"{day} 15:20:00", "toDate": f"{day} 15:46:00"}
r = requests.post("https://api.dhan.co/v2/charts/intraday", json=payload, timeout=30,
                  headers={"Accept": "application/json", "Content-Type": "application/json",
                           "access-token": tok, "client-id": cid})
print("http", r.status_code)
if r.status_code != 200:
    print(r.text[:300])
    sys.exit(1)
b = r.json()
ts = b.get("timestamp") or []
vol = b.get("volume") or [0] * len(ts)
print("bars", len(ts))
for i, t in enumerate(ts):
    print(datetime.fromtimestamp(int(t), IST).strftime("%Y-%m-%d %H:%M"),
          b["open"][i], b["high"][i], b["low"][i], b["close"][i], vol[i])
