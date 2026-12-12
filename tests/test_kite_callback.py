#!/usr/bin/env python3
"""S110 H12: services/kite_callback/server.py and kite_drop.py. No network, no Kite, no ssh, temp files only.

What each cell would catch (Rule 0):
  C1 a good login does not end with .env written, a stamp, a drop and a green page
  C2 a Kite exchange error writes anything            C3 a profile() error writes anything
  C4 a different Kite user writes anything            C5 a signed-in non-operator is served
  C6 a missing request_token / status!=success reaches Kite
  C7 market hours without confirm reaches Kite; with confirm=1 it goes through; a holiday needs no confirm
  C8 the token appears in any log line, page or Telegram text
  C9 a failed drop shows green, or stops the engine update
  C10 the .env write changes any other byte, leaves a temp file, or loses mode 600
  C11 status=test touches anything
  D1 the drop sends the API secret, any key beyond the five the retail writer accepts, an empty or malformed token,
     or a wrong expiry
Mutants M1-M6 each undo one guarantee; every mutant must turn a named cell red.
"""
from __future__ import annotations

import contextlib
import io
import os
import stat
import sys
import tempfile
import types
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
SRV_SRC = (REPO / "services" / "kite_callback" / "server.py").read_text(encoding="utf-8")
DROP_SRC = (REPO / "kite_drop.py").read_text(encoding="utf-8")
IST = ZoneInfo("Asia/Kolkata")
TOKEN = "Ab3dE5gH7jK9mN1pQ3sT5vW7yZ9bC1dE"          # 32 alnum, a fixture value
SECRET = "fixtureapisecretvalue0001"
REQ = "ReqTok0123456789abcdef0123456789"


def load(src, name, file):
    mod = types.ModuleType(name)
    mod.__file__ = str(file)
    sys.modules[name] = mod
    exec(compile(src, str(file), "exec"), mod.__dict__)
    return mod


class FakeKite:
    def __init__(self, mode):
        self.mode, self.calls = mode, []

    def generate_session(self, req, api_secret):
        self.calls.append("exchange")
        if self.mode == "exchange_error":
            raise RuntimeError("TokenException")
        return {"access_token": TOKEN}

    def set_access_token(self, t):
        self.calls.append("set")

    def profile(self):
        self.calls.append("profile")
        if self.mode == "profile_error":
            raise RuntimeError("TokenException")
        return {"user_id": "XY9999" if self.mode == "wrong_user" else "AB1234"}


def scenario(srv, mode="ok", query=None, email="op@example.com", now=(2026, 12, 10, 6, 30), trading=True,
             drop_ok=True, tg_ok=True):
    d = tempfile.mkdtemp()
    envp = Path(d) / ".env"
    original = (b"SUPABASE_URL=https://x\nZERODHA_API_KEY=key123\nZERODHA_ACCESS_TOKEN=oldtokenoldtokenoldtokenoldtoken\r\n"
                b"OTHER=1\nKITE_ACCESS_TOKEN=oldtokenoldtokenoldtokenoldtoken\n# comment\n")
    envp.write_bytes(original)
    os.chmod(envp, 0o600)
    env = {"ZERODHA_API_KEY": "key123", "ZERODHA_API_SECRET": SECRET, "KITE_EXPECTED_USER_ID": "AB1234",
           "KITE_CALLBACK_OPERATOR_EMAIL": "op@example.com"}
    kite = FakeKite(mode)
    rec = {"stamp": [], "drop": [], "tg": []}
    deps = srv.Deps(env=lambda: env, make_kite=lambda k: kite, write_env=lambda t: srv.write_env_atomic(envp, t),
                    stamp=lambda n: rec["stamp"].append(n), send_drop=lambda *a: rec["drop"].append(a) or drop_ok,
                    send_telegram=lambda text, lvl: rec["tg"].append((lvl, text)) or tg_ok,
                    is_trading_day=lambda dd: trading, now=lambda: datetime(*now, tzinfo=IST))
    q = query if query is not None else {"status": ["success"], "request_token": [REQ], "action": ["login"]}
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = srv.handle(q, email, deps)
        page = srv.render(r)
    return {"r": r, "page": page, "log": out.getvalue(), "env_after": envp.read_bytes(), "env_before": original,
            "envp": envp, "dir": d, "kite": kite, **rec}


def cells(srv, drop) -> dict:
    c = {}
    s = scenario(srv)
    c["C1"] = (s["r"].code == 200 and f"ZERODHA_ACCESS_TOKEN={TOKEN}\r".encode() in s["env_after"]
               and len(s["stamp"]) == 1 and len(s["drop"]) == 1 and s["tg"][0][0] == "INFO")
    for name, mode in (("C2", "exchange_error"), ("C3", "profile_error"), ("C4", "wrong_user")):
        x = scenario(srv, mode)
        c[name] = x["env_after"] == x["env_before"] and not x["stamp"] and not x["drop"] and x["r"].code >= 400
    x = scenario(srv, email="someone@else.com")
    c["C5"] = x["r"].code == 403 and x["kite"].calls == [] and x["env_after"] == x["env_before"]
    a = scenario(srv, query={"status": ["success"]})
    b = scenario(srv, query={"status": ["cancelled"], "request_token": [REQ]})
    c["C6"] = a["kite"].calls == [] and b["kite"].calls == [] and a["r"].code == 400 and b["r"].code == 400
    g1 = scenario(srv, now=(2026, 12, 10, 10, 0))
    g2 = scenario(srv, now=(2026, 12, 10, 10, 0),
                  query={"status": ["success"], "request_token": [REQ], "confirm": ["1"]})
    g3 = scenario(srv, now=(2026, 12, 12, 10, 0), trading=False)
    g4 = scenario(srv, now=(2026, 12, 10, 15, 50))     # the recorder's last minutes (it runs to 15:55)
    g5 = scenario(srv, now=(2026, 12, 10, 16, 0))      # after the guard: no confirm page
    c["C7"] = (g1["kite"].calls == [] and g1["r"].confirm_url and "confirm=1" in g1["r"].confirm_url
               and g2["r"].code == 200 and g3["r"].code == 200
               and g4["kite"].calls == [] and bool(g4["r"].confirm_url) and g5["r"].code == 200)
    leak = False
    for sc in (s, scenario(srv, drop_ok=False), scenario(srv, "profile_error")):
        blob = sc["log"] + sc["page"] + "".join(t for _, t in sc["tg"])
        leak |= TOKEN in blob or SECRET in blob
    c["C8"] = not leak
    f = scenario(srv, drop_ok=False)
    c["C9"] = (f["r"].code == 207 and f"ZERODHA_ACCESS_TOKEN={TOKEN}".encode() in f["env_after"]
               and f["tg"][0][0] == "CRITICAL" and "by hand" in f["page"])
    before_lines, after_lines = s["env_before"].split(b"\n"), s["env_after"].split(b"\n")
    others_same = all(a == b for a, b in zip(before_lines, after_lines)
                      if not a.startswith((b"ZERODHA_ACCESS_TOKEN=", b"KITE_ACCESS_TOKEN=")))
    # file modes are a POSIX property; on Windows (Local) os.stat reports 0o666-style bits whatever was asked
    mode600 = stat.S_IMODE(os.stat(s["envp"]).st_mode) == 0o600 if os.name == "posix" else True
    no_tmp = [p.name for p in Path(s["dir"]).iterdir()] == [".env"]
    # C10 also fails if the write translates line endings (Windows text mode): the fixture mixes \r\n and \n
    c["C10"] = s["env_after"].count(b"\r\n") == s["env_before"].count(b"\r\n") and others_same and len(before_lines) == len(after_lines) and mode600 and no_tmp \
        and f"KITE_ACCESS_TOKEN={TOKEN}".encode() in s["env_after"]
    t = scenario(srv, query={"status": ["test"]})
    c["C11"] = t["r"].code == 200 and t["kite"].calls == [] and t["env_after"] == t["env_before"] and not t["drop"]
    minted = datetime(2026, 12, 10, 6, 30, tzinfo=IST)
    content, reason = drop.build_kite_drop(TOKEN, "key123", "AB1234", minted)
    late = drop.build_kite_drop(TOKEN, "key123", "AB1234", datetime(2026, 12, 10, 5, 50, tzinfo=IST))[0]
    keys = [ln.split("=", 1)[0] for ln in (content or "").splitlines()]
    c["D1"] = (reason == "ok" and keys == ["broker", "api_key", "access_token", "user_id", "expires"]
               and SECRET not in content and "secret" not in content.lower()
               and "expires=2026-12-11T06:00:00+05:30" in content and "expires=2026-12-10T06:00:00+05:30" in late
               and drop.build_kite_drop("", "key123", "AB1234", minted)[0] is None
               and drop.build_kite_drop(TOKEN[:-1], "key123", "AB1234", minted)[0] is None
               and drop.build_kite_drop(TOKEN + "\nx=1", "key123", "AB1234", minted)[0] is None)
    # C12: the live drop sender copies the three channel settings from the engine .env into the process
    # environment (the service has no EnvironmentFile; dhan_drop reads them with os.getenv)
    import os as _os
    import tempfile as _tf
    import types as _ty
    with _tf.TemporaryDirectory() as td:
        envp = Path(td) / ".env"
        envp.write_text("MERIDIAN_RETAIL_DROP_KEY=/k\nMERIDIAN_RETAIL_DROP_KNOWN_HOSTS=/h\n"
                        "MERIDIAN_RETAIL_DROP_HOST=10.0.0.9\nOTHER=1\n")
        saved = {k: _os.environ.pop(k, None) for k in srv.DROP_SETTINGS}
        old_path, old_mod, seen = srv.ENV_PATH, sys.modules.get("kite_drop"), {}
        fake = _ty.ModuleType("kite_drop")
        fake.send_kite_drop = lambda *a: seen.update({k: _os.environ.get(k) for k in srv.DROP_SETTINGS}) or True
        srv.ENV_PATH, sys.modules["kite_drop"] = envp, fake
        try:
            ok11 = srv.live_deps().send_drop("t", "k", "u", None)
        finally:
            srv.ENV_PATH = old_path
            if old_mod is None:
                sys.modules.pop("kite_drop", None)
            else:
                sys.modules["kite_drop"] = old_mod
            for k, v in saved.items():
                _os.environ.pop(k, None)
                if v is not None:
                    _os.environ[k] = v
    c["C12"] = ok11 is True and seen == {"MERIDIAN_RETAIL_DROP_KEY": "/k", "MERIDIAN_RETAIL_DROP_KNOWN_HOSTS": "/h",
                                         "MERIDIAN_RETAIL_DROP_HOST": "10.0.0.9"}
    # C13: the page moves on to the Board after 3 seconds when the token is in place on both boxes, Telegram sent
    # or not; a failed exchange, profile or retail drop, the confirm page and the test page stay on the screen.
    REF = "<meta http-equiv=refresh content='3;url=/home'>"
    ok_page = scenario(srv)["page"]
    tg_page = scenario(srv, tg_ok=False)["page"]
    stay = [scenario(srv, drop_ok=False)["page"], scenario(srv, "exchange_error")["page"],
            scenario(srv, "wrong_user")["page"], scenario(srv, email="someone@else.com")["page"],
            scenario(srv, now=(2026, 12, 10, 10, 0))["page"], scenario(srv, query={"test": ["1"]})["page"]]
    c["C13"] = (REF in tg_page and "\u2717 telegram" in tg_page and REF in ok_page and 'href="/home"' in ok_page and TOKEN not in ok_page and REQ not in ok_page
                and all("http-equiv" not in p for p in stay))
    return c


SRV_MUTANTS = {
    "M10 every page moves on, failures too": (("    move = r.go_home and not r.confirm_url\n", "    move = True\n"), ["C13"]),
    "M12 a failed retail drop moves on": (("steps, go_home=green)", "steps, go_home=True)"), ["C13"]),
    "M13 a failed Telegram send holds the page": (("steps, go_home=green)", "steps, go_home=green and tg_ok)"), ["C13"]),
    "M11 no move to the Board": (("steps, go_home=green)", "steps)"), ["C13"]),
    "M1 write before profile": (("    steps.append((\"exchange\", \"ok\", \"\"))\n",
                                 "    steps.append((\"exchange\", \"ok\", \"\"))\n    deps.write_env(token)\n"), ["C3"]),
    "M2 no user check": (("    if user != want:", "    if False:"), ["C4"]),
    "M3 no email check": (("if not allowed or (email or \"\").strip().lower() != allowed:", "if False:"), ["C5"]),
    "M4 no market-hours guard": (("            and q.get(\"confirm\") != \"1\"):", "            and False):"), ["C7"]),
    "M8 guard ends 15:45 (recorder still running)": (("GUARD_FROM, GUARD_TO = time(8, 45), time(16, 0)",
                                                      "GUARD_FROM, GUARD_TO = time(8, 45), time(15, 45)"), ["C7"]),
    "M9 drop settings not passed to the sender": (("            if cfg.get(k) and not os.environ.get(k):",
                                                   "            if False:"), ["C12"]),
    "M5 token in the log": (("    log(\"write_env\", True, f\"lines={hits}\")",
                             "    log(\"write_env\", True, f\"lines={hits} t={token}\")"), ["C8"]),
    "M6 failed drop shown green": (("    green = drop_ok", "    green = True"), ["C9"]),
    "M7 line endings translated (Windows text mode)": (("        os.write(fd, new)\n",
                                                        "        os.write(fd, new.replace(b'\\n', b'\\r\\n'))\n"), ["C10"]),
}
DROP_MUTANTS = {
    "D-M1 secret sent": (('        "expires": next_expiry_ist(minted).isoformat(timespec="seconds"),\n',
                          '        "expires": next_expiry_ist(minted).isoformat(timespec="seconds"),\n'
                          '        "api_secret": "x",\n'), ["D1"]),
    "D-M3 extra key (minted_at) sent": (('        "expires": next_expiry_ist(minted).isoformat(timespec="seconds"),\n',
                                         '        "expires": next_expiry_ist(minted).isoformat(timespec="seconds"),\n'
                                         '        "minted_at": "x",\n'), ["D1"]),
    "D-M2 token not checked": (('    if not _TOKEN_RE.match(token):', '    if False:'), ["D1"]),
}


def main() -> int:
    srv0 = load(SRV_SRC, "kcb", REPO / "services" / "kite_callback" / "server.py")
    drop0 = load(DROP_SRC, "kdrop", REPO / "kite_drop.py")
    res = cells(srv0, drop0)
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught = 0
    allm = {**{k: ("srv", v) for k, v in SRV_MUTANTS.items()}, **{k: ("drop", v) for k, v in DROP_MUTANTS.items()}}
    for name, (which, ((old, new), named)) in allm.items():
        src = SRV_SRC if which == "srv" else DROP_SRC
        assert src.count(old) == 1, f"{name}: anchor count {src.count(old)}"
        s_mod = load(src.replace(old, new), "kcb_m", REPO / "services" / "kite_callback" / "server.py") \
            if which == "srv" else srv0
        d_mod = load(src.replace(old, new), "kdrop_m", REPO / "kite_drop.py") if which == "drop" else drop0
        r = cells(s_mod, d_mod)
        hit = [c for c in named if not r[c]]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != len(allm):
        print(f"KITE CALLBACK FAIL (cells failing {bad}; mutants caught {caught}/{len(allm)})")
        return 1
    print(f"KITE CALLBACK PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(allm)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
