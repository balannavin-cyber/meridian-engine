"""Credential readers (plan sections 6.5, 6.6). The ONLY module that opens a credential file.
Never prints, never logs, never caches -- every read is fresh from disk (rule 19)."""
from __future__ import annotations

DEFAULT_ENGINE_ENV_PATH = "/home/ssm-user/meridian-engine/.env"


class CredentialMissing(Exception):
    """Raised by read_dhan_credential when DHAN_API_TOKEN is absent or present only as a
    commented-out line. DHAN_CLIENT_ID's absence does not raise -- callers that need it check the
    returned value themselves; only the token is load-bearing for the refusal (plan section 6.5)."""


def _parse_env_file(path):
    """KEY=VALUE pairs, LAST assignment wins, '#'-comments and blank lines ignored, one surrounding
    quote pair stripped. Opens `path` exactly once per invocation -- no cache, no re-use across
    invocations."""
    out = {}
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            out[key] = value
    return out


def read_dhan_credential(path):
    """(client_id, token). Raises CredentialMissing if DHAN_API_TOKEN is absent."""
    parsed = _parse_env_file(path)
    token = parsed.get("DHAN_API_TOKEN")
    if token is None:
        raise CredentialMissing("DHAN_API_TOKEN missing from %s" % path)
    return parsed.get("DHAN_CLIENT_ID"), token


def resolve_engine_env_path(env):
    return (env or {}).get("MERDIAN_FUTOI_ENGINE_ENV", DEFAULT_ENGINE_ENV_PATH)
