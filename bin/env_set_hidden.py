#!/usr/bin/env python3
"""S110 H12: set ONE key in the engine .env from a hidden prompt. Prints only the key name and a length.

    python3 bin/env_set_hidden.py ZERODHA_API_SECRET

The value is typed at a hidden prompt (getpass), never echoed, never logged. The .env is rewritten atomically (temp
file in the same folder, mode 600, rename); every other line is byte-identical. Refuses an empty value, a value with a
newline or a space, and a key outside the allow-list below.
"""
from __future__ import annotations

import getpass
import os
import sys
from pathlib import Path

ENV = Path(__file__).resolve().parents[1] / ".env"
ALLOWED = {"ZERODHA_API_SECRET", "KITE_EXPECTED_USER_ID", "KITE_CALLBACK_OPERATOR_EMAIL"}


def upsert(raw: bytes, key: str, value: str) -> bytes:
    lines = raw.split(b"\n")
    prefix = key.encode() + b"="
    done = False
    for i, ln in enumerate(lines):
        if ln.startswith(prefix):
            lines[i] = prefix + value.encode() + (b"\r" if ln.endswith(b"\r") else b"")
            done = True
    out = b"\n".join(lines)
    if not done:
        out += (b"" if out.endswith(b"\n") or not out else b"\n") + prefix + value.encode() + b"\n"
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[1] not in ALLOWED:
        print(f"usage: env_set_hidden.py one of {sorted(ALLOWED)}")
        return 2
    key = argv[1]
    value = getpass.getpass(f"{key} (hidden): ").strip()
    if not value or any(c in value for c in "\r\n \t"):
        print(f"{key}: refused (empty or contains whitespace); nothing written")
        return 1
    new = upsert(ENV.read_bytes(), key, value)
    tmp = ENV.with_name(".env.sethidden.tmp")
    if tmp.exists():
        tmp.unlink()
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600)  # no newline translation on Windows
    try:
        os.write(fd, new)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(str(tmp), str(ENV))
    print(f"{key}: written ({len(value)} characters)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
