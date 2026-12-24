#!/usr/bin/env python3
"""MP-1PM: MP-1's one-at-a-time, half-credit-harvest arm, with the next sale made AT THE MOMENT of a pull-back. File only. EXPLORATORY.

The definition is docs/research/s110/meridian_trade_MP1PM_pullback_at_the_moment_v0.1_FOR_FREEZE_2026-12-24.md. This
file builds what that text defines and nothing else, and refuses to run if the text's sha256 is not the one below. It
reads files only: the stored baseline paths (runtime/s1/S1-paths-<INDEX>.json), the chain store written by
run_chain_store.py (runtime/chain_store/<INDEX>-<EXPIRY>.json.gz) and the margin lane's stored margin by day. No database.

MP-1P could judge a pull-back once a day, at 10:00, because the stored paths hold one entry a day. With the chain store
a sale can be made at any 5-minute checkpoint, at strikes chosen then. One thing changes from MP-1's ONE-H50:

  ONE-H50   MP-1's arm, unchanged: one position a side, closed at half the credit, the 2 x stop, 13:30 on expiry day
            (the reference; it must reproduce MP-1's own figures)
  PBM       a side emptied by a HARVEST is sold again at the first checkpoint that shows a pull-back, in the 0.30-delta
            spread the baseline's own rule chooses at that checkpoint
  NS        a side that was STOPPED is not sold again on that expiry
  PBM-NS    both

The pull-back, judged at every stored checkpoint from 10:00 to 15:00 on the sessions before expiry day, after the
harvest: the index has come back toward the sold side by at least half of one day's move from its most favourable point
since the entry of the last position held on that side (puts: from the highest stored index point; calls: from the
lowest). A day's move is MP-1's: the sold leg's own implied volatility at that checkpoint times sqrt(1 / 252). Where no
spread can be chosen or the day's move cannot be formed, no sale is made at that checkpoint. If no pull-back comes, the
side stays empty. After a stop, PBM sells as MP-1 did: the next day's 10:00 stored position.

  python3 run_mp1pm.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
from datetime import datetime, time
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_chain_store as CS  # noqa: E402
import run_mp1 as M  # noqa: E402
import run_mp1p as P  # noqa: E402
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "MP1PM-v1 (definition v0.1)"
DEFINITION = "meridian_trade_MP1PM_pullback_at_the_moment_v0.1_FOR_FREEZE_2026-12-24.md"
DEFINITION_SHA256 = "802763ab402db4702c377a9834edfa006dafe422e925eaea37465fed0029986d"
HARVEST = "H50"
PULLBACK = 0.5                                                   # of one day's move
SELL_FROM, SELL_UNTIL = time(10, 0), time(15, 0)                 # a pull-back sale is made only at these checkpoints
WIDTH = K.WIDTH                                                  # the long leg about 1 % of the index beyond the short, as stored
# name, the pull-back sale at the moment, no second sale of a stopped side
ARMS = (("ONE-H50", False, False), ("PBM", True, False), ("NS", False, True), ("PBM-NS", True, True))
BANDS = P.BANDS
RECORDED = P.RECORDED                                            # MP-1's ONE-H50, addendum 114
WEEKS, POSITIONS = 13, 92
ZERO, LAKH = Decimal(0), Decimal(100000)
n0 = M.n0


# ------------------------------------------------------------------ the spread the baseline's rule chooses at one checkpoint
def strikes_at(side: str, run: dict, stop):
    """The stored positions' own rule for the two strikes, applied to one stored run alone: the pick, or None.
    Puts: run_pa1_premium.run_entry and candidates (DELTA-0.30). Calls: run_s1.build_paths."""
    rows, spot = run["rows"], D(run["spot"])
    fwd = L.forward(rows, spot)
    F = fwd["forward"] if fwd else None
    T = L.years_to(run["run_ts"], stop)
    if side == "PUT":
        k = L.select_by_delta(L.put_deltas(rows, F, T, spot) if F is not None else {}, K.TARGET_DELTA)
        return None if k is None else H.pick_put_spread(sorted(s for s, typ in rows if typ == "PE"), spot, k, WIDTH, strict=False)
    return C.pick_call_spread(rows, spot, F, T, K.TARGET_DELTA, WIDTH)


def pick_at(side: str, run: dict, expiry: str, stop):
    """A spread that can be sold at this run: {"pick", "legs"}, or None. The rule's two strikes, a usable quote on both
    legs and a credit above zero."""
    pick = strikes_at(side, run, stop)
    if pick is None:
        return None
    if side == "PUT":
        ok, legs = L.adequacy(pick, run["rows"])["status"] == "OK", H.spread_legs(expiry, pick)
    else:
        ok, legs = C.call_adequacy(pick, run["rows"])["status"] == "OK", C.call_legs(expiry, pick)
    return {"pick": pick, "legs": legs} if ok else None


class Week:
    """One expiry's stored quotes: its checkpoints in time order, its index points, and the spread chosen at any of them."""

    def __init__(self, meta: dict, data: dict):
        self.symbol, self.expiry, self.days, self.stop, self.lot = meta["symbol"], meta["expiry"], list(meta["days"]), meta["stop"], meta["lot"]
        self.cycles = sorted((c for d in self.days for c in data[d]), key=lambda c: c["cycle_ts"])
        self.series = [(c["cycle_ts"], float(c["run"]["spot"])) for c in self.cycles if c["run"] is not None and c["run"].get("spot") is not None]
        self._pick = {}

    def left(self, d) -> int:
        """Sessions of this expiry after day d (the expiry day is 0)."""
        return len(self.days) - 1 - self.days.index(d)

    def at(self, t: datetime):
        return next((c for c in self.cycles if c["cycle_ts"] == t), None)

    def pick(self, side: str, c: dict):
        key = (side, c["cycle_ts"])
        if key not in self._pick:
            self._pick[key] = None if c["run"] is None else pick_at(side, c["run"], self.expiry, self.stop)
        return self._pick[key]


def move_stop(week: Week, t: datetime) -> datetime:
    """MP-1's clock for the day's move: 15:30 on expiry day."""
    xd = week.days[-1]
    return datetime(xd.year, xd.month, xd.day, M.STOP_AT[0], M.STOP_AT[1], tzinfo=t.tzinfo)


# ------------------------------------------------------------------ the pull-back, watched checkpoint by checkpoint
def pullback_sale(week: Week, side: str, since: datetime, after: datetime) -> tuple:
    """(checkpoint, choice, pull-back, counts): the first watched checkpoint after `after` at which the index has come
    back by PULLBACK day's moves from its most favourable point since `since`. (None, None, None, counts): none came."""
    xd, best = week.days[-1], None
    seen = {"watched": 0, "no_run": 0, "no_spread": 0, "no_move": 0}
    for c in week.cycles:
        t, run = c["cycle_ts"], c["run"]
        spot = None if run is None or run.get("spot") is None else float(run["spot"])
        if spot is not None and t >= since:
            best = spot if best is None else (max(best, spot) if side == "PUT" else min(best, spot))
        if t <= after or t.date() >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):
            continue
        seen["watched"] += 1
        if spot is None or best is None:
            seen["no_run"] += 1
            continue
        back = (best - spot) if side == "PUT" else (spot - best)
        if back <= 0:
            continue
        choice = week.pick(side, c)
        if choice is None:
            seen["no_spread"] += 1
            continue
        rr = M.reward_to_risk(choice["legs"], run, t, move_stop(week, t))
        if rr is None or not rr["move"]:
            seen["no_move"] += 1
            continue
        depth = back / spot / rr["move"]
        if depth >= PULLBACK:
            return c, choice, depth, seen
    return None, None, None, seen


def position_of(week: Week, side: str, c: dict, choice: dict, exchange: str, margin_as) -> dict:
    """A sale made at checkpoint c, in the stored positions' own form."""
    pick, t = choice["pick"], c["cycle_ts"]
    p = {"symbol": week.symbol, "week": week.expiry, "method": "DELTA-0.30", "side": side, "cohort": week.left(t.date()),
         "short": pick["short"], "long": pick["long"], "width": abs(pick["short"] - pick["long"]), "lot": week.lot,
         "exchange": exchange, "entry_ts": t, "wall_ok": None, "expiry_day": week.days[-1],
         "path": ST.path_of(choice["legs"], week.cycles, t), "moment": True, "margin_as": margin_as}
    return json.loads(json.dumps(M.R.jsonable(p)))


def manage_moment(p: dict, rates: dict) -> dict:
    """One position sold at its own checkpoint, under the arm's management: half the credit, the 2 x stop, 13:30."""
    legs = M.R.legs_of(p)
    cyc = ST.cycles_from(legs, p["path"])
    entry, _, exit_at, last, _, _ = M.times_of(p)
    policy = {"entry_from": entry, "entry_until": entry, "harvest_at": M.HARVEST[HARVEST], "risk_at": M.RISK_AT, "exit_at": exit_at, "last_exit": last}
    res = H.simulate(legs, cyc, policy, M.R.SLIP)
    res["rupees"] = None
    if res["status"] == "CLOSED":
        res["rupees"] = K.campaign_rupees(legs, res["entry_quotes"], res["exit_quotes"], int(p["lot"]), rates, p["exchange"], M.R.SLIP)
    res["checks"], res["p"] = [], p
    return res


def borrowed(cohort: list, day):
    """The stored position whose margin a pull-back sale of `day` is given: the same side and expiry's 10:00 position of
    that day, or the latest one before it. Its campaign name, or None."""
    on_or_before = sorted((datetime.fromisoformat(r["p"]["entry_ts"]), M.MV.campaign_id(r["p"])) for r in cohort
                          if datetime.fromisoformat(r["p"]["entry_ts"]).date() <= day)
    return on_or_before[-1][1] if on_or_before else None


# ------------------------------------------------------------------ one at a time, with the two rules
def chain(cohort: list, week: Week, side: str, rates: dict, pullback: bool, no_second: bool, sale=pullback_sale) -> dict:
    """One index, expiry and side. cohort: the stored 10:00 positions of that side under the arm's management.
    Returns {"held", "not_made", "watches", "not_closable"}. One at a time as in MP-1: a position is opened only after
    the one before it was closed, at a strictly later checkpoint."""
    stored = sorted((r for r in cohort if r["status"] == "CLOSED"), key=lambda r: r["entry_ts"])
    held, not_made, watches, not_closable = [], [], [], 0

    def next_stored(after):
        return next((r for r in stored if after is None or after < r["entry_ts"]), None)

    def judged(r, prev):
        return None if prev is None else P.depth_of(r, prev["entry_ts"], week.series)
    while True:
        prev = held[-1] if held else None
        moment = False
        if prev is None:
            r = next_stored(None)
        elif prev["exit_reason"] == "RISK_EXIT" and no_second:
            r = next_stored(prev["exit_ts"])
            if r is not None:
                not_made.append(dict(r, after="RISK_EXIT", depth=judged(r, prev), moment=False))
            break
        elif prev["exit_reason"] == "HARVEST" and pullback:
            alt = next_stored(prev["exit_ts"])
            if alt is not None:
                not_made.append(dict(alt, after="HARVEST", depth=judged(alt, prev), moment=False))
            c, choice, depth, seen = sale(week, side, prev["entry_ts"], prev["exit_ts"])
            watches.append(dict(seen, harvest_ts=prev["exit_ts"], sold_ts=None if c is None else c["cycle_ts"], depth=depth))
            if c is None:
                break
            r = manage_moment(position_of(week, side, c, choice, prev["p"]["exchange"], borrowed(cohort, c["cycle_ts"].date())), rates)
            r["depth"], r["harvest_ts"], moment = depth, prev["exit_ts"], True
            if r["status"] != "CLOSED":
                not_closable += 1
                break
        else:
            r = next_stored(prev["exit_ts"])
        if r is None:
            break
        held.append(dict(r, after=prev["exit_reason"] if prev else None, depth=r["depth"] if moment else judged(r, prev), moment=moment,
                         sessions=[d for d in week.days if r["entry_ts"].date() <= d <= r["exit_ts"].date()]))
    return {"held": held, "not_made": not_made, "watches": watches, "not_closable": not_closable}


# ------------------------------------------------------------------ margin
def margin_days(r: dict, hist: dict) -> dict:
    return hist.get(r["p"].get("margin_as") or M.MV.campaign_id(r["p"]), {})


def book_of(held: list, hist: dict) -> dict:
    """{date: margin}. For each side of each expiry, the own margin of the position open that day; where one position
    followed another within the day, the larger of the two (never both: a side holds one position at a time). Added
    across sides and expiries. A pull-back sale's margin is that of the stored position named in its "margin_as"."""
    side_day, missing = {}, 0
    for r in held:
        days = margin_days(r, hist)
        for d in sorted(days):
            if r["entry_ts"].date() <= d <= r["exit_ts"].date():
                if days[d] is None:
                    missing += 1
                else:
                    key = (r["p"]["symbol"], r["p"]["week"], r["p"]["side"], d)
                    side_day[key] = max(side_day.get(key, ZERO), days[d])
    book = {}
    for (_, _, _, d), m in side_day.items():
        book[d] = book.get(d, ZERO) + m
    return {"days": book, "missing": missing}


def summary(held: list, hist: dict) -> dict:
    """run_mp1.summary, with this file's margin book."""
    v = [r["rupees"] for r in held]
    wk = {}
    for r in held:
        wk[r["p"]["week"]] = wk.get(r["p"]["week"], ZERO) + r["rupees"]
    b = book_of(held, hist)
    md = sum(b["days"].values(), ZERO)
    unpriced = sum(1 for r in held if any(margin_days(r, hist).get(d) is None for d in r["sessions"]))
    return {"n": len(held), "rupees": sum(v, ZERO), "wins": sum(1 for x in v if x > 0), "weeks": wk,
            "by_reason": {k: sum(1 for r in held if r["exit_reason"] == k) for k, _ in M.REASONS},
            "worst_week": min(wk.values()) if wk else None, "drawdown": ST.drawdown([wk[k] for k in sorted(wk)]) if wk else None,
            "peak": max(b["days"].values()) if b["days"] else None, "mean": (md / len(b["days"])) if b["days"] else None,
            "market_days": len(b["days"]), "margin_days": md, "missing": b["missing"], "unpriced": unpriced, "book": b["days"],
            "per_lakh_day": float(sum(v, ZERO) / (md / LAKH)) if md else None}


# ------------------------------------------------------------------ the store against the stored positions
def parity(week: Week, mine: list) -> dict:
    """For the stored positions of one expiry: does the store give back each stored path, and does the rule applied
    to the store at each stored entry checkpoint choose the stored strikes?"""
    out = {"n": len(mine), "paths": 0, "strikes": 0}
    for p in mine:
        entry = datetime.fromisoformat(p["entry_ts"])
        rebuilt = json.loads(json.dumps(M.R.jsonable(ST.path_of(M.R.legs_of(p), week.cycles, entry))))
        out["paths"] += rebuilt == p["path"] and week.lot == p["lot"]
        c = week.at(entry)
        pick = None if c is None or c["run"] is None else strikes_at(p["side"], c["run"], week.stop)
        out["strikes"] += pick is not None and (pick["short"], pick["long"]) == (D(p["short"]), D(p["long"]))
    return out


def build(sym: str, store: dict, hist: dict, out_dir: str = None) -> dict:
    rates = {(i, e): v for i, e, v in store["rates"]}
    positions = [p for p in store["positions"] if p["method"] == "DELTA-0.30"]
    res = [M.manage(p, rates, HARVEST) for p in positions]
    b = {"rates": rates, "positions": positions, "arms": {n: [] for n, _, _ in ARMS}, "missed": {n: [] for n, _, _ in ARMS},
         "watches": {n: [] for n, _, _ in ARMS}, "not_closable": {n: 0 for n, _, _ in ARMS},
         "parity": {"n": 0, "paths": 0, "strikes": 0}, "weeks": 0, "weeks_wanted": len({p["week"] for p in positions})}
    for wk in sorted({p["week"] for p in positions}):
        path = CS.week_path(sym, wk, out_dir)
        if not os.path.exists(path):
            continue
        week = Week(*CS.unpack(CS.load_week(path)))               # one week in memory at a time
        b["weeks"] += 1
        for k, v in parity(week, [p for p in positions if p["week"] == wk]).items():
            b["parity"][k] += v
        for side in ("PUT", "CALL"):
            cohort = [r for r in res if r["p"]["week"] == wk and r["p"]["side"] == side]
            for name, pb, ns in ARMS:
                got = chain(cohort, week, side, rates, pb, ns)
                b["arms"][name] += got["held"]
                b["missed"][name] += got["not_made"]
                b["watches"][name] += got["watches"]
                b["not_closable"][name] += got["not_closable"]
        del week
    b["sums"] = {name: summary(b["arms"][name], hist) for name, _, _ in ARMS}
    return b


# ------------------------------------------------------------------ printing
tally = P.tally


def report_index(sym: str, b: dict) -> None:
    arms, sums, missed, watches = b["arms"], b["sums"], b["missed"], b["watches"]
    print(f"\n================ {sym}")
    print("1. THE ANSWER (rupees, one lot, after costs; margin: each side's open position at its own exchange margin, a pull-back sale at the stored position's it borrows)")
    print("   arm       positions |    rupees | wins | stopped harvested to-expiry | worst week  largest fall | peak margin  mean margin  days in market | rupees per lakh of margin per day")
    for name, _, _ in ARMS:
        s = sums[name]
        br = s["by_reason"]
        print(f"   {name:<9} {s['n']:>9} | {n0(s['rupees'])} | {s['wins']:>4} | {br['RISK_EXIT']:>7} {br['HARVEST']:>9} {br['PLANNED_EXIT']:>9}"
              f" | {n0(s['worst_week'], 10)} {n0(s['drawdown'], 13)} | {n0(s['peak'], 11)} {n0(s['mean'], 12)} {s['market_days']:>15} | {'-' if s['per_lakh_day'] is None else format(s['per_lakh_day'], '8.1f')}")
    print("\n2. PUTS AND CALLS APART (positions: rupees, wins, stopped)")
    for name, _, _ in ARMS:
        print(f"   {name:<9} " + " | ".join(f"{side.lower()}s {tally([r for r in arms[name] if r['p']['side'] == side])}" for side in ("PUT", "CALL")))
    print("\n3. BY EXPIRY WEEK (rupees)")
    print("   expiry      " + "".join(f"{name:>11}" for name, _, _ in ARMS))
    for wk in sorted({w for s in sums.values() for w in s["weeks"]}):
        print(f"   {wk}  " + "".join(n0(sums[name]["weeks"].get(wk), 11) for name, _, _ in ARMS))
    print("\n4. THE SALES, BY WHAT CAME BEFORE THEM ON THAT SIDE (positions: rupees, wins, stopped)")
    print("   arm       first of the week                      | after a harvest                        | after a stop")
    for name, _, _ in ARMS:
        print(f"   {name:<9} " + " | ".join(tally([r for r in arms[name] if r["after"] == key]) for key in (None, "HARVEST", "RISK_EXIT")))
    print("\n5. THE SALES AFTER A HARVEST")
    print("   a. The reference arm's (made at 10:00 the next day, wherever the index stood), by how far the index had pulled back (description)")
    again = P.sold_again(arms["ONE-H50"])
    for band in BANDS:
        print(f"      {P.band_name(band):<28} {tally(again[band])}")
    print(f"      {'could not be judged':<28} {tally(again[None])}")
    for name, pb, _ in ARMS:
        if not pb:
            continue
        w = [x for x in watches[name] if x["watched"]]
        sold = [r for r in arms[name] if r["moment"]]
        same = [r for r in sold if r["harvest_ts"].date() == r["entry_ts"].date()]
        print(f"   b. {name}: {len(watches[name])} harvests; {len(w)} left a checkpoint to sell at and the side was watched; a pull-back sale followed "
              f"{sum(1 for x in w if x['sold_ts'] is not None)}; no pull-back came after {sum(1 for x in w if x['sold_ts'] is None)}; sold but could not be closed {b['not_closable'][name]}")
        print(f"      checkpoints watched {sum(x['watched'] for x in w)}; with no stored run {sum(x['no_run'] for x in w)}; "
              f"pulled back but no spread could be chosen {sum(x['no_spread'] for x in w)}; no day's move {sum(x['no_move'] for x in w)}")
        print(f"      {'made on the day of the harvest':<28} {tally(same)}")
        print(f"      {'made on a later day':<28} {tally([r for r in sold if r not in same])}")
        for left in sorted({r["p"]["cohort"] for r in sold}, reverse=True):
            print(f"      {'with ' + str(left) + ' sessions left':<28} {tally([r for r in sold if r['p']['cohort'] == left])}")
    print("\n6. THE SALES EACH RULE DID NOT MAKE (each one's own result under the same management, had it been made)")
    for name, pb, ns in ARMS:
        if pb:
            print(f"   {name:<9} MP-1's next 10:00 sale after each harvest:  {tally([r for r in missed[name] if r['after'] == 'HARVEST'])}")
        if ns:
            print(f"   {name:<9} the first sale not made after each stop:   {tally([r for r in missed[name] if r['after'] == 'RISK_EXIT'])}")


def ledger_rows(sym: str, b: dict) -> list:
    rows = []
    for name, _, _ in ARMS:
        for made, group in (("yes", b["arms"][name]), ("no", b["missed"][name])):
            for r in group:
                p = r["p"]
                rows.append({"index": sym, "arm": name, "made": made, "at_the_moment": "yes" if r["moment"] else "no", "expiry": p["week"], "side": p["side"],
                             "sessions_left": p["cohort"], "short": p["short"], "long": p["long"],
                             "entry_ts": r["entry_ts"].isoformat(), "exit_ts": r["exit_ts"].isoformat(), "exit_reason": r["exit_reason"],
                             "after": r["after"] or "", "pullback_day_moves": "" if r["depth"] is None else f"{r['depth']:.4f}",
                             "margin_as": p.get("margin_as") or "", "credit_quoted": r["credit_quoted"], "cost_quoted": r["cost_quoted"], "rupees": r["rupees"]})
    return rows


def checks(sym: str, b: dict) -> bool:
    arms, sums, positions, par = b["arms"], b["sums"], b["positions"], b["parity"]
    key = lambda r: (id(r["p"]), r["entry_ts"], r["exit_ts"], r["exit_reason"], r["rupees"], r["after"])  # noqa: E731
    ref = M.run_arm(positions, b["rates"], HARVEST, None, True)
    same = sorted(map(key, ref)) == sorted(map(key, arms["ONE-H50"]))
    sides = {s: int(round(sum((r["rupees"] for r in arms["ONE-H50"] if r["p"]["side"] == s), ZERO))) for s in ("PUT", "CALL")}
    want = RECORDED.get(sym, {})
    rec = bool(want) and all(sides[s] == want[s] for s in ("PUT", "CALL")) and len(arms["ONE-H50"]) == want["n"]
    alone, rule_pbm, plain = True, True, True
    for name, pb, _ in ARMS:
        last = {}
        for r in sorted(arms[name], key=lambda r: r["entry_ts"]):
            k = (r["p"]["week"], r["p"]["side"])
            alone &= k not in last or last[k]["exit_ts"] < r["entry_ts"]
            if pb and r["after"] == "HARVEST":
                rule_pbm &= bool(r["moment"] and r["depth"] is not None and r["depth"] >= PULLBACK and SELL_FROM <= r["entry_ts"].time() <= SELL_UNTIL
                                 and r["entry_ts"].date() < M.times_of(r["p"])[4])
            else:
                plain &= not r["moment"]
            last[k] = r
    rule_ns = all(r["after"] != "RISK_EXIT" for name, _, ns in ARMS if ns for r in arms[name])
    stored = par["n"] == len(positions) and par["paths"] == par["n"] and b["weeks"] == b["weeks_wanted"] == WEEKS
    strikes = par["n"] == len(positions) and par["strikes"] == par["n"]
    priced = all(s["missing"] == 0 and s["unpriced"] == 0 for s in sums.values())
    print(f"   {sym}: the reference arm is MP-1's ONE-H50, position for position: {'YES' if same else 'NO'}; its totals equal the record: {'YES' if rec else 'NO'} "
          f"(puts {sides['PUT']}, calls {sides['CALL']}, {len(arms['ONE-H50'])} positions); never two positions of a side at once: {'YES' if alone else 'NO'}; "
          f"no sale follows a stop under NS: {'YES' if rule_ns else 'NO'}; every sale after a harvest under PBM was made at a watched checkpoint at the line: {'YES' if rule_pbm else 'NO'}; "
          f"no other sale was made at the moment: {'YES' if plain else 'NO'}")
    print(f"   {sym}: the store gives back every stored path ({par['paths']} of {par['n']}), {b['weeks']} of {WEEKS} weeks on file: {'YES' if stored else 'NO'}; "
          f"the rule applied to the store chooses the stored strikes at every stored entry ({par['strikes']} of {par['n']}): {'YES' if strikes else 'NO'}; "
          f"{POSITIONS} positions: {'YES' if len(positions) == POSITIONS else 'NO'}; every held session has a margin figure: {'YES' if priced else 'NO'}")
    return same and rec and alone and rule_ns and rule_pbm and plain and stored and strikes and len(positions) == POSITIONS and priced


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}. EXPLORATORY: the thirteen used weeks. File only. Definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}.")
    if got != DEFINITION_SHA256:
        return 1
    hist = M.MV.load_days(os.path.join(M.MV.STAGE4, "L1_position_days.csv"))
    built, ok_all = {}, True
    for sym in ("NIFTY", "SENSEX"):
        with open(os.path.join(M.R.OUT_DIR, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            built[sym] = build(sym, json.load(fh), hist)
    for sym, b in built.items():
        report_index(sym, b)
        rows = ledger_rows(sym, b)
        path = os.path.join(M.R.OUT_DIR, f"MP1PM-{sym}-ledger.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"   written runtime/s1/MP1PM-{sym}-ledger.csv ({len(rows)} rows) sha256 {hashlib.sha256(open(path, 'rb').read()).hexdigest()}")
    print("\n================ BOTH INDICES TOGETHER (rupees; the peak is of the two books added by date)")
    for name, _, _ in ARMS:
        tot = sum((built[s]["sums"][name]["rupees"] for s in built), ZERO)
        days = {}
        for s in built:
            for d, m in built[s]["sums"][name]["book"].items():
                days[d] = days.get(d, ZERO) + m
        md = sum(days.values(), ZERO)
        print(f"   {name:<9} {n0(tot)} on {sum(built[s]['sums'][name]['n'] for s in built):>3} | peak margin {n0(max(days.values()) if days else None)} | mean {n0(md / len(days) if days else None)} | "
              f"rupees per lakh of margin per day {'-' if not md else format(float(tot / (md / LAKH)), '.1f')}")
    print("\n================ CHECKS")
    for sym, b in built.items():
        ok_all &= checks(sym, b)
    print(f"   {'all checks pass' if ok_all else 'A CHECK FAILED: the tables above are not to be used'}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
