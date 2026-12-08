"""The ONLY module containing write SQL (plan section 8.1). No subprocess import here -- the real
psql sink lives outside this module (the fake sink in tests plays that role); this module only
builds text and classifies outcomes. No network module import either."""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone

from services.futoi import ddl

LATCH_NAME = "FUTOI_WRITE_LATCH.json"

SKIP_TIER = {"57014": "statement_timeout", "55P03": "lock", "40P01": "lock"}
# "connect" (no SQLSTATE at all -- classify_sqlstate's own text-based fallback) is skip-tier too,
# per plan section 9.2 ("57014 statement_timeout, 55P03/40P01 lock, connect"), but it is not a
# SQLSTATE code and so cannot live in SKIP_TIER (keyed by SQLSTATE); runner.py's own membership
# test needs the full set of skip-tier CATEGORY NAMES, not just the SQLSTATE-keyed subset.
SKIP_CATEGORIES = frozenset(SKIP_TIER.values()) | {"connect"}
STOP_TIER = {"42501": "rls_refused", "53300": "connection_limit", "25P03": "idle_tx_timeout",
             "23505": "unique"}

PRIV_PROBE = ("DELETE", "TRUNCATE", "INSERT", "UPDATE", "SELECT")

# E4's futures_oi_eod privilege check (public.futures_oi_eod, role futoi_eod_w). Lives here, next
# to CHECK_SQL, because the privilege-name literals it carries would otherwise be the ONLY thing
# in services/futoi/eod.py or cli.py that the futoi-confined write-verb scan has ever flagged --
# that scan has no way to tell "a quoted privilege name passed to has_table_privilege" from an
# executable write verb, so the literal belongs inside the one module the scan already excludes.
EOD_CHECK_SQL = (
    "SELECT 'role', current_user, NULL, NULL\n"
    "UNION ALL SELECT 'bypassrls', CASE WHEN rolbypassrls THEN 't' ELSE 'f' END, NULL, NULL FROM pg_roles WHERE rolname = current_user\n"
    "UNION ALL SELECT 'priv', 'futures_oi_eod', 'INSERT', CASE WHEN has_table_privilege(current_user,'public.futures_oi_eod','INSERT') THEN 't' ELSE 'f' END\n"
    "UNION ALL SELECT 'priv', 'futures_oi_eod', 'DELETE', CASE WHEN has_table_privilege(current_user,'public.futures_oi_eod','DELETE') THEN 't' ELSE 'f' END;\n"
)


def eod_check_verdict(parsed, role="futoi_eod_w"):
    """(passed: bool, {"insert_ok": bool, "delete_ok": bool}) from parse_check's own shape, run
    against EOD_CHECK_SQL's output. The two privilege-name lookups stay in this one call, inside
    this module, so no caller outside dbwrite.py/ddl.py ever needs the literal "DELETE"/"INSERT"
    keys itself (same reasoning as EOD_CHECK_SQL's placement above)."""
    priv = parsed.get("priv") or {}
    summary = {"insert_ok": priv.get("INSERT") == "t", "delete_ok": priv.get("DELETE") == "f"}
    passed = (parsed.get("role") == role and parsed.get("bypassrls") == "f" and
              summary["insert_ok"] and summary["delete_ok"])
    return passed, summary

CHECK_SQL = (
    "SELECT 'role', current_user, NULL, NULL\n"
    "UNION ALL SELECT 'super', CASE WHEN rolsuper THEN 't' ELSE 'f' END, NULL, NULL FROM pg_roles WHERE rolname = current_user\n"
    "UNION ALL SELECT 'bypassrls', CASE WHEN rolbypassrls THEN 't' ELSE 'f' END, NULL, NULL FROM pg_roles WHERE rolname = current_user\n"
    "UNION ALL SELECT 'scs', current_setting('standard_conforming_strings'), NULL, NULL\n"
    "UNION ALL SELECT 'ist_date', ((now() AT TIME ZONE 'Asia/Kolkata')::date)::text, NULL, NULL\n"
    "UNION ALL SELECT 'priv', 'futures_oi_1m', 'DELETE',   CASE WHEN has_table_privilege(current_user,'public.futures_oi_1m','DELETE')   THEN 't' ELSE 'f' END\n"
    "UNION ALL SELECT 'priv', 'futures_oi_1m', 'TRUNCATE', CASE WHEN has_table_privilege(current_user,'public.futures_oi_1m','TRUNCATE') THEN 't' ELSE 'f' END\n"
    "UNION ALL SELECT 'priv', 'futures_oi_1m', 'INSERT',   CASE WHEN has_table_privilege(current_user,'public.futures_oi_1m','INSERT')   THEN 't' ELSE 'f' END\n"
    "UNION ALL SELECT 'priv', 'futures_oi_1m', 'UPDATE',   CASE WHEN has_table_privilege(current_user,'public.futures_oi_1m','UPDATE')   THEN 't' ELSE 'f' END\n"
    "UNION ALL SELECT 'priv', 'futures_oi_1m', 'SELECT',   CASE WHEN has_table_privilege(current_user,'public.futures_oi_1m','SELECT')   THEN 't' ELSE 'f' END;\n"
)

_SQLSTATE_RE = re.compile(rb"ERROR:\s+([0-9A-Z]{5})\b")
_CONN_LIMIT_TEXT = b'too many connections for role "futoi_w"'


class LiteralRefused(Exception):
    """Raised by lit() when `value` contains a NUL byte."""


# ------------------------------------------------------------------------------------------- literals

def lit(value, ty, notnull=False):
    if value is None or value == "":
        return "''::%s" % ty if notnull else "NULL"
    text = str(value)
    if "\x00" in text:
        raise LiteralRefused("NUL byte in literal for type %s" % ty)
    escaped = text.replace("'", "''")
    return "'%s'::%s" % (escaped, ty)


def render_upsert(rows, batch_size=500):
    """One upsert script per batch. ON CONFLICT ON CONSTRAINT (a named constraint, never a column
    list, plan section 8.1)."""
    non_key_cols = [c for c in ddl.COLUMNS if c not in ddl.CONFLICT_KEY_COLUMNS]
    set_clause = ", ".join("%s = EXCLUDED.%s" % (c, c) for c in non_key_cols)
    scripts = []
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        value_rows = []
        for row in batch:
            vals = [lit(row.get(c), ddl.COLUMN_TYPES[c], notnull=c in ddl.NOT_NULL) for c in ddl.COLUMNS]
            value_rows.append("(%s)" % ", ".join(vals))
        script = (
            "\\set ON_ERROR_STOP 1\n"
            "\\set VERBOSITY sqlstate\n"
            "\\timing on\n"
            "BEGIN;\n"
            "SET LOCAL standard_conforming_strings = on;\n"
            "SET LOCAL lock_timeout = '5s';\n"
            "INSERT INTO %s (%s) VALUES %s\n"
            "ON CONFLICT ON CONSTRAINT %s DO UPDATE SET %s;\n"
            "COMMIT;\n"
            % (ddl.TABLE, ", ".join(ddl.COLUMNS), ", ".join(value_rows),
               ddl.CONFLICT_CONSTRAINT, set_clause)
        )
        scripts.append(script)
    return scripts


def plan_write(rows, model):
    """{"to_send": [...], "dup_keys": [...]}. A duplicate conflict key inside ONE write set is
    refused before sending (plan section 8.1, DUP-KEY-SENT) -- the first occurrence of a key is
    kept, later occurrences are reported as dup_keys and dropped."""
    seen = set()
    to_send, dup_keys = [], []
    for row in rows:
        key = tuple(row.get(c) for c in ddl.CONFLICT_KEY_COLUMNS)
        if key in seen:
            dup_keys.append(key)
            continue
        seen.add(key)
        to_send.append(row)
    return {"to_send": to_send, "dup_keys": dup_keys}


# ------------------------------------------------------------------------------------------- startup check

def parse_check(csv_text):
    role = super_ = bypassrls = scs = ist_date = None
    priv = {}
    for line in csv_text.splitlines():
        if not line.strip():
            continue
        parts = line.split(",")
        key = parts[0]
        if key == "role":
            role = parts[1]
        elif key == "super":
            super_ = parts[1]
        elif key == "bypassrls":
            bypassrls = parts[1]
        elif key == "scs":
            scs = parts[1]
        elif key == "ist_date":
            ist_date = parts[1]
        elif key == "priv":
            priv[parts[2]] = parts[3]
    return {"role": role, "super": super_, "bypassrls": bypassrls, "scs": scs,
            "ist_date": ist_date, "priv": priv}


def startup_verdict(parsed, ro_user, run_day, local_today, redate):
    """None = clean (no refusal). Otherwise the first failing clause's reason, R1..R10 (plan 8.2)."""
    target = local_today if redate else run_day
    role = parsed.get("role")
    if role != "futoi_w":
        return "wrong_role"                                   # R1
    if role == ro_user:
        return "write_role_equals_read_role"                  # R2
    if parsed.get("super") != "f":
        return "is_superuser"                                 # R3a
    if parsed.get("bypassrls") != "f":
        return "bypasses_rls"                                 # R3b
    priv = parsed.get("priv") or {}
    if priv.get("DELETE") != "f":
        return "has_delete"                                   # R4a
    if priv.get("TRUNCATE") != "f":
        return "has_truncate"                                 # R4b
    if priv.get("INSERT") != "t":
        return "lacks_insert"                                 # R5
    if priv.get("UPDATE") != "t":
        return "lacks_update"                                 # R6
    if priv.get("SELECT") != "t":
        return "lacks_select"                                 # R7
    if parsed.get("scs") != "on":
        return "scs_not_on"                                   # R8
    if parsed.get("ist_date") != target:
        return "server_date_mismatch"                         # R9
    if local_today != target:
        return "local_date_mismatch"                          # R10
    return None


# ------------------------------------------------------------------------------------------- classification

def classify_sqlstate(rc, stderr):
    if rc == 124:
        return "statement_timeout"
    stderr = stderr or b""
    m = _SQLSTATE_RE.search(stderr)
    if m:
        code = m.group(1).decode("ascii")
        return classify_sqlstate_code(code)
    if _CONN_LIMIT_TEXT in stderr:
        return "connection_limit"
    return "connect"


def extract_sqlstate(stderr):
    """The raw 5-char SQLSTATE code from psql stderr, or None (the "connect"/"connection_limit"
    cases, which have no SQLSTATE at all -- e.g. rc==124, a DNS/refused-connection failure, or the
    text-matched connection-limit message)."""
    stderr = stderr or b""
    m = _SQLSTATE_RE.search(stderr)
    return m.group(1).decode("ascii") if m else None


def classify_write_failure(rc, stderr):
    """(category, reason) for a failed write -- reason is "category:SQLSTATE" when stderr carried
    one (e.g. "other:42804"), else the bare category (e.g. "connect", "statement_timeout", which
    never have a SQLSTATE to append). The reason a caller records is ALWAYS this, never psql's own
    stderr text (E4 hotfix: a write failure's message text must never reach a ledger row or a
    print line, only its classified category/code)."""
    category = classify_sqlstate(rc, stderr)
    code = extract_sqlstate(stderr)
    return category, ("%s:%s" % (category, code) if code else category)


def classify_sqlstate_code(code):
    """Map a bare 5-char SQLSTATE to its category -- the in-process counterpart of
    classify_sqlstate(rc, stderr) for callers (runner.py) that already hold a parsed code rather
    than raw psql stderr bytes."""
    if code in SKIP_TIER:
        return SKIP_TIER[code]
    if code in STOP_TIER:
        return STOP_TIER[code]
    return "other"


# ------------------------------------------------------------------------------------------- cross-day latch

def latch_path(out_root, redate=False):
    return os.path.join(out_root, LATCH_NAME)


def _atomic_write_json(path, data):
    tmp = os.path.join(os.path.dirname(path), ".%s.tmp" % uuid.uuid4().hex)
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def write_latch(out_root, reason, category, at, day):
    path = latch_path(out_root)
    payload = {"reason": reason, "category": category, "at": at, "day": day}
    _atomic_write_json(path, payload)


def read_latch(out_root, redate=False):
    path = latch_path(out_root, redate=redate)
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (ValueError, OSError):
        return {"reason": "latch_unreadable"}


# ------------------------------------------------------------------------------------------- confined write path

_ALLOWED_ENV_KEYS = {"PATH", "LANG", "SystemRoot"}
_PG_KEYS = ("PGHOST", "PGPORT", "PGUSER", "PGPASSWORD", "PGDATABASE")


def w_env(base, parts):
    env = {k: v for k, v in (base or {}).items() if k in _ALLOWED_ENV_KEYS}
    for k in _PG_KEYS:
        if k in parts:
            env[k] = parts[k]
    env["PGSSLMODE"] = parts.get("PGSSLMODE", "require")
    env["PGCONNECT_TIMEOUT"] = "5"
    env["PGAPPNAME"] = "futoi-1m-writer"
    return env


def write_argv(parts, mode="run"):
    """No value from `parts` ever appears in argv -- the DSN is decomposed into libpq PG* env vars
    by w_env() instead (plan section 8.1, PW-IN-ARGV). Two shapes (plan section 8.1): `mode="run"`
    (the default, a plain script run) and `mode="check"` (quiet, tuples-only, CSV -- for a query
    whose output must be parsed back, e.g. the startup check or a scalar read like
    PsqlSink.count_today())."""
    if mode == "check":
        return ["psql", "-X", "-q", "-t", "--csv", "-f", "-"]
    return ["psql", "-X", "-f", "-"]
