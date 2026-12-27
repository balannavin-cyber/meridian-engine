#!/usr/bin/env python3
"""
fyers_pull_chain_1m.py  (MR-FOI2, 2026-11-17)

Option chain backfill from the Fyers expired-F&O API.
  resolution : 1-min
  window     : START..END (trading days, IST)
  series     : per index, per day: FRONT (nearest expiry on or after the day,
               the day's own expiry included), BACK (the expiry after it) and
               MONTHLY (the first month-end expiry on or after the day, i.e. the
               one that shares the futures expiry), when it is not already
               front or back.
  width      : every strike the API lists for the expiry, CE and PE.
  output     : fyers_chain_1m_out/<NIFTY|SENSEX>/<expiry>.csv.gz  (+ .json sidecar)
               columns: underlying,expiry,strike,opt,ts_utc,open,high,low,close,volume,oi
               ts_utc is the bar start in UTC.
Writes local files only. Touches no database.

Usage (C:\\fyers_test):
  python fyers_pull_chain_1m.py --plan     no history calls; lists expiries, ranges, contract counts
  python fyers_pull_chain_1m.py --test     pulls one NIFTY weekly expiry
  python fyers_pull_chain_1m.py            full pull; finished expiries are skipped on a re-run
  optional: --only NIFTY | --only SENSEX
"""
import argparse
import csv
import getpass
import gzip
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
START, END = "2026-03-30", "2026-08-28"
RES = "1"
OUT = "fyers_chain_1m_out"
UNDERLYINGS = {"NIFTY": "NSE:NIFTY50-INDEX", "SENSEX": "BSE:SENSEX-INDEX"}
MIN_INTERVAL = 0.15      # seconds between calls, about 400 calls/min (Prime limit about 500)
LOOKAHEAD_DAYS = 45      # expiry list is read this far past END, for the back and monthly series
RETRIES = 3
COLS = ["underlying", "expiry", "strike", "opt", "ts_utc", "open", "high", "low", "close", "volume", "oi"]

_last = [0.0]
_lines = []


def log(x=""):
    print(x, flush=True)
    _lines.append(str(x))


def flush_summary():
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "chain_summary.txt"), "a", encoding="utf-8") as f:
        f.write("\n".join(_lines) + "\n")
    del _lines[:]


def call(fn, params):
    """One API call with pacing and retries. Returns a dict; '_failed' is set when retries ran out."""
    last = {"s": "exception", "message": "not called"}
    for k in range(RETRIES):
        wait = MIN_INTERVAL - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            r = fn(params)
        except Exception as e:  # network or SDK error
            last = {"s": "exception", "message": repr(e)[:200]}
            time.sleep(2 * (k + 1))
            continue
        if not isinstance(r, dict):
            last = {"s": "bad_type", "message": str(r)[:200]}
            time.sleep(2 * (k + 1))
            continue
        msg = str(r.get("message", "")).lower()
        if r.get("code") == 429 or "limit" in msg or "too many" in msg:
            last = r
            time.sleep(5 * (k + 1))
            continue
        if r.get("s") == "error":
            # TD-DATA1-NEW-15 (fix lane, 27 Dec): an error answer (code -99 seen) is asked again and, if it persists,
            # fails; it is never "no data". Four contracts so answered on 26 Dec came back with bars when asked again.
            last = r
            time.sleep(2 * (k + 1))
            continue
        return r
    last = dict(last)
    last["_failed"] = True
    return last


def to_iso(x):
    """Expiry value as yyyy-mm-dd, whether the API gives a date string or an epoch."""
    s = str(x).strip()
    if s.isdigit() and len(s) >= 9:
        return datetime.fromtimestamp(int(s), tz=IST).date().isoformat()
    return s[:10]


def weekdays(a, b):
    d, e, out = date.fromisoformat(a), date.fromisoformat(b), []
    while d <= e:
        if d.weekday() < 5:
            out.append(d.isoformat())
        d += timedelta(days=1)
    return out


def get_expiries(fy, idx):
    """Returns ({iso: raw} for options, [iso] for futures)."""
    hi = (date.fromisoformat(END) + timedelta(days=LOOKAHEAD_DAYS)).isoformat()
    r = call(fy.expiry_dates, {"symbol": idx, "range_from": START, "range_to": hi, "date_format": "1"})
    try:
        ed = r["data"]["expiry_dates"]
        opts, futs = ed.get("options") or [], ed.get("futures") or []
    except Exception:
        raise SystemExit("expiry_dates: unexpected response for %s: %s" % (idx, json.dumps(r)[:600]))
    if not opts:
        raise SystemExit("expiry_dates: no option expiries for %s: %s" % (idx, json.dumps(r)[:600]))
    return {to_iso(x): x for x in opts}, sorted(set(to_iso(x) for x in futs))


def build_plan(opt_isos):
    """For each expiry: the first and last day it is needed, and in which roles."""
    exps = sorted(set(opt_isos))
    last_in_month = {}
    for e in exps:
        last_in_month[e[:7]] = max(last_in_month.get(e[:7], e), e)
    monthly = sorted(last_in_month.values())
    need = {}
    for d in weekdays(START, END):
        later = [e for e in exps if e >= d]
        if len(later) < 2:
            raise SystemExit("expiry list too short: no front/back expiry on or after %s" % d)
        picks = [("F", later[0]), ("B", later[1])]
        m = [e for e in monthly if e >= d]
        if m:
            picks.append(("M", m[0]))
        for role, e in picks:
            n = need.setdefault(e, {"d0": d, "d1": d, "roles": set()})
            n["d0"], n["d1"] = min(n["d0"], d), max(n["d1"], d)
            n["roles"].add(role)
    return need, monthly


def get_contracts(fy, idx, raw_expiry):
    r = call(fy.history_underlying_symbols, {"symbol": idx, "expiry_date": raw_expiry})
    try:
        items = r["data"]["contracts"]["options"] or []
    except Exception:
        return None, json.dumps(r)[:300]
    syms = []
    for it in items:
        s = it.get("symbol") if isinstance(it, dict) else it
        if s:
            syms.append(str(s))
    return sorted(set(syms)), None       # a contract listed twice is pulled once


def parse_symbol(sym, name, expiry_iso):
    """NSE:NIFTY2660224000CE (weekly: YY M DD) or NSE:NIFTY26JUN24000CE (monthly: YY MON) -> (strike, opt)."""
    body = sym.split(":")[-1]
    if not body.startswith(name):
        return None
    rest = body[len(name):]
    opt, core = rest[-2:], rest[:-2]
    if opt not in ("CE", "PE") or len(core) < 6:
        return None
    if core[:2] != expiry_iso[2:4]:
        return None
    strike = core[5:]
    try:
        float(strike)
    except ValueError:
        return None
    return strike, opt


def pull_expiry(fy, name, idx, e, raw_e, d0, d1, roles):
    folder = os.path.join(OUT, name)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, e + ".csv.gz")
    side = os.path.join(folder, e + ".json")
    if os.path.exists(path):
        note = ""
        if os.path.exists(side):
            old = json.load(open(side))
            if (old.get("d0"), old.get("d1")) != (d0, d1):
                note = "  ** file covers %s..%s, plan wants %s..%s: delete it to re-pull" % (
                    old.get("d0"), old.get("d1"), d0, d1)
        log("%s  %s  done earlier, skipped%s" % (name, e, note))
        return 0
    t0 = time.time()
    syms, err = get_contracts(fy, idx, raw_e)
    if syms is None:
        log("%s  %s  CONTRACT LIST FAILED: %s" % (name, e, err))
        return 1
    tmp = path + ".part"
    n_data = rows = oi_null = dropped = pre_open = errors = unparsed = 0
    statuses, err_rows = {}, []
    with gzip.open(tmp, "wt", newline="") as gz:
        w = csv.writer(gz)
        w.writerow(COLS)
        for sym in syms:
            ps = parse_symbol(sym, name, e)
            if ps is None:
                unparsed += 1
                err_rows.append([name, e, sym, "unparsed symbol", ""])
                continue
            strike, opt = ps
            r = call(fy.fno_historical_data, {"symbol": sym, "resolution": RES, "date_format": "1",
                                              "range_from": d0, "range_to": d1, "include_oi": "1"})
            if r.get("_failed") or r.get("s") not in ("ok", "no_data"):
                # a contract still failing after the retries keeps the expiry unfinished and is named in the log
                errors += 1
                err_rows.append([name, e, sym, r.get("s"), str(r.get("message"))[:160]])
                log("%s  %s  FAILED contract %s: s=%s code=%s after %d attempts" % (
                    name, e, sym, r.get("s"), r.get("code"), RETRIES))
                continue
            candles = r.get("candles") or []
            if not candles:
                k = "%s/%s" % (r.get("s"), r.get("code"))
                statuses[k] = statuses.get(k, 0) + 1
                continue
            cols = r.get("columns") or []
            oi_i = cols.index("open_interest") if "open_interest" in cols else 6
            kept = 0
            for c in candles:
                t = datetime.fromtimestamp(int(c[0]), tz=timezone.utc)
                hm = t.astimezone(IST).strftime("%H:%M")
                if hm >= "15:30":
                    dropped += 1
                    continue
                if hm < "09:15":
                    pre_open += 1
                oi = c[oi_i] if len(c) > oi_i else None
                if oi is None:
                    oi_null += 1
                    oi = ""
                w.writerow([name, e, strike, opt, t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                            c[1], c[2], c[3], c[4], c[5], oi])
                kept += 1
            rows += kept
            n_data += 1 if kept else 0
    bad = errors + unparsed
    if bad:
        os.replace(tmp, path + ".err")
        new = not os.path.exists(os.path.join(OUT, "chain_errors.csv"))
        with open(os.path.join(OUT, "chain_errors.csv"), "a", newline="", encoding="utf-8") as f:
            cw = csv.writer(f)
            if new:
                cw.writerow(["underlying", "expiry", "symbol", "status", "message"])
            cw.writerows(err_rows)
    else:
        os.replace(tmp, path)
        json.dump({"d0": d0, "d1": d1, "roles": sorted(roles), "contracts": len(syms), "rows": rows,
                   "resolution": RES}, open(side, "w"))
    log("%s  %s  days %s..%s  roles %s  contracts %d  with_data %d  rows %d  oi_null %d  dropped>=15:30 %d  "
        "before09:15 %d  empty %s  errors %d  unparsed %d  (%ds)%s" % (
            name, e, d0, d1, "".join(sorted(roles)), len(syms), n_data, rows, oi_null, dropped, pre_open,
            json.dumps(statuses, sort_keys=True), errors, unparsed, time.time() - t0,
            "  ** NOT FINISHED, will be re-pulled on the next run" if bad else ""))
    return bad


def run(fy, plan_only=False, test=False, only=None):
    log("##### fyers_pull_chain_1m  %s  window %s..%s  resolution %s  mode %s" % (
        datetime.now(IST).strftime("%Y-%m-%d %H:%M IST"), START, END, RES,
        "plan" if plan_only else "test" if test else "full"))
    total_bad = 0
    for name, idx in UNDERLYINGS.items():
        if only and name != only:
            continue
        if test and name != "NIFTY":
            continue
        opts, futs = get_expiries(fy, idx)
        need, monthly = build_plan(list(opts))
        m_used = sorted(e for e in need if "M" in need[e]["roles"])
        log("\n### %s: %d expiries needed.  Month-end series used: %s" % (name, len(need), ", ".join(m_used)))
        if futs:
            miss = [e for e in m_used if e not in futs]
            log("    futures expiries from the API: %s%s" % (
                ", ".join(futs), ("   ** NOT in futures list: " + ", ".join(miss)) if miss else "   (all month-end series match)"))
        else:
            log("    futures expiry list empty from the API: month-end series not cross-checked")
        order = sorted(need)
        if test:
            weekly = [e for e in order if "M" not in need[e]["roles"]]
            order = (weekly or order)[:1]
        n_contracts = 0
        for e in order:
            n = need[e]
            if plan_only:
                syms, err = get_contracts(fy, idx, opts[e])
                c = len(syms) if syms is not None else -1
                n_contracts += max(c, 0)
                log("%s  %s  days %s..%s  roles %s  contracts %s%s" % (
                    name, e, n["d0"], n["d1"], "".join(sorted(n["roles"])), c, ("  " + err) if err else ""))
            else:
                total_bad += pull_expiry(fy, name, idx, e, opts[e], n["d0"], n["d1"], n["roles"])
                flush_summary()
        if plan_only:
            log("%s: %d history calls, about %d min at the paced rate" % (
                name, n_contracts, round(n_contracts * max(MIN_INTERVAL, 0.15) / 60.0) + 1))
    log("\nfinished %s  unfinished items: %d" % (datetime.now(IST).strftime("%H:%M IST"), total_bad))
    flush_summary()
    return total_bad


def login():
    from urllib.parse import urlparse, parse_qs
    from fyers_apiv3 import fyersModel
    app_id = getpass.getpass("App ID: ").strip()
    secret = getpass.getpass("Secret ID: ").strip()
    s = fyersModel.SessionModel(client_id=app_id, secret_key=secret, redirect_uri="https://127.0.0.1/",
                                response_type="code", grant_type="authorization_code", state="chain1m")
    print("\nOpen this URL in Chrome, log in, copy the full address from the address bar:\n")
    print(s.generate_authcode())
    url = input("\nPaste the full redirected URL here: ").strip()
    s.set_token(parse_qs(urlparse(url).query)["auth_code"][0])
    tok = s.generate_token()
    if not tok.get("access_token"):
        raise SystemExit("token failed: code=%s msg=%s" % (tok.get("code"), tok.get("message")))
    return fyersModel.FyersModel(client_id=app_id, token=tok["access_token"], is_async=False, log_path="")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--only", choices=sorted(UNDERLYINGS))
    a = ap.parse_args()
    fy = login()
    bad = run(fy, plan_only=a.plan, test=a.test, only=a.only)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
