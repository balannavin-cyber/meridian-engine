#!/usr/bin/env python3
"""S110 H11: morning_readiness.py. No network, no systemd, no files outside a temp store.

What each cell would catch (Rule 0):
  K1 a working Kite token raises an alert      K2 a dead token stays silent       K3 a missing key reads as OK
  R1 a reminder before 08:00 (operator D5)     R2 no "last reminder" wording at 08:30
  D1 Dhan 401 reads as OK                      D2 a missing Dhan token reads as OK
  T1 the armed 8 Dec shape fails               T2..T11 each OFL rule 2a failure passes (service, restart, start
     window, timer, heartbeat missing/day/age, errors, write stopped, KILL, latch, code pin)
  T12 the latch alert says the write is stopped and nothing clears it automatically
  F1 a clean first cycle fails   F2 a DATA_ERROR or a RUNNING job passes   F3 no rows at all passes
  S1 silence: an earlier check with no stamp is not reported   S2 the summary is not sent on an all-green day
  S3 a holiday alerts                          S4 a Telegram failure exits 0 (alert lost silently)
Mutants M1-M6 each undo one rule; every mutant must turn at least one named cell red.
"""
from __future__ import annotations

import json
import sys
import types
from datetime import datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = (REPO / "morning_readiness.py").read_text()
IST = timezone(timedelta(hours=5, minutes=30))


def load(src: str) -> types.ModuleType:
    mod = types.ModuleType("mr")
    mod.__file__ = str(REPO / "morning_readiness.py")
    sys.path.insert(0, str(REPO))
    exec(compile(src, "morning_readiness.py", "exec"), mod.__dict__)
    return mod


def at(h, m, s=0, day=(2026, 12, 9)):
    return datetime(*day, h, m, s, tzinfo=IST)


class Store:
    def __init__(self, stamps=None):
        self.s = dict(stamps or {})

    def read(self, day, check):
        return self.s.get(check)

    def write(self, day, check, status, reasons, now):
        self.s[check] = {"status": status, "reasons": reasons}


def runner_for(props):
    def runner(args):
        unit = args[2]
        return 0, "\n".join(f"{k}={v}" for k, v in props.get(unit, {}).items())
    return runner


GOOD_UNIT = {"ActiveState": "active", "SubState": "running", "NRestarts": "0",
             "ExecMainStartTimestamp": "Wed 2026-12-09 03:20:05 UTC",
             "WorkingDirectory": "/opt/tape-live/d1f9ba243a4c"}
GOOD_TIMER = {"UnitFileState": "enabled", "ActiveState": "active"}
GOOD_HB = {"day": "2026-12-09", "updated_utc": "2026-12-09T03:20:22.12345+00:00", "state": "waiting",
           "last_cycle": "08:50", "errors": {"chain": 0, "write": 0}, "last_error": None,
           "write": {"state": "none", "reason": None, "skips": 0},
           "code_sha": "d1f9ba243a4c1882ea72f28d42ed93249887bec1"}


def tape(m, unit=None, timer=None, hb=GOOD_HB, files=(), now=at(8, 52)):
    props = {"tape-live.service": unit or GOOD_UNIT, "tape-live.timer": timer or GOOD_TIMER}
    raw = None if hb is None else (hb if isinstance(hb, str) else json.dumps(hb))
    return m.check_tape_live(now, runner=runner_for(props), read_file=lambda p: raw,
                             exists=lambda p: p.name in files)


def run_check(m, check, now, probe, stamps=None, trading=True, send_ok=True, live=False):
    st, sent = Store(stamps), []

    def send(text, level):
        sent.append((level, text))
        return send_ok
    rc = m.run(check, now, is_trading_day=lambda d: trading, send=send, probe=probe, read=st.read, write=st.write,
               live=lambda: live)
    return rc, sent, st


def cells(m) -> dict[str, bool]:
    c = {}
    prof_ok = lambda k, t: {"user_id": "AB1234"}
    def prof_dead(k, t):
        raise RuntimeError("TokenException")
    env = {"ZERODHA_API_KEY": "k", "ZERODHA_ACCESS_TOKEN": "t"}
    c["K1"] = m.check_kite(env, prof_ok) == []
    c["K2"] = bool(m.check_kite(env, prof_dead))
    c["K3"] = bool(m.check_kite({"ZERODHA_API_KEY": "k"}, prof_ok))
    # reminders: schedule starts 08:00; a dead token at 08:00 alerts, the 08:30 one says LAST
    c["R1"] = all(t >= time(8, 0) for t in m.SCHEDULE["kite_remind"])
    rc, sent, _ = run_check(m, "kite_remind", at(8, 30), lambda: ["kite: profile() failed"],
                            stamps={"dhan": {"status": "PASS"}})
    c["R2"] = rc == 1 and len(sent) == 1 and "LAST" in sent[0][1]
    c["D1"] = bool(m.check_dhan({"DHAN_CLIENT_ID": "1", "DHAN_API_TOKEN": "x"}, lambda a, b: 401))
    c["D2"] = bool(m.check_dhan({"DHAN_CLIENT_ID": "1"}, lambda a, b: 200)) and \
        m.check_dhan({"DHAN_CLIENT_ID": "1", "DHAN_API_TOKEN": "x"}, lambda a, b: 200) == []
    c["T1"] = tape(m) == []
    c["T2"] = any("rule 1" in r for r in tape(m, unit={**GOOD_UNIT, "ActiveState": "failed"}))
    c["T3"] = any("rule 2" in r for r in tape(m, unit={**GOOD_UNIT, "NRestarts": "1"}))
    c["T4"] = any("rule 3 start" in r for r in tape(m, unit={**GOOD_UNIT,
                                                              "ExecMainStartTimestamp": "Wed 2026-12-09 03:20:45 UTC"}))
    c["T5"] = any("rule 3 timer" in r for r in tape(m, timer={**GOOD_TIMER, "UnitFileState": "disabled"}))
    c["T6"] = any("rule 4" in r for r in tape(m, hb=None))
    c["T7"] = any("rule 5" in r for r in tape(m, hb={**GOOD_HB, "day": "2026-12-08"}))
    c["T8"] = any("rule 6" in r for r in tape(m, hb={**GOOD_HB, "updated_utc": "2026-12-09T03:14:00+00:00"}))
    c["T9"] = any("rule 8" in r for r in tape(m, hb={**GOOD_HB, "errors": {"chain": 1, "write": 0}}))
    c["T10"] = any("rule 9" in r for r in tape(m, hb={**GOOD_HB, "write": {"state": "stopped",
                                                                           "reason": "item_7a", "skips": 0}}))
    c["T11"] = any("rule 10" in r for r in tape(m, files=("KILL",))) and \
        any("rule 12" in r for r in tape(m, hb={**GOOD_HB, "code_sha": "0000000000000000"}))
    latch = tape(m, files=("WRITE_LATCH.json",))
    c["T12"] = any("rule 11" in r and "NOTHING" in r and "automatically" in r for r in latch)
    c["F1"] = m.check_first_cycle([{"script_name": "run", "exit_reason": "SUCCESS"},
                                   {"script_name": "gate", "exit_reason": "HOLIDAY_GATE"}], at(9, 25)) == []
    f2 = m.check_first_cycle([{"script_name": "gamma", "symbol": "SENSEX", "exit_reason": "DATA_ERROR"},
                              {"script_name": "vol", "exit_reason": "RUNNING"}], at(9, 25))
    c["F2"] = len(f2) == 2 and "RUNNING" in f2[1]
    c["F3"] = bool(m.check_first_cycle([], at(9, 25)))
    # S110 fix: the basis job's pre-09:30 skip is expected; the same reason from another job is not
    c["F4"] = m.check_first_cycle([{"script_name": "compute_basis_context_local.py",
                                    "exit_reason": "SKIPPED_NO_INPUT"}], at(9, 25)) == []
    f5 = m.check_first_cycle([{"script_name": "compute_volatility_metrics_local.py", "symbol": "NIFTY",
                               "exit_reason": "SKIPPED_NO_INPUT"},
                              {"script_name": "compute_basis_context_local.py", "exit_reason": "DATA_ERROR"}], at(9, 25))
    c["F5"] = len(f5) == 2
    # silence: at 08:52 with kite_remind and dhan stamped but nothing else due, a PASS sends nothing;
    # remove the dhan stamp and the PASS must alert that dhan did not run
    skip2 = {"retail_adopt": {"status": "SKIP"}, "retail_verify": {"status": "SKIP"}}
    full = {"kite_remind": {"status": "PASS"}, "dhan": {"status": "PASS"}, **skip2}
    rc_a, sent_a, _ = run_check(m, "tape_live", at(8, 52), lambda: [], stamps=full)
    rc_b, sent_b, _ = run_check(m, "tape_live", at(8, 52), lambda: [], stamps={"kite_remind": {"status": "PASS"}, **skip2})
    c["S1"] = rc_a == 0 and sent_a == [] and len(sent_b) == 1 and "dhan did not run" in sent_b[0][1]
    green = {**{k: {"status": "PASS"} for k in ("kite_remind", "dhan", "tape_live", "first_cycle")}, **skip2}
    rc_s, sent_s, _ = run_check(m, "summary", at(9, 30), lambda: [], stamps=green)
    rc_r, sent_r, _ = run_check(m, "summary", at(9, 30), lambda: [], stamps={**green, "dhan": {"status": "FAIL",
                                                                                     "reasons": ["dhan: 401"]}})
    c["S2"] = len(sent_s) == 1 and "all green" in sent_s[0][1] and "1 red" in sent_r[0][1]
    rc_h, sent_h, st_h = run_check(m, "kite_remind", at(8, 0), lambda: ["dead"], trading=False)
    c["S3"] = rc_h == 0 and sent_h == [] and st_h.s["kite_remind"]["status"] == "SKIP"
    rc_t, _, _ = run_check(m, "dhan", at(8, 25), lambda: ["dhan: 401"], send_ok=False)
    c["S4"] = rc_t == 3
    # --- S110 retail Kite status (retail R-S14-13) and the cutover switch
    D = "2026-12-09"
    adopt_ok = {"status": "ok", "reason": "ok", "handoff": "written", "minted_at": f"{D}T06:20:00+05:30",
                "updated_at": f"{D}T06:21:00+05:30"}
    tape_w = {"write": "ok", "profile": "ok", "reason": "ok", "mode": "write", "handoff_id": "0123456789abcdef",
              "checked_at": f"{D}T06:21:05+05:30"}
    tape_v = {**tape_w, "write": "not_run", "mode": "verify", "checked_at": f"{D}T08:40:12+05:30"}

    def rk(kind, adopt, tape_, now, rc=0, raw=None):
        body = raw if raw is not None else json.dumps({"adopt": adopt, "tape": tape_})
        return m.check_retail(kind, now, lambda: (rc, body))
    c["RK1"] = rk("adopt", adopt_ok, tape_w, at(8, 32)) == []
    set1 = {k: v for k, v in adopt_ok.items() if k != "handoff"}
    c["RK2"] = any("not adopted yet" in r for r in rk("adopt", {**set1, "status": "pending"}, tape_w, at(8, 32)))
    friday = {**tape_v, "checked_at": "2026-12-08T08:40:12+05:30"}
    r3 = rk("adopt", adopt_ok, friday, at(8, 32))
    c["RK3"] = any("mode verify" in r for r in r3) and any("not from today" in r for r in r3)
    c["RK4"] = rk("verify", adopt_ok, tape_v, at(8, 43)) == []
    c["RK5"] = any("before 08:40" in r for r in rk("verify", adopt_ok, {**tape_v, "checked_at": f"{D}T08:39:59+05:30"},
                                                   at(8, 43)))
    c["RK6"] = bool(rk("verify", adopt_ok, {k: v for k, v in tape_v.items() if k != "checked_at"}, at(8, 43)))
    r7 = rk("adopt", adopt_ok, tape_w, at(8, 32), rc=1, raw="refused reason=missing")
    c["RK7"] = len(r7) == 1 and "reason missing" in r7[0]
    c["RK8"] = bool(rk("adopt", None, None, at(8, 32), raw="<html>")) and bool(rk("verify", adopt_ok, None, at(8, 43)))
    c["RK9"] = bool(rk("verify", {**adopt_ok, "updated_at": "2026-12-08T06:21:00+05:30"}, tape_v, at(8, 43)))
    leak = rk("adopt", {**adopt_ok, "status": "A" * 40}, {**tape_w, "profile": "x y;z"}, at(8, 32))
    c["RK10"] = bool(leak) and not any("AAAA" in r or "x y" in r for r in leak)
    rc_k, sent_k, st_k = run_check(m, "retail_adopt", at(8, 32), lambda: ["would fail"], stamps={}, live=False)
    c["RK11"] = rc_k == 0 and sent_k == [] and st_k.s["retail_adopt"]["status"] == "SKIP"
    rc_l, sent_l, _ = run_check(m, "retail_adopt", at(8, 32), lambda: ["retail adopt: x"],
                                stamps={"kite_remind": {"status": "PASS"}, "dhan": {"status": "PASS"}}, live=True)
    c["RK12"] = rc_l == 1 and len(sent_l) == 1
    _, sent_m, _ = run_check(m, "kite_remind", at(8, 0), lambda: ["kite: dead"], live=False)
    _, sent_n, _ = run_check(m, "kite_remind", at(8, 0), lambda: ["kite: dead"], live=True)
    c["W1"] = "by hand" in sent_m[0][1] and "Log in to Kite now" not in sent_m[0][1] and \
        "Log in to Kite now" in sent_n[0][1] and "by hand" not in sent_n[0][1]
    return c


MUTANTS = {
    "M1 reminder from 06:45": (('"kite_remind": [time(8, 0), time(8, 15), time(8, 30)]',
                                '"kite_remind": [time(6, 45), time(8, 15), time(8, 30)]'), ["R1"]),
    "M2 latch not checked": (('if exists(TAPE_DIR / "WRITE_LATCH.json"):', 'if False:'), ["T12"]),
    "M3 RUNNING counts as clean": (('OK_EXITS = {"SUCCESS"}', 'OK_EXITS = {"SUCCESS", "RUNNING"}'), ["F2"]),
    "M4 silence ignored": (('if due and read(now.date(), other) is None:', 'if False:'), ["S1"]),
    "M5 Telegram failure swallowed": (('        return 3\n    return 1 if reasons else 0',
                                       '        return 0\n    return 1 if reasons else 0'), ["S4"]),
    "M7 any skip counts as clean": (('or (r.get("script_name"), ex) in EXPECTED_FIRST_CYCLE:',
                                     'or ex == "SKIPPED_NO_INPUT":'), ["F5"]),
    "M8 basis skip alerts again": (('or (r.get("script_name"), ex) in EXPECTED_FIRST_CYCLE:', ':'), ["F4"]),
    "M9 retail record date unchecked": (('    if upd is None or upd.date() != today:', '    if upd is None:'), ["RK9"]),
    "M10 verify time bound dropped": (('    elif kind == "verify" and chk.time() < VERIFY_NOT_BEFORE:',
                                       '    elif False:'), ["RK5"]),
    "M11 refused call passes": (('    if rc != 0:\n        m = re.search', '    if False:\n        m = re.search'), ["RK7"]),
    "M12 retail checks run before cutover": (('    if check in RETAIL_CHECKS and not live():',
                                              '    if False:'), ["RK11"]),
    "M13 tape mode unchecked": (('    if t.get("mode") != want_mode:', '    if False:'), ["RK3"]),
    "M14 manual wording lost": (('(KITE_HOW_LIVE if live() else KITE_HOW_MANUAL)', 'KITE_HOW_LIVE'), ["W1"]),
    "M15 raw value echoed": (('    return v if isinstance(v, str) and re.fullmatch(r"[a-z_]{1,24}", v) else',
                              '    return v if isinstance(v, str) else'), ["RK10"]),
    "M6 heartbeat age unchecked": (('(now - upd).total_seconds() > HEARTBEAT_MAX_AGE_S', 'False'), ["T8"]),
}


def main() -> int:
    res = cells(load(SRC))
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC.count(old) == 1, f"{name}: anchor not unique ({SRC.count(old)})"
        r = cells(load(SRC.replace(old, new)))
        hit = [c for c in named if not r[c]]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != len(MUTANTS):
        print(f"MORNING READINESS FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"MORNING READINESS PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
