#!/usr/bin/env python3
"""FX-68 (TD-FOI3-NEW-1; engine ruling 31 Dec 2026 20:47 IST): the daily scrip-master reload.

The contract table public.dhan_scripmaster reloaded only on the 1st and 15th, so after each monthly expiry
the third future was missing until the next reload (NIFTY March, 30 and 31 Dec 2026, by the futures lane's
reading). Ruled: reload every weekday at 07:00 IST, and
  a. a script_execution_log row for every run, failed runs too;
  b. a failed run alerts through bin/eod_alert.sh (the cron line's `||`), so it must exit non-zero;
  c. a refused or cut-off load leaves the old table as it was.

The live table changes only through the swap RPC, so "left as it was" means: no swap RPC call and no
write request to the live table. Offline: requests and the ledger are replaced; no network, no database.

What each cell would catch (CLAUDE.md rule 0):
  R1 the contract gate refuses a stale CSV: no write of any kind, exit 1, ledger DATA_ERROR     -- red on main
  R2 a staging insert fails at the second chunk: no swap, live untouched, exit 1, DATA_ERROR    -- red on main
  R3 the staging count differs from the rows loaded: no swap, exit 1, DATA_ERROR                 -- red on main
  R4 the download is cut off (fewer bytes than Content-Length): refused before any write, exit 1 -- red on main
  R5 a good run: one swap, exit 0, ledger SUCCESS with the live count recorded as written         -- red on main
  R6 after the swap the live count differs from the rows loaded: exit 1, DATA_ERROR (it was a
     WARN that exited 0, so no alert could fire)                                                 -- red on main
  R7 an unexpected error (the fetch raises): exit 1, and the ledger row is closed, not left RUNNING
                                                                                                 -- red on main
  R8 a dry run writes nothing, exits 0, ledger DRY_RUN                                           -- red on main
Engine review of #226, 1 Jan 2027 13:27 IST (R9-R11 red on e99555e; R12-R14 pass there and guard the
floor against refusing a good load):
  R9  a good reply that Dhan sends gzip-compressed (Content-Length counts the packed bytes, requests
      unpacks the body) is accepted, not refused as cut off
  R10 the fetch asks for the file uncompressed (Accept-Encoding: identity)
  R11 a file with fewer than 80 % of the rows now in the live table (here 79.0 %) is refused before
      any write -- the guard for a cut-off file that carries no Content-Length
  R12 exactly 80 % is accepted
  R13 an empty live table is accepted
  R14 --force loads the 79 % file
Run: python3 tests/test_reload_dhan_scripmaster.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import gzip
import importlib.util
import io
import os
import sys
import tempfile
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda *a, **k: None)
os.environ["SUPABASE_URL"] = "https://x.invalid"
os.environ["SUPABASE_SERVICE_ROLE_KEY"] = "test-not-a-key"
os.environ.pop("DHAN_SCRIPMASTER_CSV", None)
os.environ.pop("DHAN_SCRIPMASTER_URL", None)

spec = importlib.util.spec_from_file_location("reload_dhan_scripmaster", REPO / "reload_dhan_scripmaster.py")

HEAD = "SECURITY_ID,EXCH_ID,SEGMENT,INSTRUMENT,UNDERLYING_SYMBOL,SM_EXPIRY_DATE,LOT_UNITS\n"


def csv_text(expiry, n_rows):
    rows = []
    for i in range(n_rows):
        sym = "NIFTY" if i % 2 == 0 else "SENSEX"
        inst = "FUTIDX" if i % 4 < 2 else "OPTIDX"
        rows.append(f"{1000 + i},NSE,D,{inst},{sym},{expiry},65")
    return HEAD + "\n".join(rows) + "\n"


GOOD = csv_text("2099-12-30", 2500)    # 3 chunks of 1000
STALE = csv_text("2020-01-30", 2500)


class Resp:
    def __init__(self, status=200, content=b"", headers=None, body=None):
        self.status_code, self.content, self.headers, self._b = status, content, headers or {}, body
        self.text = str(body)

    def json(self):
        return self._b


class Net:
    """Records every request. Staging count is the rows posted unless overridden."""

    def __init__(self, csv, fail_chunk=None, staged_override=None, live_override=None, cut=False,
                 fetch_raises=False, live=2500, gzipped=False, no_length=False):
        self.calls, self.staged, self.live = [], 0, live
        self.gzipped, self.no_length, self.fetch_headers = gzipped, no_length, None
        self.csv, self.fail_chunk, self.cut, self.fetch_raises = csv.encode(), fail_chunk, cut, fetch_raises
        self.staged_override, self.live_override = staged_override, live_override
        self.chunks = 0

    def get(self, url, headers=None, params=None, timeout=None, **k):
        self.calls.append(("GET", url))
        if "/rest/v1/" not in url:
            self.fetch_headers = dict(headers or {})
            if self.fetch_raises:
                raise ConnectionError("no route to host")
            body = self.csv[: len(self.csv) // 2] if self.cut else self.csv
            if self.gzipped:
                return Resp(200, body, {"Content-Length": str(len(gzip.compress(self.csv))),
                                        "Content-Encoding": "gzip"})
            if self.no_length:
                return Resp(200, body, {})
            return Resp(200, body, {"Content-Length": str(len(self.csv))})
        n = self.staged if url.endswith("_staging") else self.live
        if url.endswith("_staging") and self.staged_override is not None:
            n = self.staged_override
        return Resp(200, b"", {"Content-Range": f"0-0/{n}"})

    def post(self, url, headers=None, json=None, timeout=None, **k):
        self.calls.append(("POST", url))
        if "/rpc/" in url:
            self.live = self.staged if self.live_override is None else self.live_override
            return Resp(200, body=self.staged)
        self.chunks += 1
        if self.fail_chunk == self.chunks:
            return Resp(503, body="upstream cut")
        self.staged += len(json)
        return Resp(201, body=None)

    def delete(self, url, headers=None, params=None, timeout=None, **k):
        self.calls.append(("DELETE", url))
        self.staged = 0
        return Resp(204)

    def live_touched(self):
        return [c for c in self.calls if "/rpc/" in c[1] or
                (c[0] != "GET" and c[1].endswith("/rest/v1/dhan_scripmaster"))]

    def writes(self):
        return [c for c in self.calls if c[0] != "GET"]


class Ledger:
    def __init__(self):
        self.ends, self.written = [], {}

    def record_write(self, table, n):
        self.written[table] = self.written.get(table, 0) + n

    def complete(self, notes=None):
        self.ends.append(("COMPLETE", 0))
        return 0

    def exit_with_reason(self, reason, exit_code=0, notes=None, error_message=None):
        self.ends.append((reason, exit_code))
        return exit_code


def run(net, apply=True, force=False):
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.requests = types.SimpleNamespace(get=net.get, post=net.post, delete=net.delete)
    led = Ledger()
    argv = (["--apply"] if apply else []) + (["--force"] if force else [])
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = m.main(argv, log_factory=lambda dry_run: led)
        except SystemExit as e:
            code = e.code
    return code, led, out.getvalue()


results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


def r1():
    net = Net(STALE)
    code, led, _ = run(net)
    assert net.writes() == [], net.writes()
    assert code == 1 and led.ends == [("DATA_ERROR", 1)], (code, led.ends)


def r2():
    net = Net(GOOD, fail_chunk=2)
    code, led, _ = run(net)
    assert net.live_touched() == [], net.live_touched()
    assert code == 1 and led.ends == [("DATA_ERROR", 1)], (code, led.ends)


def r3():
    net = Net(GOOD, staged_override=2499)
    code, led, _ = run(net)
    assert net.live_touched() == [], net.live_touched()
    assert code == 1 and led.ends == [("DATA_ERROR", 1)], (code, led.ends)


def r4():
    net = Net(GOOD, cut=True)
    code, led, _ = run(net)
    assert net.writes() == [], net.writes()
    assert code == 1 and led.ends == [("DATA_ERROR", 1)], (code, led.ends)


def r5():
    net = Net(GOOD)
    code, led, _ = run(net)
    assert len([c for c in net.calls if "/rpc/" in c[1]]) == 1, net.calls
    assert code == 0 and led.ends == [("COMPLETE", 0)], (code, led.ends)
    assert led.written == {"dhan_scripmaster": 2500}, led.written


def r6():
    net = Net(GOOD, live_override=2400)
    code, led, _ = run(net)
    assert code == 1 and led.ends == [("DATA_ERROR", 1)], (code, led.ends)


def r7():
    net = Net(GOOD, fetch_raises=True)
    code, led, _ = run(net)
    assert code == 1 and len(led.ends) == 1 and led.ends[0][1] == 1, (code, led.ends)
    assert net.writes() == [], net.writes()


def r8():
    net = Net(GOOD)
    code, led, _ = run(net, apply=False)
    assert net.writes() == [] and code == 0 and led.ends == [("COMPLETE", 0)], (net.writes(), code, led.ends)


def r9():
    net = Net(GOOD, gzipped=True)
    code, led, out = run(net)
    assert code == 0 and led.ends == [("COMPLETE", 0)], (code, led.ends, out[-300:])


def r10():
    net = Net(GOOD)
    run(net)
    h = {k.lower(): v for k, v in (net.fetch_headers or {}).items()}
    assert h.get("accept-encoding") == "identity", net.fetch_headers


def r11():
    net = Net(GOOD, live=3165)           # 2500 / 3165 = 78.99 %
    code, led, _ = run(net)
    assert net.writes() == [], net.writes()
    assert code == 1 and led.ends == [("DATA_ERROR", 1)], (code, led.ends)


def r12():
    net = Net(GOOD, live=3125)           # 2500 / 3125 = 80.00 %
    code, led, _ = run(net)
    assert code == 0 and led.ends == [("COMPLETE", 0)], (code, led.ends)


def r13():
    net = Net(GOOD, live=0)
    code, led, _ = run(net)
    assert code == 0 and led.ends == [("COMPLETE", 0)], (code, led.ends)


def r14():
    net = Net(GOOD, live=3165)
    code, led, _ = run(net, force=True)
    assert code == 0 and led.ends == [("COMPLETE", 0)], (code, led.ends)


for n, f in [("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7), ("R8", r8),
             ("R9", r9), ("R10", r10), ("R11", r11), ("R12", r12), ("R13", r13), ("R14", r14)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:160]}")
if bad:
    print(f"SCRIPMASTER RELOAD FAIL ({len(bad)})")
    sys.exit(1)
print(f"SCRIPMASTER RELOAD PASS ({len(results)}/{len(results)})")
