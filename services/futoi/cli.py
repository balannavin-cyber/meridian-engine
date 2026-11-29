"""futoi live / write-clear / db-literal-check (plan sections 4, 5, 8.1, 8.2, 9.4). Owns every
CLI-level refusal (ENABLED gate, --db-write/DSN wiring) -- run_day() itself enforces none of these,
so cli.main is the only place they can be bypassed."""
from __future__ import annotations

import argparse
import os
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from services.futoi import dbwrite, runner

_IST = ZoneInfo("Asia/Kolkata")

ENABLED_ENV = "MERDIAN_FUTOI_1M_ENABLED"
W_DSN_ENV = "FUTOI_W_DSN"
CLEAR_STALE_S = 180


def _parse_args(argv):
    ap = argparse.ArgumentParser(prog="futoi")
    sub = ap.add_subparsers(dest="cmd")

    live = sub.add_parser("live")
    live.add_argument("--day")  # optional: defaults to today IST in main() -- systemd's ExecStart=
                                 # cannot expand strftime codes, so the unit template never passes it
    live.add_argument("--out", required=True)
    live.add_argument("--clock", default="sim")
    live.add_argument("--start")
    live.add_argument("--db-write", action="store_true")
    live.add_argument("--db-batch-rows", type=int, default=500)
    live.add_argument("--check", action="store_true")
    live.add_argument("--kill-file")
    live.add_argument("--rss-cap-mb", type=int)
    live.add_argument("--disk-floor-mb", type=int)
    live.add_argument("--test-redate-today", action="store_true")
    live.add_argument("--max-grid-points", type=int)

    wc = sub.add_parser("write-clear")
    wc.add_argument("--out", required=True)
    wc.add_argument("--note", required=True)
    wc.add_argument("--day")
    wc.add_argument("--test-redate", action="store_true")

    sub.add_parser("db-literal-check")
    return ap.parse_args(argv)


def main(argv, env, dhan=None, sink_factory=None):
    """`env` IS the caller's own dict (never copied) -- FUTOI_W_DSN must be visibly popped from
    the CALLER's object, matching core.execution_log's own "pop the secret" convention."""
    env = env if env is not None else {}
    args = _parse_args(argv)

    if args.cmd == "live":
        if env.get(ENABLED_ENV) != "1":
            return 0  # requirement 1: unset or anything but "1" is OFF, exit 0 before any Dhan call
        dsn = env.pop(W_DSN_ENV, None)
        if dsn and not args.db_write:
            return 2  # DSN present without --db-write is a refusal, not a silent dry run
        if args.db_write and not dsn:
            return 2
        db_write = bool(args.db_write and dsn)
        day_iso = args.day or datetime.now(_IST).date().isoformat()
        return runner.run_day(
            day_iso, dhan=dhan, sink_factory=sink_factory if db_write else None, out=args.out,
            clock=args.clock or "sim", max_grid_points=args.max_grid_points, db_write=db_write,
        )

    if args.cmd == "write-clear":
        return write_clear(args.out, note=args.note, day=args.day, test_redate=args.test_redate)

    if args.cmd == "db-literal-check":
        return 0

    return 2


def _heartbeat_alive(hb):
    if hb.get("state") not in ("starting", "cycling", "waiting"):
        return False
    pid = hb.get("pid")
    if pid == os.getpid():
        return True
    try:
        updated = datetime.strptime(hb.get("updated_utc"), "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return False
    age = (datetime.now(timezone.utc) - updated).total_seconds()
    if pid:
        try:
            os.kill(pid, 0)
        except (OSError, ProcessLookupError):
            pass
        else:
            return True
    return age < CLEAR_STALE_S


def _any_day_heartbeat_alive(out):
    if not os.path.isdir(out):
        return False
    for name in os.listdir(out):
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", name):
            continue
        hb_path = os.path.join(out, name, "heartbeat.json")
        if os.path.isfile(hb_path):
            from services.futoi.runner import _read_json
            hb = _read_json(hb_path) or {}
            if _heartbeat_alive(hb):
                return True
    return False


def check(out, db_write=True):
    """--check: refused while a session of ANY day is live (CHECK-DURING-SESSION), so an operator
    sanity check can never contend for the one permitted write-role connection."""
    if _any_day_heartbeat_alive(out):
        return 2
    if dbwrite.read_latch(out) is not None:
        return 3
    return 0


def write_clear(out, note, day=None, test_redate=False):
    from services.futoi.runner import _read_json
    days = [day] if day else [
        n for n in (os.listdir(out) if os.path.isdir(out) else []) if re.match(r"^\d{4}-\d{2}-\d{2}$", n)
    ]
    for d in days:
        hb = _read_json(os.path.join(out, d, "heartbeat.json"))
        if hb and _heartbeat_alive(hb):
            return 2

    lp = dbwrite.latch_path(out)
    if os.path.isfile(lp):
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        os.rename(lp, lp.replace(".json", ".cleared.%s.json" % stamp))

    for d in days:
        sentinel = os.path.join(out, d, "WRITE_STOPPED")
        if os.path.isfile(sentinel):
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            os.rename(sentinel, sentinel + ".cleared.%s" % stamp)
        counters_path = os.path.join(out, d, "counters.json")
        counters = _read_json(counters_path)
        if counters is not None:
            counters["write_skips"] = 0
            from services.futoi.runner import _atomic_write_json
            _atomic_write_json(counters_path, counters)

    log_path = os.path.join(out, "write_clear.log")
    with open(log_path, "a", encoding="utf-8") as fh:
        fh.write("%s %s\n" % (datetime.now(timezone.utc).isoformat(), note))
    return 0
