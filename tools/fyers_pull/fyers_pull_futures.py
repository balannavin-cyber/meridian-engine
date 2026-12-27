"""Pull NIFTY and SENSEX monthly futures, 1-minute with OI, for every EXPIRED monthly contract
(expiries EXP_FROM..EXP_TO), plus a probe of the still-live Nov/Dec/Jan contracts.

Per contract it requests the last ~200 days of its life in two chunks (the API allows <=100 days per
1-minute request), keeps every candle exactly as Fyers returns it, and writes:
  fyers_futures_out/fut_<UND>_1m.csv    one row per candle:
       underlying,symbol,expiry,ts_utc,ts_ist,open,high,low,close,volume,oi
  fyers_futures_out/fut_summary.txt     per contract: bars, first/last candle, sessions, null-OI count, gaps
No credentials in any file. About 4 calls per contract (roughly 150 calls in total).
Near/next/far labels are NOT stored here: they are derived later from the expiry dates, so a roll can
never be mislabelled by this file.
"""
import csv, getpass, json, os, sys, time
from datetime import datetime, timezone, timedelta, date

IST = timezone(timedelta(hours=5, minutes=30))
EXP_FROM = "2025-04-01"      # whole vendor period too, so Fyers can be compared with (and fill) the vendor futures
EXP_TO = "2026-11-16"
UNDERLYINGS = [("NIFTY", "NSE:NIFTY50-INDEX", "NSE:NIFTY"), ("SENSEX", "BSE:SENSEX-INDEX", "BSE:SENSEX")]
OUT = "fyers_futures_out"
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
SLEEP = 0.2


def call(fn, payload):
    for attempt in range(3):
        try:
            r = fn(payload)
        except Exception as e:
            r = {"s": "error", "code": "EXC", "message": str(e)[:200]}
        time.sleep(SLEEP)
        if r.get("s") in ("ok", "no_data"):
            return r
        time.sleep(1.5 * (attempt + 1))
    return r


def fut_symbol(prefix, expiry):
    d = date.fromisoformat(expiry)
    return "%s%02d%sFUT" % (prefix, d.year % 100, MON[d.month - 1])


def hhmm(ts):
    return datetime.fromtimestamp(ts, tz=IST).strftime("%Y-%m-%d %H:%M")


def pull_contract(fy, sym, expiry):
    """All candles for an expired contract: two <=100-day chunks ending at expiry."""
    end = date.fromisoformat(expiry)
    chunks = [(end - timedelta(days=199), end - timedelta(days=100)), (end - timedelta(days=99), end)]
    candles, cols, errs = [], None, []
    for a, b in chunks:
        r = call(fy.fno_historical_data, {"symbol": sym, "resolution": "1", "date_format": "1",
                                          "range_from": a.isoformat(), "range_to": b.isoformat(), "include_oi": "1"})
        if r.get("s") == "error":
            errs.append("%s..%s code=%s msg=%s" % (a, b, r.get("code"), r.get("message")))
            continue
        cols = cols or r.get("columns")
        candles += r.get("candles") or []
    seen, out = set(), []
    for c in sorted(candles, key=lambda x: x[0]):
        if c[0] not in seen:
            seen.add(c[0])
            out.append(c)
    return out, cols, errs


def main():
    from urllib.parse import urlparse, parse_qs
    from fyers_apiv3 import fyersModel
    app_id = getpass.getpass("App ID: ").strip()
    secret = getpass.getpass("Secret ID: ").strip()
    s = fyersModel.SessionModel(client_id=app_id, secret_key=secret, redirect_uri="https://127.0.0.1/",
                                response_type="code", grant_type="authorization_code", state="futpull")
    print("\nOpen this URL in Chrome, log in, copy the full address from the address bar:\n")
    print(s.generate_authcode())
    url = input("\nPaste the full redirected URL here: ").strip()
    s.set_token(parse_qs(urlparse(url).query)["auth_code"][0])
    tok = s.generate_token()
    if not tok.get("access_token"):
        raise SystemExit("token failed: code=%s msg=%s" % (tok.get("code"), tok.get("message")))
    fy = fyersModel.FyersModel(client_id=app_id, token=tok["access_token"], is_async=False, log_path="")

    os.makedirs(OUT, exist_ok=True)
    lines = []
    failed = []     # fix lane FIX1, 27 Dec: anything still failing after the retries makes the run exit 1

    def log(x=""):
        print(x)
        lines.append(str(x))

    for name, idx, prefix in UNDERLYINGS:
        fut_exp, bad = set(), None
        a = date.fromisoformat(EXP_FROM)
        z = date.fromisoformat(EXP_TO)
        while a <= z:                       # expiry_dates allows at most 366 days per request
            b = min(a + timedelta(days=360), z)
            r = call(fy.expiry_dates, {"symbol": idx, "range_from": a.isoformat(), "range_to": b.isoformat(), "date_format": "1"})
            if r.get("s") != "ok":
                bad = "code=%s msg=%s" % (r.get("code"), r.get("message"))
                break
            fut_exp |= set(r["data"]["expiry_dates"].get("futures", []))
            a = b + timedelta(days=1)
        if bad:
            log("%s expiry_dates failed: %s" % (name, bad))
            failed.append("%s expiry list" % name)
            continue
        fut_exp = sorted(fut_exp)
        log("\n##### %s futures expiries: %s" % (name, fut_exp))
        path = os.path.join(OUT, "fut_%s_1m.csv" % name)
        total = 0
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["underlying", "symbol", "expiry", "ts_utc", "ts_ist", "open", "high", "low", "close", "volume", "oi"])
            for e in fut_exp:
                c = call(fy.history_underlying_symbols, {"symbol": idx, "expiry_date": e})
                listed = ((c.get("data") or {}).get("contracts") or {}).get("futures", []) if c.get("s") == "ok" else []
                how = "list"
                if listed:
                    sym = listed[0]
                else:
                    sym, how = fut_symbol(prefix, e), "BUILT"
                candles, cols, errs = pull_contract(fy, sym, e)
                oi_i = (cols.index("open_interest") if cols and "open_interest" in cols else 6)
                nulls = sum(1 for x in candles if len(x) <= oi_i or x[oi_i] is None)
                for x in candles:
                    ts = int(x[0])
                    w.writerow([name, sym, e, datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                                hhmm(ts), x[1], x[2], x[3], x[4], x[5], x[oi_i] if len(x) > oi_i else ""])
                total += len(candles)
                if errs:
                    failed.append(sym)
                days = sorted({hhmm(x[0])[:10] for x in candles})
                log("%s %-22s [%s] bars=%6d sessions=%3d first=%s last=%s oi_null=%d%s" % (
                    e, sym, how, len(candles), len(days), hhmm(candles[0][0]) if candles else "-",
                    hhmm(candles[-1][0]) if candles else "-", nulls, ("  ERR " + "; ".join(errs)) if errs else ""))
        log("%s total rows written: %d -> %s" % (name, total, path))

    # live contracts: the expired-contract API does not cover them. Probe the regular history API.
    log("\n##### probe: still-live contracts via the regular history API (oi_flag)")
    today = date.today()
    for name, idx, prefix in UNDERLYINGS:
        for mth in (0, 1, 2):
            m = (today.month - 1 + mth) % 12
            y = today.year + ((today.month - 1 + mth) // 12)
            sym = "%s%02d%sFUT" % (prefix, y % 100, MON[m])
            r = call(fy.history, {"symbol": sym, "resolution": "1", "date_format": "1",
                                  "range_from": (today - timedelta(days=30)).isoformat(),
                                  "range_to": today.isoformat(), "cont_flag": "1", "oi_flag": "1"})
            c = r.get("candles") or []
            ncol = len(c[0]) if c else 0
            log("  %-24s s=%s candles=%d columns_per_candle=%d first=%s last=%s code=%s msg=%s" % (
                sym, r.get("s"), len(c), ncol, hhmm(c[0][0]) if c else "-", hhmm(c[-1][0]) if c else "-",
                r.get("code", ""), r.get("message", "")))
    if failed:      # written to the summary file as well as the screen (futures lane review, 27 Dec)
        log("\nFAILED after retries (%d): %s -- re-run before loading" % (len(failed), ", ".join(failed)))
    with open(os.path.join(OUT, "fut_summary.txt"), "w") as f:
        f.write("\n".join(lines))
    log("\nsaved %s" % os.path.join(OUT, "fut_summary.txt"))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
