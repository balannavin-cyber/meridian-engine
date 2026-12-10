"""End-of-day OI loader: NSE/BSE UDiFF bhavcopy -> public.futures_oi_eod (E4). Every write SQL
text lives here (not dbwrite.py -- that module's docstring and ddl.py coupling are scoped to
futures_oi_1m only); this module reuses dbwrite.lit/classify_sqlstate and
services.futoi.live._parse_dsn/_run_psql for the DSN/subprocess plumbing rather than duplicating
it. Fetch is injected (`fetch_fn`) so no test here ever makes a real network request; the psql
seam is the same services.futoi.live._run_psql tests/test_futoi_1m_live.py already patches.

A response that is not a zip (NSE) or does not look like the CSV header (BSE) -- including an
HTTP 404 or an HTML error body -- is NOT a refusal: it is "not_published" (the file simply is not
up yet). A response that DOES look like a real bhavcopy but whose header, date, row count or
numbers are wrong IS a refusal: that means the vendor's file disagrees with what this loader
expects, which needs a human, not a retry five minutes later."""
from __future__ import annotations

import csv
import hashlib
import io
import os
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timedelta

from services.futoi import contracts, dbwrite, eod_ddl

USER_AGENT = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/120 Safari/537.36")
NSE_URL_TMPL = "https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{date}_F_0000.csv.zip"
BSE_URL_TMPL = "https://www.bseindia.com/download/BhavCopy/Derivative/BhavCopy_BSE_FO_0_0_0_{date}_F_0000.CSV"
FETCH_TIMEOUT_S = 30

DEFAULT_EOD_W_ENV_FILE = os.path.expanduser("~/.futoi_eod_w_env")
DEFAULT_OUT_ROOT = "/home/ssm-user/futoi-eod"

EXPECTED_HEADER = (
    "TradDt", "BizDt", "Sgmt", "Src", "FinInstrmTp", "FinInstrmId", "ISIN", "TckrSymb", "SctySrs",
    "XpryDt", "FininstrmActlXpryDt", "StrkPric", "OptnTp", "FinInstrmNm", "OpnPric", "HghPric",
    "LwPric", "ClsPric", "LastPric", "PrvsClsgPric", "UndrlygPric", "SttlmPric", "OpnIntrst",
    "ChngInOpnIntrst", "TtlTradgVol", "TtlTrfVal", "TtlNbOfTxsExctd", "SsnId", "NewBrdLotQty",
    "Rmks", "Rsvd1", "Rsvd2", "Rsvd3", "Rsvd4",
)

# (symbol, exchange) pairs this loader covers -- NIFTY/NSE and SENSEX/BSE only (E4 item 1: BSE's
# file also carries SENSEX50/BANKEX/FOCIT index futures, excluded by the TckrSymb == symbol filter).
SYMBOL_EXCHANGES = (("NIFTY", "NSE"), ("SENSEX", "BSE"))

_INT_COLUMNS = {"instrument_id": "FinInstrmId", "lot_size": "NewBrdLotQty", "oi_units": "OpnIntrst",
                "oi_change_units": "ChngInOpnIntrst"}
_NUMERIC_COLUMNS = {"close_price": "ClsPric", "last_price": "LastPric", "settle_price": "SttlmPric",
                    "underlying_price": "UndrlygPric"}

class BadNumber(Exception):
    """Raised internally while mapping a kept row's numeric fields; caught by parse_bhavcopy and
    turned into the named refusal reason "bad_number"."""


class EodWriteFailed(Exception):
    """Raised by send_upsert on a non-zero psql return code. .category is a
    dbwrite.classify_sqlstate() category (the write path is classified exactly like the live
    writer's); .reason is dbwrite.classify_write_failure's "category:SQLSTATE" string (e.g.
    "other:42804") -- the ONE thing a caller ever records (ledger, print line), never psql's own
    stderr text (E4 hotfix)."""

    def __init__(self, category, reason):
        super().__init__(reason)
        self.category = category
        self.reason = reason


# ------------------------------------------------------------------------------------------- fetch

def _default_fetch(url, headers, timeout):
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read()
        except Exception:  # noqa: BLE001 -- best-effort body read only
            body = b""
        return exc.code, body


def fetch_nse(date_iso, fetch_fn=None):
    """{"status": "fetched", "raw": <zip bytes>, "csv_bytes": ..., "source_file": <member name>}
    or {"status": "not_published"} -- a non-200, or a 200 body that is not a valid zip with one
    CSV member, is not_published, never a refusal (E4 item 1)."""
    fetch_fn = fetch_fn or _default_fetch
    url = NSE_URL_TMPL.format(date=date_iso.replace("-", ""))
    status, raw = fetch_fn(url, {"User-Agent": USER_AGENT}, FETCH_TIMEOUT_S)
    if status != 200:
        return {"status": "not_published"}
    try:
        zf = zipfile.ZipFile(io.BytesIO(raw))
        names = zf.namelist()
        if len(names) != 1:
            return {"status": "not_published"}
        csv_bytes = zf.read(names[0])
    except zipfile.BadZipFile:
        return {"status": "not_published"}
    return {"status": "fetched", "raw": raw, "csv_bytes": csv_bytes, "source_file": names[0]}


def fetch_bse(date_iso, fetch_fn=None):
    """{"status": "fetched", "raw": <csv bytes>, "csv_bytes": <same>, "source_file": <url
    basename>} or {"status": "not_published"} on a non-200 response. A 200 response whose body is
    HTML (or otherwise does not look like the bhavcopy header) is ALSO not_published -- that check
    runs in parse_bhavcopy, once the bytes are decoded to text, not here."""
    fetch_fn = fetch_fn or _default_fetch
    url = BSE_URL_TMPL.format(date=date_iso.replace("-", ""))
    headers = {"User-Agent": USER_AGENT, "Referer": "https://www.bseindia.com/"}
    status, raw = fetch_fn(url, headers, FETCH_TIMEOUT_S)
    if status != 200:
        return {"status": "not_published"}
    return {"status": "fetched", "raw": raw, "csv_bytes": raw, "source_file": url.rsplit("/", 1)[-1]}


def _decode_csv(csv_bytes):
    text = csv_bytes.decode("utf-8-sig", "replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _looks_published(text):
    """Cheap pre-check, run BEFORE the strict header comparison: an HTML error body, or a body
    whose first line does not look anything like a bhavcopy header, is not_published rather than
    header_mismatch (E4 item 1's "not the CSV header (BSE)" case)."""
    head = text[:300].lstrip().lower()
    if head.startswith("<") or "<html" in head or "<!doctype" in head:
        return False
    first_line = text.split("\n", 1)[0]
    cols = first_line.split(",")
    return len(cols) >= 20 and "TradDt" in cols and "FinInstrmTp" in cols


# ------------------------------------------------------------------------------------------- parse

def _map_row(raw_row, exchange, symbol, source_file, source_sha256):
    out = {"exchange": exchange, "symbol": symbol, "source_file": source_file,
           "source_sha256": source_sha256, "trade_date": raw_row["TradDt"],
           "expiry_date": raw_row["XpryDt"], "actual_expiry": raw_row["FininstrmActlXpryDt"],
           "ttl_trdg_vol_raw": raw_row["TtlTradgVol"]}
    for out_col, src_col in _INT_COLUMNS.items():
        try:
            out[out_col] = int(raw_row[src_col])
        except (TypeError, ValueError):
            raise BadNumber("%s=%r" % (src_col, raw_row.get(src_col)))
    for out_col, src_col in _NUMERIC_COLUMNS.items():
        try:
            out[out_col] = float(raw_row[src_col])
        except (TypeError, ValueError):
            raise BadNumber("%s=%r" % (src_col, raw_row.get(src_col)))
    return out


def parse_bhavcopy(text, date_iso, symbol, exchange, source_file, source_sha256):
    """{"status": "ok", "rows": [...]} | {"status": "not_published"} |
    {"status": "refused", "reason": "..."}. Checked in this order: not_published (header does not
    look real) -> header_mismatch (exact column SET, order not assumed) -> trade_date_mismatch
    (ANY row, scanned before the symbol filter) -> no_rows_<SYMBOL> / too_many_rows_<SYMBOL> (after
    FinInstrmTp=="IDF" and TckrSymb==symbol) -> bad_number -> oi_not_multiple_of_lot."""
    if not _looks_published(text):
        return {"status": "not_published"}

    reader = csv.reader(io.StringIO(text))
    try:
        header = next(reader)
    except StopIteration:
        return {"status": "not_published"}
    if set(header) != set(EXPECTED_HEADER):
        return {"status": "refused", "reason": "header_mismatch"}

    kept_raw = []
    for fields in reader:
        if not fields:
            continue
        row = dict(zip(header, fields))
        if row.get("TradDt") != date_iso:
            return {"status": "refused", "reason": "trade_date_mismatch"}
        if row.get("FinInstrmTp") == "IDF" and row.get("TckrSymb") == symbol:
            kept_raw.append(row)

    if not kept_raw:
        return {"status": "refused", "reason": "no_rows_%s" % symbol}
    if len(kept_raw) > 3:
        return {"status": "refused", "reason": "too_many_rows_%s" % symbol}

    mapped = []
    for raw_row in kept_raw:
        try:
            mapped.append(_map_row(raw_row, exchange, symbol, source_file, source_sha256))
        except BadNumber:
            return {"status": "refused", "reason": "bad_number"}

    for row in mapped:
        if row["lot_size"] == 0 or row["oi_units"] % row["lot_size"] != 0:
            return {"status": "refused", "reason": "oi_not_multiple_of_lot"}

    return {"status": "ok", "rows": mapped}


def process_exchange(exchange, symbol, date_iso, fetch_fn=None):
    """Fetch + parse for one (exchange, symbol). The returned dict always carries "raw" and
    "source_file" when bytes were actually downloaded (status "ok" or "refused"), so the caller
    can persist them for audit even on a refusal; a "not_published" result never has bytes worth
    keeping."""
    fetched = fetch_nse(date_iso, fetch_fn) if exchange == "NSE" else fetch_bse(date_iso, fetch_fn)
    if fetched["status"] == "not_published":
        return {"status": "not_published"}
    raw = fetched["raw"]
    source_file = fetched["source_file"]
    source_sha256 = hashlib.sha256(raw).hexdigest()
    text = _decode_csv(fetched["csv_bytes"])
    result = parse_bhavcopy(text, date_iso, symbol, exchange, source_file, source_sha256)
    if result["status"] != "not_published":
        result["raw"] = raw
        result["source_file"] = source_file
    return result


# ------------------------------------------------------------------------------------------- write

def _lit_cast(value, ty, notnull=False):
    """dbwrite.lit(), with an explicit cast guaranteed on EVERY shape it can return -- including
    a bare NULL. dbwrite.lit() itself cannot change: tests/test_futoi_1m.py's frozen
    NULL-AS-EMPTY-STRING guard pins lit(None, ...) to the literal string "NULL" (no cast at all),
    for the live writer's own futures_oi_1m upsert. E4 hotfix, first real run (2026-12-08): psql
    42804 (datatype_mismatch) on the generated eod upsert -- every value needs its OWN cast,
    whatever the statement shape, and a bare NULL is a shape too."""
    out = dbwrite.lit(value, ty, notnull=notnull)
    if out == "NULL":
        return "NULL::%s" % ty
    return out


def render_upsert(rows):
    """One INSERT ... ON CONFLICT (trade_date, symbol, expiry_date) DO UPDATE script for `rows`
    (one exchange's kept rows, 0-3 of them). The column-list ON CONFLICT form (E4 item 1), never a
    named constraint -- this module does not need to know one. No row-removal statement anywhere.
    Every value -- including NULL -- carries an explicit ::type cast (_lit_cast, E4 hotfix)."""
    non_key_cols = [c for c in eod_ddl.COLUMNS if c not in eod_ddl.CONFLICT_KEY_COLUMNS]
    set_clause = ", ".join("%s = EXCLUDED.%s" % (c, c) for c in non_key_cols)
    value_rows = []
    for row in rows:
        vals = [_lit_cast(row.get(c), eod_ddl.COLUMN_TYPES[c], notnull=c in eod_ddl.NOT_NULL)
                for c in eod_ddl.COLUMNS]
        value_rows.append("(%s)" % ", ".join(vals))
    return (
        "\\set ON_ERROR_STOP 1\n\\set VERBOSITY sqlstate\nBEGIN;\n"
        "SET LOCAL standard_conforming_strings = on;\nSET LOCAL lock_timeout = '5s';\n"
        "INSERT INTO %s (%s) VALUES %s\n"
        "ON CONFLICT (%s) DO UPDATE SET %s;\nCOMMIT;\n"
        % (eod_ddl.TABLE, ", ".join(eod_ddl.COLUMNS), ", ".join(value_rows),
           ", ".join(eod_ddl.CONFLICT_KEY_COLUMNS), set_clause)
    )


def send_upsert(dsn, script_text, base_env=None):
    """psql as futoi_eod_w. Reuses services.futoi.live's DSN-parse/subprocess plumbing (the same
    seam tests/test_futoi_1m_live.py already patches for the live writer) rather than importing
    subprocess here -- the password is in the child env only (dbwrite.w_env), never argv, never
    this function's own exception text (EodWriteFailed carries only a classified category)."""
    from services.futoi import live as live_mod
    parts = live_mod._parse_dsn(dsn)  # noqa: SLF001 -- same package, the one DSN parser
    argv = dbwrite.write_argv(parts)
    child_env = dbwrite.w_env(base_env if base_env is not None else os.environ, parts)
    proc = live_mod._run_psql(argv, child_env, script_text)
    if proc.returncode != 0:
        category, reason = dbwrite.classify_write_failure(proc.returncode, proc.stderr)
        raise EodWriteFailed(category, reason)


def check(dsn, base_env=None):
    """--check: login as futoi_eod_w, report current_user/rolbypassrls and the two
    has_table_privilege results dbwrite.eod_check_verdict names, with no row written --
    read-only SELECTs, no transaction needed. Returns (passed: bool, parsed: dict); parsed is
    dbwrite.parse_check's own shape (reused as-is -- it already tolerates the keys
    dbwrite.EOD_CHECK_SQL does not emit)."""
    from services.futoi import live as live_mod
    parts = live_mod._parse_dsn(dsn)  # noqa: SLF001
    argv = dbwrite.write_argv(parts, mode="check")
    child_env = dbwrite.w_env(base_env if base_env is not None else os.environ, parts)
    script = "\\set ON_ERROR_STOP 1\n\\set VERBOSITY sqlstate\n" + dbwrite.EOD_CHECK_SQL
    proc = live_mod._run_psql(argv, child_env, script)
    if proc.returncode != 0:
        return False, {"error": dbwrite.classify_sqlstate(proc.returncode, proc.stderr)}
    parsed = dbwrite.parse_check(proc.stdout.decode("utf-8", "replace"))
    passed, _summary = dbwrite.eod_check_verdict(parsed)
    return passed, parsed


def eod_w_dsn(env=None):
    """Reads FUTOI_EOD_W_DSN from ~/.futoi_eod_w_env (or env["FUTOI_EOD_W_ENV_FILE"]), mode-gated
    0600/0400 exactly like contracts.read_ro_credential (that function is generic -- not specific
    to merdian_ro -- so it is reused here rather than duplicated). The returned string is the raw
    DSN; URL-decoding of its user/password happens where send_upsert's live_mod._parse_dsn runs,
    exactly as the live sink's own DSN is decoded (live hotfix 1)."""
    path = (env or {}).get("FUTOI_EOD_W_ENV_FILE", DEFAULT_EOD_W_ENV_FILE)
    text = contracts.read_ro_credential(path)
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("FUTOI_EOD_W_DSN="):
            return line.split("=", 1)[1]
    raise RuntimeError("FUTOI_EOD_W_DSN not found in %s" % path)


# ------------------------------------------------------------------------------------------- audit copy

def _persist_download(out_root, date_iso, source_file, raw):
    day_dir = os.path.join(out_root or DEFAULT_OUT_ROOT, date_iso)
    os.makedirs(day_dir, exist_ok=True)
    path = os.path.join(day_dir, source_file)
    with open(path, "wb") as fh:
        fh.write(raw)
    return path


# ------------------------------------------------------------------------------------------- one day, both exchanges

def run_date(date_iso, out_root=None, fetch_fn=None, dsn=None, base_env=None, dry_run=False,
             ledger=None):
    """One day, both exchanges. Returns {"NIFTY": result, "SENSEX": result}; each result's
    "status" is "ok" | "refused" | "not_published" | "write_failed", with "write_rc" added on
    "ok" ("skipped" under dry_run, "sent" once send_upsert returns without raising). A
    send_upsert failure (EodWriteFailed) is caught HERE -- never left to escape to a caller --
    and turned into {"status": "write_failed", "reason": "<category>:<SQLSTATE>"} (E4 hotfix: a
    write failure is a refusal, not a crash). No row-removal, ever -- this function issues
    exactly one upsert script per exchange, nothing else."""
    results = {}
    for symbol, exchange in SYMBOL_EXCHANGES:
        result = process_exchange(exchange, symbol, date_iso, fetch_fn=fetch_fn)
        if "raw" in result:
            _persist_download(out_root, date_iso, result["source_file"], result["raw"])
        if result["status"] == "ok":
            if dry_run:
                result["write_rc"] = "skipped"
            else:
                script = render_upsert(result["rows"])
                try:
                    send_upsert(dsn, script, base_env=base_env)
                except EodWriteFailed as exc:
                    result = {"status": "write_failed", "reason": exc.reason}
                else:
                    result["write_rc"] = "sent"
                    if ledger is not None:
                        ledger.record_write("futures_oi_eod", len(result["rows"]))
        results[symbol] = result
    return results


def read_loaded_shas(dsn, date_iso, base_env=None):
    """{"NIFTY": source_sha256 | None, "SENSEX": source_sha256 | None} already persisted in
    public.futures_oi_eod for date_iso -- the ONE read --today makes before deciding whether to
    fetch at all. Read-only (BEGIN READ ONLY / ROLLBACK), through the same live_mod._run_psql seam
    send_upsert uses, so a test patches exactly one thing to control both."""
    from services.futoi import live as live_mod
    parts = live_mod._parse_dsn(dsn)  # noqa: SLF001
    argv = dbwrite.write_argv(parts, mode="check")
    child_env = dbwrite.w_env(base_env if base_env is not None else os.environ, parts)
    out = {}
    for symbol, _exchange in SYMBOL_EXCHANGES:
        sql = ("SELECT source_sha256 FROM public.futures_oi_eod WHERE trade_date = %s AND "
               "symbol = %s LIMIT 1;" % (dbwrite.lit(date_iso, "date"), dbwrite.lit(symbol, "text")))
        script = "\\set ON_ERROR_STOP 1\n\\set VERBOSITY sqlstate\nBEGIN READ ONLY;\n%s\nROLLBACK;\n" % sql
        proc = live_mod._run_psql(argv, child_env, script)
        if proc.returncode != 0:
            category, reason = dbwrite.classify_write_failure(proc.returncode, proc.stderr)
            raise EodWriteFailed(category, reason)
        text = proc.stdout.decode("utf-8", "replace").strip()
        out[symbol] = text or None
    return out


def exit_code_for(results):
    """A refusal OR a write failure is always a 2 (something needs a human); a not_published
    result is 0 everywhere EXCEPT run_today's own final-after escalation, which computes its own
    exit code directly rather than calling this."""
    if any(r["status"] in ("refused", "write_failed") for r in results.values()):
        return 2
    return 0


def run_today(today_iso, now_hhmm, final_after="20:00", out_root=None, fetch_fn=None, dsn=None,
              base_env=None, dry_run=False, ledger=None, read_loaded_shas_fn=None):
    """(exit_code, results_or_None). If both symbols already have a persisted row for today_iso
    (read_loaded_shas_fn, the ONE read made before any fetch), returns (0, None) at once -- no
    fetch, matching E4 item 2's "no download" rule literally: once today's EOD rows are in, every
    later timer firing this same evening is a no-op, not a re-check against a freshly re-fetched
    file. Otherwise runs run_date; a refusal is always exit 2; not_published is exit 0 before
    final_after ("waiting") and exit 2 at/after final_after (the engine's same-evening signal that
    the file never showed up). The idempotency read itself is caught too (EodWriteFailed), never
    left to escape -- a connection failure on that read is exit 2, both symbols reported
    write_failed, same as any other write-path failure (E4 hotfix)."""
    read_fn = read_loaded_shas_fn or read_loaded_shas
    try:
        loaded = read_fn(dsn, today_iso, base_env=base_env)
    except EodWriteFailed as exc:
        return 2, {sym: {"status": "write_failed", "reason": exc.reason} for sym, _ex in SYMBOL_EXCHANGES}
    if all(loaded.get(sym) for sym, _ex in SYMBOL_EXCHANGES):
        return 0, None

    results = run_date(today_iso, out_root=out_root, fetch_fn=fetch_fn, dsn=dsn,
                        base_env=base_env, dry_run=dry_run, ledger=ledger)
    if any(r["status"] in ("refused", "write_failed") for r in results.values()):
        return 2, results
    if any(r["status"] == "not_published" for r in results.values()):
        return (0 if now_hhmm < final_after else 2), results
    return 0, results


def run_range(date_from, date_to, out_root=None, pace_s=3.0, fetch_fn=None, dsn=None,
              base_env=None, dry_run=False, ledger=None, sleep_fn=None, is_trading_day_fn=None):
    """One day at a time, oldest first, trading days only (is_trading_day_fn, injected so a test
    never imports core.trading_calendar_gate for real); `pace_s` seconds between days (not before
    the first). Prints one line per day and exchange. Returns 2 if ANY day had a refusal, else 0
    -- not_published does not fail a range load (a recent date simply not up yet is normal)."""
    import time as _time_mod
    sleep_fn = sleep_fn or _time_mod.sleep
    d = datetime.strptime(date_from, "%Y-%m-%d").date()
    end = datetime.strptime(date_to, "%Y-%m-%d").date()
    overall_rc = 0
    first = True
    while d <= end:
        day_iso = d.isoformat()
        if is_trading_day_fn is not None and not is_trading_day_fn(day_iso):
            d += timedelta(days=1)
            continue
        if not first:
            sleep_fn(pace_s)
        first = False
        results = run_date(day_iso, out_root=out_root, fetch_fn=fetch_fn, dsn=dsn,
                            base_env=base_env, dry_run=dry_run, ledger=ledger)
        for symbol, _exchange in SYMBOL_EXCHANGES:
            r = results[symbol]
            tag = r["status"] + (":" + r["reason"] if r.get("reason") else "")
            print("EOD %s %s %s" % (day_iso, symbol, tag))
        if exit_code_for(results) != 0:
            overall_rc = 2
        d += timedelta(days=1)
    return overall_rc
