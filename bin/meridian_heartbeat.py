#!/usr/bin/env python3
"""meridian_heartbeat.py -- TD-S104-NEW-7 Layer 1 (fix lane FIX1; engine GO 30 Dec 2026): a dead-man heartbeat to an
outside service (healthchecks.io, ruling D1), so that a box that has lost name lookup, or an account that is
suspended, is reported by Telegram from OUTSIDE AWS. Every alarm MERIDIAN sends otherwise leaves from the box itself.

One run, from cron every 5 minutes on each box:
  1. take a lock; if another run holds it, print "skip: another run holds the lock" and exit 0 (runs never overlap);
  2. read the service address from ~/.meridian_heartbeat (ruling D3): it must exist, be owned by this user, be
     readable by no one else (mode 600) and begin with https:// (http only to 127.0.0.1, for the offline test);
     otherwise print "fail address-file[-mode|-owner]" and exit 2 -- no ping can be
     sent, so the service alarms on silence;
  3. resolve --lookup NAME (the box's own SSM endpoint, a setting per box: ruling a), 5 s;
  4. unless --no-agent-check, ask systemd whether --agent-unit is active (ruling b), 5 s;
  5. POST once, 10 s timeout, no retry (ruling c): to the address on success with an empty body, or to <address>/fail
     with the failing step's name as the whole body ("lookup" or "agent"; ruling e).
A lost lookup usually means the fail ping cannot leave either; the service then alarms on silence, which is the point.

The address is a credential (anyone with it can silence the alarm). It is read from the file inside this process and
sent by urllib: never a command-line argument, never printed, never in an error text (ruling d). Output is one line:
"ok", "fail <step>", "fail ping (<ExceptionType>)" or "skip: ...". Standard library only, so the same file can be
copied to a box that does not hold this repo.

Exit codes: 0 ok or skipped, 1 a step or the ping failed, 2 the address file is unusable, 64 bad arguments.

Example cron line (the engine owns the production line; ruling D3):
  */5 * * * * ( ulimit -v 200000; timeout 30 /usr/bin/python3 /home/ssm-user/meridian-engine/bin/meridian_heartbeat.py \
      --lookup ssm.eu-north-1.amazonaws.com --agent-unit <unit read on the box> ) >> ~/heartbeat.log 2>&1
"""
from __future__ import annotations

import argparse
import fcntl
import os
import socket
import subprocess
import sys
import threading
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable, Optional

PING_TIMEOUT_S = 10
LOOKUP_TIMEOUT_S = 5
AGENT_TIMEOUT_S = 5
DEFAULT_ADDRESS_FILE = Path.home() / ".meridian_heartbeat"


def read_address(path: Path, uid: int) -> tuple[Optional[str], Optional[str]]:
    """(address, None) or (None, failing step)."""
    try:
        st = path.stat()
    except OSError:
        return None, "address-file"
    if st.st_uid != uid:
        return None, "address-file-owner"
    if st.st_mode & 0o077:
        return None, "address-file-mode"
    try:
        url = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None, "address-file"
    if any(ch.isspace() for ch in url):
        return None, "address-file"
    try:
        u = urllib.parse.urlsplit(url)
    except ValueError:
        return None, "address-file"
    # https only (engine, 30 Dec 2026 ~18:33 IST); plain http only to 127.0.0.1, for the offline test's servers
    if not (u.scheme == "https" or (u.scheme == "http" and u.hostname == "127.0.0.1")):
        return None, "address-file"
    return url, None


def resolve(name: str, timeout: float) -> bool:
    """True when `name` resolves within `timeout` seconds (getaddrinfo has no timeout of its own)."""
    out = {"ok": False}

    def look():
        try:
            out["ok"] = bool(socket.getaddrinfo(name, 443))
        except OSError:
            out["ok"] = False
    t = threading.Thread(target=look, daemon=True)
    t.start()
    t.join(timeout)
    return out["ok"] and not t.is_alive()


def agent_active(unit: str, timeout: float) -> bool:
    """True when systemd says `unit` is active. Only the unit name is passed to the child process."""
    try:
        return subprocess.run(["systemctl", "is-active", "--quiet", unit], timeout=timeout,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def ping(target: str, body: bytes, timeout: float) -> None:
    """One POST, in this process. Raises on any failure; the caller prints only the exception's type."""
    req = urllib.request.Request(target, data=body, method="POST",
                                 headers={"Content-Type": "text/plain", "User-Agent": "meridian-heartbeat"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        resp.read(64)


def parse(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="meridian_heartbeat.py", add_help=True)
    ap.add_argument("--lookup", required=True, help="name to resolve, e.g. ssm.eu-north-1.amazonaws.com")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--agent-unit", help="systemd unit of the SSM agent on this box")
    g.add_argument("--no-agent-check", action="store_true", help="this box is not run through SSM")
    ap.add_argument("--address-file", type=Path, default=DEFAULT_ADDRESS_FILE)
    return ap.parse_args(argv)


def run(argv: list[str], *, read_address: Callable = read_address, resolve: Callable = resolve,
        agent_active: Callable = agent_active, ping: Callable = ping, uid: Optional[int] = None) -> int:
    try:
        args = parse(argv)
    except SystemExit:
        return 64
    lock_path = Path(str(args.address_file) + ".lock")
    try:
        lock_fh = open(lock_path, "a")
    except OSError:
        print("fail lock")
        return 1
    try:
        fcntl.flock(lock_fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lock_fh.close()
        print("skip: another run holds the lock")
        return 0
    try:
        return _once(args, read_address, resolve, agent_active, ping, os.getuid() if uid is None else uid)
    finally:
        try:
            fcntl.flock(lock_fh, fcntl.LOCK_UN)
        finally:
            lock_fh.close()


def _once(args, read_address, resolve, agent_active, ping, uid) -> int:
    url, bad = read_address(args.address_file, uid)
    if bad:
        print(f"fail {bad}")
        return 2
    step = None
    if not resolve(args.lookup, LOOKUP_TIMEOUT_S):
        step = "lookup"
    elif args.agent_unit and not agent_active(args.agent_unit, AGENT_TIMEOUT_S):
        step = "agent"
    target = url if step is None else url.rstrip("/") + "/fail"
    body = b"" if step is None else step.encode("ascii")
    try:
        ping(target, body, PING_TIMEOUT_S)
    except Exception as e:  # noqa: BLE001 -- the type only: a message can carry the address
        print(f"fail ping ({type(e).__name__})" + ("" if step is None else f"; step {step}"))
        return 1
    print("ok" if step is None else f"fail {step}")
    return 0 if step is None else 1


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
