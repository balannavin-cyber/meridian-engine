#!/usr/bin/env python3
"""MR-DATA step 5: THE THIRD BUILDER VERSION, for SENSEX's older year (proposal DATA1_SENSEX_build_proposal_2027-01-02.md, accepted by the engine 2 Jan 2027). Run through data1_month3.py only.

It is the second version, unchanged and imported, and that is the first one with its three differences. No figure is made differently. After the rows are made this file does two things, for
SENSEX only; a NIFTY row goes through untouched but for code_sha256:
  a  CUTS the rows to what the gates and the engine allow
       every row       no net gamma, no sign, no DEX (S4); no walls to the stop on the expiry day
       front, ordinary day, before 10:00      no put skew (S6)
       next expiry     prices only: ATM IV, skew, expected move, with the forward behind them. No open interest and nothing that rests on it (G1a)
  b  LABELS them
       WALL_WINDOW_NOT_PROVEN   front, ordinary day, a wall is given (S7)
       SKEW_PUT_OPENING         front, ordinary day, before 10:00
       SKEW_WEAK_CONTROL        next expiry, a skew is given (S6)
       NEXT_PRICES_ONLY         next expiry
     NET_SMALL, DEX_NOT_CHECKED and WALL_STOP_NOT_CHECKED go with their figures. SKEW_NOT_CHECKED stays as for NIFTY: the expiring contract's skew on its expiry day.
     On SENSEX's expiry days the WIDTH of the wall window is not proven (L15); that carries no label, and the table's comment says it
A SESSION THE VENDOR LACKS. On 5 June 2025 SENSEX traded (the stored spot has the whole day) and the option table has no bar. The builder would take 6 June's open-interest change from the close
of 4 June, two sessions. So where a day with a stored spot lies between a day and the session its change starts from, that day's change is blank with NO_PREV_CLOSE: its previous session has no
reading. The same kind of fault as TD-DATA1-NEW-19
ONE INPUT OF ITS OWN: 28 April 2025 has no stored SENSEX spot. On that day alone Fyers' index closes are read, from the file of gate SP1, and spot_source says so.
build_id stays data1-v1; code_sha256 covers all three versions.
"""
import csv
import gzip
import hashlib
import os
from collections import Counter
from datetime import date, timedelta

import data1_build as B
import data1_build2 as B2
import data1_build_check as C

NEW = ("WALL_WINDOW_NOT_PROVEN", "SKEW_PUT_OPENING", "SKEW_WEAK_CONTROL", "NEXT_PRICES_ONLY")
LABELS = B2.LABELS + NEW
NO_SPOT, SPOT_SHA = date(2025, 4, 28), "fca5a689cc358c24577b51cdaa2a869b8f910aed72520a482a5765dfd18df1b1"
NEVER = ("net_cr", "net_sign", "dex_net_cr", "dex_gross_cr", "put_wall_stop", "call_wall_stop", "wall_stop_window_pts", "wall_stop_status")
NOT_NEXT = ("call_oi", "put_oi", "call_oi_chg", "put_oi_chg", "carried_oi_pct", "oldest_carry_date", "max_pain", "put_wall", "call_wall", "wall_window_pts")
GONE = {"NET_SMALL", "DEX_NOT_CHECKED", "WALL_STOP_NOT_CHECKED"}
SECOND_SHA, STORED_SPOT = B2.code_sha, B.spot_day


def code_sha():
    with open(os.path.abspath(__file__), "rb") as f:
        return hashlib.sha256((SECOND_SHA() + "\n").encode() + f.read().replace(b"\r\n", b"\n")).hexdigest()


def cut(x):
    """One SENSEX row of the builder, cut and labelled. The row handed over is not changed."""
    y = dict(x, labels=set(x["labels"]) - GONE)
    y.update(dict.fromkeys(NEVER))
    if y["expiry_rank"] == 2:
        y.update(dict.fromkeys(NOT_NEXT))
        y["labels"] = (y["labels"] - {"WALL_NEAR_TIE"}) | {"NEXT_PRICES_ONLY"}
        if y["skew_put"] is not None or y["skew_call"] is not None:
            y["labels"].add("SKEW_WEAK_CONTROL")
    elif y["trade_date"] != y["expiry_date"]:
        if "OPENING" in y["labels"]:
            y["skew_put"] = None
            y["labels"].add("SKEW_PUT_OPENING")
        if y["put_wall"] is not None or y["call_wall"] is not None:
            y["labels"].add("WALL_WINDOW_NOT_PROVEN")
    return y


def fyers_spot(path=None):
    path = path or os.path.join(B.HERE, "spot_fyers.csv.gz")
    with open(path, "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != SPOT_SHA:
        raise SystemExit("STOPPED: spot_fyers.csv.gz is not the file of gate SP1")
    rows = csv.DictReader(gzip.decompress(raw).decode().splitlines())
    return B.spots_at(sorted((int(r["minute"]), float(r["close"])) for r in rows if r["underlying"] == "SENSEX" and r["day"] == NO_SPOT.isoformat()))


def spot_day(read, sym, day):
    return fyers_spot() if sym == "SENSEX" and day == NO_SPOT else STORED_SPOT(read, sym, day)


def lacking(read, x):
    """Days with a stored spot between the row's day and the session its change starts from: sessions of which the option table has nothing."""
    a, b = x["prev_close_ts"].date(), date.fromisoformat(x["trade_date"])
    return [d for d in (a + timedelta(n) for n in range(1, (b - a).days)) if spot_day(read, x["symbol"], d)]


def no_change(x):
    return dict(x, labels=x["labels"] | {"NO_PREV_CLOSE"}, prev_close_ts=None, call_oi_chg=None, put_oi_chg=None)


def build(read, month, out=print):
    said, sha = [], code_sha()
    rows = B2.build(read, month, said.append)
    for x in rows:
        x["code_sha256"] = sha
        if x["symbol"] == "SENSEX" and x["trade_date"] == NO_SPOT.isoformat():
            x["spot_source"] = "fyers_index_candles"
    rows = [cut(x) if x["symbol"] == "SENSEX" else x for x in rows]
    lost = {}
    for x in rows:
        if x["symbol"] == "SENSEX" and x["prev_close_ts"] is not None and x["trade_date"] not in lost:
            lost[x["trade_date"]] = lacking(read, x)
    rows = [no_change(x) if lost.get(x["trade_date"]) else x for x in rows]
    out(said[0])                                             # the second version's words, but the labels are counted again after the cut
    for d in sorted({x["trade_date"] for x in rows}):
        y = [x for x in rows if x["trade_date"] == d]
        c = Counter(l for x in y for l in x["labels"])
        out("%s  front %s  rows %3d of %d   %s" % (d, min(x["expiry_date"] for x in y), len(y), 2 * len(B.MARKS), "  ".join("%s %d" % (l, c[l]) for l in LABELS if c[l])))
    for d, gone in sorted(lost.items()):
        if gone:
            out("   NO CHANGE on %s: the option table has nothing of the session of %s" % (d, ", ".join(map(str, gone))))
    for t in said:
        if t.startswith(("sessions ", "   NO ROW")) and t != said[0]:
            out(t)
    return rows


def part_a4(read, rows, sym, out):
    """The second version's check A4; for SENSEX on the front expiry, the only one with open interest."""
    return B2.part_a4(read, [r for r in rows if sym != "SENSEX" or r["expiry_rank"] == "1"], sym, out)


def use():
    """Puts this version in the place of the first, for one process."""
    B.build, B.code_sha, B.LABELS, B.spot_day, C.part_a4 = build, code_sha, LABELS, spot_day, part_a4
