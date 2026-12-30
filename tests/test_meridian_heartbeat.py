#!/usr/bin/env python3
"""TD-S104-NEW-7 Layer 1 (fix lane FIX1; engine GO 30 Dec 2026 ~18:05 IST): bin/meridian_heartbeat.py, a dead-man
heartbeat to an outside service (healthchecks.io, D1). Each box pings every 5 minutes; silence or an explicit fail
alarms by Telegram from outside AWS, because an alarm sent from a box that has lost name lookup cannot leave it.

Offline: local HTTP servers on 127.0.0.1 stand in for the service; name lookup and the agent check are injected; the
address file is a temp file. No network, no systemctl, no real address.

What each cell would catch (Rule 0):
  H1  all good: no ping, a ping to the wrong path, or a body (the success ping carries nothing)
  H2  lookup lost: no fail ping, a fail ping whose body is not exactly "lookup", or exit 0
  H3  agent down: no fail ping with body exactly "agent"; and with --no-agent-check the agent is not asked at all
  H4  address file missing: a ping is attempted anyway, or the run does not fail
  H5  address file readable by group/others, or owned by another user: used instead of refused
  H6  a ping that hangs: the run waits past the timeout (engine c: 10 s, no retry; here shortened to 1 s), or retries
  H7  another run holds the lock: a second ping is sent (two runs must never overlap)
  H8  the address appears in the output or an error text (engine d), even when the ping raises with it in its message
  H9  the address reaches a subprocess argument (the process list); the agent check gets only the unit name
  H10 the constants are not: ping timeout 10 s, lookup and agent 5 s each, so a run ends inside 25 s
  H11 the lookup name and the agent unit are not taken from the command line (engine a, b: settings per box)
  H12 an address that does not begin with https:// is used (engine, 30 Dec ~18:33 IST); the one exception is
      http://127.0.0.1, for this test's local servers -- and a host that only starts with 127.0.0.1 is not it
Run: python3 tests/test_meridian_heartbeat.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import os
import sys

if os.name != "posix":  # the script locks with fcntl and runs on the Linux boxes only; the box run is the evidence
    print("MERIDIAN HEARTBEAT SKIP (Linux only: run this test on the box)")
    sys.exit(0)

import contextlib
import fcntl
import importlib.util
import io
import socket
import stat
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "bin" / "meridian_heartbeat.py"
os.environ["no_proxy"] = os.environ["NO_PROXY"] = "127.0.0.1,localhost"
SECRET = "SECRETuuid-0000-1111"


def load():
    spec = importlib.util.spec_from_file_location("meridian_heartbeat_under_test", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Recorder(BaseHTTPRequestHandler):
    hits: list = []

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        Recorder.hits.append((self.path, self.rfile.read(n)))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, *a):
        pass


@contextlib.contextmanager
def server():
    Recorder.hits = []
    srv = HTTPServer(("127.0.0.1", 0), Recorder)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}/{SECRET}"
    finally:
        srv.shutdown()


@contextlib.contextmanager
def hanging():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    s.listen(5)
    try:
        yield f"http://127.0.0.1:{s.getsockname()[1]}/{SECRET}"
    finally:
        s.close()


def addr_file(url, mode=0o600):
    d = Path(tempfile.mkdtemp(prefix="fix1_hb_"))
    p = d / ".meridian_heartbeat"
    p.write_text(url + "\n", encoding="utf-8")
    os.chmod(p, mode)
    return p


def go(m, argv, **kw):
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        rc = m.run(argv, **kw)
    return rc, buf.getvalue() + err.getvalue()


def cells(m) -> dict[str, bool]:
    c = {}
    yes, no = (lambda name, timeout: True), (lambda name, timeout: False)
    agent_calls = []

    def agent(val):
        def f(unit, timeout):
            agent_calls.append(unit)
            return val
        return f

    base = ["--lookup", "ssm.eu-north-1.amazonaws.com", "--agent-unit", "snap.amazon-ssm-agent.amazon-ssm-agent.service"]

    with server() as url:
        p = addr_file(url)
        rc, out = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(True))
        c["H1"] = rc == 0 and Recorder.hits == [(f"/{SECRET}", b"")] and out.strip() == "ok"

    looked = []
    with server() as url:
        p = addr_file(url)
        rc, out = go(m, base + ["--address-file", str(p)],
                     resolve=lambda name, timeout: looked.append(name) or False, agent_active=agent(True))
        c["H2"] = rc == 1 and Recorder.hits == [(f"/{SECRET}/fail", b"lookup")] and out.strip() == "fail lookup"

    agent_calls.clear()
    with server() as url:
        p = addr_file(url)
        rc, out = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(False))
        ok_down = rc == 1 and Recorder.hits == [(f"/{SECRET}/fail", b"agent")] and agent_calls == [base[3]]
    agent_calls.clear()
    with server() as url:
        p = addr_file(url)
        rc, out = go(m, ["--lookup", "ssm.ap-south-1.amazonaws.com", "--no-agent-check", "--address-file", str(p)],
                     resolve=yes, agent_active=agent(False))
        ok_off = rc == 0 and Recorder.hits == [(f"/{SECRET}", b"")] and agent_calls == []
    c["H3"] = ok_down and ok_off

    with server() as url:
        missing = Path(tempfile.mkdtemp(prefix="fix1_hb_")) / ".meridian_heartbeat"
        rc, out = go(m, base + ["--address-file", str(missing)], resolve=yes, agent_active=agent(True))
        c["H4"] = rc == 2 and Recorder.hits == [] and out.strip() == "fail address-file"

    with server() as url:
        p = addr_file(url, mode=0o644)
        rc1, out1 = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(True))
        p2 = addr_file(url)
        rc2, out2 = go(m, base + ["--address-file", str(p2)], resolve=yes, agent_active=agent(True),
                       uid=os.getuid() + 1)
        c["H5"] = (rc1 == 2 and out1.strip() == "fail address-file-mode" and rc2 == 2
                   and out2.strip() == "fail address-file-owner" and Recorder.hits == [])

    real_timeout = getattr(m, "PING_TIMEOUT_S", None)
    with hanging() as url:
        p = addr_file(url)
        m.PING_TIMEOUT_S = 1
        box = {}

        def call():  # bounded by the test, so a run with no timeout fails H6 instead of hanging the suite
            box["r"] = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(True))
        t0 = time.monotonic()
        th = threading.Thread(target=call, daemon=True)
        th.start()
        th.join(5)
        took = time.monotonic() - t0
        m.PING_TIMEOUT_S = real_timeout
        rc, out = box.get("r", (None, ""))
        c["H6"] = (not th.is_alive() and rc == 1 and took < 3.0 and out.strip().startswith("fail ping (")
                   and SECRET not in out)

    with server() as url:
        p = addr_file(url)
        lock_path = Path(str(p) + ".lock")
        fh = open(lock_path, "w")
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            rc, out = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(True))
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
            fh.close()
        c["H7"] = rc == 0 and Recorder.hits == [] and out.strip() == "skip: another run holds the lock"

    with server() as url:
        p = addr_file(url)

        def leaky(target, body, timeout):
            raise RuntimeError(f"cannot reach {target}")
        rc, out = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(True), ping=leaky)
        c["H8"] = rc == 1 and SECRET not in out and out.strip() == "fail ping (RuntimeError)"

    import subprocess as sp
    seen = []
    real_run, real_popen = sp.run, sp.Popen

    def rec_run(args, *a, **k):
        seen.append(list(args) if isinstance(args, (list, tuple)) else [args])
        return sp.CompletedProcess(args, 0)

    def no_popen(*a, **k):
        raise AssertionError("Popen used")
    with server() as url:
        p = addr_file(url)
        sp.run, sp.Popen = rec_run, no_popen
        try:
            rc, out = go(m, base + ["--address-file", str(p)], resolve=yes)
        finally:
            sp.run, sp.Popen = real_run, real_popen
        c["H9"] = (rc == 0 and seen != [] and all(SECRET not in " ".join(map(str, a)) for a in seen)
                   and all(base[3] in a for a in seen))

    c["H10"] = (real_timeout == 10 and getattr(m, "LOOKUP_TIMEOUT_S", None) == 5
                and getattr(m, "AGENT_TIMEOUT_S", None) == 5 and 10 + 5 + 5 < 25)
    c["H11"] = looked == ["ssm.eu-north-1.amazonaws.com"]

    sent = []
    def rec(target, body, timeout):
        sent.append(target)
    outs = {}
    for name, addr in (("https", "https://hc-ping.example/" + SECRET), ("http", "http://hc-ping.example/" + SECRET),
                       ("lookalike", "http://127.0.0.1.example/" + SECRET), ("ftp", "ftp://hc-ping.example/x")):
        p = addr_file(addr)
        outs[name] = go(m, base + ["--address-file", str(p)], resolve=yes, agent_active=agent(True), ping=rec)
    c["H12"] = (outs["https"][0] == 0 and sent == ["https://hc-ping.example/" + SECRET]
                and all(outs[k][0] == 2 and outs[k][1].strip() == "fail address-file"
                        for k in ("http", "lookalike", "ftp")))
    return c


MUTANTS = {
    "Q1 lookup ignored": ("    if not resolve(args.lookup, LOOKUP_TIMEOUT_S):\n", "    if False:\n", ["H2"]),
    "Q2 agent ignored": ("    elif args.agent_unit and not agent_active(args.agent_unit, AGENT_TIMEOUT_S):\n",
                         "    elif False:\n", ["H3"]),
    "Q3 mode not checked": ("    if st.st_mode & 0o077:\n", "    if False:\n", ["H5"]),
    "Q4 owner not checked": ("    if st.st_uid != uid:\n", "    if False:\n", ["H5"]),
    "Q5 no timeout": ("urlopen(req, timeout=timeout)", "urlopen(req)", ["H6"]),
    "Q6 no lock": ("        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)\n", "        pass\n", ["H7"]),
    "Q7 error text printed": ('        print(f"fail ping ({type(e).__name__})"', '        print(f"fail ping ({type(e).__name__}) {e}"',
                              ["H8"]),
    "Q9 any http allowed": ('    if not (u.scheme == "https" or (u.scheme == "http" and u.hostname == "127.0.0.1")):\n',
                            '    if u.scheme not in ("https", "http"):\n', ["H12"]),
    "Q8 body carries more": ('    body = b"" if step is None else step.encode("ascii")\n',
                             '    body = b"" if step is None else (step + " " + socket.gethostname()).encode("ascii")\n',
                             ["H2"]),
}


def main() -> int:
    if not SCRIPT.exists():
        print(f"FAIL  H* (bin/meridian_heartbeat.py missing)")
        print("MERIDIAN HEARTBEAT FAIL (script missing)")
        return 1
    src = SCRIPT.read_text(encoding="utf-8")
    try:
        res = cells(load())
    except Exception as e:  # noqa: BLE001
        res = {f"H* ({type(e).__name__}: {e})": False}
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    bad = [k for k, v in res.items() if not v]
    caught, missing = 0, []
    if not bad:
        for name, (old, new, named) in MUTANTS.items():
            if src.count(old) != 1:
                missing.append(name); continue
            d = Path(tempfile.mkdtemp(prefix="fix1_hb_mut_")) / "bin"
            d.mkdir()
            (d / "meridian_heartbeat.py").write_text(src.replace(old, new), encoding="utf-8")
            spec = importlib.util.spec_from_file_location(f"hb_mut_{len(missing)}_{caught}", d / "meridian_heartbeat.py")
            mm = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mm)
                r = cells(mm)
            except Exception:  # noqa: BLE001
                r = {n: False for n in named}
            hit = [n for n in named if not r.get(n, True)]
            print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
            caught += bool(hit)
    for s in missing: print(f"MUTANT NOT APPLIED: {s}")
    if bad or missing or caught != len(MUTANTS):
        print(f"MERIDIAN HEARTBEAT FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)}"
              + ("; mutants not run while cells fail" if bad else "") + ")")
        return 1
    print(f"MERIDIAN HEARTBEAT PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
