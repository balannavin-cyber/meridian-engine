#!/usr/bin/env python3
"""S110 H12 (plan A, part B1): the Kite login callback. One login by hand; everything after it runs here.

Plan: docs/research/s110/engine_morning_automation_plan_A_2026-12-09.md (v2, approved 2026-12-09 09:34 IST).

Kite redirects the operator's browser to https://marketview.meridianalpha.in/kite/callback?request_token=…&status=
success. nginx (behind the Google sign-in, auth_request at server level) proxies that one location to
127.0.0.1:8765 and passes the signed-in address as X-Auth-Email. This process then, in order, writing nothing until
step 4:
  1. checks the address, status=success and a well-formed request_token; requests are served one at a time
     (single-threaded server), so two logins cannot interleave;
  2. exchanges the request_token for an access token (generate_session, API secret from .env), in memory;
  3. calls profile() with the new token; user_id must equal KITE_EXPECTED_USER_ID;
  4. writes the engine .env atomically (ZERODHA_ACCESS_TOKEN, and KITE_ACCESS_TOKEN if present; temp file in the same
     folder, mode 600, fsync, rename; every other line byte-identical) and stamps runtime/kite_minted_at;
  5. sends the `kite` drop to the retail box (kite_drop.py);
  6. sends one Telegram line; 7. returns a page with a tick or a cross per step. The page never shows the token.
Guard (D1): on a trading day 08:45-16:00 IST a login first gets a confirm page (a new login ends the recorder's and
the feed's session). status=test returns the test page and touches nothing.
No token or secret is ever logged, printed, shown or sent to Telegram. The request_token (single use, useless
without the API secret) appears only in the confirm link of the market-hours page, which must carry it back.
"""
from __future__ import annotations

import html
import os
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, urlencode, urlparse
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

IST = ZoneInfo("Asia/Kolkata")
ENV_PATH = REPO / ".env"
STAMP_PATH = REPO / "runtime" / "kite_minted_at"
BIND = ("127.0.0.1", 8765)
DROP_SETTINGS = ("MERIDIAN_RETAIL_DROP_KEY", "MERIDIAN_RETAIL_DROP_KNOWN_HOSTS", "MERIDIAN_RETAIL_DROP_HOST")
REQ_TOKEN_RE = re.compile(r"^[A-Za-z0-9]{8,64}$")
ACCESS_TOKEN_RE = re.compile(r"^[A-Za-z0-9]{32}$")
TOKEN_KEYS = ("ZERODHA_ACCESS_TOKEN", "KITE_ACCESS_TOKEN")
# The tape recorder runs to 15:55 IST from its 15:45 build (OFL plan, 10 Dec); 16:00 leaves a margin past its stop.
GUARD_FROM, GUARD_TO = time(8, 45), time(16, 0)
# Operator, 12 Dec 2026: once the token is in place show the result for 3 seconds, then open the Board's home page.
# A path on the same host, so it follows whatever host served the callback (marketview.meridianalpha.in/home).
HOME_URL, HOME_AFTER_S = "/home", 3


def log(step: str, ok: bool, reason: str = "") -> None:
    print(f"KITE CALLBACK step={step} {'ok' if ok else 'FAIL'}{' reason=' + reason if reason else ''}", flush=True)


# ---------------------------------------------------------------------------------------------- .env write
def replace_token_lines(raw: bytes, token: str) -> tuple[bytes, int]:
    """Replace the value of each TOKEN_KEYS line; every other byte unchanged. Appends ZERODHA_ACCESS_TOKEN if absent."""
    lines = raw.split(b"\n")
    hits = 0
    for i, line in enumerate(lines):
        for key in TOKEN_KEYS:
            prefix = key.encode() + b"="
            if line.startswith(prefix):
                cr = b"\r" if line.endswith(b"\r") else b""
                lines[i] = prefix + token.encode() + cr
                hits += 1
    out = b"\n".join(lines)
    if not any(ln.startswith(b"ZERODHA_ACCESS_TOKEN=") for ln in lines):
        out = out + (b"" if out.endswith(b"\n") or not out else b"\n") + b"ZERODHA_ACCESS_TOKEN=" + token.encode() + b"\n"
        hits += 1
    return out, hits


def write_env_atomic(path: Path, token: str) -> int:
    raw = path.read_bytes()
    new, hits = replace_token_lines(raw, token)
    tmp = path.with_name(f".{path.name}.kitecb.tmp")
    try:
        tmp.unlink()
    except FileNotFoundError:
        pass
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)  # no newline translation on Windows
    try:
        os.write(fd, new)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp), str(path))
    if os.name == "posix":            # a directory can be fsynced on Linux (the box); Windows refuses to open one
        dfd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    return hits


# ---------------------------------------------------------------------------------------------- the flow
@dataclass
class Deps:
    env: Callable[[], dict]                                   # fresh read of .env values
    make_kite: Callable[[str], Any]                           # api_key -> KiteConnect-like
    write_env: Callable[[str], int] = None                    # token -> lines changed
    stamp: Callable[[datetime], None] = None
    send_drop: Callable[[str, str, str, datetime], bool] = None
    send_telegram: Callable[[str, str], bool] = None
    is_trading_day: Callable[[str], bool] = lambda d: True
    now: Callable[[], datetime] = lambda: datetime.now(IST)


@dataclass
class Result:
    code: int
    title: str
    steps: list = field(default_factory=list)                 # (name, "ok"|"fail"|"skip"|"amber", note)
    confirm_url: Optional[str] = None
    go_home: bool = False                                     # token in place on both boxes: move on to the Board


def handle(query: dict, email: str, deps: Deps) -> Result:
    q = {k: (v[0] if isinstance(v, list) else v) for k, v in query.items()}
    env = deps.env()
    allowed = (env.get("KITE_CALLBACK_OPERATOR_EMAIL") or "").strip().lower()
    if not allowed or (email or "").strip().lower() != allowed:
        log("auth", False, "email_not_allowed" if allowed else "not_configured")
        return Result(403, "Not allowed", [("sign-in", "fail", "this page is for the operator only")])
    if q.get("status") == "test":
        log("test", True)
        return Result(200, "Test page: nothing was changed", [("route and sign-in", "ok", "the callback is reachable")])
    if q.get("status") != "success":
        log("status", False, "status_not_success")
        return Result(400, "Kite did not report a successful login", [("kite login", "fail", "log in again")])
    req = q.get("request_token") or ""
    if not REQ_TOKEN_RE.match(req):
        log("request_token", False, "malformed")
        return Result(400, "Malformed login code", [("kite login", "fail", "log in again")])
    now = deps.now()
    if (deps.is_trading_day(now.date().isoformat()) and GUARD_FROM <= now.time() < GUARD_TO
            and q.get("confirm") != "1"):
        log("guard", True, "confirm_required")
        return Result(200, "Market hours: confirm first",
                      [("guard", "amber", "a new Kite login now ends the tape recorder's and the feed's session; "
                                          "the retail box takes a new token only 06:15-08:45")],
                      confirm_url="/kite/callback?" + urlencode({**q, "confirm": "1"}))
    key, secret, want = (env.get("ZERODHA_API_KEY") or "").strip(), (env.get("ZERODHA_API_SECRET") or "").strip(), \
        (env.get("KITE_EXPECTED_USER_ID") or "").strip()
    if not key or not secret or not want:
        log("config", False, "missing_key_secret_or_user")
        return Result(500, "Not configured", [("config", "fail", "API key, API secret or expected user missing")])
    steps = []
    try:                                                                                      # 2. exchange
        kite = deps.make_kite(key)
        token = (kite.generate_session(req, api_secret=secret) or {}).get("access_token", "")
    except Exception as e:  # noqa: BLE001
        log("exchange", False, type(e).__name__)
        return Result(502, "Kite refused the login code", [("exchange", "fail", f"{type(e).__name__}: log in again")])
    if not ACCESS_TOKEN_RE.match(token or ""):
        log("exchange", False, "bad_token_shape")
        return Result(502, "Kite returned an unexpected token", [("exchange", "fail", "nothing written")])
    steps.append(("exchange", "ok", ""))
    try:                                                                                      # 3. verify
        kite.set_access_token(token)
        user = (kite.profile() or {}).get("user_id", "")
    except Exception as e:  # noqa: BLE001
        log("profile", False, type(e).__name__)
        return Result(502, "The new token did not work", steps + [("profile", "fail", "nothing written")])
    if user != want:
        log("profile", False, "wrong_user")
        return Result(403, "Logged in as a different Kite user", steps + [("profile", "fail", "nothing written")])
    steps.append(("profile", "ok", ""))
    try:                                                                                      # 4. write
        hits = deps.write_env(token)
        deps.stamp(now)
    except Exception as e:  # noqa: BLE001
        log("write_env", False, type(e).__name__)
        return Result(500, "Could not update the engine", steps + [("engine .env", "fail", type(e).__name__)])
    steps.append(("engine .env", "ok", f"{hits} line(s)"))
    log("write_env", True, f"lines={hits}")
    drop_ok = bool(deps.send_drop(token, key, user, now))                                     # 5. retail
    steps.append(("retail drop", "ok" if drop_ok else "fail",
                  "" if drop_ok else "the engine is updated; the retail box is NOT: paste by hand today"))
    log("retail_drop", drop_ok)
    green = drop_ok
    text = (f"Kite token {now.strftime('%H:%M')} IST: engine OK, retail drop "
            + ("sent" if drop_ok else "FAILED (paste by hand on the retail box)"))
    tg_ok = bool(deps.send_telegram(text, "INFO" if green else "CRITICAL"))                  # 6. telegram
    steps.append(("telegram", "ok" if tg_ok else "fail", ""))
    log("telegram", tg_ok)
    return Result(200 if green else 207, "Kite token refreshed" if green else "Kite token refreshed, retail NOT",
                  steps, go_home=green)


def render(r: Result) -> str:
    mark = {"ok": "✓", "fail": "✗", "skip": "–", "amber": "!"}
    rows = "".join(f"<li>{mark.get(s, '?')} {html.escape(n)}{(': ' + html.escape(note)) if note else ''}</li>"
                   for n, s, note in r.steps)
    btn = (f'<p><a href="{html.escape(r.confirm_url)}">Yes, refresh the token now</a></p>' if r.confirm_url else "")
    # The page moves on when the token is in place on both boxes (engine .env and retail drop). A failed Telegram
    # send does not hold it (operator, 12 Dec 2026): it does not affect the day's start. Anything that does - a
    # failed exchange, profile, .env write or retail drop, the confirm page, the test page - stays on the screen.
    # Leaving also takes the login code out of the address bar.
    move = r.go_home and not r.confirm_url
    refresh = f"<meta http-equiv=refresh content='{HOME_AFTER_S};url={HOME_URL}'>" if move else ""
    note = (f'<p>Opening the Board in {HOME_AFTER_S} seconds. <a href="{HOME_URL}">Open it now</a></p>' if move else "")
    return (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'>{refresh}"
            f"<title>{html.escape(r.title)}</title><h2>{html.escape(r.title)}</h2><ul>{rows}</ul>{btn}{note}")


# ---------------------------------------------------------------------------------------------- live wiring
def live_deps() -> Deps:
    from dotenv import dotenv_values

    def make_kite(api_key):
        from kiteconnect import KiteConnect
        return KiteConnect(api_key=api_key)

    def stamp(now):
        STAMP_PATH.parent.mkdir(parents=True, exist_ok=True)
        STAMP_PATH.write_text(now.isoformat(timespec="seconds") + "\n")

    def send_drop(token, key, user, now):
        import kite_drop
        # dhan_drop._ssh_put reads its three settings with os.getenv. This service has no EnvironmentFile, so they
        # are copied from the engine .env here; without this the drop would depend on another module having loaded
        # the .env first. Paths and a host name only; no secret.
        cfg = dotenv_values(ENV_PATH)
        for k in DROP_SETTINGS:
            if cfg.get(k) and not os.environ.get(k):
                os.environ[k] = str(cfg[k]).strip()
        return kite_drop.send_kite_drop(token, key, user, now)

    def send_telegram(text, level):
        from telegram_utils import send_alert
        return send_alert(text, level=level, script_name="kite_callback")

    from core.trading_calendar_gate import is_trading_day
    return Deps(env=lambda: dict(dotenv_values(ENV_PATH)), make_kite=make_kite,
                write_env=lambda t: write_env_atomic(ENV_PATH, t), stamp=stamp, send_drop=send_drop,
                send_telegram=send_telegram, is_trading_day=is_trading_day)


class Handler(BaseHTTPRequestHandler):
    deps: Deps = None

    def log_message(self, fmt, *args):   # the default would log the full URL, request_token included
        return

    def do_GET(self):
        u = urlparse(self.path)
        if u.path != "/kite/callback":
            self.send_response(404)
            self.end_headers()
            return
        try:
            r = handle(parse_qs(u.query), self.headers.get("X-Auth-Email", ""), self.deps)
        except Exception as e:  # noqa: BLE001
            log("handler", False, type(e).__name__)
            r = Result(500, "Internal error", [("callback", "fail", type(e).__name__)])
        body = render(r).encode()
        self.send_response(r.code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> int:
    Handler.deps = live_deps()
    srv = HTTPServer(BIND, Handler)       # single-threaded: one login at a time
    log("listen", True, f"{BIND[0]}:{BIND[1]}")
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
