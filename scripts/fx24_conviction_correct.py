#!/usr/bin/env python3
"""FX-24 (fix lane, FIX1): correct gex_cycle_history.conviction on NIFTY 23 Dec 2026, leg 29 Dec 2026.

The defect. Nine rows, 08:30 to 09:10 IST, were written before the 25 Dec calendar row was closed
(FX-04, about 09:14 IST on 23 Dec), so the writer counted 25 Dec as a trading day: t_days 4 where the
answer is 3. conviction = (1 - runnerup_share_ratio) * boost(t_days) is the only stored column that uses
the count. Design: claude/fix/FX24_design_2026-12-28.md, accepted by the engine 29 Dec with three changes
(minute-level time test; BEFORE / DONE / PARTIAL states with --resume; rollback file first).

Scope, FIXED here and never taken from arguments: symbol NIFTY, expiry_date 2026-12-29,
ts >= 2026-12-23 00:00 IST and ts < 2026-12-24 00:00 IST. 24 Dec is a reserved index-day and is never read.

Classification, by EXACT equality with the writer's own function (merdian_compute.cycle.conviction_for):
  CORRECT  stored conviction == conviction_for(r, t_now)
  TARGET   stored conviction == conviction_for(r, t_now + 1)       (25 Dec counted open)
  OTHER    anything else, or a NULL ratio / conviction
States (counts written here before the first run, never taken from a run):
  BEFORE   88 rows: 9 TARGET, one in each of the nine named minutes, all created before 09:14 IST;
           79 CORRECT, all from 09:15 IST; 0 OTHER
  DONE     88 rows: 0 TARGET, 88 CORRECT, 0 OTHER                       -> writes nothing
  PARTIAL  88 rows: 1..8 TARGET, each in one of the nine named minutes and created before 09:14 IST;
           the rest CORRECT; every CORRECT row before 09:15 IST is in one of the nine minutes; 0 OTHER
           -> reported, and refused unless --resume
  anything else -> UNEXPECTED, refused.
The time test compares the IST MINUTE (HH:MM): rows are stamped a few seconds after the mark (09:10:05).

Modes (box, as the engine user, from the repo root, under ( ulimit -v 700000; ... ); refuses Mon-Fri 08:30-15:55 IST):
  python3 -B scripts/fx24_conviction_correct.py                 --check (default): read, classify, write nothing
  python3 -B scripts/fx24_conviction_correct.py --apply         BEFORE -> rollback file first, then 9 guarded updates
  python3 -B scripts/fx24_conviction_correct.py --apply --resume  PARTIAL -> finish, using the existing rollback file
  python3 -B scripts/fx24_conviction_correct.py --rollback      restore the old values, guarded on the new ones
Each update sets `conviction` ONLY, filtered on (symbol, expiry_date, ts) AND conviction = <old value>, and must
change exactly one row. The rollback file runtime/fx24_conviction_rollback.json (mode 600, never pasted) is
written, closed and read back BEFORE the first update; if that fails nothing is written. --resume never
overwrites it. Output is IST times, classes, counts and verdicts only: no conviction, ratio or level is printed.
Exit: 0 ok (check recognised a state, apply/rollback finished), 2 refused, 1 stopped part-way.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, time as dtime, timedelta
from pathlib import Path
from typing import Any, Callable, Optional
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from merdian_compute.cycle import _norm_frac, conviction_for, trading_days_between  # noqa: E402

IST = ZoneInfo("Asia/Kolkata")
TABLE = "gex_cycle_history"
SYMBOL = "NIFTY"
EXPIRY = "2026-12-29"
DAY = date(2026, 12, 23)
LO = datetime(2026, 12, 23, 0, 0, tzinfo=IST)
HI = datetime(2026, 12, 24, 0, 0, tzinfo=IST)
HOLIDAY = "2026-12-25"
T_NOW_EXPECTED = 3
TARGET_MINUTES = tuple(f"{h:02d}:{m:02d}" for h, m in
                       [(8, 30), (8, 35), (8, 40), (8, 45), (8, 50), (8, 55), (9, 0), (9, 5), (9, 10)])
CORRECT_FROM = "09:15"
WRITTEN_BEFORE = datetime(2026, 12, 23, 9, 14, tzinfo=IST)
EXPECT_TOTAL, EXPECT_TARGET, EXPECT_CORRECT = 88, 9, 79
PAGE = 1000
COLS = "symbol,expiry_date,ts,runnerup_share_ratio,conviction,created_at"
ROLLBACK = REPO / "runtime" / "fx24_conviction_rollback.json"


class Refused(Exception):
    pass


def _dt(s: str) -> datetime:
    """Parse a stamp as PostgREST sends it. It trims trailing zeros from the fraction, and the box's
    Python 3.10 fromisoformat takes exactly 3 or 6 digits, so the fraction is padded first with the
    repo's own normaliser (merdian_compute.cycle._norm_frac). Used for reading only: the key sent back
    in an update is always the raw ts string as read."""
    return datetime.fromisoformat(_norm_frac(str(s).replace("Z", "+00:00")))


def ist_minute(ts: str) -> str:
    return _dt(ts).astimezone(IST).strftime("%H:%M")


def market_hours_now(now: Optional[datetime] = None) -> bool:
    n = (now or datetime.now(IST)).astimezone(IST)
    return n.weekday() < 5 and dtime(8, 30) <= n.time() < dtime(15, 55)


def read_rows(client: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    start = 0
    while True:
        rows = (client.table(TABLE).select(COLS)
                .eq("symbol", SYMBOL).eq("expiry_date", EXPIRY)
                .gte("ts", LO.isoformat()).lt("ts", HI.isoformat())
                .order("ts").range(start, start + PAGE - 1).execute().data) or []
        out.extend(rows)
        if len(rows) < PAGE:
            break
        start += PAGE
    for r in out:  # the bound is also checked on what came back, so a dropped filter refuses
        t = _dt(r["ts"])
        if not (LO <= t < HI) or r.get("symbol") != SYMBOL or str(r.get("expiry_date")) != EXPIRY:
            raise Refused(f"a row outside the fixed scope came back (IST {t.astimezone(IST):%Y-%m-%d %H:%M})")
    return out


def holiday_is_closed(client: Any) -> bool:
    rows = (client.table("trading_calendar").select("trade_date,is_open,open_time")
            .eq("trade_date", HOLIDAY).execute().data) or []
    return len(rows) == 1 and rows[0].get("is_open") is False


def t_counts(is_open: Callable[[str], bool]) -> tuple[int, int]:
    t_now = trading_days_between(DAY, date.fromisoformat(EXPIRY), is_open)
    if t_now != T_NOW_EXPECTED:
        raise Refused(f"t_now={t_now}, want {T_NOW_EXPECTED} (24, 28 and 29 Dec open; 25 Dec closed)")
    return t_now, t_now + 1


def classify(row: dict[str, Any], t_now: int, t_old: int) -> str:
    r, c = row.get("runnerup_share_ratio"), row.get("conviction")
    if r is None or c is None:
        return "OTHER"
    if float(c) == conviction_for(r, t_now, True)[0]:
        return "CORRECT"
    if float(c) == conviction_for(r, t_old, True)[0]:
        return "TARGET"
    return "OTHER"


def state_of(rows: list[dict[str, Any]], classes: list[str]) -> str:
    n_t, n_c, n_o = classes.count("TARGET"), classes.count("CORRECT"), classes.count("OTHER")
    if len(rows) != EXPECT_TOTAL or n_o:
        return "UNEXPECTED"
    mins = [ist_minute(r["ts"]) for r in rows]
    t_rows = [(m, r) for m, r, k in zip(mins, rows, classes) if k == "TARGET"]
    c_mins = [m for m, k in zip(mins, classes) if k == "CORRECT"]
    t_ok = (all(m in TARGET_MINUTES for m, _ in t_rows)
            and len({m for m, _ in t_rows}) == len(t_rows)
            and all(_dt(r["created_at"]) < WRITTEN_BEFORE for _, r in t_rows))
    early_correct = [m for m in c_mins if m < CORRECT_FROM]
    if n_t == EXPECT_TARGET and n_c == EXPECT_CORRECT and t_ok and not early_correct:
        return "BEFORE"
    if n_t == 0 and n_c == EXPECT_TOTAL:
        return "DONE"
    if 0 < n_t < EXPECT_TARGET and n_c == EXPECT_TOTAL - n_t and t_ok \
            and all(m in TARGET_MINUTES for m in early_correct) \
            and len(early_correct) == EXPECT_TARGET - n_t:
        return "PARTIAL"
    return "UNEXPECTED"


def survey(client: Any, is_open: Callable[[str], bool], say: Callable[[str], None]):
    if not holiday_is_closed(client):
        raise Refused(f"trading_calendar has no single closed row for {HOLIDAY}")
    t_now, t_old = t_counts(is_open)
    rows = read_rows(client)
    classes = [classify(r, t_now, t_old) for r in rows]
    for r, k in zip(rows, classes):
        if k != "CORRECT" or ist_minute(r["ts"]) < CORRECT_FROM:
            say(f"  {ist_minute(r['ts'])} IST {k}")
    st = state_of(rows, classes)
    say(f"rows={len(rows)} TARGET={classes.count('TARGET')} CORRECT={classes.count('CORRECT')} "
        f"OTHER={classes.count('OTHER')} t_now={t_now} state={st}")
    return rows, classes, st, t_now, t_old


def _key(r: dict[str, Any]) -> dict[str, Any]:
    return {"symbol": r["symbol"], "expiry_date": str(r["expiry_date"]), "ts": r["ts"]}


def write_rollback(path: Path, entries: list[dict[str, Any]]) -> None:
    """Written, closed and read back BEFORE any update; never overwritten (O_EXCL)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as fh:
        json.dump(entries, fh, sort_keys=True)
        fh.flush()
        os.fsync(fh.fileno())
    if json.loads(path.read_text()) != entries:
        raise Refused("rollback file did not read back equal")


def load_rollback(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise Refused(f"no rollback file ({path.name})")
    return json.loads(path.read_text())


def guarded_update(client: Any, key: dict[str, Any], frm: float, to: float) -> int:
    res = (client.table(TABLE).update({"conviction": to})
           .eq("symbol", key["symbol"]).eq("expiry_date", key["expiry_date"]).eq("ts", key["ts"])
           .eq("conviction", frm).execute())
    return len(res.data or [])


def do_apply(client, is_open, say, resume: bool, path: Path) -> int:
    rows, classes, st, t_now, t_old = survey(client, is_open, say)
    if st == "DONE":
        say("DONE: nothing to write"); return 0
    if st == "PARTIAL" and not resume:
        raise Refused("PARTIAL: an earlier --apply stopped part-way; rerun with --resume")
    if st not in ("BEFORE", "PARTIAL"):
        raise Refused(f"state {st}")
    targets = [(r, k) for r, k in zip(rows, classes) if k == "TARGET"]
    plan = [{**_key(r), "old": float(r["conviction"]),
             "new": conviction_for(r["runnerup_share_ratio"], t_now, True)[0]} for r, _ in targets]
    if st == "BEFORE" and not path.exists():
        if resume:
            raise Refused("--resume given but the state is BEFORE and there is no rollback file")
        try:
            write_rollback(path, plan)
        except OSError as e:
            raise Refused(f"rollback file could not be written ({type(e).__name__}); nothing written")
        say(f"rollback file written and read back: {len(plan)} entries, mode 600")
    else:
        # PARTIAL, or BEFORE with a rollback file left by a run that stopped before its first update:
        # both need --resume, and the file is read, never rewritten.
        if not resume:
            raise Refused("a rollback file already exists (an earlier --apply stopped); rerun with --resume")
        saved = {(e["symbol"], e["expiry_date"], e["ts"]): e for e in load_rollback(path)}
        if len(saved) != EXPECT_TARGET:
            raise Refused(f"rollback file holds {len(saved)} entries, want {EXPECT_TARGET}")
        for p in plan:
            e = saved.get((p["symbol"], p["expiry_date"], p["ts"]))
            if e is None or e["old"] != p["old"] or e["new"] != p["new"]:
                raise Refused(f"rollback file does not hold row {ist_minute(p['ts'])} as stored now")
        say(f"rollback file read: {len(saved)} entries; {len(plan)} rows left")
    done = 0
    for p in plan:
        n = guarded_update(client, p, p["old"], p["new"])
        if n != 1:
            say(f"STOPPED at {ist_minute(p['ts'])} IST: the guarded update changed {n} rows; {done} written")
            return 1
        done += 1
        say(f"  {ist_minute(p['ts'])} IST updated")
    _, _, st2, _, _ = survey(client, is_open, say)
    say(f"written={done} read-back state={st2}")
    return 0 if st2 == "DONE" else 1


def do_rollback(client, is_open, say, path: Path) -> int:
    entries = load_rollback(path)
    t_now, t_old = t_counts(is_open)
    rows = {(r["symbol"], str(r["expiry_date"]), r["ts"]): r for r in read_rows(client)}
    changed = 0
    for e in entries:
        r = rows.get((e["symbol"], e["expiry_date"], e["ts"]))
        if r is None:
            raise Refused(f"row {ist_minute(e['ts'])} IST not found")
        cur = float(r["conviction"]) if r.get("conviction") is not None else None
        if cur == e["old"]:
            say(f"  {ist_minute(e['ts'])} IST already old"); continue
        if cur != e["new"]:
            raise Refused(f"row {ist_minute(e['ts'])} IST holds neither the old nor the new value")
        if guarded_update(client, e, e["new"], e["old"]) != 1:
            say(f"STOPPED at {ist_minute(e['ts'])} IST; {changed} restored"); return 1
        changed += 1
        say(f"  {ist_minute(e['ts'])} IST restored")
    say(f"restored={changed}")
    return 0


def main(argv: Optional[list[str]] = None, client: Any = None,
         is_open: Optional[Callable[[str], bool]] = None, now: Optional[datetime] = None,
         rollback_path: Optional[Path] = None, out: Callable[[str], None] = print) -> int:
    ap = argparse.ArgumentParser(description="FX-24: correct conviction on NIFTY 23 Dec 2026 (check unless --apply).")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--apply", action="store_true")
    g.add_argument("--rollback", action="store_true")
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args(argv)
    path = rollback_path or ROLLBACK
    if market_hours_now(now):
        out("REFUSED: Mon-Fri 08:30-15:55 IST"); return 2
    if a.resume and not a.apply:
        out("REFUSED: --resume goes with --apply"); return 2
    if client is None:
        from dotenv import load_dotenv
        from supabase import create_client
        load_dotenv(REPO / ".env")
        client = create_client(os.environ["SUPABASE_URL"].strip().strip('"').strip("'"),
                               os.environ["SUPABASE_SERVICE_ROLE_KEY"].strip().strip('"').strip("'"))
    if is_open is None:
        from core.trading_calendar_gate import is_trading_day as is_open
    mode = "APPLY" if a.apply else "ROLLBACK" if a.rollback else "CHECK (nothing is written)"
    out(f"FX-24 mode={mode} scope={SYMBOL} {EXPIRY} IST day {DAY}")
    try:
        if a.apply:
            rc = do_apply(client, is_open, out, a.resume, path)
        elif a.rollback:
            rc = do_rollback(client, is_open, out, path)
        else:
            _, _, st, _, _ = survey(client, is_open, out)
            rc = 0 if st in ("BEFORE", "DONE", "PARTIAL") else 2
    except Refused as e:
        out(f"REFUSED: {e}"); return 2
    out(f"FX-24 {mode.split()[0]} FINISHED rc={rc}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
