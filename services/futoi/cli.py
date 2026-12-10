"""futoi live / write-clear / db-literal-check (plan sections 4, 5, 8.1, 8.2, 9.4). Owns every
CLI-level refusal (ENABLED gate, --db-write/DSN wiring) -- run_day() itself enforces none of these,
so cli.main is the only place they can be bypassed.

The __main__ block at the bottom is the ONLY caller that constructs real adapters
(services.futoi.live) -- every adapter constructor there is cheap (stores config, opens nothing),
so nothing risky happens before main()'s own ENABLED/db-write/DSN gates have already run.
"""
from __future__ import annotations

import argparse
import os
import re
import resource
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from services.futoi import creds, dbwrite, eod as eod_mod, runner

_IST = ZoneInfo("Asia/Kolkata")

ENABLED_ENV = "MERDIAN_FUTOI_1M_ENABLED"
W_DSN_ENV = "FUTOI_W_DSN"
CLEAR_STALE_S = 180

# Options named in the plan but NOT implemented this round -- removed from the parser rather than
# left inert (G2b finding #7): --kill-file (no designed external-kill-signal check),
# --disk-floor-mb (no designed disk-space check), --start (no designed override beyond
# resume_from, which is test-only), --db-batch-rows (dbwrite.render_upsert's batch_size stays at
# its coded default; nothing threads an override through yet), --test-redate-today (the `live`
# subcommand's redate path is not wired; write-clear's OWN --test-redate is unrelated and unchanged).


def _parse_args(argv):
    ap = argparse.ArgumentParser(prog="futoi")
    sub = ap.add_subparsers(dest="cmd")

    live = sub.add_parser("live")
    live.add_argument("--day")  # optional: defaults to today IST in main() -- systemd's ExecStart=
                                 # cannot expand strftime codes, so the unit template never passes it
    live.add_argument("--out", required=True)
    live.add_argument("--clock", default="sim")
    live.add_argument("--db-write", action="store_true")
    live.add_argument("--check", action="store_true")
    live.add_argument("--rss-cap-mb", type=int)
    live.add_argument("--max-grid-points", type=int)

    wc = sub.add_parser("write-clear")
    wc.add_argument("--out", required=True)
    wc.add_argument("--note", required=True)
    wc.add_argument("--day")
    wc.add_argument("--test-redate", action="store_true")

    sub.add_parser("db-literal-check")

    eod = sub.add_parser("eod")
    eod.add_argument("--date")
    eod.add_argument("--today", action="store_true")
    eod.add_argument("--final-after")
    eod.add_argument("--from", dest="date_from")
    eod.add_argument("--to", dest="date_to")
    eod.add_argument("--pace", type=float, default=3.0)
    eod.add_argument("--check", action="store_true")
    eod.add_argument("--dry-run", action="store_true")
    eod.add_argument("--out")

    return ap.parse_args(argv)


def main(argv, env, dhan=None, sink_factory=None, row_source=None, cred_reader=None,
         ledger_factory=None, clock_impl=None, real_check_fn=None, startup_check_fn=None,
         gate_env_fn=None, eod_fetch_fn=None, eod_dsn=None, eod_base_env=None,
         eod_ledger_factory=None, eod_gate_env_fn=None, eod_now_hhmm_fn=None,
         eod_today_iso_fn=None, eod_is_trading_day_fn=None, eod_read_loaded_shas_fn=None):
    """`env` IS the caller's own dict (never copied) -- FUTOI_W_DSN must be visibly popped from
    the CALLER's object, matching core.execution_log's own "pop the secret" convention."""
    env = env if env is not None else {}
    args = _parse_args(argv)

    if args.cmd == "live":
        if args.check:
            # --check is a diagnostic: it runs regardless of the ENABLED gate (an operator wants
            # to verify the role/grants even while the writer is disabled), writes nothing, and
            # makes no Dhan request (plan section 8.1/8.2).
            rc = check(args.out, db_write=True)
            if rc != 0:
                print("CHECK FAIL liveness_refused")
                return rc
            fn = real_check_fn
            if fn is None:
                from services.futoi.live import real_check as fn
            passed, reason = fn(args.out, env)
            print("CHECK PASS" if passed else "CHECK FAIL %s" % reason)
            return 0 if passed else 1

        if env.get(ENABLED_ENV) != "1":
            return 0  # requirement 1: unset or anything but "1" is OFF, exit 0 before any Dhan call
        dsn = env.pop(W_DSN_ENV, None)
        if dsn and not args.db_write:
            return 2  # DSN present without --db-write is a refusal, not a silent dry run
        if args.db_write and not dsn:
            return 2
        db_write = bool(args.db_write and dsn)

        # G2c item J: zero-arg, injected -- exactly like dhan/sink_factory, a caller that does not
        # pass gate_env_fn gets the OLD behaviour (nothing read, proceed). __main__ is the only
        # caller that passes one for real; the frozen g_off guards never do, so they never cause
        # the real engine .env at /home/ssm-user/meridian-engine/.env to be read (rule 19). A
        # result of None means the gate credential was missing/empty -- exit 2.
        if gate_env_fn is not None:
            engine_env = gate_env_fn()
            if engine_env is None:
                return 2

        day_iso = args.day or datetime.now(_IST).date().isoformat()
        return runner.run_day(
            day_iso, dhan=dhan, sink_factory=sink_factory if db_write else None, out=args.out,
            clock=args.clock or "sim", max_grid_points=args.max_grid_points, db_write=db_write,
            row_source=row_source, cred_reader=cred_reader, ledger_factory=ledger_factory,
            clock_impl=clock_impl, rss_cap_mb=args.rss_cap_mb, startup_check_fn=startup_check_fn,
        )

    if args.cmd == "write-clear":
        return write_clear(args.out, note=args.note, day=args.day, test_redate=args.test_redate)

    if args.cmd == "db-literal-check":
        return 0

    if args.cmd == "eod":
        return eod_dispatch(
            args, env, fetch_fn=eod_fetch_fn, dsn=eod_dsn, base_env=eod_base_env,
            ledger_factory=eod_ledger_factory, gate_env_fn=eod_gate_env_fn,
            now_hhmm_fn=eod_now_hhmm_fn, today_iso_fn=eod_today_iso_fn,
            is_trading_day_fn=eod_is_trading_day_fn, read_loaded_shas_fn=eod_read_loaded_shas_fn,
        )

    return 2


def _default_eod_ledger_factory(expected_writes=None):
    from core.execution_log import ExecutionLog
    return ExecutionLog(script_name="capture_futures_oi_eod", product_relation="futures_oi_eod",
                         expected_writes=expected_writes)


def _close_eod_ledger(ledger, rc, results):
    """Closes the ledger row EXACTLY once, from the one return point each eod_dispatch branch
    reaches on its way out -- mirrors runner._close_ledger: a ledger failure here must never
    change the exit code the caller already decided on. `results` is the per-symbol dict
    run_date/run_today returns, or None for run_today's already-loaded short-circuit and for
    --check (which never constructs a ledger at all, same as live --check).

    R5-B: "written" means the rows of that symbol actually reached the table in THIS run -- status
    "ok" AND write_rc "sent". A dry run's "skipped" is deliberately NOT a write. A run that wrote
    one exchange while the other's file is merely not published yet is therefore SUCCESS (partial),
    not SKIPPED_NO_INPUT, which asserts the run did nothing; rc is unchanged on every path, and the
    final-after escalation stays DEPENDENCY_MISSING whatever was written."""
    if ledger is None:
        return
    try:
        if results is None:
            ledger.complete()
            return
        refused = [r.get("reason") for r in results.values()
                   if r.get("status") in ("refused", "write_failed")]
        if refused:
            ledger.exit_with_reason("DATA_ERROR", exit_code=rc, error_message=",".join(refused))
        elif any(r.get("status") == "not_published" for r in results.values()):
            written = [sym for sym, _ex in eod_mod.SYMBOL_EXCHANGES
                       if (results.get(sym) or {}).get("status") == "ok"
                       and (results.get(sym) or {}).get("write_rc") == "sent"]
            waiting = [sym for sym, _ex in eod_mod.SYMBOL_EXCHANGES
                       if (results.get(sym) or {}).get("status") == "not_published"]
            wrote_note = ("wrote %s" % ", ".join(written)) if written else None
            if rc == 0:
                if written:
                    ledger.complete(notes="partial: %s waiting; %s" % (", ".join(waiting), wrote_note))
                else:
                    ledger.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0, notes="waiting")
            else:
                ledger.exit_with_reason("DEPENDENCY_MISSING", exit_code=rc,
                                         error_message="not_published", notes=wrote_note)
        else:
            ledger.complete()
    except Exception:  # noqa: BLE001 -- the ledger must never change what already happened
        pass


def eod_dispatch(args, env, fetch_fn=None, dsn=None, base_env=None, ledger_factory=None,
                  gate_env_fn=None, now_hhmm_fn=None, today_iso_fn=None, is_trading_day_fn=None,
                  read_loaded_shas_fn=None):
    """Owns every eod-subcommand refusal/dispatch decision (plan E4 item 2); eod.py itself knows
    nothing about argv, the trading-calendar gate or script_execution_log -- exactly the same
    split cli.py/runner.py already have for `live`."""
    ledger_factory = ledger_factory or _default_eod_ledger_factory

    if args.check:
        passed, parsed = eod_mod.check(dsn, base_env=base_env)
        _passed_again, summary = dbwrite.eod_check_verdict(parsed)
        print("CHECK %s role=%r bypassrls=%r insert_ok=%r delete_ok=%r" % (
            "PASS" if passed else "FAIL", parsed.get("role"), parsed.get("bypassrls"),
            summary["insert_ok"], summary["delete_ok"]))
        return 0 if passed else 1

    if gate_env_fn is not None and gate_env_fn() is None:
        return 2

    if args.today:
        import core.trading_calendar_gate as _gate_mod
        import core.execution_log as _execlog_mod  # noqa: F401 -- import-order probe target

        today_iso = (today_iso_fn or (lambda: datetime.now(_IST).date().isoformat()))()
        ledger = ledger_factory(expected_writes=None)
        try:
            _gate_mod.assert_trading_day_or_exit(ledger)
        except SystemExit as exc:
            return exc.code if exc.code is not None else 0

        now_hhmm = (now_hhmm_fn or (lambda: datetime.now(_IST).strftime("%H:%M")))()
        rc, results = eod_mod.run_today(
            today_iso, now_hhmm, final_after=args.final_after or "20:00", out_root=args.out,
            fetch_fn=fetch_fn, dsn=dsn, base_env=base_env, dry_run=args.dry_run, ledger=ledger,
            read_loaded_shas_fn=read_loaded_shas_fn,
        )
        _close_eod_ledger(ledger, rc, results)
        return rc

    if args.date_from and args.date_to:
        is_td_fn = is_trading_day_fn
        if is_td_fn is None:
            import core.trading_calendar_gate as _gate_mod
            is_td_fn = _gate_mod.is_trading_day
        ledger = ledger_factory(expected_writes=None)
        rc = eod_mod.run_range(
            args.date_from, args.date_to, out_root=args.out, pace_s=args.pace, fetch_fn=fetch_fn,
            dsn=dsn, base_env=base_env, dry_run=args.dry_run, ledger=ledger,
            is_trading_day_fn=is_td_fn,
        )
        try:
            if ledger is not None:
                ledger.complete() if rc == 0 else ledger.exit_with_reason("DATA_ERROR", exit_code=rc)
        except Exception:  # noqa: BLE001
            pass
        return rc

    if args.date:
        ledger = ledger_factory(expected_writes=None)
        results = eod_mod.run_date(args.date, out_root=args.out, fetch_fn=fetch_fn, dsn=dsn,
                                    base_env=base_env, dry_run=args.dry_run, ledger=ledger)
        for symbol, _exchange in eod_mod.SYMBOL_EXCHANGES:
            r = results[symbol]
            tag = r["status"] + ((":" + r["reason"]) if r.get("reason") else "")
            print("EOD %s %s %s" % (args.date, symbol, tag))
        rc = eod_mod.exit_code_for(results)
        _close_eod_ledger(ledger, rc, results)
        return rc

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
    """--check's LIVENESS half: refused while a session of ANY day is live (CHECK-DURING-SESSION),
    so an operator sanity check can never contend for the one permitted write-role connection. This
    function's own signature/behaviour is unchanged from G2 -- main()'s --check dispatch runs it
    first, then (only if it returns 0) performs the real role/privilege verification."""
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


def _real_adapters(env, dsn_snapshot):
    """Constructed ONLY from __main__, after argv is parsed -- every constructor here is cheap
    (stores config; none opens a file, a socket or a subprocess), so building this tuple is safe
    regardless of what main() goes on to decide. The actual credential read, network request,
    psql invocation and ExecutionLog insert all happen lazily, inside the methods main()/run_day()
    reach only once the ENABLED/db-write/DSN gates have already passed.

    `dsn_snapshot` is `os.environ[W_DSN_ENV]` read BEFORE main() pops it (main() must still pop it
    from the real os.environ -- OFF-DSN-KEPT -- so sink_factory cannot read it from there once
    main() has run; it is captured here, once, into this closure instead). sink_factory stays a
    plain zero-argument callable, matching the one every existing caller of main() already uses."""
    from services.futoi.live import (
        DhanQuoteClient, PsqlSink, ScripmasterSource, build_cred_reader, build_ledger_factory,
        build_startup_check_fn, real_check,
    )

    dhan = DhanQuoteClient(env)
    row_source = ScripmasterSource(env)
    cred_reader = build_cred_reader(env)
    ledger_factory = build_ledger_factory(env)
    startup_check_fn = build_startup_check_fn(dsn_snapshot)

    def sink_factory():
        return PsqlSink(dsn_snapshot, base_env=os.environ)

    return dhan, sink_factory, row_source, cred_reader, ledger_factory, real_check, startup_check_fn


def _gate_env_or_exit(engine_env_path):
    """G2c item J: parse the engine .env, check preflight_gate_credential on it, and -- only if
    that passes -- set SUPABASE_URL/SUPABASE_SERVICE_ROLE_KEY into os.environ, BEFORE core.* is
    ever imported (plan section 6.6, Q-OP-10; core.trading_calendar_gate/core.execution_log are
    both imported lazily, inside runner.run_day, never at this module's own import time, so this
    function running first -- from main(), only on the live path, only after the ENABLED and
    DSN/--db-write checks -- is enough to guarantee the order).

    Returns the parsed engine-env dict on success. On a missing/empty gate credential, prints the
    refusal reason (never a value from the dict) and returns None -- the caller exits 2."""
    import sys as _sys
    from services.futoi import live
    engine_env = live.read_engine_env(engine_env_path)
    if not runner.preflight_gate_credential(engine_env):
        print("refused: the calendar gate credential is not available", file=_sys.stderr)
        return None
    live.set_supabase_env_from_engine(engine_env)
    return engine_env


if __name__ == "__main__":
    import sys

    _dsn_snapshot = os.environ.get(W_DSN_ENV)
    (_dhan, _sink_factory, _row_source, _cred_reader, _ledger_factory, _real_check,
     _startup_check_fn) = _real_adapters(os.environ, _dsn_snapshot)

    def _gate_env_fn():
        return _gate_env_or_exit(creds.resolve_engine_env_path(os.environ))

    _eod_dsn = None
    if len(sys.argv) > 1 and sys.argv[1] == "eod":
        # Lazy: only an `eod` invocation ever reads ~/.futoi_eod_w_env, so `live`/`write-clear`
        # are unaffected by that file's absence on a box that has not run eod yet.
        try:
            _eod_dsn = eod_mod.eod_w_dsn(os.environ)
        except Exception:  # noqa: BLE001 -- a missing/unreadable DSN file surfaces inside
            # eod_dispatch itself (a real send_upsert/check call with dsn=None fails loudly there),
            # never here, so --check still prints a reason instead of a bare traceback.
            _eod_dsn = None

    sys.exit(main(
        sys.argv[1:], os.environ, dhan=_dhan, sink_factory=_sink_factory, row_source=_row_source,
        cred_reader=_cred_reader, ledger_factory=_ledger_factory, real_check_fn=_real_check,
        startup_check_fn=_startup_check_fn, gate_env_fn=_gate_env_fn, eod_dsn=_eod_dsn,
        eod_gate_env_fn=_gate_env_fn,
    ))
