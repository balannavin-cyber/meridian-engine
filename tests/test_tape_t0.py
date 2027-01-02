#!/usr/bin/env python3
"""Tape T0 guards (docs/tape/T0_plan.md §8). Offline: no network, no credentials, no kiteconnect,
no boto3 -- FakeKite / FakeTicker / FakeS3 / ManualClock are injected.

  python3 tests/test_tape_t0.py [--root DIR] [--only GUARD]

--root runs the guards against another copy of the tree (tests/tape_mutants.py uses it).
Last line: "TAPE T0 PASS (12/12 guards, N/N unit checks)" or "TAPE T0 FAIL ...". Exit 0 / 1.
"""
import argparse
import ast
import base64
import gzip
import hashlib
import io
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import traceback
from datetime import date, datetime, timedelta

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap.add_argument("--only", default=None)
ARGS = ap.parse_args()
ROOT = os.path.abspath(ARGS.root)
sys.path.insert(0, ROOT)

DAY = "2026-11-02"          # a Monday
PREV = "2026-10-30"         # the Friday before
TMP = []


def tmpdir():
    d = tempfile.mkdtemp(prefix="tape_t0_")
    TMP.append(d)
    return d


# ======================================================================== fakes
class ManualClock:
    def __init__(self, ns):
        self.ns = ns

    def now_ns(self):
        return self.ns

    def sleep(self, s):
        self.ns += int(s * 1e9)

    def set(self, ns):
        self.ns = ns


def ist_ns(day, hms):
    from services.tape_runner import clock as clk
    return clk.ist_ns(day, hms)


def kite_naive(day, hms):
    """What kiteconnect's ticker produces: datetime.fromtimestamp(epoch) in the PROCESS zone."""
    return datetime.fromtimestamp(ist_ns(day, hms) // 10**9)


NIFTY_STRIKES = [22000 + 50 * i for i in range(121)]       # 22000 .. 28000
SENSEX_STRIKES = [70000 + 100 * i for i in range(201)]     # 70000 .. 90000
TOK = {}
# Ruled half-widths (listed strikes either side of ATM): NIFTY 20; SENSEX 25 from 2026-11-06 (ruling 2026-11-05,
# 15 before). Every window count below is derived from these, never written as a number.
RULED_HALF = {"NIFTY": 20, "SENSEX": 25}
WIN = {s: 2 * (2 * h + 1) for s, h in RULED_HALF.items()}     # option tokens at open: (2h+1) strikes x CE/PE
N_OPT = sum(WIN.values())
N_OPEN = 4 + N_OPT                                             # + index and future per symbol


def _instruments():
    nfo, bfo = [], []
    t = 10_000
    for name, seg, strikes, out in (("NIFTY", "NFO", NIFTY_STRIKES, nfo), ("SENSEX", "BFO", SENSEX_STRIKES, bfo)):
        for exp in (date(2026, 11, 4), date(2026, 11, 11), date(2026, 10, 28)):   # front, next, expired
            for k in strikes:
                for ot in ("CE", "PE"):
                    t += 1
                    out.append({"instrument_token": t, "name": name, "segment": seg + "-OPT", "exchange": seg,
                                "instrument_type": ot, "strike": float(k), "expiry": exp,
                                "tradingsymbol": "%s%s%d%s" % (name, exp.strftime("%y%m%d"), k, ot)})
                    if exp == date(2026, 11, 4):
                        TOK[(name, k, ot)] = t
        for exp in (date(2026, 11, 25), date(2026, 12, 30)):
            t += 1
            out.append({"instrument_token": t, "name": name, "segment": seg + "-FUT", "exchange": seg,
                        "instrument_type": "FUT", "strike": 0.0, "expiry": exp,
                        "tradingsymbol": "%s%sFUT" % (name, exp.strftime("%y%b").upper())})
            if exp == date(2026, 11, 25):
                TOK[(name, "FUT")] = t
        out.append({"instrument_token": t + 500, "name": name + "50", "segment": seg + "-OPT", "exchange": seg,
                    "instrument_type": "CE", "strike": 1.0, "expiry": date(2026, 11, 3), "tradingsymbol": "DECOY"})
    return {"NFO": nfo, "BFO": bfo}


INSTR = _instruments()
TOK[("NIFTY", "IDX")] = 256265
TOK[("SENSEX", "IDX")] = 265


class FakeKite:
    def __init__(self, profile_fails=False, prices=None, quote=None, quote_fails=False):
        self.profile_fails = profile_fails
        self.prices = prices or {"NSE:NIFTY 50": 25000.0, "BSE:SENSEX": 80000.0}
        self.quote_resp = quote
        self.quote_fails = quote_fails
        self.calls = []

    def profile(self):
        self.calls.append("profile")
        if self.profile_fails:
            raise PermissionError("Incorrect `api_key` or `access_token`.")
        return {"user_id": "XX0000"}

    def instruments(self, exch):
        self.calls.append("instruments:" + exch)
        return [dict(r) for r in INSTR[exch]]

    def ltp(self, keys):
        self.calls.append("ltp")
        tok = {"NSE:NIFTY 50": 256265, "BSE:SENSEX": 265}
        return {k: {"instrument_token": tok[k], "last_price": self.prices[k]} for k in keys}

    def quote(self, keys):
        self.calls.append("quote")
        if self.quote_fails:
            raise ConnectionError("down")
        return self.quote_resp or {}


class FakeTicker:
    MODE_FULL = "full"

    def __init__(self):
        self.subscribed = set()
        self.calls = []
        self.connected_called = False
        self.on_ticks = self.on_connect = self.on_close = self.on_error = None
        self.on_reconnect = self.on_noreconnect = None

    def connect(self, threaded=False, **kw):
        self.connected_called = True

    def subscribe(self, toks):
        self.calls.append(("subscribe", list(toks)))
        self.subscribed |= set(toks)

    def unsubscribe(self, toks):
        self.calls.append(("unsubscribe", list(toks)))
        self.subscribed -= set(toks)

    def set_mode(self, mode, toks):
        self.calls.append(("set_mode", mode, list(toks)))

    def close(self, *a):
        self.calls.append(("close",))


class FakeS3:
    def __init__(self, mode="ok"):
        self.mode = mode
        self.objects = {}
        self.puts = []

    def put_object(self, Bucket, Key, Body, ServerSideEncryption=None, ContentMD5=None):
        if isinstance(Body, (bytes, bytearray)):
            existed, data = True, bytes(Body)
        else:
            existed = os.path.exists(Body.name)
            data = Body.read()
        md5 = hashlib.md5(data)
        self.puts.append({"key": Key, "existed": existed, "sse": ServerSideEncryption, "md5": md5.hexdigest()})
        if self.mode == "fail":
            raise ConnectionError("S3 unreachable")
        if ContentMD5 != base64.b64encode(md5.digest()).decode():
            raise ValueError("BadDigest")
        self.objects[Key] = data
        etag = md5.hexdigest() if self.mode == "ok" else "0" * 32
        return {"ETag": '"%s"' % etag}


def idx_pkt(sym, price, day, hms, **extra):
    d = {"tradable": False, "mode": "full", "instrument_token": TOK[(sym, "IDX")], "last_price": price,
         "ohlc": {"high": price, "low": price, "open": price, "close": price}, "change": 0.0,
         "exchange_timestamp": kite_naive(day, hms)}
    d.update(extra)
    return d


def full_pkt(token, price, vol, day, hms, bid=None, ask=None, **extra):
    bid = price - 0.5 if bid is None else bid
    ask = price + 0.5 if ask is None else ask
    d = {"tradable": True, "mode": "full", "instrument_token": token, "last_price": price,
         "last_traded_quantity": 75, "average_traded_price": price, "volume_traded": vol,
         "total_buy_quantity": 1000, "total_sell_quantity": 1000,
         "ohlc": {"open": price, "high": price, "low": price, "close": price}, "change": 0.0,
         "last_trade_time": kite_naive(day, hms), "oi": 100, "oi_day_high": 120, "oi_day_low": 90,
         "exchange_timestamp": kite_naive(day, hms),
         "depth": {"buy": [{"quantity": 75, "price": bid - 0.05 * i, "orders": 1} for i in range(5)],
                   "sell": [{"quantity": 75, "price": ask + 0.05 * i, "orders": 1} for i in range(5)]}}
    d.update(extra)
    return d


def make_recorder(kite=None, s3=None, start="08:50", cap=None, root=None):
    from services.tape_runner.recorder import Recorder
    clock = ManualClock(ist_ns(DAY, start))
    tickers = []

    def factory():
        t = FakeTicker()
        tickers.append(t)
        return t
    rec = Recorder(kite or FakeKite(), factory, s3 or FakeS3(), clock, root=root or tmpdir(),
                   bucket="test-bucket", spool_cap=cap, threaded=False, secrets=("SECRETKEY", "SECRETTOKEN"),
                   log=lambda m: None)
    return rec, clock, tickers


def boot_open_day(rec, clock, tickers, nifty=25000.0, sensex=80000.0):
    """08:50 profile, 08:55 resolve+connect, today-dated index packet, 09:00 options."""
    assert rec.step(clock.now_ns()) is None
    clock.set(ist_ns(DAY, "08:55"))
    assert rec.step(clock.now_ns()) is None
    t = tickers[0]
    t.on_connect(t, {})
    clock.set(ist_ns(DAY, "09:00:01"))
    t.on_ticks(t, [idx_pkt("NIFTY", nifty, DAY, "09:00:01"), idx_pkt("SENSEX", sensex, DAY, "09:00:01")])
    assert rec.step(clock.now_ns()) is None
    return t


def s3_records(s3, prefix):
    out = []
    for key in sorted(s3.objects):
        if key.startswith(prefix) and key.endswith(".ndjson.gz"):
            for line in gzip.decompress(s3.objects[key]).decode().splitlines():
                out.append((key, json.loads(line)))
    return out


def run_to_stop(rec, clock):
    clock.set(ist_ns(DAY, "15:55"))       # T0.2 (operator ruling 2026-12-10): regular stop = close 15:45 + 10
    return rec.step(clock.now_ns())


# ======================================================================== guards
def g_classify_synthetic():
    from merdian_compute.tape.classify import classify, MinuteAccumulator, BUY, SELL, UNCL
    cells = []
    for seed in (1, 2, 3, 4, 5):
        rnd = random.Random(seed)
        bid, ask, vol, last = 100.0, 100.5, 0, 100.25
        prev = None
        acc = MinuteAccumulator()
        planted = []   # (qty, true side) per classified packet
        total_dv, correct, first = 0, 0, None
        for i in range(4000):
            quote_ok = rnd.random() > 0.05
            r = rnd.random()
            if prev is None or r < 0.15:
                dv, true, p = 0, None, last                      # quote-only update
            else:
                dv = rnd.choice([25, 50, 75, 150, 300])
                kind = rnd.random()
                true = BUY if rnd.random() < 0.5 else SELL
                tick = 0.05
                if kind < 0.45:                                  # at the touch
                    p = ask if true == BUY else bid
                elif kind < 0.55:                                # through the touch
                    p = ask + tick if true == BUY else bid - tick
                else:                                            # inside the spread, off mid
                    mid = (bid + ask) / 2
                    p = round(mid + (0.1 if true == BUY else -0.1), 2)
                if rnd.random() < 0.08:                          # ground-truth noise: hidden/odd prints
                    true = SELL if true == BUY else BUY
            vol += dv
            c = round(100 + rnd.uniform(-2, 2), 2)              # the quote AFTER this packet's trade
            bid, ask = c - 0.25, c + 0.25
            depth = ({"buy": [{"price": bid, "quantity": 75, "orders": 1}],
                      "sell": [{"price": ask, "quantity": 75, "orders": 1}]} if quote_ok else {})
            pkt = {"instrument_token": 1, "last_price": p, "volume_traded": vol, "depth": depth}
            tr = classify(prev, pkt)
            if prev is None:
                first = tr
            minute = "09:%02d" % (15 + i // 200)
            acc.add(minute, tr)
            if dv > 0:
                total_dv += dv
                if prev is not None and prev.get("depth"):
                    planted.append((dv, true))
                    if tr.side == true:
                        correct += dv
            prev = pkt
            last = p
        tot = acc.totals()
        cons = tot["buy_qty"] + tot["sell_qty"] + tot["uncl_qty"]
        classed = sum(q for q, _ in planted)
        share = correct / classed if classed else 0
        ok = share >= 0.80 and cons == total_dv and first.qty == 0 and first.side is None
        cells.append((ok, "seed %d: correct %.3f of classifiable volume, buy+sell+uncl=%d vs sum(dv)=%d, first=%s"
                      % (seed, share, cons, total_dv, tuple(first))))
    # a negative delta is a reset, not a trade; the next delta is measured from the reset packet
    a = {"volume_traded": 1000, "last_price": 10, "depth": {"buy": [{"price": 9.9}], "sell": [{"price": 10.1}]}}
    b = {"volume_traded": 10, "last_price": 10.1}
    c = {"volume_traded": 60, "last_price": 10.1}
    rb, rc = classify(a, b), classify(b, c)
    cells.append((rb.qty == 0 and rb.side is None and rc.qty == 50 and rc.side == UNCL,
                  "reset: %s then %s (UNCL, qty kept)" % (tuple(rb), tuple(rc))))
    return cells


FORBID_MODS = {"time", "random", "socket", "ssl", "http", "urllib", "requests", "asyncio", "secrets", "uuid"}


def g_classify_purity():
    base = os.path.join(ROOT, "merdian_compute", "tape")
    cells, bad = [], []
    files = sorted(f for f in os.listdir(base) if f.endswith(".py"))
    for f in files:
        tree = ast.parse(open(os.path.join(base, f)).read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name.split(".")[0] in FORBID_MODS:
                        bad.append("%s: import %s" % (f, a.name))
            elif isinstance(node, ast.ImportFrom):
                if (node.module or "").split(".")[0] in FORBID_MODS:
                    bad.append("%s: from %s" % (f, node.module))
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in ("now", "utcnow", "today"):
                    bad.append("%s: .%s(" % (f, node.func.attr))
    cells.append((len(files) >= 2 and not bad, "%d files scanned; forbidden: %s" % (len(files), bad or "none")))
    return cells


def g_segments_rotate():
    from services.tape_runner.segments import SegmentWriter, finish_part
    from services.tape_runner.serialize import ctl_record
    spool = tmpdir()
    closed = []
    w = SegmentWriter(spool, ["NIFTY"], on_closed=closed.append, process_start_ns=1)

    def rec(i, ns):
        return {"k": "pkt", "id": i, "recv_ns": ns}
    t_a, t_b = ist_ns(DAY, "09:19:59.9"), ist_ns(DAY, "09:20:00.0")
    w.write("NIFTY", rec("A", t_a), t_a)
    w.write("NIFTY", rec("B", t_b), t_b)
    start, end = ist_ns(DAY, "09:21:00"), ist_ns(DAY, "09:40:59")   # crosses 09:25, :30, :35, :40
    sent = ["A", "B"]
    for i in range(10_000):
        ns = start + (end - start) * i // 10_000
        w.write("NIFTY", rec(i, ns), ns)
        sent.append(i)
    w.tick(ist_ns(DAY, "09:45:00"))
    closed[:] = [finish_part(c) for c in closed]          # what the upload thread does
    seen, where = [], {}
    for p in closed:
        for line in gzip.open(p, "rt"):
            r = json.loads(line)
            if r.get("k") == "pkt":
                seen.append(r["id"])
                where[r["id"]] = os.path.basename(p)
    cells = [
        (where.get("A") == "seg_0915.ndjson.gz", "09:19:59.9 -> %s" % where.get("A")),
        (where.get("B") == "seg_0920.ndjson.gz", "09:20:00.0 -> %s" % where.get("B")),
        (sorted(map(str, seen)) == sorted(map(str, sent)),
         "%d sent, %d read back from %d gz files (multiset equal: %s)"
         % (len(sent), len(seen), len(closed), sorted(map(str, seen)) == sorted(map(str, sent)))),
        (len(closed) == 6, "files: %s" % [os.path.basename(p) for p in closed]),
    ]
    return cells


def _seg_file(spool, name="seg_0915.ndjson.gz", body=b"x" * 1000):
    d = os.path.join(spool, "NIFTY", DAY)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    with open(p, "wb") as fh:
        fh.write(body)
    return p


def g_upload_verify():
    from services.tape_runner.uploader import Uploader
    cells = []
    # good ETag: deleted only after a put that saw the file
    root = tmpdir()
    spool = os.path.join(root, "spool")
    p = _seg_file(spool)
    md5 = hashlib.md5(open(p, "rb").read()).hexdigest()
    s3 = FakeS3("ok")
    u = Uploader(s3, "b", spool, os.path.join(root, "manifest"))
    u.enqueue(p)
    u.process_once(0)
    put = s3.puts[0] if s3.puts else {}
    cells.append((not os.path.exists(p) and put.get("existed") is True and put.get("md5") == md5
                  and s3.objects.get("NIFTY/%s/seg_0915.ndjson.gz" % DAY) is not None and put.get("sse") == "AES256",
                  "good ETag: file gone=%s, put saw the file=%s, key=%s" % (not os.path.exists(p), put.get("existed"), put.get("key"))))
    man = u.manifest_lines(DAY)
    cells.append((len(man) == 1 and man[0]["md5"] == md5 and man[0]["attempts"] == 1,
                  "manifest row: %s" % (man[0] if man else None)))
    # corrupted ETag: file kept, retried with backoff, then shipped when S3 answers correctly
    root = tmpdir()
    spool = os.path.join(root, "spool")
    p = _seg_file(spool)
    s3 = FakeS3("corrupt")
    u = Uploader(s3, "b", spool, os.path.join(root, "manifest"))
    u.enqueue(p)
    u.process_once(0)
    kept1 = os.path.exists(p)
    u.process_once(int(0.5e9))           # not yet due (backoff 1 s)
    n_puts_early = len(s3.puts)
    u.process_once(int(1.0e9))           # due: second attempt, still corrupt
    kept2 = os.path.exists(p)
    s3.mode = "ok"
    u.process_once(int(3.0e9))           # backoff 2 s -> due at 3 s
    cells.append((kept1 and kept2 and n_puts_early == 1 and len(s3.puts) == 3 and not os.path.exists(p)
                  and u.counts["NIFTY"]["retried"] == 1 and u.counts["NIFTY"]["failed_attempts"] == 2,
                  "corrupt ETag: kept after 1st=%s, 2nd=%s; puts=%d (early=%d); shipped on 3rd=%s; counts=%s"
                  % (kept1, kept2, len(s3.puts), n_puts_early, not os.path.exists(p), u.counts.get("NIFTY"))))
    # exception: file kept
    root = tmpdir()
    spool = os.path.join(root, "spool")
    p = _seg_file(spool)
    u = Uploader(FakeS3("fail"), "b", spool, os.path.join(root, "manifest"))
    u.enqueue(p)
    u.process_once(0)
    cells.append((os.path.exists(p) and u.pending() == [p], "S3 exception: file kept and queued"))
    return cells


def g_subs_grow_only():
    rec, clock, tickers = make_recorder()
    t = boot_open_day(rec, clock, tickers)
    original = set(t.subscribed)
    n_open = len(original)
    # NIFTY moves 14 listed strikes (700 pts) -> window must grow
    clock.set(ist_ns(DAY, "09:30:01"))
    t.on_ticks(t, [idx_pkt("NIFTY", 25700.0, DAY, "09:30:01")])
    rec.step(clock.now_ns())
    after = set(t.subscribed)
    unsub = [c for c in t.calls if c[0] == "unsubscribe"]
    new_atm_ce = TOK[("NIFTY", 25700, "CE")]
    far_new = TOK[("NIFTY", 25700 + 50 * 20, "PE")]
    # a reconnect re-sends the full set, never a subset
    t.on_close(t, 1006, "drop")
    t.on_connect(t, {})
    resent = [c for c in t.calls if c[0] == "subscribe"][-1][1]
    run_to_stop(rec, clock)
    subs_objs = sorted(k for k in rec.uploader.s3.objects if "/subscriptions_" in k)
    last = json.loads(rec.uploader.s3.objects[subs_objs[-1]]) if subs_objs else {"tokens": []}
    toks_in_json = {r["token"]: r for r in last["tokens"]}
    all_have_minute = all(re.fullmatch(r"\d\d:\d\d", r.get("added_minute") or "") for r in last["tokens"])
    grown = [r for r in last["tokens"] if r.get("reason") == "grow"]
    return [
        (n_open == N_OPEN, "open: %d tokens subscribed (4 idx/fut + %d NIFTY + %d SENSEX expected %d)"
         % (n_open, WIN["NIFTY"], WIN["SENSEX"], N_OPEN)),
        (original <= after and new_atm_ce in after and far_new in after,
         "after a 14-strike move: original window kept=%s, new ATM + far edge added=%s, total=%d"
         % (original <= after, new_atm_ce in after and far_new in after, len(after))),
        (not unsub, "unsubscribe calls: %d" % len(unsub)),
        (set(resent) == after, "reconnect re-sent %d tokens (full set %d)" % (len(resent), len(after))),
        (set(toks_in_json) == after and all_have_minute and grown and all(r["added_minute"] == "09:30" for r in grown),
         "%s: %d tokens, every one with added_minute=%s, %d added at 09:30 by grow"
         % (subs_objs[-1].split("/")[-1] if subs_objs else None, len(toks_in_json), all_have_minute, len(grown))),
    ]



def g_subs_half_width():
    """Fails if config.SYMBOLS does not hold SENSEX half_window 25 and NIFTY 20 (the ruling of 2026-11-05), or if the
    recorder's 09:00 open subscribes any other number of option tokens per symbol than (2h+1) listed strikes x CE/PE
    around ATM, or a token outside ATM +- h, or a strike inside ATM +- h without both legs."""
    from services.tape_runner import config
    cfg = {s: config.SYMBOLS[s]["half_window"] for s in ("NIFTY", "SENSEX")}
    cells = [(cfg == RULED_HALF, "config half_window %s (ruled %s)" % (cfg, RULED_HALF))]
    grid = {"NIFTY": (NIFTY_STRIKES, 25000), "SENSEX": (SENSEX_STRIKES, 80000)}
    for s, (strikes, atm) in grid.items():                    # the fixture must be wide enough for the count to bind
        i = strikes.index(atm)
        cells.append((i >= RULED_HALF[s] and len(strikes) - 1 - i >= RULED_HALF[s],
                      "fixture %s grid holds %d strikes below / %d above ATM %d (need >= %d each side)"
                      % (s, i, len(strikes) - 1 - i, atm, RULED_HALF[s])))
    rec, clock, tickers = make_recorder()
    t = boot_open_day(rec, clock, tickers, nifty=25000.0, sensex=80000.0)
    subs = set(t.subscribed)
    for s, (strikes, atm) in grid.items():
        i, h = strikes.index(atm), RULED_HALF[s]
        want = {TOK[(s, k, ot)] for k in strikes[i - h:i + h + 1] for ot in ("CE", "PE")}
        got = {tok for tok in subs if rec.universe.by_token[tok].sym == s and rec.universe.by_token[tok].role == "OPT"}
        cells.append((got == want and len(got) == WIN[s],
                      "%s open: %d option tokens (want %d = ATM %d +- %d listed strikes x CE/PE); missing %d, extra %d"
                      % (s, len(got), WIN[s], atm, h, len(want - got), len(got - want))))
    cells.append((len(subs) == N_OPEN, "open total %d (want %d = 4 idx/fut + %s)" % (len(subs), N_OPEN, WIN)))
    return cells


def g_ctl_records():
    rec, clock, tickers = make_recorder()
    t = boot_open_day(rec, clock, tickers)
    fut = TOK[("NIFTY", "FUT")]
    clock.set(ist_ns(DAY, "10:00:00"))
    t.on_ticks(t, [full_pkt(fut, 25100, 1000, DAY, "10:00:00", tid="before")])
    clock.set(ist_ns(DAY, "10:00:05"))
    t.on_close(t, 1006, "connection lost access_token=SECRETTOKEN")
    clock.set(ist_ns(DAY, "10:00:07"))
    t.on_reconnect(t, 1)
    clock.set(ist_ns(DAY, "10:00:09"))
    t.on_connect(t, {})
    clock.set(ist_ns(DAY, "10:00:10"))
    t.on_ticks(t, [full_pkt(fut, 25101, 1075, DAY, "10:00:10", tid="after")])
    rec.step(clock.now_ns())
    assert run_to_stop(rec, clock) == 0
    recs = [r for _, r in s3_records(rec.uploader.s3, "NIFTY/")]
    ctls = [r["ctl"] for r in recs if r.get("k") == "ctl"]
    tids = [r.get("tid") for r in recs if r.get("k") == "pkt" and r.get("tid")]
    order = [r.get("ctl") or r.get("tid") for r in recs if r.get("ctl") in ("disconnect", "reconnect", "connect")
             or r.get("tid")]
    raw = b"".join(rec.uploader.s3.objects.values())
    leaked = any(gzip.decompress(v).find(b"SECRETTOKEN") >= 0 for k, v in rec.uploader.s3.objects.items()
                 if k.endswith(".gz")) or b"SECRETTOKEN" in raw
    rep = json.loads(rec.uploader.s3.objects["session/%s/daily_report_%s.json" % (DAY, DAY)])
    return [
        ("disconnect" in ctls and "reconnect" in ctls, "ctl records in NIFTY segments: %s" % sorted(set(ctls))),
        (order[-4:] == ["disconnect", "reconnect", "connect", "after"] and tids == ["before", "after"],
         "sequence %s; packets recorded around the drop: %s" % (order[-5:], tids)),
        (not leaked, "token text redacted from ctl reasons: %s" % (not leaked)),
        (rep["reconnects"] == 1 and rep["disconnects"] == 1, "report reconnects=%d disconnects=%d"
         % (rep["reconnects"], rep["disconnects"])),
    ]


def g_spool_cap():
    cap = 50 * 1024 * 1024
    rec, clock, tickers = make_recorder(s3=FakeS3("fail"), cap=cap)
    t = boot_open_day(rec, clock, tickers)
    fut = TOK[("NIFTY", "FUT")]
    rnd = random.Random(7)
    blob = lambda: "%032x" % rnd.getrandbits(128) * 64            # 2 KB, poorly compressible
    sent, code, i, vol = [], None, 0, 0
    t0 = ist_ns(DAY, "09:20:00")
    while code is None and i < 40_000:
        ns = t0 + i * 10_000_000                                   # 100 packets/s -> segments rotate
        clock.set(ns)
        batch = []
        for _ in range(50):
            vol += 75
            batch.append(full_pkt(fut, 25000, vol, DAY, "09:20:00", tid=i, pad=blob()))
            sent.append(i)
            i += 1
        t.on_ticks(t, batch)
        code = rec.step(clock.now_ns())
    on_disk = []
    for dp, _, files in os.walk(rec.spool):
        for f in files:
            p = os.path.join(dp, f)
            opener = gzip.open if f.endswith(".gz") else open
            if f.endswith((".gz", ".part", ".closed")):
                for line in opener(p, "rt"):
                    r = json.loads(line)
                    if r.get("k") == "pkt" and r.get("tid") is not None:
                        on_disk.append(r["tid"])
    hb = json.load(open(rec.heartbeat_path))
    return [
        (code == 75, "exit code %s after %d packets (cap 50 MB, S3 always failing)" % (code, len(sent))),
        (sorted(on_disk) == sent, "every packet still on disk: %d of %d" % (len(on_disk), len(sent))),
        (hb["state"] == "SPOOL_CAP", "heartbeat state=%s" % hb["state"]),
    ]


def _unit_text():
    return open(os.path.join(ROOT, "services", "tape_runner", "tape-runner.service")).read()


def _directives(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line and not line.startswith(("#", ";", "[")) and "=" in line:
            k, v = line.split("=", 1)
            out.append((k.strip(), v.strip()))
    return out


def g_token_fail():
    rec, clock, tickers = make_recorder(kite=FakeKite(profile_fails=True))
    code = rec.step(clock.now_ns())
    hb = json.load(open(rec.heartbeat_path))
    rpes = [v for k, v in _directives(_unit_text()) if k == "RestartPreventExitStatus"]
    has78 = any("78" in v.split() for v in rpes)
    return [
        (code == 78, "failing profile() -> exit %s" % code),
        (hb["state"] == "TOKEN_FAIL" and not tickers, "heartbeat %s; ticker created=%s" % (hb["state"], bool(tickers))),
        (has78, "unit RestartPreventExitStatus=%s contains 78: %s" % (rpes, has78)),
    ]


STALE_QUOTE = {"NSE:NIFTY 50": {"timestamp": datetime(2026, 10, 30, 15, 30, 0)},
               "BSE:SENSEX": {"timestamp": datetime(2026, 10, 30, 15, 30, 0)}}
TODAY_QUOTE = {"NSE:NIFTY 50": {"timestamp": datetime(2026, 11, 2, 9, 19, 58)},
               "BSE:SENSEX": {"timestamp": datetime(2026, 11, 2, 9, 19, 59)}}
OPT_TOKENS = None


def _closed_case(kite, snapshot, times=("09:00", "09:05", "09:10", "09:15", "09:16", "09:19", "09:19:59", "09:20")):
    """08:50 boot, 08:55 connect, one batch of subscribe-time snapshot packets dated the last session,
    then NO live ticks; step through `times`. Returns (exit code, time it exited, option tokens subscribed, rec)."""
    rec, clock, tickers = make_recorder(kite=kite)
    rec.step(clock.now_ns())
    clock.set(ist_ns(DAY, "08:55"))
    rec.step(clock.now_ns())
    t = tickers[0]
    t.on_connect(t, {})
    base = set(t.subscribed)
    clock.set(ist_ns(DAY, "08:55:02"))
    if snapshot:
        t.on_ticks(t, snapshot)
    code, at = None, None
    for hm in times:
        clock.set(ist_ns(DAY, hm))
        code = rec.step(clock.now_ns())
        if code is not None:
            at = hm
            break
    opts = {v for k, v in TOK.items() if len(k) == 3}
    return code, at, (t.subscribed - base) & opts, rec


def _snap(idx=True, fut=True):
    out = []
    if idx:
        out += [idx_pkt("NIFTY", 25000, PREV, "15:30:00"), idx_pkt("SENSEX", 80000, PREV, "15:30:00")]
    if fut:
        out += [full_pkt(TOK[("NIFTY", "FUT")], 25100, 5000, PREV, "15:29:59"),
                full_pkt(TOK[("SENSEX", "FUT")], 80100, 5000, PREV, "15:29:59")]
    return out


def g_closed_day():
    cells = []
    closed_key = "session/%s/CLOSED" % DAY
    # A. holiday: index + future snapshots stale for both symbols, REST quote stale -> CLOSED at 09:20, not before
    code, at, opts, rec = _closed_case(FakeKite(quote=STALE_QUOTE), _snap())
    body = json.loads(rec.uploader.s3.objects[closed_key]) if closed_key in rec.uploader.s3.objects else None
    cells.append((code == 0 and at == "09:20", "holiday: exit %s at %s (must be 0 at 09:20, never earlier)" % (code, at)))
    cells.append((body is not None and body.get("verdict") == "CLOSED" and body.get("source") == "packet+quote",
                  "CLOSED uploaded: %s" % (body and {k: body[k] for k in ("verdict", "source")})))
    cells.append((not opts, "holiday: option tokens subscribed: %d" % len(opts)))
    # B. trading day, websocket stalled after the 08:55 snapshots: same stale witnesses, quote says today -> NOT closed
    code, at, opts, rec = _closed_case(FakeKite(quote=TODAY_QUOTE), _snap())
    cells.append((code is None and closed_key not in rec.uploader.s3.objects and len(opts) == N_OPT,
                  "stalled feed on a trading day: exit %s, CLOSED uploaded=%s, options subscribed=%d (%d expected)"
                  % (code, closed_key in rec.uploader.s3.objects, len(opts), N_OPT)))
    # C. only the index snapshots arrived (no future witness), quote stale -> NOT closed, keep recording
    code, at, opts, rec = _closed_case(FakeKite(quote=STALE_QUOTE), _snap(fut=False))
    cells.append((code is None and closed_key not in rec.uploader.s3.objects and len(opts) == N_OPT,
                  "index witnesses only: exit %s, options subscribed=%d, verdict=%s"
                  % (code, len(opts), (rec.stats.closed_check or {}).get("source"))))
    # D. no packets at all and the quote fails -> NOT closed (absence is not a verdict)
    code, at, opts, rec = _closed_case(FakeKite(quote_fails=True), [])
    cells.append((code is None and closed_key not in rec.uploader.s3.objects and len(opts) == N_OPT,
                  "no packets + quote fails: exit %s, options subscribed=%d" % (code, len(opts))))
    # E. start after 09:20 (boot / install on a closed day): judged only after 60 s connected, then CLOSED
    rec, clock, tk = make_recorder(kite=FakeKite(quote=STALE_QUOTE), start="11:00")
    c0 = rec.step(clock.now_ns())
    tk[0].on_connect(tk[0], {})
    clock.set(ist_ns(DAY, "11:00:02"))
    tk[0].on_ticks(tk[0], _snap())
    clock.set(ist_ns(DAY, "11:00:30"))
    c1 = rec.step(clock.now_ns())
    clock.set(ist_ns(DAY, "11:01:01"))
    c2 = rec.step(clock.now_ns())
    cells.append((c0 is None and c1 is None and c2 == 0 and closed_key in rec.uploader.s3.objects,
                  "late start on a closed day: exits %s, %s, %s (CLOSED ~60 s after connect)" % (c0, c1, c2)))
    # F. restart after 09:20 on a trading day: today-dated packets -> options at once, never CLOSED
    rec, clock, tk = make_recorder(kite=FakeKite(quote=STALE_QUOTE), start="11:00")
    rec.step(clock.now_ns())
    tk[0].on_connect(tk[0], {})
    clock.set(ist_ns(DAY, "11:00:03"))
    tk[0].on_ticks(tk[0], [idx_pkt("NIFTY", 25000, DAY, "11:00:03"), idx_pkt("SENSEX", 80000, DAY, "11:00:03")])
    clock.set(ist_ns(DAY, "11:00:04"))
    c1 = rec.step(clock.now_ns())
    n_after = len(tk[0].subscribed)
    clock.set(ist_ns(DAY, "11:01:05"))
    c2 = rec.step(clock.now_ns())
    cells.append((c1 is None and c2 is None and n_after == N_OPEN and (rec.stats.closed_check or {}).get("verdict") == "OPEN",
                  "restart on a trading day: %d tokens at 11:00:04, verdict %s" % (n_after, (rec.stats.closed_check or {}).get("verdict"))))
    return cells


def g_smoke_s3():
    from services.tape_runner.smoke import s3_check
    cells = []
    for mode, want in (("ok", True), ("corrupt", False), ("fail", False)):
        s3, out = FakeS3(mode), []
        ok = s3_check(s3, "meridian-tape-raw", "eu-north-1", ManualClock(ist_ns(DAY, "10:00:00")), out.append)
        put = s3.puts[0] if s3.puts else {}
        key_ok = bool(re.fullmatch(r"_smoke/\d{8}T\d{6}Z\.txt", put.get("key", "")))
        verdict = "PASS" if want else "FAIL"
        cells.append((ok is want and key_ok and put.get("sse") == "AES256" and len(s3.puts) == 1
                      and any(("SMOKE S3 %s" % verdict) in l and "region=eu-north-1" in l for l in out),
                      "S3 %s -> %s; key=%s; %s" % (mode, ok, put.get("key"), out[-1] if out else "")))
    # end to end: Kite part passes, S3 returns a wrong ETag -> the smoke exits 5, not 0
    from services.tape_runner.smoke import run_smoke

    class T(FakeTicker):
        def connect(self, threaded=False, **kw):
            self.on_connect(self, {})
    out = []
    code = run_smoke(FakeKite(), T, ManualClock(ist_ns(DAY, "10:00:01")), wait_s=0, out=out.append,
                     s3=FakeS3("corrupt"), bucket="meridian-tape-raw", region="eu-north-1")
    cells.append((code == 5 and any("SMOKE FAIL: S3" in l for l in out), "run_smoke with a bad ETag -> exit %s" % code))
    return cells


FENCE = [("User", "tape"), ("EnvironmentFile", "/etc/tape/kite_api.env"),
         ("EnvironmentFile", "/etc/tape/kite_token.env"), ("EnvironmentFile", "/etc/tape/aws.env"),
         ("MemoryMax", "400M"), ("CPUWeight", "20"), ("Nice", "10"), ("LimitAS", "2000000000"),
         ("WorkingDirectory", "/var/lib/tape"), ("Restart", "on-failure"), ("RestartSec", "10"),
         ("RestartPreventExitStatus", "78 75"), ("ReadWritePaths", "/var/lib/tape"),
         ("ProtectSystem", "strict"), ("NoNewPrivileges", "true")]


def g_fence():
    d = _directives(_unit_text())
    missing = [f for f in FENCE if f not in d]
    exec_ok = ("ExecStart", "/var/lib/tape/venv/bin/python -m services.tape_runner") in d
    timer = open(os.path.join(ROOT, "services", "tape_runner", "tape-runner.timer")).read()
    td = _directives(timer)
    no_opt = "/opt/tape" not in _unit_text()
    return [
        (not missing, "unit directives missing: %s" % (missing or "none")),
        (exec_ok and no_opt, "ExecStart uses /var/lib/tape/venv: %s; no /opt/tape: %s" % (exec_ok, no_opt)),
        (("OnCalendar", "Mon..Fri *-*-* 08:50:00 Asia/Kolkata") in td and ("Persistent", "true") in td
         and "[Install]" not in [l.strip() for l in _unit_text().splitlines()], "timer weekday 08:50 IST persistent; unit has no [Install]"),
    ]


BAD_IMPORT = re.compile(r"^(supabase|psycopg2?|dhan.*|requests|merdian_compute|core|dotenv)$")
BAD_TEXT = ("postgres://", "postgresql://", "supabase.co", "place_order", "modify_order", "cancel_order")


def g_no_db_no_dhan():
    base = os.path.join(ROOT, "services", "tape_runner")
    bad_imp, bad_txt, n = [], [], 0
    for f in sorted(os.listdir(base)):
        p = os.path.join(base, f)
        if not os.path.isfile(p):
            continue
        text = open(p, encoding="utf-8").read()
        n += 1
        for s in BAD_TEXT:
            if s in text:
                bad_txt.append("%s: %s" % (f, s))
        if f.endswith(".py"):
            for node in ast.walk(ast.parse(text)):
                mods = []
                if isinstance(node, ast.Import):
                    mods = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    mods = [node.module or ""]
                for m in mods:
                    if BAD_IMPORT.match(m.split(".")[0]):
                        bad_imp.append("%s: %s" % (f, m))
    return [(n >= 10 and not bad_imp and not bad_txt,
             "%d files; forbidden imports %s; forbidden strings %s" % (n, bad_imp or "none", bad_txt or "none"))]


class _RaceClock:
    """Main thread reads `ns`. The thread named 'ticker' reads `ticker_ns`, but only after signalling
    `read` and waiting (bounded) for `step_done`: if the recorder reads the time BEFORE taking its
    lock, the main loop's step (and its rotation) runs in that gap."""

    def __init__(self, ns):
        import threading
        self.ns = ns
        self.ticker_ns = None
        self.read = threading.Event()
        self.step_done = threading.Event()

    def now_ns(self):
        import threading
        if threading.current_thread().name == "ticker":
            self.read.set()
            self.step_done.wait(0.5)
            return self.ticker_ns
        return self.ns

    def sleep(self, s):
        self.ns += int(s * 1e9)

    def set(self, ns):
        self.ns = ns


def _gz_ids(data):
    return [json.loads(l).get("tid") for l in gzip.decompress(data).decode().splitlines() if '"k":"pkt"' in l]


def g_segment_race():
    import threading
    from services.tape_runner.recorder import Recorder
    from services.tape_runner.segments import SegmentWriter, finish_part
    cells = []
    # 1. two threads at the 09:20 boundary: a batch stamped 09:19:59.999 vs the main loop's 09:20:00.000 step
    clock = _RaceClock(ist_ns(DAY, "08:50"))
    tk = []
    rec = Recorder(FakeKite(), lambda: tk.append(FakeTicker()) or tk[-1], FakeS3(), clock, root=tmpdir(),
                   bucket="b", threaded=False, log=lambda m: None)
    rec.step(clock.now_ns())
    clock.set(ist_ns(DAY, "08:55"))
    rec.step(clock.now_ns())
    t = tk[0]
    t.on_connect(t, {})
    clock.set(ist_ns(DAY, "09:00:01"))
    t.on_ticks(t, [idx_pkt("NIFTY", 25000, DAY, "09:00:01"), idx_pkt("SENSEX", 80000, DAY, "09:00:01")])
    rec.step(clock.now_ns())
    fut = TOK[("NIFTY", "FUT")]
    for i in range(1000):
        clock.set(ist_ns(DAY, "09:19:00") + i * 50_000_000)
        t.on_ticks(t, [full_pkt(fut, 25000, 75 * (i + 1), DAY, "09:19:00", tid=i)])
    clock.ticker_ns = ist_ns(DAY, "09:19:59.999")
    th = threading.Thread(target=lambda: t.on_ticks(t, [full_pkt(fut, 25000, 99999, DAY, "09:19:59", tid="late")]),
                          name="ticker")
    th.start()
    clock.read.wait(2)
    clock.set(ist_ns(DAY, "09:20:00.000"))
    rec.step(clock.now_ns())
    clock.step_done.set()
    th.join(5)
    clock.set(ist_ns(DAY, "09:20:01"))
    t.on_ticks(t, [full_pkt(fut, 25000, 100074, DAY, "09:20:01", tid="next")])
    run_to_stop(rec, clock)
    objs = rec.uploader.s3.objects
    k15, k20 = "NIFTY/%s/seg_0915.ndjson.gz" % DAY, "NIFTY/%s/seg_0920.ndjson.gz" % DAY
    ids15 = _gz_ids(objs[k15]) if k15 in objs else []
    ids20 = _gz_ids(objs[k20]) if k20 in objs else []
    rkeys = [k for k in objs if re.search(r"_r\d+\.ndjson\.gz$", k)]
    cells.append((ids15 == list(range(1000)) + ["late"] and ids20 == ["next"] and not rkeys,
                  "threaded boundary: seg_0915 holds %d packets ending %s; seg_0920 %s; _rN objects %s"
                  % (len(ids15), ids15[-1:] if ids15 else None, ids20, rkeys)))
    # 2. writer: a late record after rotation never reopens the closed segment
    spool, closed = tmpdir(), []
    w = SegmentWriter(spool, ["NIFTY"], on_closed=closed.append)
    for i in range(1000):
        w.write("NIFTY", {"k": "pkt", "tid": i}, ist_ns(DAY, "09:19:00") + i * 10**7)
    w.tick(ist_ns(DAY, "09:20:00"))
    w.write("NIFTY", {"k": "pkt", "tid": "late"}, ist_ns(DAY, "09:19:59.999"))
    w.write("NIFTY", {"k": "pkt", "tid": "next"}, ist_ns(DAY, "09:20:00.010"))
    w.close_all()
    closed[:] = [finish_part(c) for c in closed]
    got = {os.path.basename(p): _gz_ids(open(p, "rb").read()) for p in closed}
    cells.append((got.get("seg_0915.ndjson.gz") == list(range(1000)) and got.get("seg_0920.ndjson.gz") == ["late", "next"]
                  and len(closed) == 2 and w.late_records == 1,
                  "late record after tick: files %s; seg_0915 %d packets; late_records=%d"
                  % ({k: len(v) for k, v in got.items()}, len(got.get("seg_0915.ndjson.gz", [])), w.late_records)))
    # 3. finish_part never overwrites a .gz: an existing different file, and an already-uploaded key
    d = os.path.join(tmpdir(), "NIFTY", DAY)
    os.makedirs(d)
    old = os.path.join(d, "seg_0915.ndjson.gz")
    open(old, "wb").write(gzip.compress(b'{"k":"pkt","tid":"original"}\n', mtime=0))
    before = open(old, "rb").read()
    part = os.path.join(d, "seg_0915.ndjson.part")
    open(part, "w").write('{"k":"pkt","tid":"second"}\n')
    r1 = finish_part(part)
    open(part, "w").write('{"k":"pkt","tid":"third"}\n')
    r2 = finish_part(part, taken=lambda p: p.endswith("seg_0915_r2.ndjson.gz"))
    cells.append((open(old, "rb").read() == before and os.path.basename(r1) == "seg_0915_r1.ndjson.gz"
                  and os.path.basename(r2) == "seg_0915_r3.ndjson.gz" and not os.path.exists(part),
                  "existing .gz untouched; new files %s, %s (r2 skipped: already uploaded)"
                  % (os.path.basename(r1), os.path.basename(r2))))
    # crash between gzip and .part removal: the identical re-gzip is the same object, not an _r1
    open(part, "w").write('{"k":"pkt","tid":"x"}\n')
    first = finish_part(part)
    open(part, "w").write('{"k":"pkt","tid":"x"}\n')
    again = finish_part(part)
    cells.append((first == again, "identical re-gzip after a crash reuses %s" % os.path.basename(again)))
    return cells


class TokenException(Exception):
    """Same class name as kiteconnect.exceptions.TokenException (the runner matches by name)."""


class ProbeKite(FakeKite):
    """profile() raises `exc` when armed, and records whether another thread could take the
    recorder lock DURING the call (the REST call must not hold it)."""

    def __init__(self):
        super().__init__()
        self.exc = None
        self.rec = None
        self.lock_free_during_profile = []

    def profile(self):
        import threading
        if self.rec is not None and self.exc is not None:
            got = []

            def probe():
                ok = self.rec.lock.acquire(timeout=0.5)
                got.append(ok)
                if ok:
                    self.rec.lock.release()
            th = threading.Thread(target=probe)
            th.start()
            th.join(2)
            self.lock_free_during_profile.append(bool(got and got[0]))
        self.calls.append("profile")
        if self.exc is not None:
            raise self.exc
        return {"user_id": "XX0000"}


def g_token_midsession():
    cells = []
    kite = ProbeKite()
    rec, clock, tickers = make_recorder(kite=kite)
    kite.rec = rec
    t = boot_open_day(rec, clock, tickers)
    fut = TOK[("NIFTY", "FUT")]
    clock.set(ist_ns(DAY, "10:00:00"))
    t.on_ticks(t, [full_pkt(fut, 25000, 100, DAY, "10:00:00", tid="before-drop")])
    rec.step(clock.now_ns())
    clock.set(ist_ns(DAY, "10:00:05"))
    t.on_close(t, 1006, "WebSocket connection upgrade failed (403 - Forbidden)")
    n_prof = kite.calls.count("profile")
    # inside 60 s: no probe
    clock.set(ist_ns(DAY, "10:01:00"))
    c1 = rec.step(clock.now_ns())
    no_early = kite.calls.count("profile") == n_prof
    # > 60 s, network error: not a token verdict, keep running
    kite.exc = ConnectionError("dns")
    clock.set(ist_ns(DAY, "10:01:06"))
    c2 = rec.step(clock.now_ns())
    # next probe (60 s later), token rejected -> close, drain, TOKEN_FAIL, exit 1
    kite.exc = TokenException("Incorrect `api_key` or `access_token`.")
    clock.set(ist_ns(DAY, "10:02:07"))
    c3 = rec.step(clock.now_ns())
    hb = json.load(open(rec.heartbeat_path))
    objs = rec.uploader.s3.objects
    seg = "NIFTY/%s/seg_1000.ndjson.gz" % DAY
    ids = _gz_ids(objs[seg]) if seg in objs else []
    ctl = [json.loads(l) for l in gzip.decompress(objs.get(seg, gzip.compress(b""))).decode().splitlines()]
    tf = [r for r in ctl if r.get("ctl") == "error" and r.get("code") == "TOKEN_FAIL"]
    cells.append((no_early and c1 is None and c2 is None and kite.calls.count("profile") == n_prof + 2,
                  "no probe before 60 s; network error -> keep running (exits %s, %s); probes=%d"
                  % (c1, c2, kite.calls.count("profile") - n_prof)))
    cells.append((c3 == 1 and hb["state"] == "TOKEN_FAIL", "token rejected -> exit %s, heartbeat %s" % (c3, hb["state"])))
    cells.append(("before-drop" in ids and tf and not rec.uploader.pending() and ("close",) in t.calls,
                  "open segment closed + uploaded before exit (%s has %s, TOKEN_FAIL ctl=%d), queue empty=%s, ticker closed=%s"
                  % (seg.split("/")[-1], ids, len(tf), not rec.uploader.pending(), ("close",) in t.calls)))
    cells.append((kite.lock_free_during_profile and all(kite.lock_free_during_profile),
                  "recorder lock free during the REST profile() call: %s" % kite.lock_free_during_profile))
    cells.append(("session/%s/daily_report_%s.json" % (DAY, DAY) not in objs,
                  "no daily report written (the day continues after the restart)"))
    return cells


def g_sigterm():
    import signal
    from services.tape_runner.__main__ import install_signal_handlers
    cells = []
    rec, clock, tickers = make_recorder()
    t = boot_open_day(rec, clock, tickers)
    fut = TOK[("NIFTY", "FUT")]
    clock.set(ist_ns(DAY, "11:02:00"))
    t.on_ticks(t, [full_pkt(fut, 25000, 100, DAY, "11:02:00", tid="pre-term")])
    rec.step(clock.now_ns())
    fallback = []
    old = signal.signal(signal.SIGTERM, lambda s, f: fallback.append(s))   # never let a test die on SIGTERM
    try:
        install_signal_handlers(rec)
        os.kill(os.getpid(), signal.SIGTERM)
    finally:
        signal.signal(signal.SIGTERM, old)
    clock.set(ist_ns(DAY, "11:02:01"))
    code = rec.step(clock.now_ns())
    objs = rec.uploader.s3.objects
    seg = "NIFTY/%s/seg_1100.ndjson.gz" % DAY
    recs = [json.loads(l) for l in gzip.decompress(objs[seg]).decode().splitlines()] if seg in objs else []
    hb = json.load(open(rec.heartbeat_path))
    cells.append((rec.term_requested and not fallback, "SIGTERM reached the recorder handler: %s (fallback hit: %s)"
                  % (rec.term_requested, bool(fallback))))
    cells.append((code == 0 and hb["state"] == "STOPPED", "exit %s, heartbeat %s" % (code, hb["state"])))
    cells.append((any(r.get("tid") == "pre-term" for r in recs) and any(r.get("code") == "SIGTERM" for r in recs)
                  and not rec.uploader.pending() and not any(f.endswith(".part") for _, _, fs in os.walk(rec.spool) for f in fs),
                  "open segment closed, uploaded and verified before exit (%s in S3: %s); no .part left" % (seg.split("/")[-1], seg in objs)))
    cells.append(("session/%s/daily_report_%s.json" % (DAY, DAY) not in objs, "no daily report on SIGTERM"))
    # S3 down during the drain: bounded at 60 s and nothing deleted
    rec2, clock2, tk2 = make_recorder(s3=FakeS3("fail"))
    t2 = boot_open_day(rec2, clock2, tk2)
    clock2.set(ist_ns(DAY, "11:02:00"))
    t2.on_ticks(t2, [full_pkt(fut, 25000, 100, DAY, "11:02:00")])
    rec2.request_stop()
    t0 = ist_ns(DAY, "11:02:01")
    clock2.set(t0)
    code2 = rec2.step(t0)
    spent = (clock2.now_ns() - t0) / 1e9
    left = rec2.uploader.pending()
    cells.append((code2 == 0 and 59 <= spent <= 62 and left and all(os.path.exists(p) for p in left),
                  "S3 down: exit %s after %.0f s of draining; %d files kept in the spool" % (code2, spent, len(left))))
    return cells


def g_torn_line():
    from services.tape_runner.segments import SegmentWriter, finish_part
    spool = tmpdir()
    w0 = SegmentWriter(spool, ["NIFTY"], on_closed=lambda p: None)
    part = w0.part_path("NIFTY", ist_ns(DAY, "10:00:00"))
    os.makedirs(os.path.dirname(part))
    with open(part, "w") as fh:          # what a SIGKILL mid-write leaves behind
        fh.write('{"k":"pkt","tid":1}\n{"k":"pkt","tid":2}\n{"k":"pkt","tid":3,"last_pr')
    closed = []
    w = SegmentWriter(spool, ["NIFTY"], on_closed=closed.append, process_start_ns=9)   # the restarted process
    for i in (4, 5):
        w.write("NIFTY", {"k": "pkt", "tid": i}, ist_ns(DAY, "10:00:%02d" % (10 + i)))
    w.close_all()
    lines = gzip.decompress(open(finish_part(closed[0]), "rb").read()).decode().splitlines()
    good, bad = [], []
    for l in lines:
        try:
            good.append(json.loads(l))
        except ValueError:
            bad.append(l)
    tids = [r.get("tid") for r in good if r.get("k") == "pkt"]
    rot = [r for r in good if r.get("ctl") == "rotate" and r.get("process_start_ns") == 9]
    return [(tids == [1, 2, 4, 5] and bad == ['{"k":"pkt","tid":3,"last_pr'] and rot and w.torn_repairs == 1,
             "after reopen: valid packets %s, invalid lines %s (only the torn one), restart rotate ctl=%d, repairs=%d"
             % (tids, bad, len(rot), w.torn_repairs))]


def g_boot_start():
    cells = []
    td = _directives(open(os.path.join(ROOT, "services", "tape_runner", "tape-runner.timer")).read())
    cells.append((("OnBootSec", "60") in td and ("OnCalendar", "Mon..Fri *-*-* 08:50:00 Asia/Kolkata") in td,
                  "timer: OnBootSec=60 %s, weekday 08:50 IST calendar %s"
                  % (("OnBootSec", "60") in td, ("OnCalendar", "Mon..Fri *-*-* 08:50:00 Asia/Kolkata") in td)))
    # boot at 03:00 IST: exit 0 without touching Kite (the 08:50 timer starts a fresh process)
    k = FakeKite()
    rec, clock, tickers = make_recorder(kite=k, start="03:00")
    code = rec.step(clock.now_ns())
    cells.append((code == 0 and not k.calls and not tickers and json.load(open(rec.heartbeat_path))["state"] == "EARLY_EXIT",
                  "boot 03:00: exit %s, Kite calls %s, ticker %s" % (code, k.calls, bool(tickers))))
    # boot at 11:00 IST (reboot mid-session): records from there
    k = FakeKite()
    rec, clock, tickers = make_recorder(kite=k, start="11:00")
    code = rec.step(clock.now_ns())
    if tickers:
        tickers[0].on_connect(tickers[0], {})
    cells.append((code is None and "profile" in k.calls and tickers and len(tickers[0].subscribed) >= 4,
                  "boot 11:00: keeps running (exit %s), profile+resolve done, %d tokens subscribed"
                  % (code, len(tickers[0].subscribed) if tickers else 0)))
    # boot at 16:00 IST: only re-ships the spool, no Kite
    k = FakeKite()
    root = tmpdir()
    left = os.path.join(root, "spool", "NIFTY", DAY)
    os.makedirs(left)
    open(os.path.join(left, "seg_1525.ndjson.part"), "w").write('{"k":"pkt","tid":"leftover"}\n')
    rec, clock, tickers = make_recorder(kite=k, start="16:00", root=root)
    code = rec.step(clock.now_ns())
    shipped = "NIFTY/%s/seg_1525.ndjson.gz" % DAY in rec.uploader.s3.objects
    cells.append((code == 0 and not k.calls and shipped, "boot 16:00: exit %s, Kite calls %s, leftover shipped %s"
                  % (code, k.calls, shipped)))
    return cells


def g_gzip_offthread():
    import threading
    from services.tape_runner import segments as segmod
    from services.tape_runner.segments import SegmentWriter
    cells = []
    # 1. rotation on the websocket thread closes the file but never gzips there
    calls = []
    real = segmod._gzip_into

    def spy(src, path):
        calls.append(threading.current_thread().name)
        return real(src, path)
    segmod._gzip_into = spy
    try:
        rec, clock, tickers = make_recorder()
        t = boot_open_day(rec, clock, tickers)
        fut = TOK[("NIFTY", "FUT")]
        clock.set(ist_ns(DAY, "09:24:59"))
        t.on_ticks(t, [full_pkt(fut, 25000, 75, DAY, "09:24:59", tid="a")])
        rec.uploader.process_once(clock.now_ns())       # ship everything closed so far

        def ws():
            clock.set(ist_ns(DAY, "09:25:01"))
            t.on_ticks(t, [full_pkt(fut, 25000, 150, DAY, "09:25:01", tid="b")])   # crosses 09:25: rotation
        th = threading.Thread(target=ws, name="ticker")
        th.start()
        th.join(5)
        names = sorted(os.listdir(os.path.join(rec.spool, "NIFTY", DAY)))
        on_ws = [c for c in calls if c == "ticker"]
        rec.uploader.process_once(clock.now_ns())
        key = "NIFTY/%s/seg_0920.ndjson.gz" % DAY
        ids = _gz_ids(rec.uploader.s3.objects[key]) if key in rec.uploader.s3.objects else []
    finally:
        segmod._gzip_into = real
    cells.append((not on_ws and "seg_0920.ndjson.closed" in names and "seg_0920.ndjson.gz" not in names,
                  "rotation on the ws thread: gzip calls on it=%d; spool after rotation %s" % (len(on_ws), names)))
    cells.append(("a" in ids and calls and set(calls) == {"MainThread"},
                  "upload thread gzipped + shipped %s (ids %s); gzip threads %s" % (key.split("/")[-1], ids, sorted(set(calls)))))
    # 2. crash recovery: a pending .closed and an earlier .part are both shipped by the next start
    root = tmpdir()
    d = os.path.join(root, "spool", "NIFTY", DAY)
    os.makedirs(d)
    open(os.path.join(d, "seg_0930.ndjson.closed"), "w").write('{"k":"pkt","tid":"closed-pending"}\n')
    open(os.path.join(d, "seg_0935.ndjson.part"), "w").write('{"k":"pkt","tid":"part-earlier"}\n')
    rec, clock, tickers = make_recorder(start="10:00", root=root)
    rec.step(clock.now_ns())
    objs = rec.uploader.s3.objects
    got = {k.split("/")[-1]: _gz_ids(v) for k, v in objs.items() if k.startswith("NIFTY/")}
    cells.append((got.get("seg_0930.ndjson.gz") == ["closed-pending"] and got.get("seg_0935.ndjson.gz") == ["part-earlier"]
                  and not [f for f in os.listdir(d) if f.endswith((".closed", ".part")) and not f.startswith("seg_1000.")],
                  "recovery after a crash shipped %s" % got))
    # 3. a pending .closed is never replaced when the same segment is closed again (restart)
    spool = tmpdir()
    w1 = SegmentWriter(spool, ["NIFTY"], on_closed=lambda p: None)
    w1.write("NIFTY", {"k": "pkt", "tid": "first-process"}, ist_ns(DAY, "10:00:01"))
    first = w1.close("NIFTY")
    w2 = SegmentWriter(spool, ["NIFTY"], on_closed=lambda p: None)
    w2.write("NIFTY", {"k": "pkt", "tid": "second-process"}, ist_ns(DAY, "10:00:20"))
    second = w2.close("NIFTY")
    def text(path):
        if not os.path.exists(path):
            return ""
        raw = open(path, "rb").read()
        return (gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw).decode()
    a, b2 = text(first), text(second)
    cells.append((first != second and "first-process" in a and "second-process" in b2,
                  "second close of seg_1000 -> %s; first kept=%s" % (os.path.basename(second), "first-process" in a)))
    return cells


def g_rehearsal_hooks_unset():
    """Production behaviour with TAPE_KEY_PREFIX / TAPE_REHEARSAL_KEEP unset is unchanged: keys are
    the spool-relative paths, no keep copy is made anywhere, and a stray prefix cannot leave
    _rehearsal/. The set case is exercised too, because the rehearsal depends on it."""
    from services.tape_runner import config
    from services.tape_runner.uploader import Uploader
    cells = []
    env = {k: v for k, v in os.environ.items() if not k.startswith("TAPE_")}
    code = ("import sys;sys.path.insert(0,%r);from services.tape_runner import config as c;"
            "print(repr((c.KEY_PREFIX, c.REHEARSAL_KEEP)))" % ROOT)
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True).stdout.strip()
    cells.append((out == "('', '')", "env unset -> (KEY_PREFIX, REHEARSAL_KEEP) = %s" % out))
    # a full day with the defaults, cwd inside the test root so a stray relative keep copy would show
    root = tmpdir()
    old = os.getcwd()
    os.chdir(root)
    try:
        rec, clock, tickers = make_recorder(root=root)
        t = boot_open_day(rec, clock, tickers)
        clock.set(ist_ns(DAY, "10:00:00"))
        t.on_ticks(t, [full_pkt(TOK[("NIFTY", "FUT")], 25000, 100, DAY, "10:00:00")])
        run_to_stop(rec, clock)
    finally:
        os.chdir(old)
    keys = sorted(rec.uploader.s3.objects)
    bad = [k for k in keys if not k.startswith(("NIFTY/", "SENSEX/", "session/"))]
    extra = sorted({os.path.relpath(os.path.join(dp, f), root).split(os.sep)[0]
                    for dp, _, fs in os.walk(root) for f in fs} - {"spool", "state", "manifest", "heartbeat.json"})
    cells.append((rec.uploader.key_prefix == "" and rec.uploader.keep_dir == "" and keys and not bad and not extra,
                  "defaults: %d keys, non-production keys %s, files outside spool/state/manifest %s"
                  % (len(keys), bad or "none", extra or "none")))
    refused = []
    for pfx, keep in (("NIFTY/", ""), ("_rehearsal/", ""), ("_rehearsal/../x/", ""), ("", "/tmp/k"), ("_rehearsal/a", "")):
        try:
            config.check_rehearsal_hooks(pfx, keep)
        except ValueError:
            refused.append((pfx, keep))
    cells.append((len(refused) == 5, "refused %d/5 invalid settings (non-_rehearsal prefix, keep without prefix)" % len(refused)))
    # set case: prefix on the key, keep copy byte-identical, manifest/counts still keyed by date/symbol
    r2 = tmpdir()
    spool = os.path.join(r2, "spool")
    p = _seg_file(spool, body=b"segment-bytes")
    keep = os.path.join(r2, "keep")
    s3 = FakeS3("ok")
    u = Uploader(s3, "b", spool, os.path.join(r2, "manifest"), key_prefix="_rehearsal/T1/", keep_dir=keep)
    u.enqueue(p)
    u.process_once(0)
    k = "_rehearsal/T1/NIFTY/%s/seg_0915.ndjson.gz" % DAY
    kept = os.path.join(keep, k)
    cells.append((list(s3.objects) == [k] and os.path.exists(kept) and open(kept, "rb").read() == b"segment-bytes"
                  and u.manifest_lines(DAY) and list(u.counts) == ["NIFTY"],
                  "prefix set: key %s, keep copy %s, manifest day file %s, counts %s"
                  % (list(s3.objects), os.path.exists(kept), bool(u.manifest_lines(DAY)), list(u.counts))))
    return cells


def g_fsync_offlock():
    """No segment fsync while the recorder lock is held (the rehearsal measured ~190 ms on_ticks
    stalls from a 116-232 MB fsync at rotation); the upload thread fsyncs each .closed file before
    gzipping it; a .closed left by a crash between the rename and that fsync is fsynced and shipped."""
    import threading
    from services.tape_runner import segments as segmod
    cells = []
    events = []
    real_fsync, real_gz = os.fsync, segmod._gzip_into
    holder = {"rec": None}

    def spy_fsync(fd):
        try:
            path = os.readlink("/proc/self/fd/%d" % fd)
        except OSError:
            path = "?"
        rec = holder["rec"]
        owned = bool(rec is not None and rec.lock._is_owned())
        events.append(("fsync", os.path.basename(path), threading.current_thread().name, owned))
        return real_fsync(fd)

    def spy_gz(src, path):
        events.append(("gzip", os.path.basename(src), threading.current_thread().name, None))
        return real_gz(src, path)
    os.fsync, segmod._gzip_into = spy_fsync, spy_gz
    try:
        rec, clock, tickers = make_recorder()
        holder["rec"] = rec
        t = boot_open_day(rec, clock, tickers)
        fut = TOK[("NIFTY", "FUT")]
        clock.set(ist_ns(DAY, "09:24:59"))
        t.on_ticks(t, [full_pkt(fut, 25000, 75, DAY, "09:24:59", tid="a")])

        def ws():
            clock.set(ist_ns(DAY, "09:25:01"))
            t.on_ticks(t, [full_pkt(fut, 25000, 150, DAY, "09:25:01", tid="b")])   # rotation on 'ticker'
        th = threading.Thread(target=ws, name="ticker")
        th.start()
        th.join(5)
        rec.step(ist_ns(DAY, "09:25:02"))        # main tick rotates SENSEX; then the upload pass
        seg_events = [e for e in events if ".ndjson." in e[1]]
        under_lock = [e for e in seg_events if e[0] == "fsync" and e[3]]
        on_ticker = [e for e in seg_events if e[0] == "fsync" and e[2] == "ticker"]
        cells.append((not under_lock and not on_ticker,
                      "segment fsyncs under the recorder lock: %d, on the ws thread: %d" % (len(under_lock), len(on_ticker))))
        order_ok, closed_names = True, sorted({e[1] for e in seg_events if e[0] == "gzip"})
        for name in closed_names:
            i_f = next((i for i, e in enumerate(seg_events) if e[0] == "fsync" and e[1] == name), None)
            i_g = next(i for i, e in enumerate(seg_events) if e[0] == "gzip" and e[1] == name)
            order_ok &= i_f is not None and i_f < i_g
        cells.append((closed_names and order_ok, "each .closed fsynced before its gzip: %s (%s)" % (order_ok, closed_names)))
        # crash after the rename, before the upload thread's fsync: the next start fsyncs and ships it
        events.clear()
        root = tmpdir()
        d = os.path.join(root, "spool", "NIFTY", DAY)
        os.makedirs(d)
        open(os.path.join(d, "seg_0930.ndjson.closed"), "w").write('{"k":"pkt","tid":"renamed-not-synced"}\n')
        rec2, clock2, tk2 = make_recorder(start="10:00", root=root)
        holder["rec"] = rec2
        rec2.step(clock2.now_ns())
        obj = rec2.uploader.s3.objects.get("NIFTY/%s/seg_0930.ndjson.gz" % DAY)
        synced = [e for e in events if e[0] == "fsync" and e[1] == "seg_0930.ndjson.closed"]
        cells.append((obj is not None and _gz_ids(obj) == ["renamed-not-synced"] and synced,
                      "crash between rename and fsync: fsynced %d time(s), shipped %s" % (len(synced), obj is not None)))
    finally:
        os.fsync, segmod._gzip_into = real_fsync, real_gz
    return cells


def g_install_root_reads():
    """install.sh reads requirements.txt as root and hands user tape only the pins as arguments:
    no command run as tape may name the clone ($HERE / $REPO / requirements / /home), and the tape-side
    check reads nothing from disk. The pin extraction is run for real against requirements.txt."""
    path = os.path.join(ROOT, "services", "tape_runner", "install.sh")
    text = open(path).read()
    lines = text.splitlines()
    tape_lines = [l for l in lines if "sudo -u tape" in l]
    bad = [l.strip() for l in tape_lines if any(x in l for x in ("$HERE", "$REPO", "requirements", "/home"))]
    i = next((n for n, l in enumerate(lines) if "sudo -u tape" in l and "<<'PY'" in l), None)
    body = []
    if i is not None:
        for l in lines[i + 1:]:
            if l.strip() == "PY":
                break
            body.append(l)
    body_s = "\n".join(body)
    pins_line = next((l for l in lines if l.startswith("PINS=")), "")
    root_reads = "$HERE/requirements.txt" in text and "sudo -u tape" not in pins_line
    script = "\n".join(lines[lines.index(pins_line): lines.index(pins_line) + 2]) if pins_line else "false"
    req_dir = os.path.join(ROOT, "services", "tape_runner")
    out = subprocess.run(["bash", "-c", "HERE=%s; %s; echo \"$PINS\"" % (req_dir, script)],
                         capture_output=True, text=True).stdout.split()
    want = [l.split("#")[0].strip() for l in open(os.path.join(req_dir, "requirements.txt"))
            if "==" in l.split("#")[0]]
    return [
        (tape_lines and not bad, "commands run as tape: %d; naming the clone: %s" % (len(tape_lines), bad or "none")),
        (i is not None and "open(" not in body_s and "sys.argv[1:]" in body_s,
         "tape-side venv check reads pins from argv, opens no file: %s" % (i is not None and "open(" not in body_s)),
        (root_reads and out == want, "requirements.txt read as root -> pins %s (requirements.txt: %s)" % (out, want)),
    ]


GUARDS = [("classify-synthetic", g_classify_synthetic), ("classify-purity", g_classify_purity),
          ("segments-rotate", g_segments_rotate), ("upload-verify", g_upload_verify),
          ("subs-grow-only", g_subs_grow_only), ("subs-half-width", g_subs_half_width),
          ("ctl-records", g_ctl_records), ("spool-cap", g_spool_cap),
          ("token-fail", g_token_fail), ("closed-day", g_closed_day), ("fence", g_fence),
          ("no-db-no-dhan", g_no_db_no_dhan), ("smoke-s3", g_smoke_s3), ("segment-race", g_segment_race),
          ("token-midsession", g_token_midsession), ("sigterm", g_sigterm),
          ("torn-line", g_torn_line), ("boot-start", g_boot_start),
          ("gzip-offthread", g_gzip_offthread), ("rehearsal-hooks-unset", g_rehearsal_hooks_unset),
          ("fsync-offlock", g_fsync_offlock), ("install-root-reads", g_install_root_reads)]


# ======================================================================== unit checks (not guards)
def u_timestamps_two_tz():
    code = ("import sys;sys.path.insert(0,%r);from datetime import datetime;"
            "from services.tape_runner.serialize import to_ist_iso;"
            "print(to_ist_iso(datetime.fromtimestamp(%d)))" % (ROOT, ist_ns(DAY, "09:25") // 10**9))
    outs = {}
    for tz in ("UTC", "Asia/Kolkata", "America/New_York"):
        env = dict(os.environ, TZ=tz)
        outs[tz] = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True).stdout.strip()
    want = "2026-11-02T09:25:00+05:30"
    return [(set(outs.values()) == {want}, "epoch of 09:25 IST rendered %s (want %s)" % (outs, want))]


def u_gzip_deterministic():
    from services.tape_runner.segments import gzip_file
    d = tmpdir()
    src = os.path.join(d, "a.part")
    open(src, "w").write("line\n" * 1000)
    a = open(gzip_file(src, os.path.join(d, "a.gz")), "rb").read()
    os.utime(src, (1, 1))
    b = open(gzip_file(src, os.path.join(d, "b.gz")), "rb").read()
    return [(a == b and gzip.decompress(a) == b"line\n" * 1000, "gzip bytes identical across runs/mtimes: %s" % (a == b))]


def u_resolve():
    from services.tape_runner.instruments import resolve
    u = resolve(FakeKite(), date(2026, 11, 2))
    n, s = u.symbols["NIFTY"], u.symbols["SENSEX"]
    ok = (n.index.token == 256265 and s.index.token == 265 and n.future.token == TOK[("NIFTY", "FUT")]
          and all(i.expiry == "2026-11-04" for i in n.options.values()) and len(n.strikes) == 121
          and len(n.window_tokens(n.atm_pos(25010))) == WIN["NIFTY"]
          and len(s.window_tokens(s.atm_pos(80000))) == WIN["SENSEX"])
    u2 = resolve(FakeKite(), date(2026, 11, 4))          # expiry day: front is today
    u3 = resolve(FakeKite(), date(2026, 11, 5))          # day after: next weekly
    return [(ok, "front expiry 2026-11-04, front future, windows %d/%d, decoy name excluded" % (WIN["NIFTY"], WIN["SENSEX"])),
            (u2.symbols["NIFTY"].options[(25000.0, "CE")].expiry == "2026-11-04"
             and u3.symbols["NIFTY"].options[(25000.0, "CE")].expiry == "2026-11-11", "expiry-day and day-after roll")]


def u_restart_state():
    root = tmpdir()
    rec, clock, tickers = make_recorder(root=root)
    t = boot_open_day(rec, clock, tickers)
    clock.set(ist_ns(DAY, "10:00:00"))
    t.on_ticks(t, [full_pkt(TOK[("NIFTY", "FUT")], 25000, 100, DAY, "10:00:00")])
    rec.step(clock.now_ns())
    n_before = len(rec.subscribed)
    pk = rec.stats.packets["NIFTY"]
    # process dies; a new one starts at 11:00 on the same root
    from services.tape_runner.recorder import Recorder
    clock2 = ManualClock(ist_ns(DAY, "11:00:00"))
    tk = []
    rec2 = Recorder(FakeKite(), lambda: tk.append(FakeTicker()) or tk[-1], rec.uploader.s3, clock2, root=root,
                    bucket="b", threaded=False, log=lambda m: None)
    rec2.step(clock2.now_ns())
    tk[0].on_connect(tk[0], {})
    return [(rec2.stats.packets["NIFTY"] == pk and len(rec2.stats.restarts) == 1 and rec2.options_on
             and tk[0].subscribed == set(rec.subscribed) and len(rec2.subscribed) == n_before,
             "restart resumes counters (%d pkts), restores %d subscriptions, restarts=%d"
             % (rec2.stats.packets["NIFTY"], len(tk[0].subscribed), len(rec2.stats.restarts)))]


def u_report_gaps_and_skew():
    rec, clock, tickers = make_recorder()
    t = boot_open_day(rec, clock, tickers)
    sfut = TOK[("SENSEX", "FUT")]
    fut = TOK[("NIFTY", "FUT")]
    sec = ist_ns(DAY, "09:15:00")
    vol = 0
    plan = []
    s = 0
    # T0.2 (operator ruling 2026-12-10): the futures here expire 2026-11-25, not today, so they trade to the 15:45 close
    # and the gap window ends there; the feed runs to 15:45 (last packet 15:44:57.4, trailing 2.6 s, not a gap).
    while s < 6 * 3600 + 30 * 60:
        plan.append(s)
        s += 12 if s == 3600 else (75 if s == 7202 else 5)   # one 12 s and one 75 s gap planted
    for s in plan:
        ns = sec + s * 10**9 + 400_000_000                    # receive 0.4 s after the exchange second
        clock.set(ns)
        hms = (datetime(2026, 11, 2, 9, 15) + timedelta(seconds=s)).strftime("%H:%M:%S")
        vol += 75
        t.on_ticks(t, [full_pkt(fut, 25000, vol, DAY, hms), full_pkt(sfut, 80000, vol, DAY, hms)])
        if s % 60 == 0:
            rec.step(ns)
    run_to_stop(rec, clock)
    rep = json.loads(rec.uploader.s3.objects["session/%s/daily_report_%s.json" % (DAY, DAY)])
    n = rep["symbols"]["NIFTY"]
    g10 = [g["seconds"] for g in n["feed_gaps_gt10s"]]
    g60 = [g["seconds"] for g in n["feed_gaps_gt60s"]]
    sk = n["clock_skew"]
    man = rec.uploader.s3.objects.get("session/%s/MANIFEST.sha256" % DAY, b"").decode()
    keys_in_man = {l.split("  ")[1] for l in man.splitlines()}
    expect_keys = set(rec.uploader.s3.objects) - {"session/%s/MANIFEST.sha256" % DAY}
    # Rule 0: the skew check must be able to fail -- a naive IST wall time mislabelled as the
    # process zone (the TD-029 shape) has to read FAIL.
    from services.tape_runner.serialize import packet_record, skew_seconds
    from services.tape_runner.stats import skew_verdict
    recv = ist_ns(DAY, "10:00:00")
    wrong = full_pkt(fut, 1, 1, DAY, "10:00:00")
    wrong["exchange_timestamp"] = datetime(2026, 11, 2, 10, 0, 0) if os.environ.get("TZ", "UTC") != "Asia/Kolkata" \
        else datetime(2026, 11, 2, 4, 30, 0)
    bad = skew_seconds(packet_record(wrong, "NIFTY", "FUT", recv))
    return [
        (g10 == [12.0, 75.0] and g60 == [75.0], "gaps >10s %s, >60s %s" % (g10, g60)),
        (sk["verdict"] == "OK" and 0.3 <= sk["median_s"] <= 0.5 and sk["max_s"] < 1,
         "clock skew NIFTY median %s s max %.3f s n=%d verdict %s" % (sk["median_s"], sk["max_s"], sk["n"], sk["verdict"])),
        (skew_verdict(bad) == "FAIL", "mislabelled naive timestamp reads skew %.0f s -> %s" % (bad, skew_verdict(bad))),
        (keys_in_man == expect_keys and rep["closed"] is None and rep["classified"] is None,
         "MANIFEST.sha256 lists %d keys = every uploaded object incl. the report" % len(keys_in_man)),
        (all(k in n for k in ("packets", "packets_per_minute", "reconnects", "uploads", "spool_high_water_bytes",
                              "subscribed_count", "last_packet_ist", "clock_skew")), "report per-symbol fields present"),
    ]


def u_smoke_skew_fails_loudly():
    from services.tape_runner.smoke import run_smoke

    class T(FakeTicker):
        def __init__(self, ts_fn):
            super().__init__()
            self.ts_fn = ts_fn

        def connect(self, threaded=False, **kw):
            self.on_connect(self, {})
            self.on_ticks(self, [idx_pkt("NIFTY", 25000, DAY, "10:00:00", exchange_timestamp=self.ts_fn())])

    cells = []
    for label, fn, want in (("correct", lambda: kite_naive(DAY, "10:00:00"), 0),
                            ("ist-wall-time-as-local", lambda: datetime(2026, 11, 2, 10, 0, 0)
                             if os.environ.get("TZ", "UTC") != "Asia/Kolkata" else datetime(2026, 11, 2, 4, 30), 3)):
        out = []
        code = run_smoke(FakeKite(), lambda: T(fn), ManualClock(ist_ns(DAY, "10:00:01")), wait_s=0, out=out.append)
        skew_lines = [l for l in out if "CLOCK_SKEW NIFTY" in l]
        cells.append((code == want and skew_lines and (want == 0 or any("SMOKE FAIL: CLOCK SKEW" in l for l in out)),
                      "smoke %s: exit %s; %s" % (label, code, skew_lines[0] if skew_lines else "no skew line")))
    return cells


UNITS = [u_timestamps_two_tz, u_gzip_deterministic, u_resolve, u_restart_state, u_report_gaps_and_skew,
         u_smoke_skew_fails_loudly]


def main():
    results = []
    guards = [(n, f) for n, f in GUARDS if ARGS.only in (None, n)]
    for name, fn in guards:
        try:
            cells = fn()
            ok = bool(cells) and all(c[0] for c in cells)
        except Exception:
            cells = [(False, "EXCEPTION " + traceback.format_exc().strip().splitlines()[-1])]
            ok = False
        results.append((name, ok))
        print("%s %s" % ("PASS" if ok else "FAIL", name))
        for c in cells:
            print("    [%s] %s" % ("ok" if c[0] else "XX", c[1]))
    unit_ok = unit_n = 0
    if ARGS.only is None:
        for fn in UNITS:
            try:
                cells = fn()
            except Exception:
                cells = [(False, "EXCEPTION " + traceback.format_exc().strip().splitlines()[-1])]
            for c in cells:
                unit_n += 1
                unit_ok += bool(c[0])
                print("    unit %s [%s] %s" % (fn.__name__, "ok" if c[0] else "XX", c[1]))
    for d in TMP:
        shutil.rmtree(d, ignore_errors=True)
    g_ok = sum(1 for _, ok in results if ok)
    passed = g_ok == len(results) and unit_ok == unit_n and results
    print("TAPE T0 %s (%d/%d guards, %d/%d unit checks)" % ("PASS" if passed else "FAIL", g_ok, len(results),
                                                         unit_ok, unit_n))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
