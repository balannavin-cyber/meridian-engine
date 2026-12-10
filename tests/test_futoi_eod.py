#!/usr/bin/env python3
"""FOI E4 -- guards for services/futoi/eod.py (the NSE/BSE UDiFF end-of-day OI loader) and
services/futoi/cli.py's `eod` subcommand dispatch. Nothing here is frozen (tests/test_futoi_1m.py
and tests/futoi/fixtures.json are untouched by E4, per the operator's own instruction).

No guard here makes a real network request, opens a real credential file, or runs a real psql.
Every seam eod.py exposes for exactly this purpose (fetch_fn, services.futoi.live._run_psql,
read_loaded_shas_fn, is_trading_day_fn, core.trading_calendar_gate.assert_trading_day_or_exit) is
injected or monkeypatched.

  python3 tests/test_futoi_eod.py
"""
from __future__ import annotations

import csv
import io
import os
import re
import sys
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests.test_futoi_1m import patched_attr, tmp_out_dir  # noqa: E402
from tests.test_futoi_1m_live import _FakeProc  # noqa: E402

from services.futoi import cli, eod as eod_mod, eod_ddl  # noqa: E402

DATE_ISO = "2026-12-02"


# ------------------------------------------------------------------------------------------- fixture rows

def _row(trad_dt, fin_instrm_tp, fin_instrm_id, tckr_symb, xpry_dt, cls_pric, last_pric,
         sttlm_pric, undrlyg_pric, opn_intrst, chng_in_oi, ttl_trdg_vol, new_brd_lot_qty,
         strk_pric="", optn_tp=""):
    return {
        "TradDt": trad_dt, "BizDt": trad_dt, "Sgmt": "FO", "Src": "NSE", "FinInstrmTp": fin_instrm_tp,
        "FinInstrmId": fin_instrm_id, "ISIN": "", "TckrSymb": tckr_symb, "SctySrs": "",
        "XpryDt": xpry_dt, "FininstrmActlXpryDt": xpry_dt, "StrkPric": strk_pric,
        "OptnTp": optn_tp, "FinInstrmNm": "%s FUTIDX" % tckr_symb, "OpnPric": cls_pric,
        "HghPric": cls_pric, "LwPric": cls_pric, "ClsPric": cls_pric, "LastPric": last_pric,
        "PrvsClsgPric": cls_pric, "UndrlygPric": undrlyg_pric, "SttlmPric": sttlm_pric,
        "OpnIntrst": opn_intrst, "ChngInOpnIntrst": chng_in_oi, "TtlTradgVol": ttl_trdg_vol,
        "TtlTrfVal": "0", "TtlNbOfTxsExctd": "1", "SsnId": "F1", "NewBrdLotQty": new_brd_lot_qty,
        "Rmks": "", "Rsvd1": "", "Rsvd2": "", "Rsvd3": "", "Rsvd4": "",
    }


def _nifty_rows(date_iso=DATE_ISO):
    return [
        _row(date_iso, "IDF", "35001", "NIFTY", "2026-12-29", "26120.50", "26121.00", "26120.50",
             "26115.75", "12039365", "-4550", "215430", "65"),
        _row(date_iso, "IDF", "35002", "NIFTY", "2027-01-25", "26180.30", "26181.00", "26180.30",
             "26115.75", "1110720", "12800", "54210", "65"),
        _row(date_iso, "IDF", "35003", "NIFTY", "2027-02-23", "26059.20", "26060.00", "26059.20",
             "26115.75", "205465", "3100", "1804", "65"),
    ]


def _nifty_option_row(date_iso=DATE_ISO):
    """FinInstrmTp != "IDF" -- must be excluded even though TckrSymb matches."""
    return _row(date_iso, "IDO", "35999", "NIFTY", "2026-12-31", "180.10", "180.50", "180.10",
                "26115.75", "900000", "5000", "33000", "65", strk_pric="26000", optn_tp="CE")


def _sensex_rows(date_iso=DATE_ISO):
    return [
        _row(date_iso, "IDF", "81001", "SENSEX", "2026-12-31", "86500.00", "86510.00", "86500.00",
             "86480.25", "37640", "-800", "18900", "20"),
        _row(date_iso, "IDF", "81002", "SENSEX", "2027-01-28", "86700.00", "86705.00", "86700.00",
             "86480.25", "3675", "120", "2100", "25"),
        _row(date_iso, "IDF", "81003", "SENSEX", "2027-02-25", "86900.00", "86905.00", "86900.00",
             "86480.25", "100", "5", "150", "25"),
    ]


def _sensex_excluded_rows(date_iso=DATE_ISO):
    return [
        _row(date_iso, "IDF", "82001", "SENSEX50", "2026-12-31", "28500.00", "28510.00", "28500.00",
             "28480.25", "5000", "100", "900", "10"),
        _row(date_iso, "IDF", "82002", "BANKEX", "2026-12-31", "58500.00", "58510.00", "58500.00",
             "58480.25", "6000", "-200", "1200", "15"),
        _row(date_iso, "IDF", "82003", "FOCIT", "2026-12-31", "3500.00", "3510.00", "3500.00",
             "3480.25", "7000", "50", "600", "10"),
    ]


def _csv_text(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=eod_mod.EXPECTED_HEADER)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue().replace("\n", "\r\n")


def _nse_zip_bytes(csv_text, name="BhavCopy_NSE_FO_0_0_0_20261202_F_0000.csv"):
    import zipfile
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr(name, csv_text.encode("utf-8"))
    return buf.getvalue()


def _make_fetch_fn(nse_result=None, bse_result=None):
    """nse_result/bse_result: (status, bytes) tuples. Counts calls so a guard can assert the
    fetch was (or was not) made."""
    calls = []

    def _fetch(url, headers, timeout):
        calls.append(url)
        if "nsearchives" in url:
            return nse_result
        return bse_result

    _fetch.calls = calls
    return _fetch


def _ok_fetch_fn(nifty_rows=None, sensex_rows=None, extra_nifty=None, extra_sensex=None):
    nifty_csv = _csv_text((nifty_rows or _nifty_rows()) + (extra_nifty or []))
    sensex_csv = _csv_text((sensex_rows or _sensex_rows()) + (extra_sensex or []))
    return _make_fetch_fn(
        nse_result=(200, _nse_zip_bytes(nifty_csv)),
        bse_result=(200, sensex_csv.encode("utf-8")),
    )


# ------------------------------------------------------------------------------------------- (1) exact parsed values

def g_eod_parse_values():
    """Exact parsed values for all six real rows (2 Dec 2026), hand-checked against the E4 paste
    (NSE NIFTY 12039365/1110720/205465 lot 65; BSE SENSEX 37640 lot 20, 3675/100 lot 25; ClsPric
    26059.20 and TtlTradgVol 1804 on the NSE row named for them)."""
    bad = []
    fetch_fn = _ok_fetch_fn()
    nifty = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    sensex = eod_mod.process_exchange("BSE", "SENSEX", DATE_ISO, fetch_fn=fetch_fn)

    if nifty["status"] != "ok":
        return False, "NIFTY parse status=%r, want ok (%r)" % (nifty["status"], nifty.get("reason"))
    if sensex["status"] != "ok":
        return False, "SENSEX parse status=%r, want ok (%r)" % (sensex["status"], sensex.get("reason"))

    by_expiry_n = {r["expiry_date"]: r for r in nifty["rows"]}
    want_n = {
        "2026-12-29": {"oi_units": 12039365, "lot_size": 65},
        "2027-01-25": {"oi_units": 1110720, "lot_size": 65},
        "2027-02-23": {"oi_units": 205465, "lot_size": 65, "close_price": 26059.20, "ttl_trdg_vol_raw": "1804"},
    }
    for expiry, want in want_n.items():
        row = by_expiry_n.get(expiry)
        if row is None:
            bad.append("NIFTY %s row missing" % expiry)
            continue
        for k, v in want.items():
            if row.get(k) != v:
                bad.append("NIFTY %s.%s = %r, want %r" % (expiry, k, row.get(k), v))
        if row["symbol"] != "NIFTY" or row["exchange"] != "NSE" or row["trade_date"] != DATE_ISO:
            bad.append("NIFTY %s symbol/exchange/trade_date wrong: %r" % (expiry, row))

    by_expiry_s = {r["expiry_date"]: r for r in sensex["rows"]}
    want_s = {
        "2026-12-31": {"oi_units": 37640, "lot_size": 20},
        "2027-01-28": {"oi_units": 3675, "lot_size": 25},
        "2027-02-25": {"oi_units": 100, "lot_size": 25},
    }
    for expiry, want in want_s.items():
        row = by_expiry_s.get(expiry)
        if row is None:
            bad.append("SENSEX %s row missing" % expiry)
            continue
        for k, v in want.items():
            if row.get(k) != v:
                bad.append("SENSEX %s.%s = %r, want %r" % (expiry, k, row.get(k), v))
        if row["symbol"] != "SENSEX" or row["exchange"] != "BSE" or row["trade_date"] != DATE_ISO:
            bad.append("SENSEX %s symbol/exchange/trade_date wrong: %r" % (expiry, row))

    if "raw" not in nifty or "raw" not in sensex:
        bad.append("ok results must carry raw bytes for audit persistence")

    if bad:
        return False, "; ".join(bad)
    return True, "all six rows' mapped fields match the hand-checked values exactly"


# ------------------------------------------------------------------------------------------- (2) exclusions

def g_eod_exclusions():
    """FinInstrmTp != "IDF" (an index OPTION row) is excluded even with a matching TckrSymb
    (EXPIRY-SCHEDULE-shaped mistake would be EOD-DATE-CHECK/EOD-HEADER unrelated -- this is the
    plain filter); SENSEX50/BANKEX/FOCIT (TckrSymb != "SENSEX") are excluded from the BSE file
    (EOD-SENSEX50-ADMITTED)."""
    bad = []
    fetch_fn = _ok_fetch_fn(extra_nifty=[_nifty_option_row()], extra_sensex=_sensex_excluded_rows())
    nifty = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    sensex = eod_mod.process_exchange("BSE", "SENSEX", DATE_ISO, fetch_fn=fetch_fn)

    if nifty["status"] != "ok" or len(nifty["rows"]) != 3:
        bad.append("NIFTY with an extra IDO row: status=%r rows=%d, want ok/3 (the option row leaked in)"
                   % (nifty["status"], len(nifty.get("rows", []))))
    if sensex["status"] != "ok" or len(sensex["rows"]) != 3:
        bad.append("SENSEX with SENSEX50/BANKEX/FOCIT present: status=%r rows=%d, want ok/3 "
                   "(EOD-SENSEX50-ADMITTED)" % (sensex["status"], len(sensex.get("rows", []))))
    elif any(r["instrument_id"] in (82001, 82002, 82003) for r in sensex["rows"]):
        bad.append("a SENSEX50/BANKEX/FOCIT row's instrument_id leaked into the kept rows")

    if bad:
        return False, "; ".join(bad)
    return True, "option rows and SENSEX50/BANKEX/FOCIT are excluded from the kept symbol rows"


# ------------------------------------------------------------------------------------------- (3) each refusal reason

def g_eod_refusals():
    """Each named refusal reason fires on the input it names, and ONLY that one (EOD-LOT-CHECK-
    REMOVED, EOD-DATE-CHECK-REMOVED, EOD-HEADER-CHECK-REMOVED)."""
    bad = []

    # header_mismatch: drop one expected column from the header line.
    bad_header_cols = [c for c in eod_mod.EXPECTED_HEADER if c != "Rsvd4"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=bad_header_cols, extrasaction="ignore")
    w.writeheader()
    for row in _nifty_rows():
        w.writerow(row)
    fetch_fn = _make_fetch_fn(nse_result=(200, _nse_zip_bytes(buf.getvalue())))
    r = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    if r.get("status") != "refused" or r.get("reason") != "header_mismatch":
        bad.append("dropped-column header: status=%r reason=%r, want refused/header_mismatch (EOD-HEADER-CHECK-REMOVED)" % (r.get("status"), r.get("reason")))

    # trade_date_mismatch: one row's TradDt is a different day.
    rows = _nifty_rows()
    rows[1] = dict(rows[1], TradDt="2026-12-01")
    fetch_fn = _make_fetch_fn(nse_result=(200, _nse_zip_bytes(_csv_text(rows))))
    r = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    if r.get("status") != "refused" or r.get("reason") != "trade_date_mismatch":
        bad.append("one row with a different TradDt: status=%r reason=%r, want refused/trade_date_mismatch "
                   "(EOD-DATE-CHECK-REMOVED)" % (r.get("status"), r.get("reason")))

    # no_rows_NIFTY: no IDF/NIFTY row at all.
    fetch_fn = _make_fetch_fn(nse_result=(200, _nse_zip_bytes(_csv_text([_nifty_option_row()]))))
    r = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    if r.get("status") != "refused" or r.get("reason") != "no_rows_NIFTY":
        bad.append("zero IDF/NIFTY rows: status=%r reason=%r, want refused/no_rows_NIFTY" % (r.get("status"), r.get("reason")))

    # too_many_rows_NIFTY: 4 IDF/NIFTY rows (3 is the plan's own cap).
    rows4 = _nifty_rows() + [_row(DATE_ISO, "IDF", "35004", "NIFTY", "2027-03-30", "26200.00",
                                   "26201.00", "26200.00", "26115.75", "50000", "100", "900", "65")]
    fetch_fn = _make_fetch_fn(nse_result=(200, _nse_zip_bytes(_csv_text(rows4))))
    r = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    if r.get("status") != "refused" or r.get("reason") != "too_many_rows_NIFTY":
        bad.append("4 IDF/NIFTY rows: status=%r reason=%r, want refused/too_many_rows_NIFTY" % (r.get("status"), r.get("reason")))

    # oi_not_multiple_of_lot: OpnIntrst not a multiple of NewBrdLotQty.
    rows_bad_oi = _nifty_rows()
    rows_bad_oi[0] = dict(rows_bad_oi[0], OpnIntrst="12039366")  # 12039366 % 65 != 0
    fetch_fn = _make_fetch_fn(nse_result=(200, _nse_zip_bytes(_csv_text(rows_bad_oi))))
    r = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    if r.get("status") != "refused" or r.get("reason") != "oi_not_multiple_of_lot":
        bad.append("OpnIntrst not a multiple of lot: status=%r reason=%r, want refused/oi_not_multiple_of_lot "
                   "(EOD-LOT-CHECK-REMOVED)" % (r.get("status"), r.get("reason")))

    # bad_number: a kept numeric field that is not a number.
    rows_bad_num = _nifty_rows()
    rows_bad_num[0] = dict(rows_bad_num[0], ClsPric="N/A")
    fetch_fn = _make_fetch_fn(nse_result=(200, _nse_zip_bytes(_csv_text(rows_bad_num))))
    r = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_fn)
    if r.get("status") != "refused" or r.get("reason") != "bad_number":
        bad.append("ClsPric='N/A': status=%r reason=%r, want refused/bad_number" % (r.get("status"), r.get("reason")))

    if bad:
        return False, "; ".join(bad)
    return True, "header_mismatch, trade_date_mismatch, no_rows_NIFTY, too_many_rows_NIFTY, oi_not_multiple_of_lot, bad_number all fire on exactly the input that names them"


# ------------------------------------------------------------------------------------------- (4) not_published

def g_eod_not_published():
    """A 404, an HTML body (BSE), and a non-zip body (NSE) are all not_published, never a refusal
    (EOD-NOTPUB-AS-REFUSAL would turn any of these into a named refusal reason instead)."""
    bad = []

    fetch_404 = _make_fetch_fn(nse_result=(404, b"Not Found"), bse_result=(404, b"Not Found"))
    r_nse = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_404)
    r_bse = eod_mod.process_exchange("BSE", "SENSEX", DATE_ISO, fetch_fn=fetch_404)
    if r_nse.get("status") != "not_published":
        bad.append("NSE 404: status=%r, want not_published (EOD-NOTPUB-AS-REFUSAL)" % r_nse.get("status"))
    if r_bse.get("status") != "not_published":
        bad.append("BSE 404: status=%r, want not_published (EOD-NOTPUB-AS-REFUSAL)" % r_bse.get("status"))

    html_body = b"<html><body><h1>404 Not Found</h1></body></html>"
    fetch_html = _make_fetch_fn(bse_result=(200, html_body))
    r_html = eod_mod.process_exchange("BSE", "SENSEX", DATE_ISO, fetch_fn=fetch_html)
    if r_html.get("status") != "not_published":
        bad.append("BSE 200+HTML body: status=%r, want not_published" % r_html.get("status"))

    fetch_notzip = _make_fetch_fn(nse_result=(200, b"this is not a zip file at all"))
    r_notzip = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=fetch_notzip)
    if r_notzip.get("status") != "not_published":
        bad.append("NSE 200+non-zip body: status=%r, want not_published" % r_notzip.get("status"))

    if bad:
        return False, "; ".join(bad)
    return True, "404, an HTML body, and a non-zip body are all not_published, never a refusal"


# ------------------------------------------------------------------------------------------- (5) --today no-op on same sha

def g_eod_today_noop():
    """--today exits 0 at once, with ZERO fetch calls, when both symbols already have a loaded row
    for today (EOD-NOOP-IGNORES-SHA would ignore read_loaded_shas_fn and fetch anyway)."""
    bad = []
    fetch_fn = _ok_fetch_fn()

    def already_loaded(dsn, date_iso, base_env=None):
        return {"NIFTY": "deadbeef" * 8, "SENSEX": "cafebabe" * 8}

    # dry_run=True: under a correct implementation this never reaches send_upsert at all (the
    # already-loaded short-circuit returns before run_date is even called); it is set anyway so a
    # mutant that removes the short-circuit (EOD-NOOP-IGNORES-SHA) fails on the assertion below,
    # never by falling through to a real psql subprocess against the fake dsn.
    rc, results = eod_mod.run_today(DATE_ISO, "17:30", final_after="20:00", fetch_fn=fetch_fn,
                                     dsn="postgresql://u:p@h/db", read_loaded_shas_fn=already_loaded,
                                     dry_run=True)
    if rc != 0 or results is not None:
        bad.append("already-loaded today: (rc,results)=%r, want (0, None)" % ((rc, results),))
    if fetch_fn.calls:
        bad.append("a fetch was made despite both symbols already being loaded: %r (EOD-NOOP-IGNORES-SHA)" % fetch_fn.calls)

    # control: when NOT already loaded, the fetch DOES happen (otherwise the case above would be
    # vacuous -- read_loaded_shas_fn always being "ignored in our favour" would look identical).
    def not_loaded(dsn, date_iso, base_env=None):
        return {"NIFTY": None, "SENSEX": None}

    fetch_fn2 = _ok_fetch_fn()
    rc2, results2 = eod_mod.run_today(DATE_ISO, "17:30", final_after="20:00", fetch_fn=fetch_fn2,
                                       dsn="postgresql://u:p@h/db", read_loaded_shas_fn=not_loaded,
                                       dry_run=True)
    if not fetch_fn2.calls:
        bad.append("control: no fetch happened even when nothing was loaded yet (read_loaded_shas_fn check is vacuous)")
    if rc2 != 0 or results2 is None:
        bad.append("not-loaded-yet day: (rc,results)=%r, want (0, <dict>)" % ((rc2, results2),))

    if bad:
        return False, "; ".join(bad)
    return True, "--today makes zero fetch calls when already loaded; it does fetch otherwise"


# ------------------------------------------------------------------------------------------- (6) --final-after

def g_eod_final_after():
    """not_published is exit 0 before --final-after and exit 2 at/after it (EOD-FINAL-NEVER would
    never escalate, or EOD-NOTPUB-AS-REFUSAL would already have failed g_eod_not_published)."""
    bad = []
    fetch_404 = _make_fetch_fn(nse_result=(404, b""), bse_result=(404, b""))

    def not_loaded(dsn, date_iso, base_env=None):
        return {"NIFTY": None, "SENSEX": None}

    rc_before, _ = eod_mod.run_today(DATE_ISO, "19:59", final_after="20:00", fetch_fn=fetch_404,
                                      dsn="postgresql://u:p@h/db", read_loaded_shas_fn=not_loaded)
    if rc_before != 0:
        bad.append("not_published at 19:59 with final_after=20:00: rc=%r, want 0 (waiting)" % rc_before)

    rc_at, _ = eod_mod.run_today(DATE_ISO, "20:00", final_after="20:00", fetch_fn=fetch_404,
                                  dsn="postgresql://u:p@h/db", read_loaded_shas_fn=not_loaded)
    if rc_at != 2:
        bad.append("not_published AT final_after=20:00: rc=%r, want 2 (EOD-FINAL-NEVER)" % rc_at)

    rc_after, _ = eod_mod.run_today(DATE_ISO, "20:15", final_after="20:00", fetch_fn=fetch_404,
                                     dsn="postgresql://u:p@h/db", read_loaded_shas_fn=not_loaded)
    if rc_after != 2:
        bad.append("not_published AFTER final_after=20:00: rc=%r, want 2 (EOD-FINAL-NEVER)" % rc_after)

    if bad:
        return False, "; ".join(bad)
    return True, "not_published is 0 before final_after, 2 at/after it"


# ------------------------------------------------------------------------------------------- (7) password never in argv/log

def g_eod_pw_in_argv():
    """The DSN password never appears in argv, nor in any text a failure could surface (dbwrite's
    own PW-IN-ARGV discipline, reused here -- EOD-PW-IN-ARGV)."""
    bad = []
    secret = "eod-secret-marker-5h9"
    dsn = "postgresql://futoi_eod_w:%s@db.example.invalid:5432/postgres" % secret
    captured = []

    def fake_run_psql(argv, child_env, script_text, timeout=60):
        captured.append((list(argv), dict(child_env)))
        return _FakeProc(0, b"", b"")

    from services.futoi import live as live_mod
    with patched_attr(live_mod, "_run_psql", fake_run_psql):
        eod_mod.send_upsert(dsn, "SELECT 1;\n", base_env={"PATH": "/bin"})

    if not captured:
        bad.append("send_upsert never invoked live._run_psql")
    else:
        call_argv, child_env = captured[-1]
        if any(secret in str(a) for a in call_argv):
            bad.append("the password appeared in argv %r (EOD-PW-IN-ARGV)" % call_argv)
        env_pw = child_env.get("PGPASSWORD")
        if env_pw != secret:
            bad.append("PGPASSWORD in the child env was %r, want %r (the password must reach psql SOMEHOW)" % (env_pw, secret))

    if bad:
        return False, "; ".join(bad)
    return True, "the DSN password is in the child env only, never argv"


# ------------------------------------------------------------------------------------------- (8) upsert shape

def g_eod_upsert_shape():
    """render_upsert's script contains ON CONFLICT (...) DO UPDATE SET and no DELETE verb anywhere
    (EOD-DELETE-ADDED)."""
    bad = []
    rows = eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=_ok_fetch_fn())["rows"]
    script = eod_mod.render_upsert(rows)
    if "ON CONFLICT (trade_date, symbol, expiry_date) DO UPDATE SET" not in script:
        bad.append("the upsert script is missing the exact ON CONFLICT (...) DO UPDATE SET clause")
    if "DELETE" in script.upper():
        bad.append("the upsert script names DELETE (EOD-DELETE-ADDED): %r" % script)
    if script.count("INSERT INTO") != 1:
        bad.append("the upsert script has %d INSERT statement(s), want exactly 1" % script.count("INSERT INTO"))

    if bad:
        return False, "; ".join(bad)
    return True, "the upsert is ON CONFLICT (trade_date, symbol, expiry_date) DO UPDATE SET ..., never a DELETE"


# ------------------------------------------------------------------------------------------- (9) ledger closes exactly once

class _FakeLedger:
    """Every close records its kwargs as the LAST tuple element, on both paths, so a guard can read
    `close[-1].get("notes")` without first knowing which path was taken."""

    def __init__(self):
        self.closes = []

    def record_write(self, *a, **kw):
        pass

    def complete(self, *a, **kw):
        self.closes.append(("complete", kw))
        return 0

    def exit_with_reason(self, reason, exit_code=0, **kw):
        self.closes.append(("exit_with_reason", reason, exit_code, kw))
        return exit_code


def g_eod_ledger_lifecycle():
    """The ledger closes EXACTLY once on every exit path this subcommand has: --date ok,
    --date refused, --today already-loaded, --today not_published (both sides of final_after),
    --today holiday (gate), --from/--to."""
    bad = []

    def _check_one(label, fn):
        ledger = _FakeLedger()
        rc = fn(ledger)
        if len(ledger.closes) != 1:
            bad.append("%s: ledger closed %d time(s), want exactly 1 (%r)" % (label, len(ledger.closes), ledger.closes))
        return rc

    with tmp_out_dir() as out:
        args = cli._parse_args(["eod", "--date", DATE_ISO, "--out", out, "--dry-run"])
        _check_one("date-ok", lambda ledger: cli.eod_dispatch(
            args, {}, fetch_fn=_ok_fetch_fn(), dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger))

    with tmp_out_dir() as out:
        args = cli._parse_args(["eod", "--date", DATE_ISO, "--out", out, "--dry-run"])
        bad_fetch = _make_fetch_fn(nse_result=(200, b"not a zip"), bse_result=(200, _csv_text(_sensex_rows()).encode()))
        _check_one("date-refused-or-notpub", lambda ledger: cli.eod_dispatch(
            args, {}, fetch_fn=bad_fetch, dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger))

    def _today_args():
        return cli._parse_args(["eod", "--today"])

    def already_loaded(dsn, date_iso, base_env=None):
        return {"NIFTY": "x" * 64, "SENSEX": "y" * 64}

    def not_loaded(dsn, date_iso, base_env=None):
        return {"NIFTY": None, "SENSEX": None}

    with patched_attr(__import__("core.trading_calendar_gate", fromlist=["x"]),
                       "assert_trading_day_or_exit", lambda log=None: None):
        _check_one("today-already-loaded", lambda ledger: cli.eod_dispatch(
            _today_args(), {}, fetch_fn=_ok_fetch_fn(), dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger, gate_env_fn=lambda: {"ok": True},
            today_iso_fn=lambda: DATE_ISO, now_hhmm_fn=lambda: "17:30",
            read_loaded_shas_fn=already_loaded))

        fetch_404 = _make_fetch_fn(nse_result=(404, b""), bse_result=(404, b""))
        _check_one("today-waiting", lambda ledger: cli.eod_dispatch(
            _today_args(), {}, fetch_fn=fetch_404, dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger, gate_env_fn=lambda: {"ok": True},
            today_iso_fn=lambda: DATE_ISO, now_hhmm_fn=lambda: "17:30",
            read_loaded_shas_fn=not_loaded))

        _check_one("today-final-after", lambda ledger: cli.eod_dispatch(
            cli._parse_args(["eod", "--today", "--final-after", "20:00"]), {}, fetch_fn=fetch_404,
            dsn="postgresql://u:p@h/db", ledger_factory=lambda **kw: ledger,
            gate_env_fn=lambda: {"ok": True}, today_iso_fn=lambda: DATE_ISO,
            now_hhmm_fn=lambda: "20:05", read_loaded_shas_fn=not_loaded))

    import core.trading_calendar_gate as _gate_mod
    with patched_attr(_gate_mod, "assert_trading_day_or_exit",
                       lambda log=None: (_ for _ in ()).throw(SystemExit(log.exit_with_reason("HOLIDAY_GATE") if log else 0))):
        _check_one("today-holiday", lambda ledger: cli.eod_dispatch(
            _today_args(), {}, fetch_fn=_ok_fetch_fn(), dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger, gate_env_fn=lambda: {"ok": True},
            today_iso_fn=lambda: DATE_ISO, now_hhmm_fn=lambda: "17:30"))

    with tmp_out_dir() as out:
        args = cli._parse_args(["eod", "--from", DATE_ISO, "--to", DATE_ISO, "--out", out,
                                 "--pace", "0", "--dry-run"])
        _check_one("range", lambda ledger: cli.eod_dispatch(
            args, {}, fetch_fn=_ok_fetch_fn(), dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger, is_trading_day_fn=lambda d: True))

    if bad:
        return False, "; ".join(bad)
    return True, "the ledger closes exactly once on every eod exit path exercised"


# ------------------------------------------------------------------------------------------- (10) holiday no-op, no fetch

def g_eod_holiday_noop():
    """--today on a gate-closed day exits 0 with ZERO fetch calls -- the gate decision is made
    BEFORE run_today ever calls fetch_fn."""
    bad = []
    fetch_fn = _ok_fetch_fn()
    ledger = _FakeLedger()

    import core.trading_calendar_gate as _gate_mod

    def _closed_gate(log=None):
        code = log.exit_with_reason("HOLIDAY_GATE") if log is not None else 0
        raise SystemExit(code)

    with patched_attr(_gate_mod, "assert_trading_day_or_exit", _closed_gate):
        rc = cli.eod_dispatch(
            cli._parse_args(["eod", "--today"]), {}, fetch_fn=fetch_fn, dsn="postgresql://u:p@h/db",
            ledger_factory=lambda **kw: ledger, gate_env_fn=lambda: {"ok": True},
            today_iso_fn=lambda: DATE_ISO, now_hhmm_fn=lambda: "17:30")

    if rc != 0:
        bad.append("a gate-closed --today returned rc=%r, want 0" % rc)
    if fetch_fn.calls:
        bad.append("a fetch was made on a gate-closed day: %r" % fetch_fn.calls)
    if len(ledger.closes) != 1:
        bad.append("ledger closed %d time(s) on the holiday path, want exactly 1 (%r)" % (len(ledger.closes), ledger.closes))

    if bad:
        return False, "; ".join(bad)
    return True, "a holiday is exit 0 with zero fetch calls and exactly one ledger close"


# ------------------------------------------------------------------------------------------- (11) explicit casts (E4 hotfix)

_LIT_CAST_RE = re.compile(r"(?:'(?:[^']|'')*'|NULL)::(\w+)")


def g_eod_explicit_casts():
    """E4 hotfix item 1: every value in the generated upsert -- including a bare NULL -- carries
    an explicit ::type cast, and that type matches eod_ddl.COLUMN_TYPES (derived independently
    here from eod_ddl's own column list, never from render_upsert's output -- EOD-CAST-REMOVED).
    Checked against BOTH fixtures (NSE/NIFTY, BSE/SENSEX), and against a row with one blank field
    (FininstrmActlXpryDt -- NSE sometimes leaves this empty) so the NULL-cast path is actually
    exercised, not just the common non-null one."""
    bad = []
    n_cols = len(eod_ddl.COLUMNS)

    nifty_rows_blank = _nifty_rows()
    nifty_rows_blank[0] = dict(nifty_rows_blank[0], FininstrmActlXpryDt="")
    cases = [
        ("NSE/NIFTY", "NSE", "NIFTY", _make_fetch_fn(nse_result=(200, _nse_zip_bytes(_csv_text(nifty_rows_blank))))),
        ("BSE/SENSEX", "BSE", "SENSEX", _make_fetch_fn(bse_result=(200, _csv_text(_sensex_rows()).encode("utf-8")))),
    ]
    for label, exchange, symbol, fetch_fn in cases:
        result = eod_mod.process_exchange(exchange, symbol, DATE_ISO, fetch_fn=fetch_fn)
        if result["status"] != "ok":
            bad.append("%s: test setup status=%r (%r)" % (label, result["status"], result.get("reason")))
            continue
        rows = result["rows"]
        script = eod_mod.render_upsert(rows)
        casts = _LIT_CAST_RE.findall(script)
        want_n = len(rows) * n_cols
        if len(casts) != want_n:
            bad.append("%s: found %d cast value(s) in the script, want %d = %d row(s) x %d column(s) "
                       "-- a value is missing its cast (EOD-CAST-REMOVED)" % (label, len(casts), want_n, len(rows), n_cols))
            continue
        for i, cast_ty in enumerate(casts):
            col = eod_ddl.COLUMNS[i % n_cols]
            want_ty = eod_ddl.COLUMN_TYPES[col]
            if cast_ty != want_ty:
                bad.append("%s value #%d (column %s) cast as ::%s, want ::%s (EOD-CAST-REMOVED)"
                           % (label, i, col, cast_ty, want_ty))

    if "NULL::date" not in eod_mod.render_upsert(
        eod_mod.process_exchange("NSE", "NIFTY", DATE_ISO, fetch_fn=cases[0][3])["rows"]):
        bad.append("test setup error: the blanked FininstrmActlXpryDt row never produced a NULL::date "
                   "value -- the NULL-cast path was never actually exercised")

    if bad:
        return False, "; ".join(bad)
    return True, "every value in both fixtures' generated upserts, including one NULL, carries the exact cast eod_ddl names for its column"


# ------------------------------------------------------------------------------------------- (12) write failure handled, not a traceback (E4 hotfix)

def g_eod_write_failure_handled():
    """E4 hotfix item 2: a send/read failure (classified via SQLSTATE, never raw stderr text)
    exits 2 with reason "other:42804" and closes the ledger EXACTLY once -- never an uncaught
    traceback out of cli.eod_dispatch (EOD-WRITEFAIL-TRACEBACK)."""
    bad = []
    from services.futoi import live as live_mod

    def failing_run_psql(argv, child_env, script_text, timeout=60):
        return _FakeProc(3, b"", b"ERROR:  42804\n")

    ledger = _FakeLedger()
    with tmp_out_dir() as out:
        args = cli._parse_args(["eod", "--date", DATE_ISO, "--out", out])
        try:
            with patched_attr(live_mod, "_run_psql", failing_run_psql):
                rc = cli.eod_dispatch(args, {}, fetch_fn=_ok_fetch_fn(), dsn="postgresql://u:p@h/db",
                                       ledger_factory=lambda **kw: ledger)
        except Exception as exc:  # noqa: BLE001 -- an uncaught exception here IS the defect
            return False, ("cli.eod_dispatch raised %s: %s instead of returning an exit code "
                           "(EOD-WRITEFAIL-TRACEBACK)" % (type(exc).__name__, exc))

    if rc != 2:
        bad.append("rc=%r, want 2 (EOD-WRITEFAIL-TRACEBACK)" % rc)
    if len(ledger.closes) != 1:
        bad.append("ledger closed %d time(s), want exactly 1 (%r)" % (len(ledger.closes), ledger.closes))
    else:
        close = ledger.closes[0]
        if close[0] != "exit_with_reason" or close[1] != "DATA_ERROR" or close[2] != 2:
            bad.append("ledger close was %r, want ('exit_with_reason', 'DATA_ERROR', 2, ...)" % (close,))
        msg = (close[3] if len(close) > 3 else {}).get("error_message") or ""
        if "other:42804" not in msg:
            bad.append("ledger error_message=%r, want it to contain 'other:42804'" % msg)
        if "ERROR" in msg or "stdin" in msg:
            bad.append("ledger error_message=%r leaked raw psql stderr text, want ONLY the classified "
                       "category:SQLSTATE reason" % msg)

    with patched_attr(live_mod, "_run_psql", failing_run_psql):
        results = eod_mod.run_date(DATE_ISO, fetch_fn=_ok_fetch_fn(), dsn="postgresql://u:p@h/db")
    for symbol in ("NIFTY", "SENSEX"):
        r = results.get(symbol, {})
        if r.get("status") != "write_failed" or r.get("reason") != "other:42804":
            bad.append("run_date's %s result=%r, want status=write_failed reason='other:42804'" % (symbol, r))

    if bad:
        return False, "; ".join(bad)
    return True, "a write failure is classified (other:42804), exits 2, closes the ledger exactly once, and never raises"


# ------------------------------------------------------------------------------------------- (13-15) ledger label on a partial run (R5-B)

def _ok_run_psql(argv, child_env, script_text, timeout=60):
    """A psql that succeeds and does nothing. No network, no database, no credential file -- the
    same seam g_eod_pw_in_argv already patches, with rc 0 instead of rc 3."""
    return _FakeProc(0, b"", b"")


def _notpub_nse_ok_bse():
    """NSE/NIFTY 404 -> not_published; BSE/SENSEX a valid bhavcopy -> ok."""
    return _make_fetch_fn(nse_result=(404, b""),
                          bse_result=(200, _csv_text(_sensex_rows()).encode("utf-8")))


def _run_date_dispatch(ledger, fetch_fn, extra_argv=(), run_psql=_ok_run_psql):
    """One `eod --date` dispatch against the injected fetch_fn, with live._run_psql replaced. An
    --out is ALWAYS passed: a successful BSE fetch persists its bytes, and out_root=None would
    write them under eod.DEFAULT_OUT_ROOT, outside the temp directory."""
    from services.futoi import live as live_mod
    with tmp_out_dir() as out:
        args = cli._parse_args(["eod", "--date", DATE_ISO, "--out", out] + list(extra_argv))
        with patched_attr(live_mod, "_run_psql", run_psql):
            return cli.eod_dispatch(args, {}, fetch_fn=fetch_fn, dsn="postgresql://u:p@h/db",
                                     ledger_factory=lambda **kw: ledger)


def _one_close(label, ledger, bad):
    if len(ledger.closes) != 1:
        bad.append("%s: ledger closed %d time(s), want exactly 1 (%r)"
                   % (label, len(ledger.closes), ledger.closes))
        return None
    return ledger.closes[0]


def _notes_of(close):
    return (close[-1] or {}).get("notes") or ""


def g_eod_ledger_partial():
    """R5-B item 1 case (a): a run in which ONE exchange's rows were actually written and the other
    is merely not published yet closes the ledger SUCCESS (`complete`) with notes naming both
    sides -- NOT SKIPPED_NO_INPUT, which asserts the run did nothing. rc stays 0 (NIFTY is waiting;
    nothing needs a human) and the ledger still closes exactly once.
    Mutant EOD-WRITING-RUN-AS-SKIPPED: case (a) reverted to the SKIPPED_NO_INPUT close."""
    bad = []
    ledger = _FakeLedger()
    rc = _run_date_dispatch(ledger, _notpub_nse_ok_bse())

    if rc != 0:
        bad.append("rc=%r, want 0 (a not-yet-published NIFTY before any final-after is 'waiting')" % rc)
    close = _one_close("partial", ledger, bad)
    if close is not None:
        if close[0] != "complete":
            bad.append("ledger closed as %r, want ('complete', ...) -> exit_reason SUCCESS "
                       "(EOD-WRITING-RUN-AS-SKIPPED)" % (close,))
        notes = _notes_of(close)
        if "NIFTY" not in notes or "waiting" not in notes:
            bad.append("notes=%r does not name NIFTY as waiting (EOD-WRITING-RUN-AS-SKIPPED)" % notes)
        if "SENSEX" not in notes or "wrote" not in notes:
            bad.append("notes=%r does not name SENSEX as written (EOD-WRITING-RUN-AS-SKIPPED)" % notes)

    if bad:
        return False, "; ".join(bad)
    return True, ("a run that wrote SENSEX while NIFTY is unpublished closes SUCCESS once, with "
                  "notes naming NIFTY waiting and SENSEX written, rc 0")


def g_eod_ledger_nothing_written():
    """R5-B item 1 case (b), UNCHANGED behaviour: when NOTHING was written, a not_published day is
    still SKIPPED_NO_INPUT with notes "waiting". Paired with its own discrimination control -- the
    identical dispatch in which one exchange WAS written must NOT close SKIPPED_NO_INPUT, otherwise
    this guard would read the same verdict for a run that did nothing and a run that wrote half the
    day, and so could not fail for the reason it names (rule 0)."""
    bad = []
    ledger = _FakeLedger()
    rc = _run_date_dispatch(ledger, _make_fetch_fn(nse_result=(404, b""), bse_result=(404, b"")))

    if rc != 0:
        bad.append("both not_published, before final-after: rc=%r, want 0" % rc)
    close = _one_close("nothing-written", ledger, bad)
    if close is not None:
        if close[0] != "exit_with_reason" or close[1] != "SKIPPED_NO_INPUT" or close[2] != 0:
            bad.append("ledger closed as %r, want ('exit_with_reason', 'SKIPPED_NO_INPUT', 0, ...)"
                       % (close,))
        elif _notes_of(close) != "waiting":
            bad.append("notes=%r, want 'waiting'" % _notes_of(close))

    # control: one exchange written -> NOT SKIPPED_NO_INPUT. Without this, "nothing written reads
    # SKIPPED_NO_INPUT" is satisfied by an implementation that reads SKIPPED_NO_INPUT always.
    ledger_ctl = _FakeLedger()
    _run_date_dispatch(ledger_ctl, _notpub_nse_ok_bse())
    close_ctl = _one_close("nothing-written control", ledger_ctl, bad)
    if close_ctl is not None and close_ctl[0] == "exit_with_reason" and close_ctl[1] == "SKIPPED_NO_INPUT":
        bad.append("control: a run that DID write SENSEX also closed SKIPPED_NO_INPUT (%r) -- "
                   "'nothing written' is indistinguishable from 'something written'" % (close_ctl,))

    if bad:
        return False, "; ".join(bad)
    return True, ("nothing written + not_published is SKIPPED_NO_INPUT 'waiting'; the same day with "
                  "one exchange written is not")


def g_eod_ledger_dryrun():
    """R5-B item 1: a DRY RUN is not a write. --dry-run leaves write_rc "skipped", so a day with one
    ok-but-skipped exchange and one not_published exchange is still SKIPPED_NO_INPUT. Paired with
    its own control -- the identical dispatch WITHOUT --dry-run must close SUCCESS, otherwise this
    guard cannot tell "skipped does not count" from "nothing ever counts".
    Mutant EOD-DRYRUN-COUNTS-AS-WRITE: `written` stops requiring write_rc == "sent"."""
    bad = []
    ledger = _FakeLedger()
    rc = _run_date_dispatch(ledger, _notpub_nse_ok_bse(), extra_argv=["--dry-run"])

    if rc != 0:
        bad.append("--dry-run with one not_published exchange: rc=%r, want 0" % rc)
    close = _one_close("dry-run", ledger, bad)
    if close is not None:
        if close[0] != "exit_with_reason" or close[1] != "SKIPPED_NO_INPUT" or close[2] != 0:
            bad.append("--dry-run closed the ledger as %r, want ('exit_with_reason', "
                       "'SKIPPED_NO_INPUT', 0, ...) -- a dry run is not a write "
                       "(EOD-DRYRUN-COUNTS-AS-WRITE)" % (close,))
        elif _notes_of(close) != "waiting":
            bad.append("--dry-run notes=%r, want 'waiting' (EOD-DRYRUN-COUNTS-AS-WRITE)" % _notes_of(close))

    # control: the SAME day WITHOUT --dry-run does send, and closes SUCCESS.
    ledger_ctl = _FakeLedger()
    _run_date_dispatch(ledger_ctl, _notpub_nse_ok_bse())
    close_ctl = _one_close("dry-run control", ledger_ctl, bad)
    if close_ctl is not None and close_ctl[0] != "complete":
        bad.append("control: the same day WITHOUT --dry-run closed as %r, want ('complete', ...) -- "
                   "the dry-run assertion above is vacuous unless a real write differs" % (close_ctl,))

    if bad:
        return False, "; ".join(bad)
    return True, "--dry-run's skipped write is not counted as a write; the same day without it is"


def g_eod_ledger_final_partial():
    """R5-B item 1 case (c): at/after --final-after, a still-unpublished exchange is
    DEPENDENCY_MISSING with exit_code 2 and error_message "not_published" (unchanged) -- but when
    the OTHER exchange was written in this same run, the close now also carries notes naming it.
    Mutant EOD-FINAL-PARTIAL-AS-SUCCESS: the final-after branch closes SUCCESS when anything was
    written, hiding a file that never showed up."""
    bad = []
    from services.futoi import live as live_mod

    def not_loaded(dsn, date_iso, base_env=None):
        return {"NIFTY": None, "SENSEX": None}

    ledger = _FakeLedger()
    import core.trading_calendar_gate as _gate_mod
    with tmp_out_dir() as out:
        with patched_attr(_gate_mod, "assert_trading_day_or_exit", lambda log=None: None), \
             patched_attr(live_mod, "_run_psql", _ok_run_psql):
            rc = cli.eod_dispatch(
                cli._parse_args(["eod", "--today", "--final-after", "20:00", "--out", out]), {},
                fetch_fn=_notpub_nse_ok_bse(), dsn="postgresql://u:p@h/db",
                ledger_factory=lambda **kw: ledger, gate_env_fn=lambda: {"ok": True},
                today_iso_fn=lambda: DATE_ISO, now_hhmm_fn=lambda: "20:05",
                read_loaded_shas_fn=not_loaded)

    if rc != 2:
        bad.append("NIFTY still unpublished at 20:05 with --final-after 20:00: rc=%r, want 2 "
                   "(EOD-FINAL-PARTIAL-AS-SUCCESS)" % rc)
    close = _one_close("final-partial", ledger, bad)
    if close is not None:
        if close[0] != "exit_with_reason" or close[1] != "DEPENDENCY_MISSING" or close[2] != 2:
            bad.append("ledger closed as %r, want ('exit_with_reason', 'DEPENDENCY_MISSING', 2, ...) "
                       "(EOD-FINAL-PARTIAL-AS-SUCCESS)" % (close,))
        else:
            kw = close[-1] or {}
            if (kw.get("error_message") or "") != "not_published":
                bad.append("error_message=%r, want 'not_published'" % kw.get("error_message"))
            notes = kw.get("notes") or ""
            if "SENSEX" not in notes or "wrote" not in notes:
                bad.append("notes=%r does not name SENSEX as written" % notes)

    if bad:
        return False, "; ".join(bad)
    return True, ("a final-after partial is DEPENDENCY_MISSING/2/not_published, with notes naming "
                  "SENSEX as written")


# ------------------------------------------------------------------------------------------- main

GUARDS = [
    ("eod-parse-values", g_eod_parse_values),
    ("eod-exclusions", g_eod_exclusions),
    ("eod-refusals", g_eod_refusals),
    ("eod-not-published", g_eod_not_published),
    ("eod-today-noop", g_eod_today_noop),
    ("eod-final-after", g_eod_final_after),
    ("eod-pw-in-argv", g_eod_pw_in_argv),
    ("eod-upsert-shape", g_eod_upsert_shape),
    ("eod-ledger-lifecycle", g_eod_ledger_lifecycle),
    ("eod-holiday-noop", g_eod_holiday_noop),
    ("eod-explicit-casts", g_eod_explicit_casts),
    ("eod-write-failure-handled", g_eod_write_failure_handled),
    ("eod-ledger-partial", g_eod_ledger_partial),
    ("eod-ledger-nothing-written", g_eod_ledger_nothing_written),
    ("eod-ledger-dryrun", g_eod_ledger_dryrun),
    ("eod-ledger-final-partial", g_eod_ledger_final_partial),
]


def main(argv=None):
    ok_n = 0
    for name, fn in GUARDS:
        try:
            ok, msg = fn()
        except Exception as exc:  # noqa: BLE001 -- a crash is a FAIL, never silent
            ok, msg = False, "%s: %s" % (type(exc).__name__, exc)
            traceback.print_exc()
        print("GUARD %-24s %s %s" % (name, "PASS" if ok else "FAIL", msg))
        ok_n += 1 if ok else 0
    total = len(GUARDS)
    print("FUTOI EOD GUARDS %s (%d/%d)" % ("PASS" if ok_n == total else "FAIL", ok_n, total))
    return 0 if ok_n == total else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
