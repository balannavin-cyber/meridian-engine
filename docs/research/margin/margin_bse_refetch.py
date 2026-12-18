# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_bse_refetch.py -->
"""Margin lane: refetch the BSE files the console run could not get.

Run on Local (PowerShell), in Downloads:  python -I margin_bse_refetch.py
Reads margin_bse_fetch_log.csv (written by margin_bse_console_fetch.js) and,
for every bod/final row whose status is not 200, downloads the same file from
www.bseindia.com/bsedata/Risk_Automate/ with browser headers and the
risk-parameter page as Referer. Slow on purpose; on 406 it waits and retries.
Skips files already in Downloads. Checks each is a real ZIP.
Writes margin_bse_refetch_log.csv. No login. Reads no prices (Q1-R untouched).
"""
import csv, os, time, urllib.request, urllib.error, datetime as dt

FILES = "https://www.bseindia.com/bsedata/Risk_Automate/"
HDRS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Referer": "https://www.bseindia.com/markets/derivatives/derireports/riskparameternew",
    "Accept": "*/*",
}

def fetch(name):
    for t in range(1, 6):
        req = urllib.request.Request(FILES + name, headers=HDRS)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if data[:2] != b"PK":
                return "not a zip", len(data), None
            return "200", len(data), data
        except urllib.error.HTTPError as e:
            if e.code in (403, 406):
                wait = 60 * t
                print(f"  blocked {e.code}, waiting {wait} s (try {t}/5)")
                time.sleep(wait); continue
            if e.code == 404 and t < 3:
                time.sleep(20); continue  # 404s were inconsistent; try again
            return str(e.code), 0, None
        except Exception as e:
            if t == 5: return type(e).__name__, 0, None
            time.sleep(15)
    return "blocked", 0, None

def main():
    rows = list(csv.DictReader(open("margin_bse_fetch_log.csv")))
    todo = [r for r in rows if r["kind"] in ("bod", "final") and r["status"] != "200"]
    print(f"{len(todo)} files to refetch")
    out = []
    for r in todo:
        name = r["file"]
        if os.path.exists(name) and open(name, "rb").read(2) == b"PK":
            st, n = "already here", os.path.getsize(name)
        else:
            st, n, data = fetch(name)
            if data:
                open(name, "wb").write(data)
        print(r["date"], r["kind"], name, st, n)
        out.append({**r, "refetch_status": st, "refetch_bytes": n})
        time.sleep(5)
    with open("margin_bse_refetch_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ["date"])
        w.writeheader(); w.writerows(out)
    good = sum(1 for x in out if x["refetch_status"] in ("200", "already here"))
    print(f"recovered {good} of {len(out)}; still missing:",
          ", ".join(f'{x["date"]} {x["kind"]}' for x in out if x["refetch_status"] not in ("200", "already here")) or "none")

if __name__ == "__main__":
    main()
