# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_probe_nse.py -->
"""Margin lane, Stage 0: does NSE publish its daily risk files publicly?

Run on Local (PowerShell):  python -I margin_probe_nse.py
It downloads nothing to keep. For each weekday from 24 Aug to 15 Dec 2026 and
each candidate address, it records the HTTP status and the size. A holiday
returns 404 like a missing file; the feasibility page separates them against
the exchange holiday list.

The candidate addresses are hypotheses to test, not known facts.
It reads no prices, so Q1-R is not touched.
Standard library only, no login, no credentials.
"""
import csv, datetime as dt, time, urllib.request, urllib.error, http.cookiejar, sys

START, END = dt.date(2026, 8, 24), dt.date(2026, 12, 15)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

CANDIDATES = {
    "span_eod_zip":  "https://nsearchives.nseindia.com/archives/nsccl/span/nsccl.{ymd}.s.zip",
    "span_bod_zip":  "https://nsearchives.nseindia.com/archives/nsccl/span/nsccl.{ymd}.i1.zip",
    "elm_ael_csv":   "https://nsearchives.nseindia.com/archives/exp_lim/ael_{dmy}.csv",
    "elm_contracts": "https://nsearchives.nseindia.com/content/nsccl/F_AEL_OPT_CONTRACTS_{dmy}.csv",
}

def opener():
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = [("User-Agent", UA), ("Accept", "*/*"),
                     ("Referer", "https://www.nseindia.com/")]
    try:  # NSE sets cookies on its home page; archives may need them
        op.open("https://www.nseindia.com/", timeout=20).read(1)
    except Exception as e:
        print("warn: home page cookie fetch failed:", e, file=sys.stderr)
    return op

def probe(op, url):
    req = urllib.request.Request(url, method="GET")
    try:
        with op.open(req, timeout=30) as r:
            n = len(r.read())
            return r.status, n, ""
    except urllib.error.HTTPError as e:
        return e.code, 0, ""
    except Exception as e:
        return -1, 0, type(e).__name__

def main():
    op = opener()
    out = f"margin_probe_nse_{dt.date.today():%Y-%m-%d}.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "weekday", "candidate", "url", "status", "bytes", "error"])
        d = START
        while d <= END:
            if d.weekday() < 5:
                for name, pat in CANDIDATES.items():
                    url = pat.format(ymd=d.strftime("%Y%m%d"), dmy=d.strftime("%d%m%Y"))
                    st, n, err = probe(op, url)
                    w.writerow([d.isoformat(), d.strftime("%a"), name, url, st, n, err])
                    time.sleep(0.4)  # be polite to the exchange
            d += dt.timedelta(days=1)
    # summary per candidate
    rows = list(csv.DictReader(open(out)))
    for name in CANDIDATES:
        r = [x for x in rows if x["candidate"] == name]
        ok = [x for x in r if x["status"] == "200" and int(x["bytes"]) > 0]
        first = ok[0]["date"] if ok else "-"
        last = ok[-1]["date"] if ok else "-"
        print(f"{name:14s} {len(ok):3d}/{len(r)} weekdays found  first {first}  last {last}")
    print("written:", out)

if __name__ == "__main__":
    main()
