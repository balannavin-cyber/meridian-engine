#!/usr/bin/env python3
"""Replay gates for the recorder-to-15:45 change (docs/tape/T0_2_recorder_1545_plan.md sections 6-7).

  python tests/tape_t0_2_live_replay.py --live-root <checkout> --day YYYY-MM-DD --real <scratch copy of the day>
        --chain-csv <gex_strike_snapshots_NIFTY.csv> --chain-csv <..._SENSEX.csv> --work <scratch dir>
        [--late] [--adversarial] [--no-offline]

Inputs. --real is a SCRATCH COPY of a recorded day (refused under tape_data). B is built from it by hard links (copies
where the volume refuses) plus the CLEAN SYNTHETIC tail seg_1540 / seg_1545 / seg_1550 (tests/tape_t0_2/gen_tail.py), i.e.
what the 15:55 stop records; its directory ends in _SYNTH_TAIL and carries SYNTHETIC_TAIL.json.

OFFLINE gate (services/tape_offline/process_day.py of THIS tree; skipped with --no-offline). A runs WITH
--verify-manifest (a real recording: its MANIFEST must verify). B runs WITHOUT it: the day's MANIFEST does not list the
synthetic files, so the check fails by design (build record, "Fixtures"); the result file names this.
  O1 A exits 0;  O2 B exits 0;
  O3 tape_minute.csv rows with minute < 15:30: both files exist, both have > 0 such rows, and they are identical parsed rows
     (csv.reader lists, compared in file order);
  O4 G3 verdict and verdict_detail identical.
LIVE gate: <checkout> is a READ-ONLY extraction of the live runner (git archive <commit> services merdian_compute, plus a
CODE_SHA file), never edited; `python -m services.tape_live.cli live --source local --chain local --clock sim` (no S3, no
database, no network; segment HHMM visible at HHMM + 5 min + 2 s by the runner's own local schedule), on A and on B.
  L1 every one of live/tape_live_{cycle,events,wall,label}.csv and the *.db.csv states EXISTS on both sides and has > 0
     rows with ts <= <day>T15:30:00+05:30 (the first of ts_ist / T / ts in the header), and those are identical parsed rows
     (csv.reader lists, in file order); cycles/0920..1530 exist (> 0 files) and are identical in names and bytes;
  L2 late_segments == [] in B;  L3 missed_grid_points == [] in B;
  L4 epoch_log and rebuilds identical to A;  L5 label rows per (symbol, wall) = 75 in A and in B ((930 - 560) / 5 + 1);
  L6 bad_files == [] in B; both runs exit 0.
NEGATIVE CONTROL (always): the comparisons are re-run against a COPY of B's outputs with one row before 15:30 changed
(offline: tape_minute.csv; live: tape_live_cycle.csv). O3 and L1 must turn red; if either does not, the gate FAILS.
REPORTED, NOT GATED: --late (B with seg_1530 / 1535 / 1540 visible 6 min late, after the runner's 20 s lag) and
--adversarial (a separate copy *_SYNTH_TAIL_ADV with gen_tail --adversarial: the planted stale packet, see gen_tail.py).
Every phase is timed (seconds, wall clock). Writes <work>/result_<day>_<sha8>.json. Last line
"REPLAY GATES PASS|FAIL day=.. live_sha=..". Exit 0 PASS, 1 FAIL.
"""
import argparse
import csv
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
GEN = os.path.join(HERE, "tape_t0_2", "gen_tail.py")
GRID_N = (930 - 560) // 5 + 1
STATE = ("tape_live_cycle.csv", "tape_live_events.csv", "tape_live_wall.csv", "tape_live_label.csv")
TS_COLS = ("ts_ist", "T", "ts")
SCRUB = ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_SESSION_TOKEN", "TAPE_LIVE_RO_DSN", "TAPE_LIVE_W_DSN")
TIMES = {}


def timed(name, fn, *a, **k):
    t0 = time.time()
    try:
        return fn(*a, **k)
    finally:
        TIMES[name] = round(time.time() - t0, 1)
        print("  phase %-22s %8.1f s" % (name, TIMES[name]), flush=True)


def under_tape_data(p):
    return "tape_data" in os.path.abspath(p).replace("\\", "/").lower().split("/")


def link_tree(src, dst):
    for dp, _ds, fs in os.walk(src):
        rel = os.path.relpath(dp, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in fs:
            s, d = os.path.join(dp, f), os.path.join(dst, rel, f)
            try:
                os.link(s, d)
            except OSError:
                shutil.copy2(s, d)


def sha256_file(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def tail_problems(raw, day, adversarial):
    """[] when <raw>/SYNTHETIC_TAIL.json was written by THIS gen_tail.py (same sha256) for this day and case, and every file
    it lists exists with its recorded sha256; otherwise one line per problem."""
    p = os.path.join(raw, "SYNTHETIC_TAIL.json")
    if not os.path.isfile(p):
        return ["missing %s" % p]
    meta = json.load(open(p, encoding="utf-8"))
    out = []
    gen_now = sha256_file(GEN)
    if meta.get("generator_sha256") != gen_now:
        out.append("generator_sha256 %s != this gen_tail.py %s" % (meta.get("generator_sha256"), gen_now))
    if meta.get("day") != day:
        out.append("day %s != %s" % (meta.get("day"), day))
    if bool(meta.get("adversarial")) != bool(adversarial):
        out.append("adversarial %s != %s" % (meta.get("adversarial"), bool(adversarial)))
    files = meta.get("files") or []
    if not files:
        out.append("no files listed")
    for f in files:
        fp = os.path.join(raw, *f["file"].split("/"))
        if not os.path.isfile(fp):
            out.append("missing %s" % f["file"])
        elif sha256_file(fp) != f["sha256"]:
            out.append("sha256 mismatch %s" % f["file"])
    return out


def make_tail_copy(rawA, work, day, adversarial):
    """Build <work>/raw_<day>_SYNTH_TAIL[_ADV] (hard links + gen_tail), or reuse an existing one; either way the tail must
    pass tail_problems(), else RuntimeError (the caller refuses; nothing is deleted or rebuilt automatically)."""
    raw = os.path.join(work, "raw_%s_SYNTH_TAIL%s" % (day, "_ADV" if adversarial else ""))
    reused = os.path.isdir(raw)
    if not reused:
        link_tree(rawA, raw)
        cmd = [sys.executable, "-I", GEN, raw, "--day", day] + (["--adversarial"] if adversarial else [])
        g = subprocess.run(cmd, capture_output=True, text=True)
        if g.returncode != 0:
            raise RuntimeError("gen_tail failed: %s" % (g.stdout + g.stderr).strip())
    bad = tail_problems(raw, day, adversarial)
    if bad:
        raise RuntimeError("%s tail %s refused: %s" % ("reused" if reused else "new", raw, "; ".join(bad)))
    return raw


def env_for(pythonpath):
    env = {k: v for k, v in os.environ.items() if k not in SCRUB}
    env.update(PYTHONPATH=pythonpath, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    return env


def tail(p, n=4):
    return (p.stdout + p.stderr).strip().splitlines()[-n:]


# ---------------------------------------------------------------------------------------------------- offline
def run_offline(raw, day, out, verify):
    shutil.rmtree(out, ignore_errors=True)
    cmd = [sys.executable, "-m", "services.tape_offline.process_day", raw, "--day", day, "--out", out]
    if verify:
        cmd.append("--verify-manifest")
    p = subprocess.run(cmd, cwd=TREE, capture_output=True, text=True, env=env_for(TREE))
    return p.returncode, tail(p)


def minute_rows_before(out, lim="15:30"):
    """(header, rows with minute < lim) or None when tape_minute.csv is missing."""
    p = os.path.join(out, "tape_minute.csv")
    if not os.path.isfile(p):
        return None
    rd = list(csv.reader(io.StringIO(open(p, encoding="utf-8", newline="").read())))
    if not rd:
        return ([], [])
    i = rd[0].index("minute")
    return (rd[0], [r for r in rd[1:] if r[i] < lim])


def offline_compare(oA, oB, rcA=0, rcB=0):
    a, b = minute_rows_before(oA), minute_rows_before(oB)
    na = len(a[1]) if a else None
    nb = len(b[1]) if b else None
    o3 = a is not None and b is not None and na > 0 and nb > 0 and a == b
    gpa, gpb = os.path.join(oA, "g3_report.json"), os.path.join(oB, "g3_report.json")
    gA = json.load(open(gpa)) if os.path.isfile(gpa) else {}
    gB = json.load(open(gpb)) if os.path.isfile(gpb) else {}
    syms = sorted(gA.get("symbols", {}))
    same_v = bool(syms) and all(gA["symbols"][s]["verdict"] == gB.get("symbols", {}).get(s, {}).get("verdict")
                                and gA["symbols"][s]["verdict_detail"] == gB["symbols"][s]["verdict_detail"] for s in syms)
    return {
        "O1 A (real recording) with --verify-manifest exits 0": rcA == 0,
        "O2 B (SYNTHETIC tail copy) WITHOUT --verify-manifest exits 0": rcB == 0,
        "O3 tape_minute rows < 15:30 exist and are identical parsed rows (A %s rows, B %s rows)" % (na, nb): o3,
        "O4 G3 verdict and verdict_detail identical": same_v,
    }, {"verdicts": {s: gA["symbols"][s]["verdict"] for s in syms}, "rows_A": na, "rows_B": nb}


# ---------------------------------------------------------------------------------------------------- live
def run_live(live_root, day, raw, chains, out, arrival=None):
    shutil.rmtree(out, ignore_errors=True)
    cmd = [sys.executable, "-m", "services.tape_live.cli", "live", "--day", day, "--out", out, "--source", "local",
           "--raw", raw, "--chain", "local", "--clock", "sim", "--start", "08:50"]
    for c in chains:
        cmd += ["--chain-csv", c]
    if arrival:
        cmd += ["--arrival", arrival]
    p = subprocess.run(cmd, cwd=live_root, capture_output=True, text=True, env=env_for(live_root))
    return p.returncode, tail(p, 20)


def rows_upto(path, limit):
    """(header, rows with ts <= limit) or None when the file is missing."""
    if not os.path.isfile(path):
        return None
    rd = list(csv.reader(io.StringIO(open(path, encoding="utf-8", newline="").read())))
    if not rd:
        return ([], [])
    hdr = rd[0]
    col = next((hdr.index(c) for c in TS_COLS if c in hdr), None)
    return (hdr, rd[1:] if col is None else [r for r in rd[1:] if r[col] <= limit])


def manifest(out, day):
    p = os.path.join(out, day, "live", "run_manifest.json")
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else {}


def label_counts(out, day):
    p = os.path.join(out, day, "live", "tape_live_label.csv")
    c = {}
    if os.path.isfile(p):
        for r in csv.DictReader(open(p, encoding="utf-8", newline="")):
            k = "%s/%s" % (r["symbol"], r["wall"])
            c[k] = c.get(k, 0) + 1
    return c


def cycle_files(out, day, upto="1530"):
    d = os.path.join(out, day, "live", "cycles")
    return {n: open(os.path.join(d, n), "rb").read() for n in sorted(os.listdir(d))
            if n[:4].isdigit() and n[:4] <= upto} if os.path.isdir(d) else {}


def live_compare(outA, outB, day):
    """-> (ok, per-file row counts, problems). Every compared file must exist on BOTH sides and have > 0 rows."""
    limit = "%sT15:30:00+05:30" % day
    live = os.path.join(outA, day, "live")
    names = list(STATE) + (sorted(n for n in os.listdir(live) if n.endswith(".db.csv")) if os.path.isdir(live) else [])
    counts, problems = {}, []
    for n in names:
        a = rows_upto(os.path.join(outA, day, "live", n), limit)
        b = rows_upto(os.path.join(outB, day, "live", n), limit)
        counts[n] = (len(a[1]) if a else None, len(b[1]) if b else None)
        if a is None or b is None:
            problems.append("%s missing (A %s, B %s)" % (n, a is not None, b is not None))
        elif not a[1] or not b[1]:
            problems.append("%s has 0 rows <= 15:30 (A %d, B %d)" % (n, len(a[1]), len(b[1])))
        elif a != b:
            problems.append("%s differs" % n)
    ca, cb = cycle_files(outA, day), cycle_files(outB, day)
    counts["cycles/0920..1530 files"] = (len(ca), len(cb))
    if not ca or not cb:
        problems.append("cycles/0920..1530 empty (A %d, B %d)" % (len(ca), len(cb)))
    elif ca != cb:
        problems.append("cycles differ: names %s, bytes %s" % (sorted(set(ca) ^ set(cb)),
                                                              [k for k in ca if k in cb and ca[k] != cb[k]][:5]))
    return not problems, counts, problems


def live_checks(outA, outB, day, rcA, rcB):
    mA, mB = manifest(outA, day), manifest(outB, day)
    ok1, counts, problems = live_compare(outA, outB, day)
    lA, lB = label_counts(outA, day), label_counts(outB, day)
    rows1 = sum(v[0] or 0 for k, v in counts.items() if k.endswith(".csv"))
    return {
        "L1 live rows <= 15:30 exist and are identical (%d rows in %d files, %d cycle files)"
        % (rows1, len([k for k in counts if k.endswith(".csv")]), counts.get("cycles/0920..1530 files", (0, 0))[0]): ok1,
        "L2 late_segments == [] in B": mB.get("late_segments") == [],
        "L3 missed_grid_points == [] in B": mB.get("missed_grid_points") == [],
        "L4 epoch_log and rebuilds identical to A": bool(mA) and mA.get("epoch_log") == mB.get("epoch_log")
                                                    and mA.get("rebuilds") == mB.get("rebuilds"),
        "L5 labels per (symbol, wall) = %d in A and B" % GRID_N: bool(lA) and set(lA.values()) == {GRID_N} and lA == lB,
        "L6 bad_files == [] in B, both exit 0": mB.get("bad_files") == [] and rcA == 0 and rcB == 0,
    }, {"row_counts": counts, "problems": problems, "labels_A": lA, "labels_B": lB,
        "late_segments_A": mA.get("late_segments"), "late_segments_B": mB.get("late_segments"),
        "missed_A": mA.get("missed_grid_points"), "rebuilds_A": len(mA.get("rebuilds") or []),
        "epoch_log_A_n": len(mA.get("epoch_log") or []), "bad_files_B": mB.get("bad_files")}


# ---------------------------------------------------------------------------------------------------- negative control
def tamper_first_row(path, col, limit, cmp):
    """Change one data row (the first whose `col` satisfies cmp(value, limit)) in place; -> the row index, or None."""
    rd = list(csv.reader(io.StringIO(open(path, encoding="utf-8", newline="").read())))
    i = rd[0].index(col)
    for j, r in enumerate(rd[1:], 1):
        if cmp(r[i], limit):
            k = next(x for x in range(len(r)) if x != i)
            r[k] = (r[k] or "") + "9"
            buf = io.StringIO()
            csv.writer(buf, lineterminator="\n").writerows(rd)
            open(path, "w", encoding="utf-8", newline="").write(buf.getvalue())
            return j
    return None


def negative_control(work, day, oA, oB, lA, lB):
    """Re-run O3 and L1 against a copy of B with one row before 15:30 changed: both must go red."""
    out = {}
    if oA and oB:
        t = os.path.join(work, "negctl_off_B")
        shutil.rmtree(t, ignore_errors=True)
        shutil.copytree(oB, t)
        row = tamper_first_row(os.path.join(t, "tape_minute.csv"), "minute", "15:30", lambda v, l: v < l)
        c, _ = offline_compare(oA, t)
        name = [k for k in c if k.startswith("O3")][0]
        out["O3"] = {"tampered_row": row, "check": name, "red": c[name] is False}
        shutil.rmtree(t, ignore_errors=True)
    if lA and lB:
        t = os.path.join(work, "negctl_live_B")
        shutil.rmtree(t, ignore_errors=True)
        os.makedirs(os.path.join(t, day))
        shutil.copytree(os.path.join(lB, day, "live"), os.path.join(t, day, "live"))
        row = tamper_first_row(os.path.join(t, day, "live", "tape_live_cycle.csv"), "T", "%sT15:30:00+05:30" % day,
                               lambda v, l: v <= l)
        ok1, _, problems = live_compare(lA, t, day)
        out["L1"] = {"tampered_row": row, "check": "L1", "red": ok1 is False, "problems": problems}
        shutil.rmtree(t, ignore_errors=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live-root", required=True)
    ap.add_argument("--day", required=True)
    ap.add_argument("--real", required=True)
    ap.add_argument("--chain-csv", action="append", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--late", action="store_true")
    ap.add_argument("--adversarial", action="store_true")
    ap.add_argument("--no-offline", action="store_true")
    a = ap.parse_args()
    day, work, rawA = a.day, os.path.abspath(a.work), os.path.abspath(a.real)
    if under_tape_data(rawA) or under_tape_data(work):
        print("REFUSED: --real and --work must be scratch paths, never under tape_data", file=sys.stderr)
        return 2
    live_root = os.path.abspath(a.live_root)
    if not os.path.isfile(os.path.join(live_root, "services", "tape_live", "cli.py")):
        print("REFUSED: --live-root %s has no services/tape_live/cli.py (not a live checkout)" % live_root, file=sys.stderr)
        return 1
    sha = open(os.path.join(live_root, "CODE_SHA"), encoding="ascii").read().strip()
    os.makedirs(work, exist_ok=True)
    try:
        rawB = timed("prepare B (tail)", make_tail_copy, rawA, work, day, False)
    except RuntimeError as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("B = %s (CLEAN SYNTHETIC 15:40-15:55 tail; offline run WITHOUT --verify-manifest)" % os.path.basename(rawB), flush=True)
    res = {"day": day, "live_sha": sha, "A": rawA, "B": rawB, "B_is_synthetic": True, "B_verify_manifest": False,
           "synthetic_tail": json.load(open(os.path.join(rawB, "SYNTHETIC_TAIL.json"), encoding="utf-8"))}
    checks = {}
    oA = oB = None
    if not a.no_offline:
        oA, oB = os.path.join(work, "off_A"), os.path.join(work, "off_B")
        rcA, tA = timed("offline A", run_offline, rawA, day, oA, True)
        rcB, tB = timed("offline B", run_offline, rawB, day, oB, False)
        c, info = offline_compare(oA, oB, rcA, rcB)
        info.update(A_tail=tA, B_tail=tB)
        res["offline"] = info
        checks.update(c)
    lA, lB = os.path.join(work, "live_A_" + sha[:8]), os.path.join(work, "live_B_" + sha[:8])
    rcLA, tLA = timed("live A", run_live, live_root, day, rawA, a.chain_csv, lA)
    rcLB, tLB = timed("live B", run_live, live_root, day, rawB, a.chain_csv, lB)
    c, info = live_checks(lA, lB, day, rcLA, rcLB)
    info.update(rc_A=rcLA, rc_B=rcLB, tail_A=tLA, tail_B=tLB)
    # a live run is failed when it exits non-zero OR leaves no <out>/<day>/live folder (nothing to compare or copy)
    live_failed = {n: (rc, t) for n, rc, t, o in (("A", rcLA, tLA, lA), ("B", rcLB, tLB, lB))
                   if rc != 0 or not os.path.isdir(os.path.join(o, day, "live"))}
    for n, (rc, t) in sorted(live_failed.items()):
        print("  live %s exited %s (live folder present: %s); its last %d lines:"
              % (n, rc, os.path.isdir(os.path.join(lA if n == "A" else lB, day, "live")), len(t)), flush=True)
        for x in t:
            print("    | " + x, flush=True)
    if live_failed:
        c[next(k for k in c if k.startswith("L1"))] = False         # a failed live run is red, whatever the files say
    res["live"] = info
    checks.update(c)
    # offline outputs usable for the negative control only when both runs exited 0 and both folders exist
    off_bad = [] if oA is None else [n for n, rc, o in (("A", rcA, oA), ("B", rcB, oB)) if rc != 0 or not os.path.isdir(o)]
    if live_failed:
        neg = {}
        res["negative_control_skipped"] = "live run(s) %s failed" % "+".join(sorted(live_failed))
        checks["NC negative control: SKIPPED (live run %s failed)" % "+".join(sorted(live_failed))] = False
    else:
        neg = negative_control(work, day, None if off_bad else oA, None if off_bad else oB, lA, lB)
        res["negative_control"] = neg
        if off_bad:
            res["negative_control_skipped"] = "offline part: offline %s exited non-zero or left no output folder" % "+".join(off_bad)
            checks["NC negative control: offline part SKIPPED (offline %s failed)" % "+".join(off_bad)] = False
        checks["NC negative control: a tampered B row before 15:30 turns %s red" % "+".join(sorted(neg))] = \
            bool(neg) and all(v["red"] for v in neg.values())
    if live_failed and (a.late or a.adversarial):
        print("  late / adversarial phases SKIPPED: live run(s) failed", flush=True)
        res["late_adversarial_skipped"] = True
    if a.late and not live_failed:
        arr = os.path.join(work, "arrival_late_%s.json" % day)
        with open(arr, "w", encoding="utf-8") as fh:
            json.dump({"%s/seg_%s.ndjson.gz" % (s, lb): t for s in ("NIFTY", "SENSEX")
                       for lb, t in (("1530", "15:45"), ("1535", "15:50"), ("1540", "15:55"))}, fh)
        outL = os.path.join(work, "live_BL_" + sha[:8])
        rcL, tL = timed("live late B", run_live, live_root, day, rawB, a.chain_csv, outL, arr)
        mL = manifest(outL, day)
        okL, _cnt, probL = live_compare(lA, outL, day)
        jl = os.path.join(outL, day, "arrival_log.csv")
        seen = sorted(r["key"].rsplit("/", 1)[1] for r in csv.DictReader(open(jl, encoding="utf-8", newline=""))
                      if r["kind"] == "segment" and r["key"].rsplit("/", 1)[1][4:8] >= "1530") if os.path.isfile(jl) else None
        res["late_report_NOT_GATED"] = {"rc": rcL, "late_segments": mL.get("late_segments"), "rows_upto_1530_identical_to_A": okL,
                                        "last_20_lines": tL if rcL != 0 else [],
                                        "problems": probL, "post_1530_segments_seen": seen,
                                        "epoch_log_same_as_A": mL.get("epoch_log") == manifest(lA, day).get("epoch_log")}
    if a.adversarial and not live_failed:
        try:
            rawX = timed("prepare B-adversarial", make_tail_copy, rawA, work, day, True)
        except RuntimeError as e:
            print("REFUSED: %s" % e, file=sys.stderr)
            return 2
        rep = {"B": os.path.basename(rawX)}
        if oA:
            oX = os.path.join(work, "off_BX")
            rcX, _t = timed("offline B-adversarial", run_offline, rawX, day, oX, False)
            cX, iX = offline_compare(oA, oX, 0, rcX)
            rep["offline"] = {"rc": rcX, "O3_identical": [v for k, v in cX.items() if k.startswith("O3")][0], "rows": iX}
        outX = os.path.join(work, "live_BX_" + sha[:8])
        rcX, _t = timed("live B-adversarial", run_live, live_root, day, rawX, a.chain_csv, outX)
        okX, _cnt, probX = live_compare(lA, outX, day)
        rep["live"] = {"rc": rcX, "L1_identical": okX, "problems": probX}
        res["adversarial_report_NOT_GATED"] = rep
    res["checks"] = checks
    res["phase_seconds"] = TIMES
    ok = all(checks.values())
    p = os.path.join(work, "result_%s_%s.json" % (day, sha[:8]))
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, default=str)
    for k, v in checks.items():
        print("  [%s] %s" % ("ok" if v else "XX", k))
    for k, v in neg.items():
        print("  negative control %s: tampered row %s -> %s" % (k, v["tampered_row"], "RED (as required)" if v["red"] else "NOT RED"))
    if "negative_control_skipped" in res:
        print("  negative control SKIPPED: %s" % res["negative_control_skipped"])
    if res["live"]["problems"]:
        print("  live problems: %s" % res["live"]["problems"])
    for k in ("late_report_NOT_GATED", "adversarial_report_NOT_GATED"):
        if k in res:
            print("  %s: %s" % (k, json.dumps(res[k], default=str)[:600]))
    print("REPLAY GATES %s day=%s live_sha=%s (result %s)" % ("PASS" if ok else "FAIL", day, sha[:12], p))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
