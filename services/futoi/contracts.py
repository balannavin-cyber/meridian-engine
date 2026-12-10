"""The scripmaster resolver (plan section 6.2). Pure function over already-fetched rows -- the DB
fetch itself and the once-per-session property are the runner's concern (row_source), not this
module's. read_ro_credential is the ONLY function here that touches a file, and only to check its
mode before reading it (the merdian_ro-shaped credential, plan section 6.2 / bin/roq.sh:84-88)."""
from __future__ import annotations

import os
import stat

SELECT_COLUMNS = (
    "SECURITY_ID", "DISPLAY_NAME", "INSTRUMENT", "INSTRUMENT_TYPE", "UNDERLYING_SYMBOL",
    "SM_EXPIRY_DATE", "SEGMENT", "EXCH_ID", "LOT_SIZE",
)

_ALLOWED_MODES = (0o600, 0o400)

# The production row_source (services.futoi.runner) defaults to THIS when the caller injects none --
# the plan's own M2 measurement (futoi_stage1_writer_plan.md section 2), not a guess: NIFTY and
# SENSEX each hold exactly 2 live FUTIDX contracts as of 2026-11-28. A real cli.py always injects a
# row_source wired to a real merdian_ro connection; this fallback exists purely so that calling
# services.futoi.runner.run_day() directly (as every guard here does) never needs a database.
DEFAULT_SCRIPMASTER_ROWS = {
    "NIFTY": [
        {"EXCH_ID": "NSE", "INSTRUMENT": "FUTIDX", "INSTRUMENT_TYPE": "FUT", "LOT_SIZE": "65.0",
         "SECURITY_ID": "58875", "SM_EXPIRY_DATE": "2026-12-29"},
        {"EXCH_ID": "NSE", "INSTRUMENT": "FUTIDX", "INSTRUMENT_TYPE": "FUT", "LOT_SIZE": "65.0",
         "SECURITY_ID": "54749", "SM_EXPIRY_DATE": "2027-01-25"},
    ],
    "SENSEX": [
        {"EXCH_ID": "BSE", "INSTRUMENT": "FUTIDX", "INSTRUMENT_TYPE": "FUTIDX", "LOT_SIZE": "20.0",
         "SECURITY_ID": "1145756", "SM_EXPIRY_DATE": "2026-12-31"},
        {"EXCH_ID": "BSE", "INSTRUMENT": "FUTIDX", "INSTRUMENT_TYPE": "FUTIDX", "LOT_SIZE": "25.0",
         "SECURITY_ID": "1172959", "SM_EXPIRY_DATE": "2027-01-28"},
    ],
}


class CredentialModeRefused(Exception):
    """Raised by read_ro_credential when the file's POSIX mode is not 0600/0400."""


def read_ro_credential(path):
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode not in _ALLOWED_MODES:
        raise CredentialModeRefused(
            "refusing to read %s: mode 0o%o is not 600/400" % (path, mode))
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def resolve_from_rows(rows_by_symbol, today_iso):
    """{"NIFTY": [{"security_id","expiry_date","expiry_rank","lot_size","segment"}, ...], ...}.
    First 3 by ascending SM_EXPIRY_DATE (ISO strings sort correctly), SM_EXPIRY_DATE >= today_iso
    (plan: "today IST", never a naive local date). Fewer than 3: no substitution, no padding."""
    out = {}
    for symbol, rows in (rows_by_symbol or {}).items():
        eligible = [r for r in rows if r["SM_EXPIRY_DATE"] >= today_iso]
        eligible.sort(key=lambda r: r["SM_EXPIRY_DATE"])
        resolved = []
        for i, r in enumerate(eligible[:3], start=1):
            segment = "NSE_FNO" if r["EXCH_ID"] == "NSE" else "BSE_FNO"
            resolved.append({
                "security_id": r["SECURITY_ID"],
                "expiry_date": r["SM_EXPIRY_DATE"],
                "expiry_rank": i,
                "lot_size": int(float(r["LOT_SIZE"])),
                "segment": segment,
            })
        out[symbol] = resolved
    return out
