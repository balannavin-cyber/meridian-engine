#!/usr/bin/env python3
"""PIN-1: does a firm pin mark a contained expiry? Reads one stored file. No database, no network.

S110_PIN1. Frozen text: docs/research/s110/meridian_trade_PIN1_firm_pin_containment_v1.1_FOR_FREEZE_2026-12-16.md
(frozen Wed 16 Dec 2026 12:09 IST). Window A only: the run file of the pin behaviour study of 21 Nov 2026.

Stage 0 prints counts and reads no outcome. Stage 1 reads outcomes only for an index whose two groups each hold
10 or more expiries at the primary observation.

Usage:
  python3 run_pin1.py --stage 0 --file ~/meridian-cc/docs/research/pin_proof/lookback_v5/runs.csv
  python3 run_pin1.py --stage 1 --file ~/meridian-cc/docs/research/pin_proof/lookback_v5/runs.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from merdian_compute.situations import pintest as P  # noqa: E402

VERSION = "PIN1-v1"
FROZEN_SHA256 = "305dc48d561112906352fa3a3e90832a8cc409118fb6c368ebf5b7f698d7cd9f"
OUT_DIR = os.path.join(ENGINE, "runtime", "pin1")
PARTS = ("seq_move", "gap", "morning", "start_dist")


def read_rows(path: str) -> list:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stage0(rows: list) -> dict:
    """Counts only. Nothing after an observation is read."""
    data = P.index(rows)
    obs = P.observations(data)
    cuts = P.finish(obs)
    table = {f"{s}:{oid}": P.counts(obs, s, oid) for s in sorted(data) for oid in P.OBS}
    return {"data": data, "obs": obs, "cuts": cuts, "counts": table}


def stage1(rows: list) -> dict:
    s0 = stage0(rows)
    out = {}
    for symbol in sorted(s0["data"]):
        c = s0["counts"][f"{symbol}:P"]
        if not P.large_enough(c):
            out[symbol] = {"result": "INADEQUATE", "counts_at_P": c, "note": "outcomes not read"}
            continue
        res = {}
        for oid in P.OBS:
            g = P.group(s0["obs"], symbol, oid)
            for o in g:
                o.update(P.outcome(s0["data"][symbol], o))
            block = {"groups": P.describe(g, P.OUTCOME_KEYS + PARTS),
                     "near_pin": P.describe([o for o in g if o["near_pin"]], ("D", "max_abs")),
                     "far_from_pin": P.describe([o for o in g if not o["near_pin"]], ("D", "max_abs")),
                     "rank_sum": P.rank_sum([o["D"] for o in g if o["firm"]], [o["D"] for o in g if not o["firm"]])}
            if oid == "P":
                block["verdict"] = P.verdict(g)
            res[oid] = block
        out[symbol] = {"result": res["P"]["verdict"]["result"], "counts_at_P": c, "by_observation": res}
    return {"counts": s0["counts"], "cuts": s0["cuts"], "results": out}


def _fmt(v) -> str:
    return "-" if v is None else (f"{v:.3f}" if isinstance(v, float) else str(v))


def print_counts(counts: dict, cuts: dict) -> None:
    print("Counts (expiries). No outcome is read in this table.")
    hdr = ("index:obs", "expiries", "valid", "held", "lead>=0.05", "FIRM", "NOT FIRM", "F+quiet", "F+not", "N+quiet",
           "N+not", "quiet?", "crosses", "quiet cut")
    print(" | ".join(hdr))
    for key, c in counts.items():
        print(" | ".join(str(x) for x in (key, c["expiries"], c["valid"], c["held"], c["clear_lead"], c["firm"],
                                          c["not_firm"], c["firm_quiet"], c["firm_not_quiet"], c["not_firm_quiet"],
                                          c["not_firm_not_quiet"], c["quiet_unknown"], c["crosses_a_session"],
                                          _fmt(cuts.get(key)))))
        for reason, n in sorted(c["excluded"].items()):
            print(f"    excluded {n}: {reason}")
    for key, c in counts.items():
        if key.endswith(":P"):
            print(f"{key} groups large enough for stage 1: {'yes' if P.large_enough(c) else 'NO (INADEQUATE)'}")


def print_results(res: dict) -> None:
    for symbol, r in res["results"].items():
        print(f"\n=== {symbol}: {r['result']} ===")
        if "by_observation" not in r:
            print("  " + r["note"])
            continue
        for oid, b in r["by_observation"].items():
            t = b["rank_sum"]
            print(f"  observation {oid}: FIRM n={t['n_firm']}, NOT FIRM n={t['n_other']}, "
                  f"share of pairs where FIRM moved less={_fmt(t['share_firm_less'])}, one-sided p={_fmt(t['p'])}")
            for k in P.OUTCOME_KEYS + PARTS:
                f, n = b["groups"]["firm"][k], b["groups"]["not_firm"][k]
                print(f"    median {k:<16} FIRM {_fmt(f['median']):>9} (n={f['n']})   NOT FIRM {_fmt(n['median']):>9} (n={n['n']})")
            for name in ("near_pin", "far_from_pin"):
                f, n = b[name]["firm"], b[name]["not_firm"]
                print(f"    {name:<13} median D  FIRM {_fmt(f['D']['median'])} (n={f['n']})   NOT FIRM {_fmt(n['D']['median'])} (n={n['n']})")
            if oid == "P":
                v = b["verdict"]
                print(f"    median D: FIRM {_fmt(v['median_firm'])}, NOT FIRM {_fmt(v['median_other'])}, "
                      f"difference {_fmt(v.get('median_difference'))}")
                for name, cell in (v.get("cells") or {}).items():
                    print(f"    cell {name:<20} n={cell['n']} median D {_fmt(cell['median'])}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    ap.add_argument("--stage", type=int, choices=(0, 1), required=True)
    a = ap.parse_args()
    path = os.path.expanduser(a.file)
    got = sha256(path)
    if got != FROZEN_SHA256:
        print(f"STOP: this is not the frozen file. sha256 {got}, expected {FROZEN_SHA256}")
        return 2
    rows = read_rows(path)
    print(f"{VERSION} stage {a.stage}; file sha256 matches the frozen value; {len(rows)} runs")
    os.makedirs(OUT_DIR, exist_ok=True)
    if a.stage == 0:
        s0 = stage0(rows)
        print_counts(s0["counts"], s0["cuts"])
        payload = {"version": VERSION, "stage": 0, "sha256": got, "counts": s0["counts"], "cuts": s0["cuts"]}
    else:
        res = stage1(rows)
        print_counts(res["counts"], res["cuts"])
        print_results(res)
        payload = dict(res, version=VERSION, stage=1, sha256=got)
    out = os.path.join(OUT_DIR, f"PIN1-S{a.stage}-A.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, default=str)
    print(f"written {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
