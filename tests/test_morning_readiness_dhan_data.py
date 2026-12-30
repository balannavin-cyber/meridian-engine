#!/usr/bin/env python3
"""TD-S109-NEW-1 gap a (fix lane FIX1; engine GO 30 Dec 2026 ~16:23 IST): the 08:25 "dhan" morning check also asks
Dhan for data -- the NIFTY option-chain expiry list -- and names a refusal through core.dhan_refusal.

Why: on 28 Dec 2026 the token was good and the data-API subscription was not; the 08:25 check (profile only) passed
and the first sign was a chain warning at 08:34. One message, whichever of the two calls fails.

Offline: morning_readiness.py loaded from source; both Dhan calls are stubs. No network, no .env, no Telegram.

What each cell would catch (Rule 0):
  DD1 token OK and data OK raises an alert
  DD2 a 401 DH-902 on the expiry list passes, or the reason does not name HTTP 401, the path and
      SUBSCRIPTION_LAPSED, or the reply body (client id, errorType) reaches the reason
  DD3 a rejected token also makes the data call (two failures for one cause), or gives no reason
  DD4 a data call that raises passes, or its exception text reaches the reason
  DD5 HTTP 200 with an empty expiry list passes
  DD6 the run sends more than one message, or none, for a data refusal
  DD7 the classification is not the shared one: DH-901 must read TOKEN_EXPIRED, 500 DATA_ERROR
  DD8 main() does not pass the data call to check_dhan: the check is built but never runs on the box
  DD9 a rejected token does not tell the operator what to do: run bin/dhan_login.sh once AT A TIME, not again within
      five minutes (engine rulings 30 Dec ~16:35 and ~16:42 IST); and a data refusal with a good token says no such thing
  DD10 the time is not the last login stamp + 300 s rounded up to the next minute: stamp 08:23:40 must give 08:29
      (the engine's case), 08:23:00 gives 08:28, an unreadable / naive / missing stamp gives 08:29, and a stamp so
      old that its time has passed gives the current time rounded up (never a time already gone)
  DD11 the 300 s here is not the 300 s of refresh_dhan_token.LOGIN_ATTEMPT_SPACING_S (a parity claim, tested)
  DD12 main() does not pass the stamp-based time to check_dhan
Run: python3 tests/test_morning_readiness_dhan_data.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import ast
import re
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = (REPO / "morning_readiness.py").read_text()
IST = timezone(timedelta(hours=5, minutes=30))
ENV = {"DHAN_CLIENT_ID": "1", "DHAN_API_TOKEN": "x"}
BODY = '{"errorType":"Data_Error","errorCode":"DH-902","errorMessage":"not subscribed","dhanClientId":"1100123456"}'
OK_LIST = (200, '{"data":["2026-12-31","2027-01-07"],"status":"success"}')


def load(src: str) -> types.ModuleType:
    mod = types.ModuleType("mr_dd")
    mod.__file__ = str(REPO / "morning_readiness.py")
    sys.path.insert(0, str(REPO))
    exec(compile(src, "morning_readiness.py", "exec"), mod.__dict__)
    return mod


def chk(m, profile_status, data):
    calls = []

    def data_fn(cid, tok):
        calls.append((cid, tok))
        if isinstance(data, Exception):
            raise data
        return data
    try:
        return m.check_dhan(ENV, lambda a, b: profile_status, data_fn), calls
    except TypeError as e:
        return [f"__TypeError__ {e}"], calls


def cells(m) -> dict[str, bool]:
    c = {}
    r, _ = chk(m, 200, OK_LIST)
    c["DD1"] = r == []
    r, _ = chk(m, 200, (401, BODY))
    c["DD2"] = (len(r) == 1 and all(x in r[0] for x in ("HTTP 401", "/v2/optionchain/expirylist", "SUBSCRIPTION_LAPSED"))
                and "1100123456" not in r[0] and "errorType" not in r[0])
    r, calls = chk(m, 401, (401, BODY))
    c["DD3"] = len(r) == 1 and calls == [] and "token" in r[0]
    r, _ = chk(m, 200, RuntimeError("secret-ish detail 1100123456"))
    c["DD4"] = len(r) == 1 and "RuntimeError" in r[0] and "1100123456" not in r[0]
    r, _ = chk(m, 200, (200, '{"data":[],"status":"success"}'))
    c["DD5"] = len(r) == 1 and "empty" in r[0]
    sent = []

    class Store:
        def __init__(self): self.s = {}
        def read(self, day, check): return self.s.get(check)
        def write(self, day, check, status, reasons, now): self.s[check] = {"status": status, "reasons": reasons}
    st = Store()
    reasons, _ = chk(m, 200, (401, BODY))
    rc = m.run("dhan", datetime(2026, 12, 28, 8, 25, 5, tzinfo=IST), is_trading_day=lambda d: True,
               send=lambda t, lvl: sent.append((lvl, t)) or True, probe=lambda: reasons,
               read=st.read, write=st.write, live=lambda: False)
    c["DD6"] = rc == 1 and len(sent) == 1 and sent[0][0] == "CRITICAL" and "SUBSCRIPTION_LAPSED" in sent[0][1]
    r1, _ = chk(m, 200, (401, '{"errorCode":"DH-901","errorMessage":"invalid token"}'))
    r2, _ = chk(m, 200, (500, '{"errorCode":"DH-908"}'))
    c["DD7"] = (len(r1) == 1 and "TOKEN_EXPIRED" in r1[0]) and (len(r2) == 1 and "DATA_ERROR" in r2[0])
    try:
        r_tok = m.check_dhan(ENV, lambda a, b: 401, lambda a, b: OK_LIST, lambda: "08:29")
    except TypeError:
        r_tok = [""]
    r_sub, _ = chk(m, 200, (401, BODY))
    c["DD9"] = (len(r_tok) == 1 and "bin/dhan_login.sh once at 08:29" in r_tok[0] and "five minutes" in r_tok[0]
                and "dhan_login.sh" not in r_sub[0])
    f = getattr(m, "dhan_login_time", None)
    now = datetime(2026, 12, 28, 8, 25, 5, tzinfo=IST)
    if f is None:
        c["DD10"] = False
    else:
        c["DD10"] = (f("2026-12-28T08:23:40+05:30", now) == "08:29"
                     and f("2026-12-28T08:23:00+05:30", now) == "08:28"
                     and f(None, now) == "08:29" and f("garbage", now) == "08:29"
                     and f("2026-12-28T08:23:40", now) == "08:29"
                     and f("2026-12-27T08:20:00+05:30", now) == "08:26")
    rdt = (REPO / "refresh_dhan_token.py").read_text(encoding="utf-8")
    mm = re.search(r"^LOGIN_ATTEMPT_SPACING_S = (\d+)$", rdt, re.M)
    c["DD11"] = bool(mm) and getattr(m, "LOGIN_SPACING_S", None) == int(mm.group(1))
    return c


def wiring_login(src: str) -> bool:
    tree = ast.parse(src)
    mains = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"]
    calls = [x for mn in mains for x in ast.walk(mn) if isinstance(x, ast.Call)
             and isinstance(x.func, ast.Name) and x.func.id == "check_dhan"]
    uses = lambda node: any(isinstance(y, ast.Name) and y.id == "dhan_login_time" for y in ast.walk(node))
    return bool(calls) and all(len(x.args) >= 4 and uses(x.args[3]) for x in calls) and "dhan_login_attempt.stamp" in src


def wiring(src: str) -> bool:
    tree = ast.parse(src)
    mains = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"]
    calls = [x for mn in mains for x in ast.walk(mn) if isinstance(x, ast.Call)
             and isinstance(x.func, ast.Name) and x.func.id == "check_dhan"]
    defined = any(isinstance(n, ast.FunctionDef) and n.name == "dhan_expiry_status" for n in tree.body)
    return defined and bool(calls) and all(
        (len(x.args) >= 3 and isinstance(x.args[2], ast.Name) and x.args[2].id == "dhan_expiry_status")
        or any(k.arg == "data_fn" and isinstance(k.value, ast.Name) and k.value.id == "dhan_expiry_status"
               for k in x.keywords) for x in calls)


MUTANTS = {
    "Q1 no data call": ('    if data_fn is None:\n        return []\n', '    return []\n', ["DD2", "DD4", "DD5"]),
    "Q2 fixed reason": ('    reason = classify_dhan_failure(status, text)\n', '    reason = "SUBSCRIPTION_LAPSED"\n', ["DD7"]),
    "Q3 body echoed": ('on {DHAN_EXPIRY_PATH} ({reason})', 'on {DHAN_EXPIRY_PATH} ({reason}) {text}', ["DD2"]),
    "Q4 data after a dead token": ('        return [f"dhan: profile answered HTTP {status}: token rejected (the 08:20 mint failed?)."\n'
                                   '                f" Run bin/dhan_login.sh once at {when}; do not run it again within five minutes."]\n',
                                   '        pass\n', ["DD3"]),
    "Q5 empty list passes": ('    if not lst:\n', '    if False:\n', ["DD5"]),
    "Q6 no operator step": (' Run bin/dhan_login.sh once at {when}; do not run it again within five minutes.', '', ["DD9"]),
    "Q7 no rounding up": ('    if t.second or t.microsecond:\n', '    if False:\n', ["DD10"]),
    "Q8 no spacing added": ('    t = last + timedelta(seconds=LOGIN_SPACING_S)\n', '    t = last\n', ["DD10"]),
    "Q9 a time already gone": ('    t = max(t, now)\n', '    pass\n', ["DD10"]),
}


def main() -> int:
    try:
        res = cells(load(SRC))
    except Exception as e:  # noqa: BLE001
        res = {f"DD* load ({type(e).__name__})": False}
    res["DD8"] = wiring(SRC)
    res["DD12"] = wiring_login(SRC)
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    bad = [k for k, v in res.items() if not v]
    caught, missing = 0, []
    if not bad:
        for name, (old, new, named) in MUTANTS.items():
            if SRC.count(old) != 1:
                missing.append(name); continue
            try:
                r = cells(load(SRC.replace(old, new)))
            except Exception:  # noqa: BLE001
                r = {n: False for n in named}
            hit = [n for n in named if not r.get(n, True)]
            print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
            caught += bool(hit)
    for s in missing: print(f"MUTANT NOT APPLIED: {s}")
    if bad or missing or caught != len(MUTANTS):
        print(f"MORNING DHAN DATA FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)}"
              + ("; mutants not run while cells fail" if bad else "") + ")")
        return 1
    print(f"MORNING DHAN DATA PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
