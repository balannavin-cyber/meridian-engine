#!/usr/bin/env python3
"""S110 H12 (plan A, B1): put the /kite/callback route into the Board's nginx file. Run as root.

    sudo python3 deploy/nginx/install_kite_callback_location.py /etc/nginx/sites-available/marketview

It inserts deploy/nginx/kite_callback.location.conf directly AFTER the one line that sets $email from the Google
sign-in (server level, inside the 443 server block), so the route is covered by the same auth_request as every other
location. It refuses, changing nothing, when the route is already there or the anchor line is not present exactly
once. It keeps a dated backup beside the file, runs `nginx -t`, and puts the backup back if the test fails. It does
NOT reload nginx: the operator runs `sudo systemctl reload nginx` (never restart). It prints no line of the file.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ANCHOR = "    auth_request_set $email $upstream_http_x_auth_request_email;"
MARK = "location = /kite/callback"
SNIPPET = Path(__file__).resolve().parent / "kite_callback.location.conf"


def insert(text: str, snippet: str) -> tuple[str | None, str]:
    """(new text, 'ok') or (None, reason). Pure: no file, no nginx."""
    if MARK in text:
        return None, "already_installed"
    lines = text.split("\n")
    hits = [i for i, ln in enumerate(lines) if ln.rstrip("\r") == ANCHOR]
    if len(hits) != 1:
        return None, f"anchor_found_{len(hits)}_times"
    if MARK not in snippet or "proxy_pass http://127.0.0.1:8765;" not in snippet:
        return None, "snippet_not_the_callback_route"
    eol = "\r" if lines[hits[0]].endswith("\r") else ""
    block = [ln + eol for ln in snippet.rstrip("\n").split("\n")]
    return "\n".join(lines[:hits[0] + 1] + block + lines[hits[0] + 1:]), "ok"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    new, why = insert(path.read_text(), SNIPPET.read_text())
    if new is None:
        print(f"KITE ROUTE: refused ({why}); nothing changed")
        return 1
    backup = path.with_name(path.name + ".PRE_S110_KITECB_" + datetime.now(timezone.utc).strftime("%Y%m%d_%H%M"))
    shutil.copy2(path, backup)
    tmp = path.with_name("." + path.name + ".kitecb.tmp")
    tmp.write_text(new)
    shutil.copymode(path, tmp)
    tmp.replace(path)
    test = subprocess.run(["nginx", "-t"], capture_output=True, text=True)
    if test.returncode != 0:
        shutil.copy2(backup, path)
        print(f"KITE ROUTE: nginx -t FAILED; the backup was put back ({backup.name}). Nothing is changed.")
        return 1
    print(f"KITE ROUTE: installed; nginx -t ok; backup {backup.name}. Now run: sudo systemctl reload nginx")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
