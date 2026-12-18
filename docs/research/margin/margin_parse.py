# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_parse.py -->
"""Margin lane, Stage 1: parse SPAN XML 4.00 risk files into compact JSON.

Keeps only NIFTY and SENSEX index options, from both clearing corporations'
files (each file carries both indices under interoperable clearing):
  NSE file: products NIFTY / SENSEX, ccDef NIFTY / SENSEX
  BSE file: products NFTYOPT / BSXOPT, ccDef NFTY / BSX
For each (file, index) it writes one gzip JSON:
  margin_data/parsed/<exch>/<INDEX>_<YYYYMMDD>_<kind>.json.gz
holding: scan-point definitions (16 scenarios + weights), the underlying price,
the index futures (expiry, price; the near-month price is the ELM base),
every expiry series (expiry, time, volatility, price scan, vol scan) with every
option (type, strike, price, delta, 16 risk-array values, composite delta),
and the ccDef rules (spread list in priority order, short-option minimum,
tiers). Data files only: nothing here is written into a note (Q1-R).

Usage (Local PowerShell):
  python -I margin_parse.py <file.zip> [...]          parse given files
  python -I margin_parse.py --all                      parse every file in margin_data
  python -I margin_parse.py --check <file.zip>         parse + print structural checks
Standard library only.
"""
import sys, os, io, re, json, gzip, zipfile, glob, math
import xml.etree.ElementTree as ET

ROOT = r"C:\GammaEnginePython\margin_data"
TARGETS = {  # exchange tag in file -> {product pfCode: (INDEX, ccDef code)}
    "NSE": {"NIFTY": ("NIFTY", "NIFTY"), "SENSEX": ("SENSEX", "SENSEX")},
    "BSE": {"NFTYOPT": ("NIFTY", "NFTY"), "BSXOPT": ("SENSEX", "BSX")},
}

FUT_CODE = {  # option pfCode -> futures pfCode, used only if futPf has no undPf link
    "NSE": {"NIFTY": "NIFTY", "SENSEX": "SENSEX"},
    "BSE": {"NFTYOPT": "NFTYFUT", "BSXOPT": "BSXFUT"},
}

def f(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default

def obj(el):
    """Small element -> nested dict/list (repeated tags become lists)."""
    kids = list(el)
    if not kids:
        return (el.text or "").strip()
    out = {}
    for k in kids:
        v = obj(k)
        if k.tag in out:
            if not isinstance(out[k.tag], list):
                out[k.tag] = [out[k.tag]]
            out[k.tag].append(v)
        else:
            out[k.tag] = v
    return out

def file_meta(path):
    name = os.path.basename(path)
    m = re.match(r"nsccl\.(\d{8})\.(s|i1)\.zip$", name, re.I)
    if m:
        return "nse", m.group(1), {"s": "eod", "i1": "bod"}[m.group(2).lower()]
    m = re.match(r"BSERISK(\d{8})-(00|01|02|03|04|FINAL)\.ZIP$", name, re.I)
    if m:
        part = m.group(2).upper()
        return "bse", m.group(1), {"00": "bod", "FINAL": "eod"}.get(part, "i" + part)
    raise ValueError(f"unrecognised file name: {name}")

def open_inner(path):
    z = zipfile.ZipFile(path)
    names = [n for n in z.namelist() if n.lower().endswith((".xml", ".spn"))]
    if len(names) != 1:
        raise ValueError(f"{path}: expected one xml/spn inside, found {names}")
    return io.BytesIO(z.read(names[0])), names[0]

def parse(path):
    exch_dir, ymd, kind = file_meta(path)
    fh, inner = open_inner(path)
    stack, header = [], {}
    point_def = None
    exch_tag = None
    products = {}      # pfCode -> dict
    und_ids = {}       # pfCode -> (exch, pfId) of underlying
    phy_price = {}     # (exch, pfId) -> price
    fut_prices = {}    # (exch, pfId) of underlying -> [{"pe", "p"}]
    fut_by_code = {}   # futures pfCode -> [{"pe", "p"}]  (fallback if no undPf link)
    ccdefs = {}        # cc code -> dict
    for ev, el in ET.iterparse(fh, events=("start", "end")):
        if ev == "start":
            stack.append(el.tag)
            continue
        tag = el.tag
        parent = stack[-2] if len(stack) > 1 else ""
        if tag in ("created", "fileFormat") and parent == "spanFile":
            header[tag] = (el.text or "").strip()
        elif tag in ("date", "isSetl", "run", "time", "setlQualifier") and parent == "pointInTime":
            header["pit_" + tag] = (el.text or "").strip()
        elif tag == "exch" and parent == "exchange":
            exch_tag = (el.text or "").strip()
        elif tag == "pointDef":
            point_def = obj(el)
            el.clear()
        elif tag == "phyPf":
            pid = (el.findtext("pfId") or "").strip()
            phy = el.find("phy")
            if phy is not None:
                phy_price[(exch_tag, pid)] = f(phy.findtext("p"))
            el.clear()
        elif tag == "futPf":
            futs = [{"pe": (fu.findtext("pe") or "").strip(), "p": f(fu.findtext("p"))}
                    for fu in el.findall("fut")]
            fut_by_code.setdefault((exch_tag, (el.findtext("pfCode") or "").strip()), []).extend(futs)
            und = el.find("undPf")
            if und is not None:
                key = ((und.findtext("exch") or "").strip(), (und.findtext("pfId") or "").strip())
                fut_prices.setdefault(key, []).extend(futs)
            el.clear()
        elif tag == "oopPf":
            code = (el.findtext("pfCode") or "").strip()
            if exch_tag in TARGETS and code in TARGETS[exch_tag]:
                und = el.find("undPf")
                und_ids[code] = ((und.findtext("exch") or "").strip(), (und.findtext("pfId") or "").strip()) if und is not None else None
                series = []
                for s in el.findall("series"):
                    sr = s.find("scanRate")
                    opts = []
                    for o in s.findall("opt"):
                        ra = o.find("ra")
                        arr = [f(a.text) for a in ra.findall("a")] if ra is not None else []
                        opts.append({
                            "cId": (o.findtext("cId") or "").strip(),
                            "o": (o.findtext("o") or "").strip(),
                            "k": f(o.findtext("k")),
                            "p": f(o.findtext("p")),
                            "d": f(o.findtext("d")),
                            "ra": arr,
                            "ra_d": f(ra.findtext("d")) if ra is not None else None,
                        })
                    series.append({
                        "pe": (s.findtext("pe") or "").strip(),
                        "setlDate": (s.findtext("setlDate") or "").strip(),
                        "t": f(s.findtext("t")),
                        "v": f(s.findtext("v")),
                        "cvf": f(s.findtext("cvf"), 1.0),
                        "priceScan": f(sr.findtext("priceScan")) if sr is not None else None,
                        "volScan": f(sr.findtext("volScan")) if sr is not None else None,
                        "opts": opts,
                    })
                products[code] = {
                    "pfId": (el.findtext("pfId") or "").strip(),
                    "name": (el.findtext("name") or "").strip(),
                    "cvf": f(el.findtext("cvf"), 1.0),
                    "exercise": (el.findtext("exercise") or "").strip(),
                    "series": series,
                }
            el.clear()
        elif tag == "ccDef":
            cc = (el.findtext("cc") or "").strip()
            wanted = {t[1] for t in TARGETS.get(exch_tag, {}).values()}
            if cc in wanted:
                d = obj(el)
                spreads = d.get("dSpread", [])
                if isinstance(spreads, dict):
                    spreads = [spreads]
                d["dSpread"] = [{
                    "spread": int(sp["spread"]),
                    "chargeMeth": sp.get("chargeMeth"),
                    "rate": f(sp["rate"]["val"]) if isinstance(sp.get("rate"), dict) else None,
                    "legs": [{"pe": lg["pe"], "rs": lg["rs"], "i": f(lg["i"])} for lg in
                             (sp["pLeg"] if isinstance(sp["pLeg"], list) else [sp["pLeg"]])],
                } for sp in spreads]
                ccdefs[cc] = d
            el.clear()
        elif not any(a in ("oopPf", "ccDef", "phyPf", "futPf", "pointDef") for a in stack[:-1]) and tag not in ("spanFile", "pointInTime", "clearingOrg", "exchange"):
            el.clear()
        stack.pop()
    out = []
    for code, (index, cc) in TARGETS.get(exch_tag, {}).items():
        if code not in products:
            raise ValueError(f"{path}: product {code} not found")
        if cc not in ccdefs:
            raise ValueError(f"{path}: ccDef {cc} not found")
        und = und_ids.get(code)
        futs = fut_prices.get(und, []) if und else []
        if not futs:
            futs = fut_by_code.get((exch_tag, FUT_CODE[exch_tag][code]), [])
        rec = {
            "source_file": os.path.basename(path), "inner_file": inner,
            "exchange_file": exch_dir, "kind": kind, "date": ymd, "index": index,
            "header": header, "point_def": point_def,
            "underlying_price": phy_price.get(und) if und else None,
            "futures": sorted(futs, key=lambda x: x["pe"]),
            "product": products[code], "ccdef": ccdefs[cc],
        }
        out.append(rec)
    return out

def _out_path(path):
    """Parsed path for the NIFTY record of a source file (both indices are written together)."""
    exch_dir, ymd, kind = file_meta(path)
    return os.path.join(ROOT, "parsed", exch_dir, f"NIFTY_{ymd}_{kind}.json.gz")

def write(recs):
    paths = []
    for r in recs:
        d = os.path.join(ROOT, "parsed", r["exchange_file"])
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, f'{r["index"]}_{r["date"]}_{r["kind"]}.json.gz')
        with gzip.open(p, "wt", encoding="utf-8") as fh:
            json.dump(r, fh, separators=(",", ":"))
        paths.append(p)
    return paths

def check(recs):
    """Structural checks only; prints no price and no index level (Q1-R)."""
    ok = True
    for r in recs:
        pr, cc = r["product"], r["ccdef"]
        n_opt = sum(len(s["opts"]) for s in pr["series"])
        bad_ra = sum(1 for s in pr["series"] for o in s["opts"] if len(o["ra"]) != 16)
        pts = r["point_def"].get("scanPointDef", []) if isinstance(r["point_def"], dict) else []
        pts = [p for p in (pts if isinstance(pts, list) else [pts]) if isinstance(p, dict) and p.get("point")]
        print(f'{r["exchange_file"]} {r["index"]} {r["date"]} {r["kind"]}: '
              f'{len(pr["series"])} expiries, {n_opt} options, {bad_ra} without 16 values, '
              f'{len(pts)} scan points, {len(cc["dSpread"])} spreads, '
              f'underlying price {"present" if r["underlying_price"] else "MISSING"}, '
              f'{len(r.get("futures") or [])} futures')
        if bad_ra or len(pts) != 16 or not r["underlying_price"] or not r.get("futures"):
            ok = False
        # SPAN identity on deep in-the-money calls (delta ~ 1): scenarios 15/16
        # should be +/- (extreme multiple x price scan x cover fraction), and
        # scenarios 3..14 +/- 1/3, 2/3, 3/3 of the scan. Report the worst ratio only.
        worst = 0.0
        for s in pr["series"]:
            ps = s["priceScan"]
            for o in s["opts"]:
                if o["o"] == "C" and o["d"] and o["d"] > 0.999 and len(o["ra"]) == 16 and ps:
                    up3 = -o["ra"][2]  # scenario 3: price up 1/3 (loss negative for long call)
                    worst = max(worst, abs(up3 / (ps / 3) - 1))
        print(f'   deep ITM call check, scenario 3 vs scan/3: worst relative gap {worst:.4f}')
        if worst > 0.02:
            ok = False
    print("CHECK", "PASS" if ok else "FAIL")
    return ok

def main(argv):
    if not argv:
        print(__doc__); return
    if argv[0] == "--all":
        files = sorted(glob.glob(os.path.join(ROOT, "nse", "nsccl.*.zip")) +
                       glob.glob(os.path.join(ROOT, "bse", "BSERISK*-*.ZIP")))
        files = [p for p in files if not os.path.exists(_out_path(p))] if "--new" in argv else files
        done = 0
        for p in files:
            try:
                write(parse(p)); done += 1
                print("parsed", os.path.basename(p))
            except Exception as e:
                print("FAILED", os.path.basename(p), type(e).__name__, e)
        print(f"parsed {done} of {len(files)} files")
        return
    if argv[0] == "--check":
        for p in argv[1:]:
            recs = parse(p); check(recs); write(recs)
        return
    for p in argv:
        print(write(parse(p)))

if __name__ == "__main__":
    main(sys.argv[1:])
