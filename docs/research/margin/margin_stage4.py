# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_stage4.py -->
"""Margin lane, Stage 4: exchange margin history for the LIFE-1 positions.

Run on Local (PowerShell), from the folder holding margin_calc.py:
  python -I margin_stage4.py <positions.csv> [--out <folder>]

Input: replay_positions_life1_2026-12-17.csv from the engine. It has 184 rows
and these columns: campaign, index, expiry, side, opt_type, short_strike,
long_strike, lot_size, open_ts, close_ts. It holds no prices.

Reads the parsed NSE Clearing files (operator ruling 17 Dec 2026: NSE's file
for both indices) from margin_data\\parsed\\nse\\:
  <INDEX>_<YYYYMMDD>_bod.json.gz   beginning of day (i1): what a broker blocks
  <INDEX>_<YYYYMMDD>_eod.json.gz   end of day (s): the exchange's overnight view.
      Contracts expiring that day are not in it and carry nothing overnight:
      their end-of-day cell is NOT_CARRIED_EXPIRED_TODAY, and a book's
      end-of-day figure on an expiry day covers only the positions still open.

Writes CSVs to margin_data\\stage4\\ (Local only, outside git).

| Level | Day rows | Summary |
|---|---|---|
| 1, each spread | L1_position_days.csv | L1_position_summary.csv |
| 2, put + call opened together (same index, expiry, sessions left) | L2_pair_days.csv | L2_pair_summary.csv |
| 3, every open position of an index on a day, as one portfolio | L3_book_days.csv | (none) |

stage4_report.txt holds row counts and every day that could not be
computed, with its reason.

Figures: exchange margin only (SPAN requirement + ELM). No premium payable,
no option price, no index or futures price is written.

The days held run from the open date to the close date, both included. These
are trading days: weekdays less the exchange holidays below. A day with no
file is a row marked MISSING_FILE, never filled in.

Summary figures are taken from the beginning-of-day column:
  open-day margin, peak and the day it fell on, average over days held,
  expiry-day margin, and rupee-days (the sum over days held).
The end-of-day peak is given beside them.

Q1-R guard: no day after NIFTY 23 Nov 2026 or SENSEX 26 Nov 2026 is
computed. Such a day stops the run (engine, 17 Dec, section 3).
"""
import csv, gzip, json, os, sys, datetime as dt
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import margin_calc as mc

ROOT = r"C:\GammaEnginePython\margin_data"
HOLIDAYS = {"20260914", "20261002", "20261020", "20261110", "20261124"}   # weekday holidays, feasibility page
LAST_DAY = {"NIFTY": "20261123", "SENSEX": "20261126"}                     # Q1-R: engine 17 Dec, section 3
COLS = ["campaign", "index", "expiry", "side", "opt_type", "short_strike", "long_strike",
        "lot_size", "open_ts", "close_ts"]


class Stage4Error(ValueError):
    pass


def ymd(ts):
    """'2026-08-26 10:00:00' / '2026-08-26T10:00:00+05:30' / '20260826' -> '20260826'."""
    s = ts.strip()
    if len(s) >= 10 and s[4] == "-" and s[7] == "-":
        return s[0:4] + s[5:7] + s[8:10]
    if len(s) >= 8 and s[:8].isdigit():
        return s[:8]
    raise Stage4Error(f"cannot read a date from {ts!r}")


def trading_days(first, last, holidays=HOLIDAYS):
    d = dt.date(int(first[:4]), int(first[4:6]), int(first[6:]))
    end = dt.date(int(last[:4]), int(last[4:6]), int(last[6:]))
    out = []
    while d <= end:
        s = d.strftime("%Y%m%d")
        if d.weekday() < 5 and s not in holidays:
            out.append(s)
        d += dt.timedelta(days=1)
    return out


def read_positions(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise Stage4Error("no positions in file")
    missing = [c for c in COLS if c not in rows[0]]
    if missing:
        raise Stage4Error(f"columns missing: {missing}")
    out = []
    for r in rows:
        typ = {"PE": "P", "CE": "C"}.get(r["opt_type"].strip().upper())
        if typ is None:
            raise Stage4Error(f"{r['campaign']}: opt_type {r['opt_type']!r}")
        p = {
            "campaign": r["campaign"].strip(), "index": r["index"].strip().upper(),
            "expiry": ymd(r["expiry"]), "side": r["side"].strip().upper(), "type": typ,
            "short": float(r["short_strike"]), "long": float(r["long_strike"]),
            "lot": int(float(r["lot_size"])),
            "open": ymd(r["open_ts"]), "close": ymd(r["close_ts"]),
        }
        p["sessions_left"] = p["campaign"].rsplit("-", 1)[-1]
        if p["close"] < p["open"]:
            raise Stage4Error(f"{p['campaign']}: close before open")
        if p["close"] > LAST_DAY[p["index"]]:
            raise Stage4Error(f"{p['campaign']}: held past {LAST_DAY[p['index']]} (Q1-R guard)")
        out.append(p)
    return out


def legs_of(p):
    return [{"index": p["index"], "expiry": p["expiry"], "strike": p["short"], "type": p["type"], "lots": -1},
            {"index": p["index"], "expiry": p["expiry"], "strike": p["long"], "type": p["type"], "lots": 1}]


class Files:
    """Parsed-file loader with a small cache; a missing file is None."""
    def __init__(self, root):
        self.root, self.cache = root, {}

    def get(self, index, day, kind):
        key = (index, day, kind)
        if key not in self.cache:
            path = os.path.join(self.root, "parsed", "nse", f"{index}_{day}_{kind}.json.gz")
            if os.path.exists(path):
                with gzip.open(path, "rt", encoding="utf-8") as fh:
                    self.cache[key] = json.load(fh)
            else:
                self.cache[key] = None
        return self.cache[key]


def compute(legs, day, index, rec, lot_sizes):
    """One figure: (status, dict). status OK / MISSING_FILE / ERROR:<reason>."""
    if rec is None:
        return "MISSING_FILE", {}
    try:
        r = mc.margin(legs, day, rec, lot_sizes)
    except mc.MarginError as e:
        return f"ERROR:{e}", {}
    return "OK", {"scan": r["scan_risk"], "spread_charge": r["calendar_spread_charge"],
                  "span_requirement": r["span_requirement"], "elm": r["elm"], "total": r["total"],
                  "expiry_day_split": int(r["expiry_day_split"]), "source_file": r["source_file"]}


def near_future_expires(rec, day):
    if not rec:
        return ""
    futs = sorted(x["pe"] for x in rec.get("futures") or [] if x.get("pe", "") >= day)
    return int(bool(futs) and futs[0] == day)


def day_row(key_cols, legs, day, index, files, lot_sizes, expiry):
    row = dict(key_cols)
    row.update({"date": day, "expiry_day": int(day == expiry)})
    for kind in ("bod", "eod"):
        rec = files.get(index, day, kind)
        use = legs
        if kind == "eod":
            # contracts expiring today are settled and leave the end-of-day file;
            # they carry no overnight margin, so the overnight view holds only the rest
            use = [lg for lg in legs if lg["expiry"] != day]
        if not use:
            status, f = "NOT_CARRIED_EXPIRED_TODAY", {}
        else:
            status, f = compute(use, day, index, rec, lot_sizes)
        row[f"{kind}_status"] = status
        for k in ("scan", "spread_charge", "span_requirement", "elm", "total"):
            row[f"{kind}_{k}"] = f.get(k, "")
        row[f"{kind}_file"] = f.get("source_file", "")
        if kind == "bod":
            row["expiry_day_split"] = f.get("expiry_day_split", "")
            row["near_future_expires_today"] = near_future_expires(rec, day)
    return row


def summarise(key_cols, rows):
    s = dict(key_cols)
    ok = [r for r in rows if r["bod_status"] == "OK"]
    s["days_held"] = len(rows)
    s["days_computed"] = len(ok)
    s["open_day_margin"] = rows[0]["bod_total"] if rows and rows[0]["bod_status"] == "OK" else ""
    if ok:
        peak = max(ok, key=lambda r: r["bod_total"])
        s["peak_margin"], s["peak_date"] = peak["bod_total"], peak["date"]
        s["average_margin"] = round(sum(r["bod_total"] for r in ok) / len(ok), 2)
        s["rupee_days"] = round(sum(r["bod_total"] for r in ok), 2)
    else:
        s.update({"peak_margin": "", "peak_date": "", "average_margin": "", "rupee_days": ""})
    exp = [r for r in rows if r["expiry_day"] and r["bod_status"] == "OK"]
    s["expiry_day_margin"] = exp[0]["bod_total"] if exp else ""
    eok = [r for r in rows if r["eod_status"] == "OK"]
    s["eod_peak_margin"] = max(r["eod_total"] for r in eok) if eok else ""
    return s


def write_csv(path, rows):
    if not rows:
        open(path, "w").close()
        return
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def run(positions_path, out_dir, root=ROOT, holidays=HOLIDAYS, log=print):
    pos = read_positions(positions_path)
    files = Files(root)
    os.makedirs(out_dir, exist_ok=True)
    problems = []
    # Every computation is first listed as a task keyed by (index, day), so that each
    # day's two files are loaded once, however many positions are open on that day.
    tasks = defaultdict(list)      # (index, day) -> [(level, key_id, key_cols, legs, lots, expiry)]
    order = {"L1": [], "L2": []}   # key ids in output order
    keys = {}

    # level 1: each spread
    for p in sorted(pos, key=lambda p: (p["index"], p["open"], p["campaign"])):
        lots = {p["index"]: [{"from_expiry": "00000000", "lot": p["lot"]}]}
        kid = ("L1", p["campaign"])
        keys[kid] = {"campaign": p["campaign"], "index": p["index"], "expiry": p["expiry"], "side": p["side"]}
        order["L1"].append(kid)
        for d in trading_days(p["open"], p["close"], holidays):
            tasks[(p["index"], d)].append((kid, legs_of(p), lots, p["expiry"]))

    # level 2: put + call opened together
    groups = defaultdict(list)
    for p in pos:
        groups[(p["index"], p["expiry"], p["sessions_left"], p["open"])].append(p)
    for (index, expiry, sl, opened), ps in sorted(groups.items()):
        sides = sorted(p["side"] for p in ps)
        if sides != ["CALL", "PUT"]:
            problems.append(f"L2 group {index} {expiry} sessions-left {sl} opened {opened}: sides {sides}, not a pair; skipped")
            continue
        if len({p["lot"] for p in ps}) != 1:
            raise Stage4Error(f"lot sizes differ inside pair {index} {expiry} {sl}")
        lots = {index: [{"from_expiry": "00000000", "lot": ps[0]["lot"]}]}
        kid = ("L2", f"{index}-{expiry}-{sl}-{opened}")
        keys[kid] = {"pair": f"{index}-{expiry}-{sl}", "index": index, "expiry": expiry,
                     "campaigns": " + ".join(sorted(p["campaign"] for p in ps))}
        order["L2"].append(kid)
        for d in trading_days(min(p["open"] for p in ps), max(p["close"] for p in ps), holidays):
            open_now = [p for p in ps if p["open"] <= d <= p["close"]]
            if len(open_now) != 2:
                problems.append(f"L2 {keys[kid]['pair']} {d}: {len(open_now)} of 2 legs open; computed on those")
            tasks[(index, d)].append((kid, [lg for p in open_now for lg in legs_of(p)], lots, expiry))

    # level 3: whole book of an index on a day
    for index in sorted({p["index"] for p in pos}):
        ps = [p for p in pos if p["index"] == index]
        lot_set = {p["lot"] for p in ps}
        if len(lot_set) != 1:
            raise Stage4Error(f"{index}: lot sizes differ across the book {sorted(lot_set)}")
        lots = {index: [{"from_expiry": "00000000", "lot": next(iter(lot_set))}]}
        for d in trading_days(min(p["open"] for p in ps), max(p["close"] for p in ps), holidays):
            open_now = [p for p in ps if p["open"] <= d <= p["close"]]
            if not open_now:
                continue
            kid = ("L3", index, d)
            keys[kid] = {"index": index, "positions_open": len(open_now),
                         "expiries_open": len({p["expiry"] for p in open_now}),
                         "_expiry_day": int(any(p["expiry"] == d for p in open_now))}
            tasks[(index, d)].append((kid, [lg for p in open_now for lg in legs_of(p)], lots, ""))

    # compute, one (index, day) at a time
    done = {}
    for n, (index, d) in enumerate(sorted(tasks), 1):
        for kid, legs, lots, expiry in tasks[(index, d)]:
            cols = {k: v for k, v in keys[kid].items() if not k.startswith("_")}
            row = day_row(cols, legs, d, index, files, lots, expiry)
            if kid[0] == "L3":
                row["expiry_day"] = keys[kid]["_expiry_day"]
            done.setdefault(kid, []).append(row)
        if n % 20 == 0:
            log(f"  {n}/{len(tasks)} index-days computed")
        files.cache.clear()

    l1 = [r for kid in order["L1"] for r in done.get(kid, [])]
    l1s = [summarise(keys[kid], done.get(kid, [])) for kid in order["L1"]]
    l2 = [r for kid in order["L2"] for r in done.get(kid, [])]
    l2s = [summarise(keys[kid], done.get(kid, [])) for kid in order["L2"]]
    l3 = [done[kid][0] for kid in sorted(k for k in done if k[0] == "L3")]
    log(f"level 1: {len(l1s)} positions, {len(l1)} position-days")
    log(f"level 2: {len(l2s)} pairs, {len(l2)} pair-days")
    log(f"level 3: {len(l3)} index-days")

    for name, rows in (("L1_position_days", l1), ("L1_position_summary", l1s),
                       ("L2_pair_days", l2), ("L2_pair_summary", l2s), ("L3_book_days", l3)):
        write_csv(os.path.join(out_dir, name + ".csv"), rows)

    # report
    lines = [f"positions file: {os.path.basename(positions_path)}  ({len(pos)} positions)", ""]
    for name, rows in (("L1 position-days", l1), ("L2 pair-days", l2), ("L3 index-days", l3)):
        for kind in ("bod", "eod"):
            bad = [r for r in rows if r[f"{kind}_status"] != "OK"]
            lines.append(f"{name:18s} {kind}: {len(rows) - len(bad)} of {len(rows)} computed")
            reasons = defaultdict(set)
            for r in bad:
                reasons[r[f"{kind}_status"]].add(r["date"])
            for why, days in sorted(reasons.items()):
                lines.append(f"    {why}: {len(days)} day(s): {', '.join(sorted(days))}")
    nf = sorted({r["date"] for r in l1 if r["near_future_expires_today"] == 1})
    lines += ["", "days on which ELM used a near future expiring that day (rule open until the 29/31 Dec readings): "
              + (", ".join(nf) if nf else "none")]
    if problems:
        lines += ["", "notes:"] + ["  " + x for x in problems]
    report = "\n".join(lines)
    with open(os.path.join(out_dir, "stage4_report.txt"), "w", encoding="utf-8") as fh:
        fh.write(report + "\n")
    log("")
    log(report)
    return {"l1": l1, "l1s": l1s, "l2": l2, "l2s": l2s, "l3": l3, "problems": problems}


def main(a):
    if not a:
        print(__doc__); return 1
    out = os.path.join(ROOT, "stage4")
    if "--out" in a:
        out = a[a.index("--out") + 1]
    run(a[0], out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
