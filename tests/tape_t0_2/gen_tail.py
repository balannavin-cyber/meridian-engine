#!/usr/bin/env python3
"""SYNTHETIC 15:40-15:55 tail for a recorded day (tape T0.2 replay gates; docs/tape/T0_2_recorder_1545_plan.md section 6).

  python -I tests/tape_t0_2/gen_tail.py <copy_root> --day YYYY-MM-DD [--adversarial]

<copy_root> is a SCRATCH COPY of a recorded day (layout <root>/<SYM>/<day>/seg_HHMM.ndjson.gz, <root>/session/<day>/...),
whose directory name must end in "_SYNTH_TAIL" (clean tail) or "_SYNTH_TAIL_ADV" (with --adversarial). The generator
refuses any path under C:\\tape_data (the real recordings are read-only and never written). Real days recorded before
2026-12-07 end at seg_1535 (recorder stop 15:40); this adds seg_1540, seg_1545 and seg_1550 per symbol, i.e. what the 15:55
stop records, and nothing else:

  - non-expiring FUTURE packets every 5 s, receive time and exchange time 15:40:00 .. 15:54:55, each a copy of that
    symbol's last real FUT packet with the clock fields moved and volume_traded / last_trade_time advanced;
  - NO packets from expiring contracts or options after 15:30 (their silence is expected);
  - every synthetic segment starts with a `rotate` ctl record carrying "synthetic": true.

--adversarial (a SEPARATE, labelled case, reported and never gated) also plants ONE packet per symbol in seg_1540: the
last real FUT packet re-sent at receive 15:40:30 with exchange_timestamp 15:29:58. The replay does NOT discard it
(measured 2026-12-10 on 2026-11-02; an earlier version of this docstring wrongly said it would). merdian_compute/tape/
replay.py holds packets in a heap keyed (exchange time, recv, digest) (:214) and releases, at the end of each 5-minute
slot, only those with exchange time < slot start - 600 s (:232-238, WATERMARK_S :33); late_beyond_watermark (:284-286)
fires only for a key below the last key already RELEASED for that token. After slot 1535 the release frontier is 15:25, so
a 15:29:58 packet fed with slot 1540 is still in order: it is released before the real 15:29:59 packet, and that real
packet, whose cumulative volume is now lower, is discarded as volume_regression (:298-300). Minute 15:29 of the FUT row
changes. This tests the replay's reorder rule, not the recorder.

Clean tail only: the exchange time of the symbol's FUT packets must be non-decreasing from the last real FUT packet
through every synthetic packet, in file order. If it is not (for example a real FUT packet stamped after 15:40:00), the
generator REFUSES with exit 3 before writing any file. The adversarial tail is not checked: its planted packet breaks the
order by design.

Labelled: <copy_root>/SYNTHETIC_TAIL.json lists every synthetic file with its sha256 (over the .gz bytes) and the
generator's git commit. The day's MANIFEST.sha256 is NOT changed, so it does not list the synthetic files (a second
label). gzip mtime=0: deterministic bytes. Standard library only; no network.
"""
import argparse
import gzip
import hashlib
import io
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30))
NS = 10 ** 9
SYMS = ("NIFTY", "SENSEX")
LABELS = ("1540", "1545", "1550")


def ist_ns(day, hms):
    return int(datetime.fromisoformat("%sT%s+05:30" % (day, hms)).timestamp()) * NS


def iso(ns, frac=True):
    dt = datetime.fromtimestamp(ns // NS, IST)
    if frac:
        dt = dt.replace(microsecond=(ns % NS) // 1000)
    return dt.isoformat()


def dumps(rec):
    return json.dumps(rec, separators=(",", ":"))


def gz_bytes(lines):
    raw = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=6) as gz:
        gz.write(("\n".join(lines) + "\n").encode("utf-8"))
    return raw.getvalue()


def last_fut(day_dir):
    """The last real FUT packet of the day (by recv_ns), and the last segment's process_start_ns."""
    best, pstart = None, None
    for n in sorted(os.listdir(day_dir)):
        if not (n.startswith("seg_") and n.endswith(".ndjson.gz")):
            continue
        with gzip.open(os.path.join(day_dir, n), "rt", encoding="utf-8") as fh:
            for line in fh:
                r = json.loads(line)
                if r.get("k") == "ctl" and r.get("ctl") == "rotate":
                    pstart = r.get("process_start_ns", pstart)
                if r.get("k") == "pkt" and r.get("role") == "FUT" and (best is None or r["recv_ns"] > best["recv_ns"]):
                    best = r
    return best, pstart


def first_decrease(stamps):
    """Index of the first exchange time below the one before it (ISO strings with offset), or None if non-decreasing."""
    prev = None
    for i, s in enumerate(stamps):
        t = datetime.fromisoformat(s)
        if prev is not None and t < prev:
            return i
        prev = t
    return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--day", required=True)
    ap.add_argument("--adversarial", action="store_true")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    if "tape_data" in root.replace("\\", "/").lower().split("/"):
        print("REFUSED: %s is under tape_data (read-only); copy the day to a scratch directory first" % root, file=sys.stderr)
        return 2
    suffix = "_SYNTH_TAIL_ADV" if a.adversarial else "_SYNTH_TAIL"
    if not os.path.basename(root.rstrip("\\/")).endswith(suffix):
        print("REFUSED: the copy root's name must end in %s (the label)" % suffix, file=sys.stderr)
        return 2
    day = a.day
    here = os.path.dirname(os.path.abspath(__file__))
    commit = subprocess.run(["git", "-C", here, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or "unknown"
    # HEAD alone does not identify the code that ran while the tree is dirty: record this file's own bytes, and the state
    st = subprocess.run(["git", "-C", here, "status", "--porcelain"], capture_output=True, text=True)
    dirty = None if st.returncode != 0 else bool(st.stdout.strip())
    with open(os.path.abspath(__file__), "rb") as fh:
        gen_sha = hashlib.sha256(fh.read()).hexdigest()
    listed, pending = [], []          # nothing is written until every symbol has passed its checks
    for sym in SYMS:
        d = os.path.join(root, sym, day)
        have = sorted(os.listdir(d))
        clash = [n for n in have if any(n.startswith("seg_%s" % lb) for lb in LABELS)]
        if clash:
            print("REFUSED: %s already has %s (this is not a pre-2026-12-07 day recorded to 15:40)" % (d, clash), file=sys.stderr)
            return 2
        fut, pstart = last_fut(d)
        if fut is None:
            print("REFUSED: no FUT packet in %s" % d, file=sys.stderr)
            return 2
        vol = int(fut.get("volume_traded") or 0)
        prev = "1535"
        stamps = [fut["exchange_timestamp"]]                      # order check starts at the last real FUT packet
        for lb in LABELS:
            s0 = ist_ns(day, "%s:%s:00" % (lb[:2], lb[2:]))
            lines = [dumps({"k": "ctl", "ctl": "rotate", "recv_ns": s0, "recv_ist": iso(s0), "seg": lb, "prev_seg": prev,
                            "process_start_ns": pstart, "synthetic": True})]
            for i in range(60):                                   # every 5 s for 5 minutes
                t = s0 + i * 5 * NS
                vol += 65
                p = dict(fut)
                p.update({"recv_ns": t, "recv_ist": iso(t), "exchange_timestamp": iso(t, frac=False),
                          "last_trade_time": iso(t, frac=False), "volume_traded": vol})
                lines.append(dumps(p))
                if a.adversarial and lb == "1540" and i == 6:     # receive 15:40:30: the planted stale packet (--adversarial)
                    adv = dict(fut)
                    adv.update({"recv_ns": t, "recv_ist": iso(t), "exchange_timestamp": "%sT15:29:58+05:30" % day})
                    lines.append(dumps(adv))
            stamps += [json.loads(x)["exchange_timestamp"] for x in lines if json.loads(x).get("k") == "pkt"]
            data = gz_bytes(lines)
            name = "seg_%s.ndjson.gz" % lb
            pending.append((os.path.join(d, name), data))
            listed.append({"file": "%s/%s/%s" % (sym, day, name), "sha256": hashlib.sha256(data).hexdigest(),
                           "packets": len(lines) - 1})
            prev = lb
        bad = None if a.adversarial else first_decrease(stamps)
        if bad is not None:
            print("REFUSED: %s exchange time decreases on the clean tail: %s then %s (stamp %d; stamp 0 is the last real FUT "
                  "packet); nothing written" % (sym, stamps[bad - 1], stamps[bad], bad), file=sys.stderr)
            return 3
    for path, data in pending:
        with open(path, "wb") as fh:
            fh.write(data)
    with open(os.path.join(root, "SYNTHETIC_TAIL.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"synthetic": True, "day": day, "generator": "tests/tape_t0_2/gen_tail.py", "generator_commit": commit,
                   "generator_sha256": gen_sha, "worktree_dirty": dirty, "adversarial": bool(a.adversarial),
                   "note": "SYNTHETIC 15:40-15:55 tail added to a scratch copy of a real recorded day; not a recording",
                   "files": listed}, fh, indent=1)
    print("SYNTHETIC TAIL %s: %d files" % (day, len(listed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
