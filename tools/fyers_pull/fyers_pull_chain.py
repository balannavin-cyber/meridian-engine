"""Backfill the option chain gap from Fyers' expired F&O API: 3-minute bars with OI, full chain, nearest expiry.

For every trading day the 'nearest expiry' is the first option expiry on or after that day, so each expiry E is
pulled for the days (previous expiry, E] clipped to [START, END]. Every strike, CE and PE, one call per contract.

  python fyers_pull_chain.py --plan          # no history calls: shows expiries, contract counts, call estimate
  python fyers_pull_chain.py --test          # one NIFTY expiry only (~470 calls, a few minutes)
  python fyers_pull_chain.py                 # the full window, both indices, resumable (re-run to continue)

Output (no credentials in any file):
  fyers_chain_out/<UND>/<expiry>.csv.gz   underlying,expiry,strike,opt,ts_utc,open,high,low,close,volume,oi
  fyers_chain_out/<UND>/<expiry>.done     stats for a finished expiry (an expiry with .done is skipped on re-run)
  fyers_chain_out/chain_summary.txt       per expiry: contracts, contracts with data, rows, null OI, errors
  fyers_chain_out/chain_errors.csv        contracts that failed after retries
Bars starting at or after 15:30 IST are dropped (and counted): their content is not yet verified.
"""
raise SystemExit("fyers_pull_chain.py is retired (fix lane, 27 Dec 2026): use tools/fyers_pull/fyers_pull_chain_1m.py")  # 28 expiries, 0 failed contracts, loaded to fyers_chain_bars_3m
import csv, getpass, gzip, json, os, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta, date

IST = timezone(timedelta(hours=5, minutes=30))
START, END = "2026-06-01", "2026-08-28"     # gap is ~3 Jun..~21 Aug; the margin overlaps HOCS and OCS for validation
RESOLUTION = "3"
UNDERLYINGS = [("NIFTY", "NSE:NIFTY50-INDEX"), ("SENSEX", "BSE:SENSEX-INDEX")]
OUT = "fyers_chain_out"
AUDIT = "fyers_audit_out"                    # contracts_<UND>.json from the phase-1 audit is reused when present
WORKERS = 4
MIN_INTERVAL = 0.15                          # seconds between call starts, all workers together (~400 calls/min)
OPT_RE = re.compile(r"^(?:NSE|BSE):[A-Z]+(\d{2})(?:([A-Z]{3})|([1-9OND])(\d{2}))(\d+(?:\.\d+)?)(CE|PE)$")

_lock = threading.Lock()
_next = [0.0]
_consec = [0]


def throttle():
    with _lock:
        now = time.time()
        wait = _next[0] - now
        _next[0] = max(now, _next[0]) + MIN_INTERVAL
    if wait > 0:
        time.sleep(wait)


def call(fn, payload):
    r = {"s": "error", "code": "NONE", "message": ""}
    for attempt in range(4):
        throttle()
        try:
            r = fn(payload)
        except Exception as e:
            r = {"s": "error", "code": "EXC", "message": str(e)[:200]}
        if r.get("s") in ("ok", "no_data"):
            _consec[0] = 0
            return r
        _consec[0] += 1
        if _consec[0] >= 25:
            raise SystemExit("25 consecutive failed calls - stopping. Last: code=%s msg=%s" % (r.get("code"), r.get("message")))
        time.sleep(2.0 * (attempt + 1) * (3 if str(r.get("code")) in ("429", "-429") else 1))
    return r


def strike_of(sym):
    m = OPT_RE.match(sym)
    return (float(m.group(5)), m.group(6)) if m else (None, None)


def fmt_strike(x):
    return str(int(x)) if float(x).is_integer() else str(x)


def load_contracts(fy, name, idx, expiries):
    p = os.path.join(AUDIT, "contracts_%s.json" % name)
    have = json.load(open(p)) if os.path.exists(p) else {}
    for e in expiries:
        c = have.get(e)
        if c and "error" not in c and c.get("options"):
            continue
        r = call(fy.history_underlying_symbols, {"symbol": idx, "expiry_date": e})
        if r.get("s") == "ok":
            cc = r["data"]["contracts"]
            have[e] = {"futures": cc.get("futures", []), "options": cc.get("options", [])}
        else:
            have[e] = {"error": "code=%s msg=%s" % (r.get("code"), r.get("message"))}
    return have


def plan_for(fy, name, idx):
    z0 = date.fromisoformat(START) - timedelta(days=21)
    z1 = date.fromisoformat(END) + timedelta(days=21)
    r = call(fy.expiry_dates, {"symbol": idx, "range_from": z0.isoformat(), "range_to": z1.isoformat(), "date_format": "1"})
    if r.get("s") != "ok":
        raise SystemExit("%s expiry_dates failed: code=%s msg=%s" % (name, r.get("code"), r.get("message")))
    exp = sorted(set(r["data"]["expiry_dates"].get("options", [])))
    out = []
    for i, e in enumerate(exp):
        prev = date.fromisoformat(exp[i - 1]) if i else date.fromisoformat(START) - timedelta(days=1)
        a = max(prev + timedelta(days=1), date.fromisoformat(START))
        b = min(date.fromisoformat(e), date.fromisoformat(END))
        if a <= b:
            out.append((e, a.isoformat(), b.isoformat()))
    return out


def pull_expiry(fy, name, e, a, b, syms, errors):
    path = os.path.join(OUT, name, e + ".csv.gz")
    tmp = path + ".tmp"
    stats = {"contracts": len(syms), "with_data": 0, "rows": 0, "oi_null": 0, "dropped_after_1530": 0, "errors": 0}

    def one(sym):
        r = call(fy.fno_historical_data, {"symbol": sym, "resolution": RESOLUTION, "date_format": "1",
                                          "range_from": a, "range_to": b, "include_oi": "1"})
        return sym, r

    with gzip.open(tmp, "wt", newline="", encoding="utf-8") as f, ThreadPoolExecutor(WORKERS) as ex:
        w = csv.writer(f)
        w.writerow(["underlying", "expiry", "strike", "opt", "ts_utc", "open", "high", "low", "close", "volume", "oi"])
        for sym, r in ex.map(one, syms):
            if r.get("s") == "error":
                stats["errors"] += 1
                errors.append([name, e, sym, r.get("code"), r.get("message")])
                continue
            cands = r.get("candles") or []
            cols = r.get("columns")
            oi_i = cols.index("open_interest") if cols and "open_interest" in cols else 6
            strike, opt = strike_of(sym)
            n = 0
            for x in cands:
                ts = int(x[0])
                if datetime.fromtimestamp(ts, tz=IST).strftime("%H:%M") >= "15:30":
                    stats["dropped_after_1530"] += 1
                    continue
                oi = x[oi_i] if len(x) > oi_i else None
                if oi is None:
                    stats["oi_null"] += 1
                w.writerow([name, e, fmt_strike(strike), opt, datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
                            x[1], x[2], x[3], x[4], x[5], "" if oi is None else oi])
                n += 1
            stats["rows"] += n
            stats["with_data"] += 1 if n else 0
    os.replace(tmp, path)
    json.dump(stats, open(os.path.join(OUT, name, e + ".done"), "w"))
    return stats


def login():
    from urllib.parse import urlparse, parse_qs
    from fyers_apiv3 import fyersModel
    app_id = getpass.getpass("App ID: ").strip()
    secret = getpass.getpass("Secret ID: ").strip()
    s = fyersModel.SessionModel(client_id=app_id, secret_key=secret, redirect_uri="https://127.0.0.1/",
                                response_type="code", grant_type="authorization_code", state="chainpull")
    print("\nOpen this URL in Chrome, log in, copy the full address from the address bar:\n")
    print(s.generate_authcode())
    url = input("\nPaste the full redirected URL here: ").strip()
    s.set_token(parse_qs(urlparse(url).query)["auth_code"][0])
    tok = s.generate_token()
    if not tok.get("access_token"):
        raise SystemExit("token failed: code=%s msg=%s" % (tok.get("code"), tok.get("message")))
    return fyersModel.FyersModel(client_id=app_id, token=tok["access_token"], is_async=False, log_path="")


def run(fy, plan_only=False, test=False):
    os.makedirs(OUT, exist_ok=True)
    lines, errors = [], []

    def log(x=""):
        print(x); lines.append(str(x))

    log("window %s .. %s  resolution %s-min  workers %d" % (START, END, RESOLUTION, WORKERS))
    total_calls = 0
    for name, idx in UNDERLYINGS:
        if test and name != "NIFTY":
            continue
        os.makedirs(os.path.join(OUT, name), exist_ok=True)
        plan = plan_for(fy, name, idx)
        if test:
            plan = plan[len(plan) // 2:len(plan) // 2 + 1]
        contracts = load_contracts(fy, name, idx, [p[0] for p in plan])
        log("\n##### %s: %d expiries in window" % (name, len(plan)))
        for e, a, b in plan:
            c = contracts.get(e, {})
            syms = sorted(c.get("options", []), key=lambda s: (strike_of(s)[0] or 0, s)) if "error" not in c else []
            if "error" in c or not syms:
                log("%s  days %s..%s  NO CONTRACT LIST (%s)" % (e, a, b, c.get("error", "empty")))
                errors.append([name, e, "", "contract_list", c.get("error", "empty")])
                continue
            total_calls += len(syms)
            done = os.path.join(OUT, name, e + ".done")
            if plan_only:
                log("%s  days %s..%s  contracts %d" % (e, a, b, len(syms)))
                continue
            if os.path.exists(done):
                st = json.load(open(done)); log("%s  days %s..%s  already done: %s" % (e, a, b, st)); continue
            t0 = time.time()
            st = pull_expiry(fy, name, e, a, b, syms, errors)
            log("%s  days %s..%s  contracts %d  with_data %d  rows %d  oi_null %d  dropped>=15:30 %d  errors %d  (%.0fs)" % (
                e, a, b, st["contracts"], st["with_data"], st["rows"], st["oi_null"], st["dropped_after_1530"], st["errors"], time.time() - t0))
    log("\nhistory calls %s: %d (about %.0f min at the pacing used)" % ("planned" if plan_only else "made/planned", total_calls, total_calls * MIN_INTERVAL / 60))
    with open(os.path.join(OUT, "chain_errors.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["underlying", "expiry", "symbol", "code", "message"]); w.writerows(errors)
    open(os.path.join(OUT, "chain_summary.txt"), "w").write("\n".join(lines) + "\n")
    log("saved fyers_chain_out\\chain_summary.txt  (errors: %d, see chain_errors.csv)" % len(errors))


if __name__ == "__main__":
    run(login(), plan_only="--plan" in sys.argv, test="--test" in sys.argv)
