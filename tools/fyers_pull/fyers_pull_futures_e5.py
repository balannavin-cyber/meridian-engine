"""
fyers_pull_futures_e5.py -- FOI lane E5, 2026-12-08. Laptop only (C:\\fyers_test). Reads the token saved by fyers_login.py.

Pulls 1-minute bars with OI for the NIFTY and SENSEX monthly futures that the existing table
fyers_futures_bars_1m does not yet cover:
  - EXPIRED since the last pull (expiry 2026-11-17 .. yesterday): via fno_historical_data (expired API),
    the last ~200 days of each contract's life, in two <=100-day chunks.
  - LIVE now (near, next, far): via the regular history API with oi_flag and cont_flag 0 (the
    contract itself, NOT a continuous series), from LIVE_FROM to today, in <=100-day chunks.
    A first bar earlier than the contract could have been listed is a red flag; the summary prints it.
Writes the same CSV format as fyers_pull_futures.py, into a NEW folder so the old files are untouched:
  fyers_futures_out_e5/fut_<UND>_1m.csv   underlying,symbol,expiry,ts_utc,ts_ist,open,high,low,close,volume,oi
  fyers_futures_out_e5/fut_summary.txt
No credentials are printed or written (the token is read from fyers_access_token.txt).
"""
import csv, os, sys, time
from datetime import datetime, timezone, timedelta, date

IST = timezone(timedelta(hours=5, minutes=30))
EXPIRED_FROM = "2026-11-17"            # the previous pull ran to expiries <= 2026-11-16
LIVE_FROM = date(2026, 6, 1)           # far enough back to cover each live contract's whole listed life
UNDERLYINGS = [("NIFTY", "NSE:NIFTY50-INDEX", "NSE:NIFTY"), ("SENSEX", "BSE:SENSEX-INDEX", "BSE:SENSEX")]
MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
OUT = "fyers_futures_out_e5"
# Live contracts as captured by futures_oi_1m on 2026-12-08 (the expired-data expiry list may not include future expiries).
LIVE_KNOWN = {"NIFTY": ["2026-12-29", "2027-01-25", "2027-02-23"], "SENSEX": ["2026-12-31", "2027-01-28", "2027-02-25"]}
SLEEP = 0.25


def _read(name):
    with open(name) as f:
        return f.read().strip()


def call(fn, payload):
    r = {}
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


def hhmm(ts):
    return datetime.fromtimestamp(ts, tz=IST).strftime("%Y-%m-%d %H:%M")


def fut_symbol(prefix, expiry):
    d = date.fromisoformat(expiry)
    return "%s%02d%sFUT" % (prefix, d.year % 100, MON[d.month - 1])


def dedupe(candles):
    seen, out = set(), []
    for c in sorted(candles, key=lambda x: x[0]):
        if c[0] not in seen:
            seen.add(c[0]); out.append(c)
    return out


def pull_expired(fy, sym, expiry):
    end = date.fromisoformat(expiry)
    chunks = [(end - timedelta(days=199), end - timedelta(days=100)), (end - timedelta(days=99), end)]
    candles, cols, errs = [], None, []
    for a, b in chunks:
        r = call(fy.fno_historical_data, {"symbol": sym, "resolution": "1", "date_format": "1",
                                          "range_from": a.isoformat(), "range_to": b.isoformat(), "include_oi": "1"})
        if r.get("s") == "error":
            errs.append("%s..%s code=%s msg=%s" % (a, b, r.get("code"), r.get("message"))); continue
        cols = cols or r.get("columns")
        candles += r.get("candles") or []
    return dedupe(candles), cols, errs


def pull_live(fy, sym):
    today = date.today()
    a, candles, errs = LIVE_FROM, [], []
    while a <= today:
        b = min(a + timedelta(days=99), today)
        r = call(fy.history, {"symbol": sym, "resolution": "1", "date_format": "1",
                              "range_from": a.isoformat(), "range_to": b.isoformat(), "cont_flag": "0", "oi_flag": "1"})
        if r.get("s") == "error":
            errs.append("%s..%s code=%s msg=%s" % (a, b, r.get("code"), r.get("message")))
        else:
            candles += r.get("candles") or []
        a = b + timedelta(days=1)
    return dedupe(candles), None, errs


def main():
    from fyers_apiv3 import fyersModel
    app_id, token = _read("fyers_app_id.txt"), _read("fyers_access_token.txt")
    fy = fyersModel.FyersModel(client_id=app_id, token=token, is_async=False, log_path="")
    os.makedirs(OUT, exist_ok=True)
    lines = []
    failed = []     # fix lane FIX1, 27 Dec: anything still failing after the retries makes the run exit 1

    def log(x=""):
        print(x); lines.append(str(x))

    today = date.today()
    for name, idx, prefix in UNDERLYINGS:
        # expired-data API: range must end in the past (a future range_to gave code -50 on 8 Dec)
        r = call(fy.expiry_dates, {"symbol": idx, "range_from": EXPIRED_FROM,
                                   "range_to": (today - timedelta(days=1)).isoformat(), "date_format": "1"})
        api = set()
        if r.get("s") == "ok":
            api = set(r["data"]["expiry_dates"].get("futures", []))
        else:
            log("%s expiry_dates failed: code=%s msg=%s (continuing with the known live contracts)" % (name, r.get("code"), r.get("message")))
            failed.append("%s expiry list" % name)
        exps = sorted(api | set(LIVE_KNOWN[name]))
        log("\n##### %s futures expiries from %s: %s" % (name, EXPIRED_FROM, exps))
        path = os.path.join(OUT, "fut_%s_1m.csv" % name)
        total = 0
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["underlying", "symbol", "expiry", "ts_utc", "ts_ist", "open", "high", "low", "close", "volume", "oi"])
            for e in exps:
                expired = date.fromisoformat(e) < today
                sym = fut_symbol(prefix, e)
                how = "expired-api" if expired else "history-api"
                candles, cols, errs = pull_expired(fy, sym, e) if expired else pull_live(fy, sym)
                oi_i = cols.index("open_interest") if cols and "open_interest" in cols else 6
                nulls = sum(1 for x in candles if len(x) <= oi_i or x[oi_i] is None)
                for x in candles:
                    ts = int(x[0])
                    w.writerow([name, sym, e, datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                                hhmm(ts), x[1], x[2], x[3], x[4], x[5], x[oi_i] if len(x) > oi_i else ""])
                total += len(candles)
                if errs:
                    failed.append(sym)
                days = sorted({hhmm(x[0])[:10] for x in candles})
                late = sum(1 for x in candles if hhmm(x[0])[11:] >= "15:30")
                log("%s %-22s [%s] bars=%6d sessions=%3d first=%s last=%s oi_null=%d bars>=15:30=%d%s" % (
                    e, sym, how, len(candles), len(days), hhmm(candles[0][0]) if candles else "-",
                    hhmm(candles[-1][0]) if candles else "-", nulls, late, ("  ERR " + "; ".join(errs)) if errs else ""))
        log("%s total rows written: %d -> %s" % (name, total, path))
    if failed:      # written to the summary file as well as the screen (futures lane review, 27 Dec)
        log("\nFAILED after retries (%d): %s -- re-run before loading" % (len(failed), ", ".join(failed)))
    with open(os.path.join(OUT, "fut_summary.txt"), "w") as f:
        f.write("\n".join(lines))
    log("\nsaved %s" % os.path.join(OUT, "fut_summary.txt"))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
