#!/usr/bin/env python3
"""Tape T0.2 replay FIXTURE guards: the synthetic tail generator and the replay's reuse of a tail copy.

  python -I tests/test_tape_t0_2_fixtures.py

Standard library only; no network, no database, no C:\\tape_data. Every day used here is built by this file from a few
hand-written packets in a fresh tempfile.mkdtemp() directory, which this file deletes at the end (it deletes nothing else).
Expected values are computed here from the generator's stated rule (60 packets per 5-minute segment, every 5 s from the
segment start), not read back from a run.

Guards:
  tail-order-clean     a clean tail on a day whose last real FUT packet is at 15:34:59: gen_tail exits 0, writes 3
                       segments per symbol, and the exchange time read back from the files is non-decreasing from the last
                       real FUT packet through every synthetic one.
  tail-order-refuses   the same day with the last real FUT packet stamped 15:41:00 (after the first synthetic 15:40:00):
                       the clean tail REFUSES with exit 3 and writes no segment and no SYNTHETIC_TAIL.json. Control: the
                       --adversarial case on the same day is not order-checked and exits 0. first_decrease() finds the
                       planted packet of the adversarial seg_1540 at the index the planting rule gives.
  tail-reuse-sha       make_tail_copy() of tests/tape_t0_2_live_replay.py: a new tail and an untouched reused tail pass;
                       a reused tail REFUSES (RuntimeError) on one changed byte in a listed segment, a changed
                       generator_sha256, a missing listed file, a missing SYNTHETIC_TAIL.json, and a clean tail offered
                       as the adversarial one.
Last line: TAPE T0.2 FIXTURES PASS|FAIL (n/m guards). Exit 0 PASS, 1 FAIL.
"""
import gzip
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(HERE, "tape_t0_2", "gen_tail.py")
REPLAY = os.path.join(HERE, "tape_t0_2_live_replay.py")
DAY = "2026-11-02"
IST = timezone(timedelta(hours=5, minutes=30))
SYMS = ("NIFTY", "SENSEX")
LABELS = ("1540", "1545", "1550")
PER_SEG = 5 * 60 // 5          # one packet every 5 s for 5 minutes, the generator's stated rule


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ns(hms):
    return int(datetime.fromisoformat("%sT%s+05:30" % (DAY, hms)).timestamp()) * 10 ** 9


def write_seg(path, recs):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r) + "\n")


def make_day(root, last_fut_exch):
    """A recorded day to 15:40 in miniature: seg_1530 and seg_1535 per symbol, two FUT packets, the later one at
    exchange time `last_fut_exch` (received 15:39:59)."""
    for sym in SYMS:
        d = os.path.join(root, sym, DAY)
        for lb, recv, exch in (("1530", "15:30:01", "15:30:00"), ("1535", "15:39:59", last_fut_exch)):
            write_seg(os.path.join(d, "seg_%s.ndjson.gz" % lb), [
                {"k": "ctl", "ctl": "rotate", "recv_ns": ns(recv), "seg": lb, "process_start_ns": ns("08:50:00")},
                {"k": "pkt", "role": "FUT", "sym": sym, "token": 1, "recv_ns": ns(recv),
                 "exchange_timestamp": "%sT%s+05:30" % (DAY, exch), "volume_traded": 1000}])
    os.makedirs(os.path.join(root, "session", DAY), exist_ok=True)


def run_gen(root, adversarial=False):
    cmd = [sys.executable, "-I", GEN, root, "--day", DAY] + (["--adversarial"] if adversarial else [])
    return subprocess.run(cmd, capture_output=True, text=True)


def read_pkts(path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return [r for r in map(json.loads, fh) if r.get("k") == "pkt"]


def synthetic_files(root):
    return sorted(os.path.join(s, DAY, n) for s in SYMS for n in os.listdir(os.path.join(root, s, DAY))
                  if n[4:8] in LABELS)


# ------------------------------------------------------------------------------------------------------------- guards
def g_tail_order_clean(tmp):
    cells = []
    root = os.path.join(tmp, "a_SYNTH_TAIL")
    make_day(root, "15:34:59")
    g = run_gen(root)
    cells.append((g.returncode == 0, "gen_tail clean exit %s (expected 0) %s" % (g.returncode, (g.stdout + g.stderr).strip()[-200:])))
    want = sorted(os.path.join(s, DAY, "seg_%s.ndjson.gz" % lb) for s in SYMS for lb in LABELS)
    cells.append((synthetic_files(root) == want, "synthetic segments written: %d (expected %d)" % (len(synthetic_files(root)), len(want))))
    for sym in SYMS:
        stamps = ["%sT15:34:59+05:30" % DAY]
        n = 0
        for lb in LABELS:
            pk = read_pkts(os.path.join(root, sym, DAY, "seg_%s.ndjson.gz" % lb))
            n += len(pk)
            stamps += [p["exchange_timestamp"] for p in pk]
        t = [datetime.fromisoformat(s) for s in stamps]
        down = [i for i in range(1, len(t)) if t[i] < t[i - 1]]
        cells.append((n == PER_SEG * len(LABELS) and not down,
                      "%s: %d synthetic packets (expected %d), exchange-time decreases at %s (expected none)"
                      % (sym, n, PER_SEG * len(LABELS), down[:3])))
    return cells


def g_tail_order_refuses(tmp):
    cells = []
    gen = load(GEN, "gen_tail_under_test")
    root = os.path.join(tmp, "b_SYNTH_TAIL")
    make_day(root, "15:41:00")                    # later than the first synthetic packet (15:40:00)
    g = run_gen(root)
    err = (g.stdout + g.stderr).strip()
    cells.append((g.returncode == 3 and "exchange time decreases" in err,
                  "clean tail on an out-of-order day: exit %s (expected 3), message %r" % (g.returncode, err[-160:])))
    left = synthetic_files(root) + (["SYNTHETIC_TAIL.json"] if os.path.exists(os.path.join(root, "SYNTHETIC_TAIL.json")) else [])
    cells.append((left == [], "files written by the refused run: %s (expected none)" % left))
    adv = os.path.join(tmp, "b_SYNTH_TAIL_ADV")
    make_day(adv, "15:41:00")
    ga = run_gen(adv, adversarial=True)
    cells.append((ga.returncode == 0, "control: --adversarial on the same day is not order-checked: exit %s (expected 0)" % ga.returncode))
    # the planting rule: in seg_1540 the planted packet follows synthetic packet i == 6, so it is packet index 7
    pk = read_pkts(os.path.join(adv, "NIFTY", DAY, "seg_1540.ndjson.gz"))
    got = gen.first_decrease([p["exchange_timestamp"] for p in pk])
    cells.append((got == 7, "first_decrease on the adversarial seg_1540: %s (expected 7, the planted 15:29:58 packet)" % got))
    cells.append((gen.first_decrease(["%sT15:40:00+05:30" % DAY, "%sT15:40:05+05:30" % DAY, "%sT15:40:05+05:30" % DAY]) is None,
                  "first_decrease on equal and rising stamps: None"))
    return cells


def g_tail_reuse_sha(tmp):
    cells = []
    rp = load(REPLAY, "replay_under_test")
    real = os.path.join(tmp, "real_day")
    make_day(real, "15:34:59")
    work = os.path.join(tmp, "work")
    os.makedirs(work)

    def attempt(adversarial=False):
        try:
            return rp.make_tail_copy(real, work, DAY, adversarial), None
        except RuntimeError as e:
            return None, str(e)

    raw, err = attempt()
    cells.append((err is None, "new tail passes: %s" % (err or "ok")))
    seg = os.path.join(raw, "NIFTY", DAY, "seg_1545.ndjson.gz")
    meta_p = os.path.join(raw, "SYNTHETIC_TAIL.json")
    before = os.stat(seg).st_mtime_ns
    raw2, err = attempt()
    cells.append((err is None and raw2 == raw and os.stat(seg).st_mtime_ns == before,
                  "untouched tail is reused, not rebuilt: %s" % (err or "ok")))

    def refused(label, want, adversarial=False):
        _r, e = attempt(adversarial)
        cells.append((e is not None and "reused" in e and want in e, "%s -> refused for %r: %s" % (label, want, e)))

    orig = open(seg, "rb").read()
    open(seg, "wb").write(orig[:-1] + bytes([orig[-1] ^ 1]))
    refused("one byte changed in NIFTY seg_1545", "sha256 mismatch NIFTY/%s/seg_1545.ndjson.gz" % DAY)
    open(seg, "wb").write(orig)
    meta_b = open(meta_p, "rb").read()
    m = json.loads(meta_b)
    m["generator_sha256"] = "0" * 64
    open(meta_p, "w", encoding="utf-8").write(json.dumps(m))
    refused("generator_sha256 changed", "generator_sha256 %s" % ("0" * 64))
    open(meta_p, "wb").write(meta_b)
    os.rename(seg, seg + ".away")
    refused("listed file missing", "missing NIFTY/%s/seg_1545.ndjson.gz" % DAY)
    os.rename(seg + ".away", seg)
    os.rename(meta_p, meta_p + ".away")
    refused("SYNTHETIC_TAIL.json missing", "SYNTHETIC_TAIL.json")
    os.rename(meta_p + ".away", meta_p)
    shutil.copytree(raw, raw + "_ADV")
    refused("clean tail offered as the adversarial one", "adversarial False != True", adversarial=True)
    _r, e = attempt()
    cells.append((e is None, "restored tail passes again: %s" % (e or "ok")))
    return cells


GUARDS = (("tail-order-clean", g_tail_order_clean), ("tail-order-refuses", g_tail_order_refuses),
          ("tail-reuse-sha", g_tail_reuse_sha))


def main():
    tmp = tempfile.mkdtemp(prefix="tape_t0_2_fix_")
    passed = 0
    try:
        for name, fn in GUARDS:
            try:
                os.makedirs(os.path.join(tmp, name))
                cells = fn(os.path.join(tmp, name))
            except Exception:
                cells = [(False, "EXCEPTION " + traceback.format_exc().strip().splitlines()[-1])]
            ok = bool(cells) and all(c for c, _ in cells)
            passed += ok
            print("%s %s" % ("PASS" if ok else "FAIL", name))
            for c, msg in cells:
                print("    [%s] %s" % ("ok" if c else "XX", msg))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok = passed == len(GUARDS)
    print("TAPE T0.2 FIXTURES %s (%d/%d guards)" % ("PASS" if ok else "FAIL", passed, len(GUARDS)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
