# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_probe_bse.py -->
"""Margin lane, Stage 0: are BSE's daily risk files fetchable by script?

Run on Local (PowerShell):  python -I margin_probe_bse.py
For each weekday from 24 Aug to 15 Dec 2026 it asks the server for the
beginning-of-day (-00), last intraday (-04) and final (-FINAL) file at the
address Chrome downloaded from (www.bseindia.com/bsedata/Risk_Automate/, read
from the downloaded file's Zone.Identifier on 16 Dec 2026). The site's bot
filter admits a request only with the risk-parameter page as Referer.
It asks for the headers only (HEAD, or a 1-byte range), so nothing large is
downloaded. A holiday gives "not found" like a missing file; the feasibility
page separates them using the exchange holiday list.
Reads no prices, so Q1-R is untouched. Standard library only, no login.
"""
import csv, datetime as dt, time, urllib.request, urllib.error, sys

START, END = dt.date(2026, 8, 24), dt.date(2026, 12, 15)
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
BASE = "https://www.bseindia.com/bsedata/Risk_Automate/BSERISK{ymd}-{part}.ZIP"
REFERER = "https://www.bseindia.com/markets/derivatives/derireports/riskparameternew"
CANDIDATES = [("bsedata", "00"), ("bsedata", "04"), ("bsedata", "FINAL")]

def probe(url):
    hdrs = {"User-Agent": UA, "Referer": REFERER, "Accept": "*/*"}
    for method, extra in (("HEAD", {}), ("GET", {"Range": "bytes=0-0"})):
        req = urllib.request.Request(url, method=method, headers={**hdrs, **extra})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                size = r.headers.get("Content-Length", "")
                cr = r.headers.get("Content-Range", "")
                if cr and "/" in cr:
                    size = cr.split("/")[-1]
                return r.status, size, method, ""
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (403, 405, 501):
                continue  # try the ranged GET before giving up
            return e.code, "", method, ""
        except Exception as e:
            return -1, "", method, type(e).__name__
    return -1, "", "GET", "both methods refused"

def main():
    out = f"margin_probe_bse_{dt.date.today():%Y-%m-%d}.csv"
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "weekday", "folder", "part", "url", "status", "bytes", "method", "error"])
        d = START
        while d <= END:
            if d.weekday() < 5:
                for folder, part in CANDIDATES:
                    url = BASE.format(ymd=d.strftime("%Y%m%d"), part=part)
                    st, n, m, err = probe(url)
                    w.writerow([d.isoformat(), d.strftime("%a"), folder, part, url, st, n, m, err])
                    time.sleep(0.4)
            d += dt.timedelta(days=1)
    rows = list(csv.DictReader(open(out)))
    for folder, part in CANDIDATES:
        r = [x for x in rows if x["folder"] == folder and x["part"] == part]
        ok = [x for x in r if x["status"] in ("200", "206")]
        miss = [x["date"] for x in r if x["status"] not in ("200", "206")]
        sizes = [int(x["bytes"]) for x in ok if x["bytes"].isdigit()]
        rng = f"{min(sizes)}-{max(sizes)} bytes" if sizes else "size n/a"
        print(f"{folder}/{part:5s} {len(ok):3d}/{len(r)} found  {rng}")
        if 0 < len(miss) <= 10:
            print("   missing:", ", ".join(miss))
        elif miss:
            codes = sorted({x['status'] for x in r if x['status'] not in ('200', '206')})
            print(f"   {len(miss)} missing; status codes seen: {', '.join(codes)}")
    print("written:", out)

if __name__ == "__main__":
    main()
