#!/usr/bin/env python3
"""FX-67 part 2 (engine ruling 31 Dec 2026): the four remaining per-symbol lot-size tables.

merdian_trade_logger.py, merdian_exit_monitor.py and merdian_signal_dashboard.py each held
{'NIFTY': 65, 'SENSEX': 20} with 65 as the fallback; merdian_order_placer.py held
{'NIFTY': 75, 'SENSEX': 20} as the fallback when the Dhan scrip master gave no lot size. SENSEX
contracts expiring after 31 Dec 2026 are 25 units. Each now takes the size from
merdian_utils.lot_size_for(symbol, expiry), and an unknown size is said, never guessed.

Offline: supabase and dotenv are replaced by stubs before import (no .env is read, no database
is reached); the order placer reads a scrip master written by the test to a temporary file.

What each cell would catch (CLAUDE.md rule 0):
  C1 trade logger close_trade: a SENSEX trade expiring 7 Jan 2027 books P&L at 25 units  -- red on main (20)
  C2 close_trade on a trade with no expiry (trade_log.expiry_date is nullable, read 31 Dec 2026
     20:37 IST): the close is recorded -- exit price, exit time, status CLOSED -- with pnl empty
     and "lot size unknown" in the notes; exit_alerts FIRED; capital_tracker NOT written; returns
     None                                                                       -- red on main (65)
  C3 exit monitor: Deployed for a SENSEX 7 Jan trade is at 25 units, in the console and
     the Telegram text                                                                    -- red on main (20)
  C4 exit monitor with no trade row still fires the alert, and says the deployed amount is
     unknown instead of INR 0                                                             -- red on main
  C5 dashboard build(): lot size, lot cost and deployed for a SENSEX 7 Jan signal at 25   -- red on main (20)
  C6 dashboard build() with no expiry: no lot cost and no deployed, no exception          -- red on main
  C7 order placer find_security: the size is the scrip master's SEM_LOT_UNITS (25); with
     the column blank it refuses (raises), never a fallback figure                        -- red on main (75/20)
  C8 none of the four modules still defines or imports LOT_SIZE                           -- red on main
  Engine ruling 31 Dec 2026 20:09 IST, the order placer against lot_size_for (C10-C13 red on 09dc703):
  C9  an opening BUY where SEM_LOT_UNITS (25) equals lot_size_for (25) is sent, quantity lots x 25
      (passes on 09dc703; guards against the check refusing a good order)
  C10 an opening BUY where SEM_LOT_UNITS (20) differs from lot_size_for (25) is refused naming both;
      nothing is sent
  C11 a square-off SELL with the same difference is sent at SEM_LOT_UNITS (20), with a warning
      naming both
  C12 an opening BUY of a contract lot_size_for does not know is refused; nothing is sent
  C13 a square-off SELL of such a contract is sent at SEM_LOT_UNITS, with a warning
  Engine ruling 20:09 IST (a), the logger (red on 65c7b2c, which refused the close):
  C14 the CLI close of a trade with no expiry says the P&L was not computed and capital_tracker
      was NOT updated
  C15 the dashboard's /close_trade answer says the same when no P&L comes back
Run: python3 tests/test_lot_size_consumers.py   (exit 0 PASS, 1 FAIL)
"""
import ast
import contextlib
import importlib
import io
import os
import sys
import tempfile
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

MODULES = ["merdian_trade_logger", "merdian_exit_monitor", "merdian_signal_dashboard", "merdian_order_placer"]


# ---- stubs: no .env, no database ---------------------------------------------------------------
class Q:
    def __init__(self, db, table):
        self.db, self.table, self.op, self.payload = db, table, "select", None

    def select(self, *a, **k):
        return self

    def eq(self, *a, **k):
        return self

    def order(self, *a, **k):
        return self

    def limit(self, *a, **k):
        return self

    def update(self, payload):
        self.op, self.payload = "update", payload
        return self

    def insert(self, payload):
        self.op, self.payload = "insert", payload
        return self

    def execute(self):
        if self.op != "select":
            self.db.writes.append((self.table, self.op, self.payload))
            return types.SimpleNamespace(data=[dict(self.payload or {}, id="t-1")])
        return types.SimpleNamespace(data=list(self.db.rows.get(self.table, [])))


class DB:
    def __init__(self):
        self.rows, self.writes = {}, []

    def table(self, name):
        return Q(self, name)


FAKE = DB()
sys.modules["supabase"] = types.SimpleNamespace(create_client=lambda *a, **k: FAKE)
sys.modules["dotenv"] = types.SimpleNamespace(load_dotenv=lambda *a, **k: None)
sys.modules["generate_pine_overlay"] = types.SimpleNamespace(generate_pine_content=lambda *a, **k: "")
os.environ.setdefault("SUPABASE_URL", "https://x.invalid")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "test-not-a-key")


def load(name):
    sys.modules.pop(name, None)
    with contextlib.redirect_stdout(io.StringIO()):
        return importlib.import_module(name)


def reset(rows=None):
    FAKE.rows, FAKE.writes = dict(rows or {}), []


def unknown_lot_size():
    return getattr(importlib.import_module("merdian_utils"), "UnknownLotSize", None)


results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


SENSEX_JAN = {"id": "t-1", "symbol": "SENSEX", "lots": 2, "entry_price": 100.0,
              "expiry_date": "2027-01-07", "strike": 85000, "option_type": "CE"}


def c1():
    tl = load("merdian_trade_logger")
    reset({"trade_log": [SENSEX_JAN], "capital_tracker": []})
    pnl = tl.close_trade("t-1", 110.0)
    assert pnl == 10.0 * 2 * 25, pnl
    booked = [p for t, op, p in FAKE.writes if t == "trade_log" and op == "update"]
    assert booked and booked[0]["pnl"] == 500.0, booked


def c2():
    tl = load("merdian_trade_logger")
    reset({"trade_log": [dict(SENSEX_JAN, expiry_date=None, notes="Manual entry.")],
           "capital_tracker": [{"capital": 1_000_000}]})
    got = tl.close_trade("t-1", 110.0)
    assert got is None, got
    rows = [p for t, op, p in FAKE.writes if t == "trade_log" and op == "update"]
    assert len(rows) == 1, FAKE.writes
    r = rows[0]
    assert r["exit_price"] == 110.0 and r["status"] == "CLOSED" and r.get("exit_ts"), r
    assert "pnl" in r and r["pnl"] is None, r
    assert "lot size unknown" in r.get("notes", "") and "Manual entry." in r.get("notes", ""), r
    assert [p for t, op, p in FAKE.writes if t == "exit_alerts"], FAKE.writes
    assert not [w for w in FAKE.writes if w[0] == "capital_tracker"], FAKE.writes


def c14():
    import builtins
    tl = load("merdian_trade_logger")
    trade = dict(SENSEX_JAN, expiry_date=None, notes="")
    reset({"trade_log": [trade], "capital_tracker": [{"capital": 1_000_000}]})
    tl.fetch_open_trades = lambda: [trade]
    old = builtins.input
    builtins.input = lambda *a: "110"
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            tl.cli_close_trade("t-1")
    finally:
        builtins.input = old
    text = out.getvalue()
    assert "not computed" in text.lower() and "capital_tracker NOT updated" in text, text


def c15():
    src = (REPO / "merdian_signal_dashboard.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    hits = [ast.get_source_segment(src, n) for n in ast.walk(tree)
            if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "pnl_str" for t in n.targets)]
    assert hits, "no pnl_str in the dashboard"
    assert any("capital not updated" in h for h in hits), hits


def fire(alert, trade_rows):
    em = load("merdian_exit_monitor")
    sent = []
    em.send_telegram = sent.append
    reset({"trade_log": trade_rows})
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        em.fire_alert(alert)
    return out.getvalue(), "".join(sent)


ALERT = {"id": "a-1", "trade_id": "t-1", "symbol": "SENSEX", "strike": 85000, "option_type": "CE",
         "lots": 2, "exit_ts": "2027-01-04T05:00:00+00:00"}


def c3():
    console, tg = fire(ALERT, [SENSEX_JAN])
    for text in (console, tg):
        assert "Deployed: INR 5,000" in text, text


def c4():
    console, tg = fire(dict(ALERT, trade_id=None), [])
    fired = [p for t, op, p in FAKE.writes if t == "exit_alerts" and op == "update"]
    assert fired and fired[0]["status"] == "FIRED", FAKE.writes
    for text in (console, tg):
        assert "Deployed: INR 0" not in text and "unknown" in text.lower(), text


def build(expiry):
    ds = load("merdian_signal_dashboard")
    sig = {"action": "BUY_CE", "trade_allowed": True, "confidence_score": 70, "ts": "2027-01-04T04:00:00+00:00",
           "atm_strike": 85000, "expiry_date": expiry, "dte": 3, "atm_iv_avg": 14.0,
           "ict_tier": "TIER1", "ict_lots_t1": 2}
    ds.fetch_signal = lambda s: sig
    ds.fetch_zone = lambda s: None
    ds.fetch_capital = lambda s: {"capital": 1_000_000}
    ds.fetch_spot = lambda s: {"spot": 85000.0}
    ds.fetch_premium = lambda *a: 100.0
    return ds.build("SENSEX")


def c5():
    d = build("2027-01-07")
    assert (d["lot_size"], d["lot_cost"], d["deployed"]) == (25, 2500.0, 5000.0), \
        (d.get("lot_size"), d.get("lot_cost"), d.get("deployed"))


def c6():
    d = build(None)
    assert d.get("lot_cost") is None and d.get("deployed") is None, (d.get("lot_cost"), d.get("deployed"))


HEAD = ("SEM_EXM_EXCH_ID,SEM_SEGMENT,SEM_INSTRUMENT_NAME,SEM_OPTION_TYPE,SEM_TRADING_SYMBOL,"
        "SEM_EXPIRY_DATE,SEM_STRIKE_PRICE,SEM_SMST_SECURITY_ID,SEM_LOT_UNITS\n")


def find(lot_units):
    op = load("merdian_order_placer")
    tmp = Path(tempfile.mkdtemp()) / "scrip.csv"
    tmp.write_text(HEAD + f"BSE,D,OPTIDX,CE,SENSEX-Jan2027-85000-CE,2027-01-07 14:30:00,85000.00000,123,{lot_units}\n")
    op.SCRIP_CACHE = tmp
    op.load_scrip_master = lambda force=False: []
    with contextlib.redirect_stdout(io.StringIO()):
        return op.find_security("SENSEX", 85000, "2027-01-07", "CE")


def c7():
    assert find("25.0")["lot_size"] == 25
    try:
        got = find("")
    except Exception:
        return
    raise AssertionError(f"no lot size in the scrip master, and find_security returned {got['lot_size']}")


def c8():
    bad = []
    for name in MODULES:
        tree = ast.parse((REPO / f"{name}.py").read_text(encoding="utf-8"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Name) and n.id == "LOT_SIZE":
                bad.append(f"{name}:{n.lineno}")
            if isinstance(n, ast.alias) and n.name == "LOT_SIZE":
                bad.append(f"{name} imports LOT_SIZE")
    assert bad == [], bad


class Posted:
    status_code = 200

    def json(self):
        return {"orderId": "o-1", "orderStatus": "TRANSIT"}


def order(lot_units, expiry, txn):
    op = load("merdian_order_placer")
    tmp = Path(tempfile.mkdtemp()) / "scrip.csv"
    tmp.write_text(HEAD + f"BSE,D,OPTIDX,CE,SENSEX-X-85000-CE,{expiry} 14:30:00,85000.00000,123,{lot_units}\n")
    op.SCRIP_CACHE = tmp
    op.load_scrip_master = lambda force=False: []
    sent = []
    op.requests.post = lambda url, headers=None, json=None, timeout=None: (sent.append(json), Posted())[1]
    out = io.StringIO()
    err = None
    with contextlib.redirect_stdout(out):
        try:
            op.place_order("SENSEX", 85000, expiry, "CE", 2, txn)
        except Exception as e:  # noqa: BLE001 -- the cell inspects it
            err = e
    return sent, out.getvalue(), err


def c9():
    sent, _, err = order("25", "2027-01-07", "BUY")
    assert err is None and len(sent) == 1 and sent[0]["quantity"] == 50, (err, sent)


def c10():
    sent, _, err = order("20", "2027-01-07", "BUY")
    assert sent == [] and err is not None, (sent, err)
    assert "20" in str(err) and "25" in str(err), str(err)


def c11():
    sent, log, err = order("20", "2027-01-07", "SELL")
    assert err is None and len(sent) == 1 and sent[0]["quantity"] == 40, (err, sent)
    warn = [l for l in log.splitlines() if "WARN" in l]
    assert warn and "20" in warn[0] and "25" in warn[0], log


def c12():
    sent, _, err = order("20", "2025-12-30", "BUY")
    assert sent == [] and err is not None, (sent, err)


def c13():
    sent, log, err = order("20", "2025-12-30", "SELL")
    assert err is None and len(sent) == 1 and sent[0]["quantity"] == 40, (err, sent)
    assert any("WARN" in l for l in log.splitlines()), log


for n, f in [("C1", c1), ("C2", c2), ("C3", c3), ("C4", c4), ("C5", c5), ("C6", c6), ("C7", c7), ("C8", c8),
             ("C9", c9), ("C10", c10), ("C11", c11), ("C12", c12), ("C13", c13),
             ("C14", c14), ("C15", c15)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:160]}")
if bad:
    print(f"LOT SIZE CONSUMERS FAIL ({len(bad)})")
    sys.exit(1)
print(f"LOT SIZE CONSUMERS PASS ({len(results)}/{len(results)})")
