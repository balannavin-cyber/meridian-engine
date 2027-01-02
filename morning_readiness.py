#!/usr/bin/env python3
"""S110 H11 (plan A, part A1): morning readiness checks on the production box. Fail loud on Telegram.

Plan: docs/research/s110/engine_morning_automation_plan_A_2026-12-09.md (v2, approved by the operator 2026-12-09
09:34 IST). Event first, clock second (D5): the steps a Kite login causes run on the login (B1, later). These timed
checks cover only what the login does not cause, plus a reminder that starts at 08:00 IST.

    python3 morning_readiness.py kite_remind   # every 15 min 08:00-15:15 and 15:25 IST (FX-70): Kite token works?
    python3 morning_readiness.py dhan          # 08:25: Dhan profile answers 200 with the engine's token, and the
                                               #   NIFTY expiry list answers (data API; TD-S109-NEW-1 gap a)
    python3 morning_readiness.py retail_adopt  # 08:32: retail box adopted today's Kite token (after cutover)
    python3 morning_readiness.py retail_verify # 08:43: retail box's 08:40 verify passed (after cutover)
    python3 morning_readiness.py tape_live     # 08:52: tape-live.service armed (OFL rules 2a, 9 Dec)
    python3 morning_readiness.py first_cycle   # 09:25: every job started 09:15-09:25 ended cleanly
    python3 morning_readiness.py summary       # 09:30: one line per check, always sent
    add --dry-run to print the message instead of sending it.

Rules every check follows:
  - Not a trading day (core.trading_calendar_gate): stamp SKIP, send nothing, exit 0.
  - Each run writes runtime/morning_readiness/<IST day>/<check>.json (status, time, reasons). No secret is ever in a
    stamp, a log line or a message: names, statuses, counts and reason codes only.
  - Silence is failure: a run reports every earlier scheduled check of the day that left no stamp.
  - A Telegram message that cannot be sent makes the run exit 3, so the log shows it.
Exit codes: 0 PASS or SKIP, 1 FAIL (alert sent), 3 the alert could not be sent.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Optional
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
REPO = Path(__file__).resolve().parent
STAMP_ROOT = REPO / "runtime" / "morning_readiness"

# Scheduled times (IST). kite_remind: every 15 minutes from 08:00 to 15:15, and 15:25 (FX-70 C2, engine ruling
# 2 Jan 2027 05:13 IST: after a late login on 1 Jan the reminders had stopped at 08:30). It is silent when the token
# works, so a working token ends the reminders. The latest one due counts for silence.
KITE_REMIND_FIRST = time(8, 0)
KITE_REMIND_LAST = time(15, 25)
RETAIL_TOKEN_CUTOFF = time(8, 45)


def _kite_remind_slots() -> list[time]:
    out, t = [], datetime.combine(date(2000, 1, 1), KITE_REMIND_FIRST)
    while t.time() <= time(15, 15):
        out.append(t.time())
        t += timedelta(minutes=15)
    return out + [KITE_REMIND_LAST]


SCHEDULE: dict[str, list[time]] = {
    "kite_remind": _kite_remind_slots(),
    "dhan": [time(8, 25)],
    "retail_adopt": [time(8, 32)],
    "retail_verify": [time(8, 43)],
    "tape_live": [time(8, 52)],
    "first_cycle": [time(9, 25)],
    "summary": [time(9, 30)],
}
GRACE = timedelta(minutes=3)          # a run counts as missing this long after its slot
# Cutover switch (plan A): this file exists once the Kite callback is live (the operator creates it on the cutover
# evening and removes it on a rollback). Without it the two retail checks stamp SKIP, and the Kite reminder asks
# for the manual token steps, because a Kite login alone does nothing until the callback is live.
LIVE_FLAG = STAMP_ROOT / "kite_callback.live"
RETAIL_CHECKS = ("retail_adopt", "retail_verify")
VERIFY_NOT_BEFORE = time(8, 40)       # retail R-S14-13: the 08:40 verify result, read at 08:43
KITE_HOW_LIVE = "Log in to Kite now"
KITE_HOW_MANUAL = ("Refresh the Kite token by hand now (the manual steps on both boxes). "
                   "A Kite login alone does nothing until the callback is live")
TAPE_DIR = Path("/var/lib/tape-live")
TAPE_UNIT, TAPE_TIMER, TAPE_USER = "tape-live.service", "tape-live.timer", "tapelive"
HEARTBEAT_MAX_AGE_S = 360             # OFL rule 6
OK_EXITS = {"SUCCESS"}
CLOSED_EXITS = {"HOLIDAY_GATE", "OFF_HOURS"}
# Expected at the first cycle and never an alert: the basis job has no futures rows before the futures capture
# starts at 09:30 IST and records SKIPPED_NO_INPUT with exit code 0 (ruling S92-SKIP-EXIT0, 2026-10-08).
# Exact pairs only: the same reason from any other job is still reported.
EXPECTED_FIRST_CYCLE = {("compute_basis_context_local.py", "SKIPPED_NO_INPUT")}


# ---------------------------------------------------------------------------------------------- small helpers
def ist_now() -> datetime:
    return datetime.now(IST)


def parse_utc(text: Any) -> Optional[datetime]:
    """Any ISO stamp -> aware UTC, or None. Python 3.10 safe (core.ts_parse pads fractions)."""
    if not text:
        return None
    try:
        from core.ts_parse import parse_pg_ts
        return parse_pg_ts(text)
    except Exception:  # noqa: BLE001
        return None


def parse_systemd_ts(text: str) -> Optional[datetime]:
    """'Wed 2026-12-09 03:20:01 UTC' -> aware UTC. Empty or 'n/a' -> None."""
    parts = (text or "").split()
    if len(parts) < 3 or parts[-1] != "UTC":
        return None
    try:
        return datetime.strptime(f"{parts[-3]} {parts[-2]}", "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def run_cmd(args: list[str]) -> tuple[int, str]:
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=20)
        return p.returncode, p.stdout
    except Exception as e:  # noqa: BLE001
        return 99, f"{type(e).__name__}"


def systemd_props(unit: str, props: list[str], runner=run_cmd) -> dict[str, str]:
    rc, out = runner(["systemctl", "show", unit] + [f"-p{p}" for p in props])
    found = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            found[k] = v
    return found


# ---------------------------------------------------------------------------------------------- stamps
def stamp_dir(day: date) -> Path:
    return STAMP_ROOT / day.isoformat()


def write_stamp(day: date, check: str, status: str, reasons: list[str], now: datetime) -> None:
    d = stamp_dir(day)
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f".{check}.tmp"
    tmp.write_text(json.dumps({"check": check, "status": status, "reasons": reasons,
                               "at_ist": now.isoformat(timespec="seconds")}))
    tmp.replace(d / f"{check}.json")


def read_stamp(day: date, check: str) -> Optional[dict]:
    p = stamp_dir(day) / f"{check}.json"
    try:
        return json.loads(p.read_text())
    except Exception:  # noqa: BLE001
        return None


def missing_earlier(check: str, now: datetime, read=read_stamp) -> list[str]:
    """Scheduled checks that were due before this run (slot + GRACE) and left no stamp today."""
    out = []
    for other, slots in SCHEDULE.items():
        if other == check:
            continue
        due = [s for s in slots if datetime.combine(now.date(), s, IST) + GRACE <= now]
        if due and read(now.date(), other) is None:
            out.append(f"{other} did not run (due {due[-1].strftime('%H:%M')})")
    return out


# ---------------------------------------------------------------------------------------------- the checks
def check_kite(env: dict, profile_fn) -> list[str]:
    """[] when the engine's Kite token answers profile() today; else reason codes."""
    key, tok = env.get("ZERODHA_API_KEY", ""), env.get("ZERODHA_ACCESS_TOKEN", "")
    if not key or not tok:
        return ["kite: key or token missing from the engine .env"]
    try:
        prof = profile_fn(key, tok)
    except Exception as e:  # noqa: BLE001
        return [f"kite: profile() failed ({type(e).__name__}): the token is not valid today"]
    if not prof or not prof.get("user_id"):
        return ["kite: profile() returned no user"]
    return []


DHAN_EXPIRY_PATH = "/v2/optionchain/expirylist"
# The operator's login waits for refresh_dhan_token.py's spacing guard: its LOGIN_ATTEMPT_SPACING_S (300 s) from the
# last stamp. tests/test_morning_readiness_dhan_data.py DD11 asserts the two numbers agree.
LOGIN_SPACING_S = 300
LOGIN_STAMP = REPO / "logs" / "dhan_login_attempt.stamp"
LOGIN_TIME_FALLBACK = "08:29"


def dhan_login_time(stamp_text: Optional[str], now: datetime) -> str:
    """HH:MM IST at which bin/dhan_login.sh will not be refused: the last login stamp + LOGIN_SPACING_S, rounded up to
    the next minute, and never a time already gone. An unreadable, naive or missing stamp gives LOGIN_TIME_FALLBACK
    (engine ruling 30 Dec 2026 ~16:42 IST: after three failed attempts the last stamp is 08:22:40 to 08:23:40)."""
    try:
        last = datetime.fromisoformat(str(stamp_text).strip())
    except (TypeError, ValueError):
        return LOGIN_TIME_FALLBACK
    if last.tzinfo is None:
        return LOGIN_TIME_FALLBACK
    t = last + timedelta(seconds=LOGIN_SPACING_S)
    t = max(t, now)
    if t.second or t.microsecond:
        t = t.replace(second=0, microsecond=0) + timedelta(minutes=1)
    return t.astimezone(IST).strftime("%H:%M")


def read_login_stamp() -> Optional[str]:
    try:
        return LOGIN_STAMP.read_text(encoding="utf-8")
    except OSError:
        return None


def check_dhan(env: dict, http_status_fn, data_fn=None, login_at=None) -> list[str]:
    """[] when the token answers /v2/profile AND the data API answers the NIFTY expiry list; else ONE reason.
    TD-S109-NEW-1 gap a (engine GO 30 Dec 2026): on 28 Dec the token was good and the data-API subscription was not.
    A refusal is named through core.dhan_refusal (status, path, ledger reason) -- never the reply text. A rejected
    token stops before the data call: one cause, one reason."""
    cid, tok = env.get("DHAN_CLIENT_ID", ""), env.get("DHAN_API_TOKEN", "")
    if not cid or not tok:
        return ["dhan: client id or token missing from the engine .env"]
    try:
        status = http_status_fn(cid, tok)
    except Exception as e:  # noqa: BLE001
        return [f"dhan: profile call failed ({type(e).__name__})"]
    if status != 200:
        try:
            when = login_at() if login_at is not None else LOGIN_TIME_FALLBACK
        except Exception:  # noqa: BLE001
            when = LOGIN_TIME_FALLBACK
        return [f"dhan: profile answered HTTP {status}: token rejected (the 08:20 mint failed?)."
                f" Run bin/dhan_login.sh once at {when}; do not run it again within five minutes."]
    if data_fn is None:
        return []
    try:
        status, text = data_fn(cid, tok)
    except Exception as e:  # noqa: BLE001
        return [f"dhan: data call {DHAN_EXPIRY_PATH} failed ({type(e).__name__})"]
    if status != 200:
        from core.dhan_refusal import classify_dhan_failure
        reason = classify_dhan_failure(status, text)
        return [f"dhan: token OK but the data API refused: HTTP {status} on {DHAN_EXPIRY_PATH} ({reason})"]
    try:
        import json as _json
        lst = (_json.loads(text) or {}).get("data")
    except Exception:  # noqa: BLE001
        lst = None
    if not lst:
        return [f"dhan: data API answered HTTP 200 on {DHAN_EXPIRY_PATH} with an empty expiry list"]
    return []


def check_tape_live(now: datetime, runner=run_cmd, read_file=None, exists=None) -> list[str]:
    """OFL rules 2a (ofl_to_engine_morning_2026-12-09.md). Reads no file under /etc/tape-live."""
    read_file = read_file or _sudo_read
    exists = exists or _sudo_exists
    bad: list[str] = []
    sp = systemd_props(TAPE_UNIT, ["ActiveState", "SubState", "NRestarts", "ExecMainStartTimestamp",
                                   "WorkingDirectory"], runner)
    tp = systemd_props(TAPE_TIMER, ["UnitFileState", "ActiveState"], runner)
    not_running = "runner not running: start by hand until 09:20 (sudo systemctl start tape-live.service)"
    if (sp.get("ActiveState"), sp.get("SubState")) != ("active", "running"):                      # rule 1
        bad.append(f"rule 1 service {sp.get('ActiveState')}/{sp.get('SubState')}: {not_running}")
    if sp.get("NRestarts", "") != "0":                                                             # rule 2
        bad.append(f"rule 2 restarts {sp.get('NRestarts') or '?'}")
    st = parse_systemd_ts(sp.get("ExecMainStartTimestamp", ""))                                    # rule 3
    lo = datetime.combine(now.date(), time(8, 50, 0), IST)
    if st is None or not (lo <= st <= lo + timedelta(seconds=30)):
        when = st.astimezone(IST).strftime("%Y-%m-%d %H:%M:%S") if st else "none"
        bad.append(f"rule 3 start {when} IST, expected today 08:50:00-08:50:30: {not_running}")
    if (tp.get("UnitFileState"), tp.get("ActiveState")) != ("enabled", "active"):
        bad.append(f"rule 3 timer {tp.get('UnitFileState')}/{tp.get('ActiveState')}")
    hb_path = TAPE_DIR / now.date().isoformat() / "heartbeat.json"
    raw = read_file(hb_path)                                                                       # rule 4
    hb = None
    if raw is None:
        bad.append(f"rule 4 heartbeat missing: {not_running}")
    else:
        try:
            hb = json.loads(raw)
        except ValueError:
            bad.append("rule 4 heartbeat does not parse")
    if hb is not None:
        if hb.get("day") != now.date().isoformat():                                               # rule 5
            bad.append(f"rule 5 heartbeat day {hb.get('day')}: {not_running}")
        upd = parse_utc(hb.get("updated_utc"))                                                     # rule 6
        if upd is None or (now - upd).total_seconds() > HEARTBEAT_MAX_AGE_S:
            age = int((now - upd).total_seconds()) if upd else None
            bad.append(f"rule 6 heartbeat age {age} s (max {HEARTBEAT_MAX_AGE_S}): {not_running}")
        lc = str(hb.get("last_cycle") or "")                                                       # rule 7
        if hb.get("state") not in ("waiting", "cycling") or not lc or lc < "08:50":
            bad.append(f"rule 7 state {hb.get('state')} last_cycle {lc or 'none'}")
        errs = hb.get("errors")                                                                    # rule 8
        if not isinstance(errs, dict) or any(v != 0 for v in errs.values()) or hb.get("last_error"):
            bad.append(f"rule 8 errors {errs if isinstance(errs, dict) else 'missing'}"
                       f"{'; last_error set' if hb.get('last_error') else ''}")
        w = hb.get("write") if isinstance(hb.get("write"), dict) else None                       # rule 9
        if w is None or w.get("state") == "stopped" or w.get("reason") or (w.get("skips") or 0) != 0:
            bad.append(f"rule 9 write {w.get('state') if w else 'missing'} reason {w.get('reason') if w else '-'} "
                       f"skips {w.get('skips') if w else '-'}")
        sha, wd = str(hb.get("code_sha") or ""), os.path.basename(sp.get("WorkingDirectory", "").rstrip("/"))
        if not sha or not wd or not (sha.startswith(wd) or wd.startswith(sha)):                    # rule 12
            bad.append(f"rule 12 code pin: heartbeat {sha[:12] or 'none'} vs unit dir {wd or 'none'}")
    if exists(TAPE_DIR / "KILL"):                                                                  # rule 10
        bad.append("rule 10 KILL file present: someone left the kill file")
    if exists(TAPE_DIR / "WRITE_LATCH.json"):                                                      # rule 11
        bad.append("rule 11 write latch set: the runner is up but writes NOTHING to the database until you "
                   "clear it (cli write-clear). Your decision; nothing clears it automatically")
    return bad


def _sudo_read(path: Path) -> Optional[str]:
    rc, out = run_cmd(["sudo", "-n", "-u", TAPE_USER, "cat", str(path)])
    return out if rc == 0 else None


def _sudo_exists(path: Path) -> bool:
    rc, _ = run_cmd(["sudo", "-n", "-u", TAPE_USER, "test", "-e", str(path)])
    return rc == 0


def callback_live() -> bool:
    return LIVE_FLAG.exists()


def _word(v: Any) -> str:
    """An enum value safe to echo: short lowercase word, else 'invalid'. Never echoes free text."""
    import re
    return v if isinstance(v, str) and re.fullmatch(r"[a-z_]{1,24}", v) else ("null" if v is None else "invalid")


def _ist_stamp(text: Any) -> Optional[datetime]:
    try:
        d = datetime.fromisoformat(str(text))
    except (TypeError, ValueError):
        return None
    return d.astimezone(IST) if d.tzinfo else None


def check_retail(kind: str, now: datetime, fetch: Callable[[], tuple[int, str]]) -> list[str]:
    """The retail box's own account of the Kite token (retail R-S14-13; key list in
    retail_to_engine_ked_install_2026-12-11.md). kind 'adopt' is the 08:32 read, 'verify' the 08:43 read.
    Anything other than a clean, complete, dated answer is a failure: refusal, timeout, bad JSON, missing key."""
    import re
    who = f"retail {kind}"
    try:
        rc, text = fetch()
    except Exception as e:  # noqa: BLE001
        return [f"{who}: the status call failed ({type(e).__name__})"]
    if rc != 0:
        m = re.search(r"reason[=: ]+([a-z_]{1,24})", text or "")
        return [f"{who}: status call refused or failed (rc {rc}{', reason ' + m.group(1) if m else ''})"]
    try:
        doc = json.loads(text)
    except (TypeError, ValueError):
        return [f"{who}: the reply is not JSON"]
    if not isinstance(doc, dict) or not isinstance(doc.get("adopt"), dict):
        return [f"{who}: the reply has no adopt object"]
    a, t, today, bad = doc["adopt"], doc.get("tape"), now.date(), []
    if a.get("status") != "ok":
        bad.append(f"{who}: adopt status {_word(a.get('status'))} (reason {_word(a.get('reason'))})")
    upd = _ist_stamp(a.get("updated_at"))
    if upd is None or upd.date() != today:
        bad.append(f"{who}: adopt record is not from today")
    if kind == "adopt":
        if "handoff" not in a:
            bad.append(f"{who}: token dropped but not adopted yet (no handoff)")
        elif a.get("handoff") != "written":
            bad.append(f"{who}: handoff {_word(a.get('handoff'))}")
    if not isinstance(t, dict):
        return bad + [f"{who}: no tape result"]
    want_mode = "write" if kind == "adopt" else "verify"
    if t.get("mode") != want_mode:
        bad.append(f"{who}: tape result is mode {_word(t.get('mode'))}, expected {want_mode}")
    chk = _ist_stamp(t.get("checked_at"))
    if chk is None or chk.date() != today:
        bad.append(f"{who}: tape result is not from today")
    elif kind == "verify" and chk.time() < VERIFY_NOT_BEFORE:
        bad.append(f"{who}: tape verify ran at {chk.strftime('%H:%M:%S')}, before 08:40")
    if kind == "adopt" and t.get("write") != "ok":
        bad.append(f"{who}: tape write {_word(t.get('write'))} (reason {_word(t.get('reason'))})")
    if t.get("profile") != "ok":
        bad.append(f"{who}: tape profile {_word(t.get('profile'))} (reason {_word(t.get('reason'))})")
    return bad


def retail_status_fetch(env: dict) -> tuple[int, str]:
    """`get kite_status` over the drop channel, with the same ssh options as dhan_drop._ssh_put."""
    import dhan_drop
    cfg = {k: (env.get(k) or os.getenv(k, "")).strip() for k in
           ("MERIDIAN_RETAIL_DROP_KEY", "MERIDIAN_RETAIL_DROP_KNOWN_HOSTS", "MERIDIAN_RETAIL_DROP_HOST")}
    if not all(cfg.values()):
        return 98, "reason=not_configured"
    p = subprocess.run(
        ["ssh", "-F", "/dev/null", "-i", cfg["MERIDIAN_RETAIL_DROP_KEY"], "-o", "BatchMode=yes",
         "-o", "IdentitiesOnly=yes", "-o", "ConnectTimeout=10", "-o", "StrictHostKeyChecking=yes",
         "-o", f"UserKnownHostsFile={cfg['MERIDIAN_RETAIL_DROP_KNOWN_HOSTS']}",
         f"{dhan_drop.SSH_USER}@{cfg['MERIDIAN_RETAIL_DROP_HOST']}", "get", "kite_status"],
        input=b"", timeout=30, capture_output=True)
    return p.returncode, (p.stdout or p.stderr or b"").decode("utf-8", "replace")[:2100]


def check_first_cycle(rows: list[dict], now: datetime) -> list[str]:
    """rows: script_execution_log rows started 09:15-09:25 IST today (script_name, symbol, exit_reason)."""
    if not rows:
        return ["first cycle: no job logged between 09:15 and 09:25"]
    bad = []
    for r in rows:
        ex = r.get("exit_reason")
        if ex in OK_EXITS or ex in CLOSED_EXITS or (r.get("script_name"), ex) in EXPECTED_FIRST_CYCLE:
            continue
        who = f"{r.get('script_name')}{'/' + r['symbol'] if r.get('symbol') else ''}"
        bad.append(f"first cycle: {who} {'still RUNNING' if ex == 'RUNNING' else ex}")
    return bad


# ---------------------------------------------------------------------------------------------- live I/O
def load_env() -> dict:
    from dotenv import dotenv_values  # rule 19: values read by name, never printed
    return dict(dotenv_values(REPO / ".env"))


def kite_profile(key: str, tok: str) -> dict:
    from kiteconnect import KiteConnect
    k = KiteConnect(api_key=key)
    k.set_access_token(tok)
    return k.profile()


def dhan_profile_status(cid: str, tok: str) -> int:
    import requests
    r = requests.get("https://api.dhan.co/v2/profile", headers={"access-token": tok, "client-id": cid}, timeout=10)
    return r.status_code


def dhan_expiry_status(cid: str, tok: str) -> tuple[int, str]:
    """One data-API call: the NIFTY (13, IDX_I) option-chain expiry list. (status, reply text); the text is used only
    to classify, never printed."""
    import requests
    r = requests.post(f"https://api.dhan.co{DHAN_EXPIRY_PATH}",
                      headers={"access-token": tok, "client-id": cid, "Content-Type": "application/json"},
                      json={"UnderlyingScrip": 13, "UnderlyingSeg": "IDX_I"}, timeout=10)
    return r.status_code, r.text


def first_cycle_rows(env: dict, now: datetime) -> list[dict]:
    import requests
    lo = datetime.combine(now.date(), time(9, 15), IST).astimezone(timezone.utc)
    hi = datetime.combine(now.date(), time(9, 25), IST).astimezone(timezone.utc)
    key = env.get("SUPABASE_SERVICE_ROLE_KEY", "")
    r = requests.get(f"{env.get('SUPABASE_URL', '').rstrip('/')}/rest/v1/script_execution_log",
                     headers={"apikey": key, "Authorization": f"Bearer {key}"},
                     params=[("select", "script_name,symbol,exit_reason"),
                             ("started_at", f"gte.{lo.isoformat()}"), ("started_at", f"lt.{hi.isoformat()}")],
                     timeout=20)
    r.raise_for_status()
    return r.json()


def send_telegram(text: str, level: str) -> bool:
    from telegram_utils import send_alert
    return bool(send_alert(text, level=level, script_name="morning_readiness.py"))


# ---------------------------------------------------------------------------------------------- one run
def run(check: str, now: datetime, *, is_trading_day: Callable[[str], bool], send: Callable[[str, str], bool],
        probe: Callable[[], list[str]], read=read_stamp, write=write_stamp,
        live: Callable[[], bool] = callback_live) -> int:
    day = now.date()
    if not is_trading_day(day.isoformat()):
        write(day, check, "SKIP", ["not a trading day"], now)
        print(f"{check}: SKIP (not a trading day)")
        return 0
    if check == "summary":
        lines, red = [], 0
        for other, slots in SCHEDULE.items():
            if other == "summary":
                continue
            s = read(day, other)
            if s is None:
                lines.append(f"✗ {other}: did not run")
                red += 1
            else:
                ok = s["status"] in ("PASS", "SKIP")
                red += 0 if ok else 1
                lines.append(f"{'✓' if ok else '✗'} {other}: {s['status']}"
                             + ("" if ok else f" ({'; '.join(s.get('reasons', [])[:2])})"))
        text = f"Morning readiness {day.isoformat()}: " + ("all green" if red == 0 else f"{red} red") + "\n" + \
            "\n".join(lines)
        write(day, check, "PASS" if red == 0 else "FAIL", [] if red == 0 else [f"{red} red"], now)
        return 0 if send(text, "INFO" if red == 0 else "CRITICAL") else 3
    # Minute-level window (engine review 2 Jan 2027 05:55 IST): cron starts a second or two after the minute, so
    # 15:25:02 is still the 15:25 slot.
    if check == "kite_remind" and not (KITE_REMIND_FIRST <= now.time().replace(second=0, microsecond=0)
                                       <= KITE_REMIND_LAST):
        print(f"kite_remind: {now.strftime('%H:%M')} IST is outside {KITE_REMIND_FIRST.strftime('%H:%M')}-"
              f"{KITE_REMIND_LAST.strftime('%H:%M')}; nothing sent")
        return 0
    if check in RETAIL_CHECKS and not live():
        write(day, check, "SKIP", ["Kite callback not live yet"], now)
        print(f"{check}: SKIP (Kite callback not live yet)")
        return 0
    reasons = probe()
    gaps = missing_earlier(check, now, read)
    # FX-70 (engine review 2 Jan 2027 05:55 IST): from the 09:30 summary on, which already reports every check that
    # did not run, kite_remind speaks only about the token; otherwise one missing check would repeat every 15 minutes.
    if check == "kite_remind" and now.time() >= SCHEDULE["summary"][0]:
        gaps = []
    status = "PASS" if not reasons else "FAIL"
    write(day, check, status, reasons, now)
    print(f"{check}: {status} {len(reasons)} reason(s); {len(gaps)} earlier check(s) missing")
    if not reasons and not gaps:
        return 0
    if check == "kite_remind" and reasons:
        if now.time() < time(8, 30):
            tail = "."
        elif now.time() < RETAIL_TOKEN_CUTOFF:
            tail = " — LAST reminder: the retail box stops taking a new token at 08:45."
        else:   # FX-70 C2: reminders go on to 15:25
            tail = (f". It is {now.strftime('%H:%M')} IST: after the login the engine reloads the previous closes by "
                    f"itself within 5 minutes (FX-70); the retail box does not take a token after 08:45.")
        text = "Kite: the engine's token is not valid today. " + (KITE_HOW_LIVE if live() else KITE_HOW_MANUAL) + tail
    else:
        text = f"Morning check {check} {now.strftime('%H:%M')} IST: " + ("FAILED" if reasons else "passed")
    text += "".join(f"\n• {r}" for r in reasons + gaps)
    sent = send(text, "CRITICAL" if reasons else "WARNING")
    if not sent:
        print(f"{check}: ALERT NOT SENT (Telegram failed)", file=sys.stderr)
        return 3
    return 1 if reasons else 0


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in SCHEDULE:
        print(__doc__)
        return 2
    check, dry = argv[1], "--dry-run" in argv
    sys.path.insert(0, str(REPO))
    from core.trading_calendar_gate import is_trading_day
    now = ist_now()
    env = load_env()
    probes = {
        "kite_remind": lambda: check_kite(env, kite_profile),
        "dhan": lambda: check_dhan(env, dhan_profile_status, dhan_expiry_status,
                                   lambda: dhan_login_time(read_login_stamp(), now)),
        "retail_adopt": lambda: check_retail("adopt", now, lambda: retail_status_fetch(env)),
        "retail_verify": lambda: check_retail("verify", now, lambda: retail_status_fetch(env)),
        "tape_live": lambda: check_tape_live(now),
        "first_cycle": lambda: check_first_cycle(first_cycle_rows(env, now), now),
        "summary": lambda: [],
    }

    def safe_probe() -> list[str]:
        try:
            return probes[check]()
        except Exception as e:  # noqa: BLE001 -- a check that cannot run is a FAIL, never a silent pass
            return [f"{check}: the check itself failed ({type(e).__name__})"]

    send = (lambda text, level: (print(f"[dry-run {level}]\n{text}") or True)) if dry else send_telegram
    return run(check, now, is_trading_day=is_trading_day, send=send, probe=safe_probe)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
