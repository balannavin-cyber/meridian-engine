"""S110 H12 (plan A, part B2): push the freshly minted Kite token to the retail box as a `kite` drop.

Same channel, same account and the same safety rules as the Dhan drop: it reuses `dhan_drop._ssh_put` and
`dhan_drop._unsafe_reason` unchanged, so the Dhan path is untouched (its log prefix "DHAN DROP name=kite" is the
shared sender's, not a Dhan send). Standard library only. Never raises; never sends an empty or malformed token;
refuses any key containing "secret"; logs a name, a byte count and a reason code only, never a value.

Content, one key=value per line, exactly the five keys the retail drop writer accepts for `kite`
(kite_release_checklist_2026-11-21.md): broker=kite, api_key, access_token, user_id, expires (next 06:00 IST, when Kite
expires the session). The writer refuses the whole drop on any other key, so minted_at is NOT sent (the retail lane,
2026-12-09 10:32 IST). The API secret is never sent.
"""
from __future__ import annotations

import re
from datetime import datetime, time, timedelta

import dhan_drop

_TOKEN_RE = re.compile(r"^[A-Za-z0-9]{32}$")
_FIELD_RE = re.compile(r"^[A-Za-z0-9]{1,64}$")


def _log(content: bytes, ok: bool, reason: str) -> None:
    print(f"KITE DROP name=kite bytes={len(content)} {'ok' if ok else 'refused'} reason={reason}")


def next_expiry_ist(minted: datetime) -> datetime:
    """Kite sessions end at 06:00 IST: the next 06:00 strictly after the mint."""
    six = datetime.combine(minted.date(), time(6, 0), minted.tzinfo)
    return six if minted < six else six + timedelta(days=1)


def build_kite_drop(access_token: str, api_key: str, user_id: str, minted: datetime) -> tuple[str | None, str]:
    """(content, "ok") or (None, reason). Pure: no I/O."""
    token = (access_token or "").strip()
    if not _TOKEN_RE.match(token):
        return None, "bad_token"
    if not _FIELD_RE.match((api_key or "").strip()):
        return None, "bad_api_key"
    if not _FIELD_RE.match((user_id or "").strip()):
        return None, "bad_user_id"
    if not minted.isoformat(timespec="seconds").endswith("+05:30"):
        return None, "bad_minted_at"
    values = {
        "broker": "kite",
        "api_key": api_key.strip(),
        "access_token": token,
        "user_id": user_id.strip(),
        "expires": next_expiry_ist(minted).isoformat(timespec="seconds"),
    }
    if any("secret" in k.lower() for k in values):
        return None, "secret_key"
    content = "\n".join(f"{k}={v}" for k, v in values.items()) + "\n"
    reason = dhan_drop._unsafe_reason(content)
    if reason is not None:
        return None, reason
    return content, "ok"


def send_kite_drop(access_token: str, api_key: str, user_id: str, minted: datetime | None = None) -> bool:
    try:
        content, reason = build_kite_drop(access_token, api_key, user_id, minted or dhan_drop._now_ist())
        if content is None:
            _log(b"", False, reason)
            return False
        return bool(dhan_drop._ssh_put("kite", content))
    except Exception:  # noqa: BLE001 -- never raises into the caller
        try:
            _log(b"", False, "exception")
        except Exception:  # noqa: BLE001
            pass
        return False
