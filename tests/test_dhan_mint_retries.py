#!/usr/bin/env python3
"""TD-S109-NEW-1 gap b (fix lane FIX1; engine GO 30 Dec 2026 ~16:23 IST): the 08:20 Dhan token mint
(refresh_dhan_token.py, crontab `50 2 * * *` UTC, read on the box 30 Dec 16:22 IST) tries up to four times on
"Invalid TOTP", each with a code made in a new 30 s window, and stops at once on any other answer.

Measured 3 Dec 2026 (TD-S109-NEW-1): the mint failed twice with "Invalid TOTP" (once at once, once after its 30 s
wait) and gave up; the operator minted by hand at ~08:42; three pre-open cycles were lost.

Time bound, derived before the build: the request timeout is 30 s and the wait 30 s, so four attempts take at most
4 x 30 + 3 x 30 = 210 s from 08:20:00, i.e. end by 08:23:30, before the 08:25 morning check (engine: "ended by
08:24"). A 30 s wait always lands in the next 30 s TOTP window, whatever the phase.

Offline: refresh_dhan_token.py loaded from source with the harness of tests/test_dhan_login_guard.py (temp BASE_DIR,
recording requests.post, sleep patched). No network, no real .env, no real login.

What each cell would catch (Rule 0):
  R1 three Invalid TOTP then a token: still gives up after two, or does not wait 30 s between tries
  R2 four Invalid TOTP: tries a fifth time, or does not fail (status, login-status False, exception)
  R3 Invalid TOTP then another error: keeps trying on an answer that is not Invalid TOTP
  R4 Invalid TOTP then "once every 2 minutes": not the existing clean exit 2
  R5 a retry re-sends the old code instead of a new one
  R6 the worst case can run past 08:24 (attempts, wait or timeout raised)
  R7 a retry line prints the reply text, the PIN or the seed (names and statuses only)
  R8 a retry is made without writing the login-attempt stamp first (E10 / D2)
Run: python3 tests/test_dhan_mint_retries.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import re
import sys
import tempfile
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_dhan_login_guard as G  # noqa: E402

SRC = G.RDT_PATH.read_text(encoding="utf-8")
PIN, SEED = G.REQUIRED_ENV["DHAN_PIN"], G.REQUIRED_ENV["DHAN_TOTP_SEED"]


def other_fail():
    return G.FakeResponse(500, {}, "broker outage")


def rate_limited():
    return G.FakeResponse(400, {}, "Token can be generated once every 2 minutes")


def run(src, seq):
    tmp = Path(tempfile.mkdtemp(prefix="fix1_mint_"))
    post = G.make_recording_post(list(seq))
    with G.patched_sleep() as sleeps, G.rdt_env():
        mod, root, drops, statuses = G.load_rdt(src, post, tmp, now=None)
        codes = iter(f"C{i}" for i in range(1, 20))
        mod.generate_totp = lambda seed: next(codes)
        stamps = []
        real_stamp = mod._write_login_attempt_stamp
        mod._write_login_attempt_stamp = lambda: (stamps.append(len(post.calls)), real_stamp())[1]
        rc, exc, out = G.run_main(mod)
    env = (root / ".env").read_text(encoding="utf-8")
    return {"rc": rc, "exc": exc, "out": out, "calls": post.calls, "sleeps": sleeps, "statuses": statuses,
            "env": env, "stamps": stamps, "mod": mod}


def cells(src) -> dict[str, bool]:
    c = {}
    inv, ok = G.invalid_totp_resp, G.ok_resp
    r = run(src, [inv(), inv(), inv(), ok(token="TOK_FOURTH")])
    c["R1"] = (r["rc"] == 0 and r["exc"] is None and len(r["calls"]) == 4 and r["sleeps"] == [30, 30, 30]
               and "TOK_FOURTH" in r["env"])
    r = run(src, [inv(), inv(), inv(), inv(), ok()])
    c["R2"] = (isinstance(r["exc"], RuntimeError) and len(r["calls"]) == 4 and r["sleeps"] == [30, 30, 30]
               and r["statuses"] == [False] and "OLD_TOKEN" in r["env"])
    r7 = r
    r = run(src, [inv(), other_fail(), ok()])
    c["R3"] = isinstance(r["exc"], RuntimeError) and len(r["calls"]) == 2 and r["statuses"] == [False]
    r = run(src, [inv(), rate_limited(), ok()])
    c["R4"] = r["rc"] == 2 and r["exc"] is None and len(r["calls"]) == 2
    r = run(src, [inv(), inv(), inv(), ok()])
    c["R5"] = [p.get("totp") for p in r["calls"]] == ["C1", "C2", "C3", "C4"]
    m = r["mod"]
    att, wait = getattr(m, "TOTP_ATTEMPTS", 0), getattr(m, "TOTP_RETRY_WAIT_S", 999)
    timeout = int(re.search(r"timeout=(\d+),\n    \)\n\n    if resp.status_code >= 300", src).group(1)) \
        if re.search(r"timeout=(\d+),\n    \)\n\n    if resp.status_code >= 300", src) else 999
    c["R6"] = att == 4 and wait == 30 and att * timeout + (att - 1) * wait <= 240
    retry_lines = [ln for ln in r7["out"].splitlines() if "Invalid TOTP on attempt" in ln]
    c["R7"] = (len(retry_lines) == 3 and all("supplied" not in ln for ln in retry_lines)
               and PIN not in r7["out"] and SEED not in r7["out"])
    c["R8"] = r["stamps"] == [0, 1, 2, 3]
    return c


MUTANTS = {
    "Q1 two attempts": ("TOTP_ATTEMPTS = 4\n", "TOTP_ATTEMPTS = 2\n", ["R1", "R6"]),
    "Q2 retry on any error": ('                if "Invalid TOTP" in error_msg and attempt < TOTP_ATTEMPTS:\n',
                              '                if attempt < TOTP_ATTEMPTS and "once every" not in error_msg:\n', ["R3"]),
    "Q3 old code re-sent": ("                    totp_code = generate_totp(totp_seed)\n", "                    pass\n", ["R5"]),
    "Q4 no wait": ("                    _time.sleep(TOTP_RETRY_WAIT_S)\n", "                    pass\n", ["R1"]),
    "Q5 reply text printed": ('Waiting {TOTP_RETRY_WAIT_S}s for the next code window...")',
                              'Waiting {TOTP_RETRY_WAIT_S}s for the next code window... {error_msg}")', ["R7"]),
}


def main() -> int:
    try:
        res = cells(SRC)
    except Exception as e:  # noqa: BLE001
        res = {f"R* ({type(e).__name__}: {e})": False}
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    bad = [k for k, v in res.items() if not v]
    caught, missing = 0, []
    if not bad:
        for name, (old, new, named) in MUTANTS.items():
            if SRC.count(old) != 1:
                missing.append(name); continue
            try:
                r = cells(SRC.replace(old, new))
            except Exception:  # noqa: BLE001
                r = {n: False for n in named}
            hit = [n for n in named if not r.get(n, True)]
            print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
            caught += bool(hit)
    for s in missing: print(f"MUTANT NOT APPLIED: {s}")
    if bad or missing or caught != len(MUTANTS):
        print(f"DHAN MINT RETRIES FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)}"
              + ("; mutants not run while cells fail" if bad else "") + ")")
        return 1
    print(f"DHAN MINT RETRIES PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
