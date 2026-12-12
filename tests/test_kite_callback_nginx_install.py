#!/usr/bin/env python3
"""S110 H12: the nginx route installer's insert() (pure). What each cell would catch:
  N1 the route is not placed directly after the $email line, inside the 443 block
  N2 a second run inserts it twice            N3 a file with no anchor, or two, is changed
  N4 a snippet that is not the callback route is inserted   N5 any other line of the file changes
Mutants each undo one refusal; every mutant must turn a named cell red."""
from __future__ import annotations

import sys
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = (REPO / "deploy" / "nginx" / "install_kite_callback_location.py").read_text(encoding="utf-8")
SNIP = (REPO / "deploy" / "nginx" / "kite_callback.location.conf").read_text(encoding="utf-8")
A = "    auth_request_set $email $upstream_http_x_auth_request_email;"
CONF = ("server {\n    listen 80 default_server;\n    location / { return 301 https://$host$request_uri; }\n}\n"
        "server {\n    server_name marketview.example;\n    location / {\n        try_files $uri /index.html;\n    }\n"
        "    auth_request /oauth2/auth;\n    error_page 401 = /oauth2/sign_in;\n" + A + "\n"
        "    location = /oauth2/auth {\n        auth_request off; internal;\n    }\n    listen 443 ssl;\n}\n")


def load(src):
    m = types.ModuleType("inst")
    m.__file__ = str(REPO / "deploy" / "nginx" / "install_kite_callback_location.py")
    exec(compile(src, "inst", "exec"), m.__dict__)
    return m


def cells(m):
    c = {}
    new, why = m.insert(CONF, SNIP)
    lines = (new or "").split("\n")
    i = lines.index(A) if new and A in lines else -1
    c["N1"] = why == "ok" and i > 0 and lines[i + 1:i + 1 + len(SNIP.rstrip("\n").split("\n"))] == SNIP.rstrip("\n").split("\n") \
        and "location = /oauth2/auth {" in lines[i + 1 + len(SNIP.rstrip("\n").split("\n"))]
    again, why2 = m.insert(new or CONF, SNIP)
    c["N2"] = again is None and why2 == "already_installed"
    none, w0 = m.insert(CONF.replace(A, "    # gone"), SNIP)
    two, w2 = m.insert(CONF + A + "\n", SNIP)
    c["N3"] = none is None and two is None and "0" in w0 and "2" in w2
    bad, wb = m.insert(CONF, "location = /kite/callback { return 200; }\n")
    c["N4"] = bad is None
    n = len(SNIP.rstrip("\n").split("\n"))
    c["N5"] = new is not None and lines[:i + 1] + lines[i + 1 + n:] == CONF.split("\n")
    return c


MUTANTS = {
    "N-M1 installs twice": (("    if MARK in text:\n        return None, \"already_installed\"\n", ""), ["N2"]),
    "N-M2 any anchor count": (("    if len(hits) != 1:", "    if len(hits) < 1:"), ["N3"]),
    "N-M3 inserted before the anchor": (("lines[:hits[0] + 1] + block + lines[hits[0] + 1:]",
                                         "lines[:hits[0]] + block + lines[hits[0]:]"), ["N1"]),
    "N-M4 any snippet accepted": (("    if MARK not in snippet or \"proxy_pass http://127.0.0.1:8765;\" not in snippet:",
                                   "    if False:"), ["N4"]),
}


def main() -> int:
    res = cells(load(SRC))
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC.count(old) == 1, f"{name}: anchor count {SRC.count(old)}"
        try:
            r = cells(load(SRC.replace(old, new)))
        except Exception:  # noqa: BLE001 -- a mutant that crashes a cell is caught
            r = {k: False for k in res}
        hit = [c for c in named if not r[c]]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != len(MUTANTS):
        print(f"KITE ROUTE INSTALL FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"KITE ROUTE INSTALL PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
