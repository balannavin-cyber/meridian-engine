# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_fetch_nse.py -->
"""Margin lane: download NSE SPAN risk files for 24 Aug to 15 Dec 2026.

Run on Local (PowerShell):  python -I margin_fetch_nse.py
Saves the overnight file (i1, created the evening before; what a broker uses
before the open) and the end-of-day file (s) for every trading day into
C:\\GammaEnginePython\\margin_data\\nse\\. Addresses as proven by
margin_probe_nse.py on 16 Dec 2026. A 404 on a weekday is expected only on the
5 exchange holidays; any other is reported. Skips files already present.
Checks each file is a real ZIP. Writes margin_fetch_nse_log.csv in that folder.
Standard library only, no login. Reads no prices (Q1-R untouched).
"""
import csv, datetime as dt, os, time, urllib.request, urllib.error

OUT = r"C:\GammaEnginePython\margin_data\nse"
START, END = dt.date(2026, 8, 24), dt.date(2026, 12, 15)
HOLIDAYS = {dt.date(2026, 9, 14), dt.date(2026, 10, 2), dt.date(2026, 10, 20),
            dt.date(2026, 11, 10), dt.date(2026, 11, 24)}
URL = "https://nsearchives.nseindia.com/archives/nsccl/span/nsccl.{ymd}.{kind}.zip"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

def fetch(url):
    for t in range(1, 4):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*",
                                                   "Referer": "https://www.nseindia.com/"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return "200", r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return "404", None
            if t == 3: return str(e.code), None
        except Exception as e:
            if t == 3: return type(e).__name__, None
        time.sleep(10 * t)
    return "failed", None

def main():
    os.makedirs(OUT, exist_ok=True)
    log, d = [], START
    while d <= END:
        if d.weekday() < 5:
            ymd = d.strftime("%Y%m%d")
            for kind in ("i1", "s"):
                name = f"nsccl.{ymd}.{kind}.zip"
                path = os.path.join(OUT, name)
                if os.path.exists(path) and open(path, "rb").read(2) == b"PK":
                    st, n = "already here", os.path.getsize(path)
                else:
                    st, data = fetch(URL.format(ymd=ymd, kind=kind))
                    n = 0
                    if data is not None:
                        if data[:2] == b"PK":
                            open(path, "wb").write(data); n = len(data)
                        else:
                            st = "not a zip"
                    time.sleep(0.5)
                note = "holiday" if d in HOLIDAYS else ""
                log.append([d.isoformat(), kind, name, st, n, note])
                print(d.isoformat(), kind, st, n, note)
        d += dt.timedelta(days=1)
    with open(os.path.join(OUT, "margin_fetch_nse_log.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "kind", "file", "status", "bytes", "note"]); w.writerows(log)
    ok = [x for x in log if x[3] in ("200", "already here")]
    bad = [f"{x[0]} {x[1]} {x[3]}" for x in log if x[3] not in ("200", "already here") and x[5] != "holiday"]
    hol_ok = [x for x in log if x[5] == "holiday" and x[3] in ("200", "already here")]
    print(f"saved {len(ok)} files (expected 154); unexpected gaps: {', '.join(bad) or 'none'}")
    if hol_ok:
        print("note: files found on holidays:", ", ".join(f"{x[0]} {x[1]}" for x in hol_ok))

if __name__ == "__main__":
    main()
