#!/usr/bin/env python3
"""Cells and mutants for merdian_compute/situations/protect.py and run_pa1b_protect.py (S110, PA-1b). No database.

    python3 tests/test_pa1b_protect.py

Expected values are reasoned by hand in the comments. The end-to-end world is built so that, on the WALL position
entered 11 Nov 10:00 against a wall of 24000 (short 23950):
  12 Nov  put OI at 24000 is 900 against 1000 the session before        -> W2 on all day
  12 Nov  from 11:00 spot is 23995, below the wall                      -> W1 on from 11:00
  so two signs are on at 11:00 and 11:05; the trigger is the 11:05 cycle; DEF-EXIT closes at 11:10.
"""

from __future__ import annotations

import math
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
PSRC = (REPO / "merdian_compute" / "situations" / "protect.py").read_text(encoding="utf-8")
RSRC = (REPO / "run_pa1b_protect.py").read_text(encoding="utf-8")
IST, UTC = timezone(timedelta(hours=5, minutes=30)), timezone.utc
PREV, EXP = "2026-11-10", "2026-11-17"
PREV_DAYS = [date(2026, 11, d) for d in (4, 5, 6, 9, 10)]
DAYS = [date(2026, 11, d) for d in (11, 12, 13, 16, 17)]
STRIKES = [23500 + 50 * i for i in range(21)]
STOP = datetime(2026, 11, 17, 15, 30, tzinfo=IST)


def load(src, name):
    m = types.ModuleType(name)
    m.__file__ = str(REPO / ("run_pa1b_protect.py" if name == "pa1b" else "merdian_compute/situations/protect.py"))
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def iso(dt):
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def at(d, h, m):
    return datetime(2026, 11, d, h, m, tzinfo=IST)


def N(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def put_price(run_ts, k, fwd, sigma):
    T = (STOP - run_ts).total_seconds() / (365 * 86400)
    d1 = (math.log(fwd / k) + sigma * sigma * T / 2) / (sigma * math.sqrt(T))
    return max(0.55, round(k * N(-(d1 - sigma * math.sqrt(T))) - fwd * N(-d1), 2))      # floored so a far put keeps a usable bid


def spot_at(t):
    return 23995.0 if (t.date() == DAYS[1] and t.time() >= time(11, 0)) else 24060.0


def sigma_at(t):
    return 0.14 if t.date() == DAYS[2] else 0.12


def oi_at(t, k):
    base = 900 if (k == 24000 and t.date() == DAYS[1]) else 1000
    return base * 1.1 if t.date() == DAYS[2] else base


def chain_rows(t, with_oi=True):
    out, fwd, sg = [], spot_at(t) + 20, sigma_at(t)
    for k in STRIKES:
        p = put_price(t, k, fwd, sg)
        c = round(p + fwd - k, 2)
        for typ, x in (("PE", p), ("CE", c)):
            r = {"strike": float(k), "option_type": typ, "bid": round(x - 0.05, 2), "ask": round(x + 0.05, 2)}
            r.update({"oi": oi_at(t, k), "spot": spot_at(t)} if with_oi else {"iv": 12.0, "delta": -0.25})
            out.append(r)
    return out


def world(v2_negative_on=None, v2_ratio=0.5):
    asked = []

    def stamps(day, lo=time(9, 15), hi=time(15, 30)):
        t = datetime.combine(day, lo, IST) + timedelta(seconds=6)
        while t.time() < hi:
            yield t
            t += timedelta(minutes=5)

    def read(sql):
        asked.append(sql)
        if "trading_calendar" in sql:
            return []
        if "gamma_metrics" in sql:
            return [{"expiry": e, "day": d.isoformat()} for e, ds in ((PREV, PREV_DAYS), (EXP, DAYS)) for d in ds]
        if "expiry_contract_stop" in sql:
            return [{"stop": "15:30:00", "close": "15:40:00"}]
        if "contract_lot_sizes" in sql:
            return [{"lot_size": 65}]
        if "trade_charge_rates" in sql:
            return [{"item": "BROKERAGE_PER_ORDER", "exchange": "ALL", "rate": "20", "valid_from": "2026-12-12"}]
        if "select distinct (ts at" in sql:
            return [{"d": d.isoformat()} for d in PREV_DAYS[-2:]]
        day = date.fromisoformat(sql.split("ts >= '")[1][:10])
        if "gex_cycle_history" in sql:
            return [{"ts": iso(datetime.combine(day, time(9, 15, 6), IST)), "put_wall_strike": 24000,
                     "created_at": iso(datetime.combine(day, time(9, 16, 6), IST))}]
        if "gex_strike_v2" in sql:
            neg = (v2_negative_on is not None and day == v2_negative_on) or "in_band" not in sql     # out-of-band strikes carry a negative net
            return [{"run_id": t.strftime("r%d%H%M"), "net": (-100.0 if neg else 100.0) * v2_ratio, "absnet": 100.0} for t in stamps(day)]
        lo_t = datetime.fromisoformat(sql.split("ts >= '")[1].split("'")[0]).astimezone(IST).time()
        hi_t = datetime.fromisoformat(sql.split("ts < '")[1].split("'")[0]).astimezone(IST).time()
        if "group by 1, 2" in sql:          # run heads, inside the window the query asked for
            return [{"run_id": t.strftime("r%d%H%M"), "ts": iso(t), "spot": spot_at(t)} for t in stamps(day, max(lo_t, time(9, 15)), min(hi_t, time(15, 30)))]
        if "and run_id = '" in sql:
            rid = sql.split("run_id = '")[1].split("'")[0]
            t = next(x for x in stamps(day) if x.strftime("r%d%H%M") == rid)
            return chain_rows(t, with_oi=False)
        band, puts_all = "abs(strike - spot) <= spot * 0.01" in sql, "option_type = 'PE' or" in sql      # the fake applies the filter the SQL states
        near = lambda t, r: abs(r["strike"] - spot_at(t)) <= spot_at(t) * 0.01
        return [{"run_id": t.strftime("r%d%H%M"), **{k: v for k, v in r.items() if k != "spot"}} for t in stamps(day) for r in chain_rows(t)
                if not band or near(t, r) or (puts_all and r["option_type"] == "PE")]
    read.asked = asked
    return read


def run(t, spot, rows):
    return {"run_id": "x", "run_ts": t, "expiry": EXP, "spot": spot, "rows": {(Dec(k), typ): v for (k, typ), v in rows.items()}}


def priced(t, fwd, sigma, oi):
    rows = {}
    for k in STRIKES:
        p = put_price(t, k, fwd, sigma)
        c = round(p + fwd - k, 2)
        rows[(k, "PE")] = {"bid": round(p - 0.05, 2), "ask": round(p + 0.05, 2), "oi": oi}
        rows[(k, "CE")] = {"bid": round(c - 0.05, 2), "ask": round(c + 0.05, 2), "oi": oi}
    return rows


def cells(P, M) -> dict:
    c = {}
    r0 = run(at(12, 11, 0), 23990.0, {(24000, "PE"): {"oi": 900}})
    rp = run(at(11, 11, 0), 24210.0, {(24000, "PE"): {"oi": 1000}})
    # S1 spot at or below the wall: 23990 against 24000 yes; 24010 no; equal yes; no wall: unknown
    c["S1"] = P.w1(r0, 24000) is True and P.w1(run(at(12, 11, 0), 24010.0, {}), 24000) is False \
        and P.w1(run(at(12, 11, 0), 24000.0, {}), 24000) is True and P.w1(r0, None) is None
    # S2 OI at the wall strike: 900 against 1000 one session earlier yes; equal no; no earlier run: unknown
    c["S2"] = P.w2(r0, rp, 24000) is True and P.w2(rp, rp, 24000) is False and P.w2(r0, None, 24000) is None \
        and P.w2(r0, rp, 23900) is None
    # S3 net gamma: -10 of 100 is R 0.10, negative -> on; -4 of 100 is R 0.04 -> unknown; +10 -> off; nothing -> unknown
    c["S3"] = P.w3({"net": -10, "absnet": 100}) is True and P.w3({"net": -4, "absnet": 100}) is None \
        and P.w3({"net": 10, "absnet": 100}) is False and P.w3(None) is None and P.w3({"net": -5, "absnet": 0}) is None
    # S4 puts bought: OI up AND IV up. Spot 24210: the put strikes below spot are 23500..24200, 15 of them. With 23500 missing
    #    from the earlier run the basket is 14. OI 1100 against 1000 and sigma 0.14 against 0.12 -> on; sigma 0.10 -> off; OI 900 -> off.
    now = run(at(13, 11, 0), 24210.0, priced(at(13, 11, 0), 24230.0, 0.14, 1100))
    earlier_rows = priced(at(12, 15, 25), 24230.0, 0.12, 1000)
    del earlier_rows[(23500, "PE")]
    earlier = run(at(12, 15, 25), 24210.0, earlier_rows)
    s, f = P.w4(now, earlier, STOP)
    calm = P.w4(run(at(13, 11, 0), 24210.0, priced(at(13, 11, 0), 24230.0, 0.10, 1100)), earlier, STOP)[0]
    less = P.w4(run(at(13, 11, 0), 24210.0, priced(at(13, 11, 0), 24230.0, 0.14, 900)), earlier, STOP)[0]
    #    the IV strike is the listed put nearest 24230 x 0.98 = 23745.4 -> 23750
    c["S4"] = s is True and f["basket"] == 14 and f["oi_now"] == Dec(15400) and f["oi_prev"] == Dec(14000) and f["iv_strike"] == Dec(23750) \
        and abs(f["iv_now"] - 0.14) < 0.003 and abs(f["iv_prev"] - 0.12) < 0.003 and calm is False and less is False \
        and P.w4(now, None, STOP)[0] is None
    # S5 the trigger. Counts by cycle: 0, 2, 2, 1, 2, (no run), 2, 2; entry at the second cycle.
    #    k = 2: hits at 2nd, 3rd, 5th, 7th, 8th. A signal needs the previous cycle WITH A RUN to be a hit too:
    #           3rd yes; 5th no (the 4th was 1); 7th yes (the 6th has no run, the 5th was a hit); 8th yes.
    #    k = 1: hits at 2nd, 3rd, 4th, 5th, 7th, 8th -> signals at 3rd, 4th, 5th, 7th, 8th.  harvest_ok: every cycle with a count of 1 or more.
    counts = [0, 2, 2, 1, 2, None, 2, 2]
    cy = [{"cycle_ts": at(12, 10, 0) + timedelta(minutes=5 * i), "run": None if n is None else {}} for i, n in enumerate(counts)]
    sg = [None if n is None else {"count": n} for n in counts]
    f2, f1 = P.flag_cycles(cy, sg, cy[1]["cycle_ts"], 2), P.flag_cycles(cy, sg, cy[1]["cycle_ts"], 1)
    c["S5"] = [i for i, x in enumerate(f2) if x.get("exit_signal")] == [2, 6, 7] and [i for i, x in enumerate(f1) if x.get("exit_signal")] == [2, 3, 4, 6, 7] \
        and [i for i, x in enumerate(f2) if x.get("harvest_ok")] == [1, 2, 3, 4, 6, 7] and "exit_signal" not in f2[0] and "exit_signal" not in f2[5]
    # S6 prefix property (rule 0a): the flags of the first five cycles do not depend on what follows
    c["S6"] = P.flag_cycles(cy[:5], sg[:5], cy[1]["cycle_ts"], 2) == f2[:5]
    # S7 the hedge. Long put 23700. Signal at the 3rd cycle. The 4th cycle's long quote is unusable, so the buy is at the 5th:
    #    ask 5.0 + 0.05 = 5.05. The spread closes at the 7th with the long put's bid 9.0 -> sold at 8.95. Hedge result 3.90.
    lg = {"strike": Dec(23700), "opt_type": "PE", "side": "LONG", "lots": 1}
    quotes = [(4.0, 4.1), (4.0, 4.1), (4.5, 4.6), (0.0, 4.9), (4.9, 5.0), (7.0, 7.1), (9.0, 9.1)]
    hc = [{"cycle_ts": at(12, 10, 0) + timedelta(minutes=5 * i), "run": {"rows": {(Dec(23700), "PE"): {"bid": b, "ask": a}}}, "exit_signal": i == 2}
          for i, (b, a) in enumerate(quotes)]
    base = {"status": "CLOSED", "entry_ts": hc[0]["cycle_ts"], "exit_ts": hc[6]["cycle_ts"], "exit_quotes": [({"side": "SHORT"}, Dec(30), Dec(31)), (lg, Dec("9.0"), Dec("9.1"))]}
    h = P.hedge_overlay(hc, base, lg, Dec("0.05"))
    late = [dict(x, exit_signal=(i == 5)) for i, x in enumerate(hc)]            # signalled on the last cycle before the exit: nothing to buy
    c["S7"] = h["status"] == "HEDGED" and h["buy_ts"] == hc[4]["cycle_ts"] and h["buy"] == Dec("5.05") and h["sell"] == Dec("8.95") and h["pnl"] == Dec("3.90") \
        and P.hedge_overlay(late, base, lg, Dec("0.05"))["status"] == "NO_HEDGE" \
        and P.hedge_overlay([dict(x, exit_signal=False) for x in hc], base, lg, Dec("0.05"))["status"] == "NO_HEDGE"
    # S8 the comparison by hand. Base +100 (fired, policy +40), base +50 (not fired, +50), base -200 (fired, -60), base -30 (not fired, -30):
    #    fired 2, on winners 1, on losers 1; loss avoided (-60 - -200) = 140; profit given up (100 - 40) = 60.
    cm = P.compare([{"base": Dec(100), "policy": Dec(40), "fired": True}, {"base": Dec(50), "policy": Dec(50), "fired": False},
                    {"base": Dec(-200), "policy": Dec(-60), "fired": True}, {"base": Dec(-30), "policy": Dec(-30), "fired": False}])
    c["S8"] = (cm["fired"], cm["fired_on_winners"], cm["fired_on_losers"], cm["loss_avoided"], cm["profit_given_up"], cm["base_total"], cm["policy_total"]) \
        == (2, 1, 1, Dec(140), Dec(60), Dec(-80), Dec(0))
    # S9 an unknown sign never raises the count: W1 and W2 unknown (no wall), W3 on, W4 unknown (no earlier run) -> count 1
    sn = P.signs(r0, None, None, {"net": -10, "absnet": 100}, None, STOP)
    c["S9"] = sn["count"] == 1 and sn["unknown"] == ["W1", "W2", "W4"] and P.signs(None, None, None, None, None, STOP) is None

    # ---- end to end, through the runner, on the fake world
    rd = world()
    cycles, _ = M.X4.cycles_of("NIFTY", rd)
    expiry, days = cycles[0]
    data = {d: M.day_data("NIFTY", d, expiry, rd) for d in days + [PREV_DAYS[-1]]}
    v2 = {}
    for d in days:
        v2.update(M.v2_of("NIFTY", d, expiry, rd))
    prev_of = {d: (days[i - 1] if i else PREV_DAYS[-1]) for i, d in enumerate(days)}
    rates = {("BROKERAGE_PER_ORDER", "ALL"): "20"}
    e = M.PA.run_entry("NIFTY", expiry, days, 4, STOP, rd)
    x = e["methods"]["WALL"]
    pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
    pos = M.run_position("NIFTY", expiry, days, "WALL", pick, e["cycle_ts"], e["wall"], data, v2, prev_of, STOP, 65, rates)
    a = pos["arms"]
    # R1 the previous session before the cycle is the last listed one, 10 Nov
    c["R1"] = M.previous_day("NIFTY", expiry, days[0], [], rd) == PREV_DAYS[-1] and M.previous_day("NIFTY", expiry, days[0], ["2026-11-10"], rd) == PREV_DAYS[-2]
    # R2 the trigger and the defensive exit, as set out in the header: trigger 12 Nov 11:05, DEF-EXIT closes 11:10 as SIGNAL_EXIT
    c["R2"] = pick["short"] == Dec(23950) and pos["wall_at_entry"] == Dec(24000) and pos["first_trigger_ts"] == at(12, 11, 5) \
        and a["DEF-EXIT"]["exit_reason"] == "SIGNAL_EXIT" and a["DEF-EXIT"]["exit_ts"] == at(12, 11, 10) and a["DEF-EXIT"]["signal_ts"] == at(12, 11, 5)
    # R3 sensitivity: with 1 of 4, W2 alone is on from 12 Nov 09:15 -> signal 09:20, close 09:25. With 3 of 4 a third sign is needed:
    #    W4 comes on 13 Nov (OI and IV up) but spot is back above the wall then (W1 off) and OI at 24000 is up (W2 off): never three.
    c["R3"] = a["DEF-EXIT-k1"]["exit_ts"] == at(12, 9, 25) and a["DEF-EXIT-k3"]["exit_reason"] != "SIGNAL_EXIT" and a["DEF-EXIT-k3"]["signal_ts"] is None
    # R4 the hedge is bought at the cycle after the trigger (11:10) at the long put's ask plus a tick, and its two orders are charged:
    #    BASE has 4 orders, DEF-HEDGE 6, at Rs 20 each (the only rate in this world) -> the rupee results differ by hedge points x 65 - 40
    hd = a["DEF-HEDGE"]["hedge"]
    long_ask = Dec(str(round(put_price(at(12, 11, 10) + timedelta(seconds=6), int(pick["long"]), spot_at(at(12, 11, 10)) + 20, 0.12) + 0.05, 2)))
    c["R4"] = hd["status"] == "HEDGED" and hd["buy_ts"] == at(12, 11, 10) and hd["buy"] == long_ask + Dec("0.05") \
        and a["DEF-HEDGE"]["rupees"] - a["BASE"]["rupees"] == hd["pnl"] * 65 - 40 and a["BASE"]["hedge"] is None
    # R5 the gated harvest: no sign is on during 11 Nov, so STATE cannot harvest that day even if the premium halves; and on a world
    #    where no sign ever comes on, STATE-EXIT equals BASE while plain HARVEST may close early
    c["R5"] = pos["sign_cycles"]["W2"] > 0 and (a["STATE-EXIT"]["exit_ts"] is None or a["STATE-EXIT"]["exit_ts"] > at(12, 9, 15))
    # R6 V2 negative on 13 Nov with R 0.5: W3 is on that day; with R 0.04 it is unknown, never on
    neg = world(v2_negative_on=DAYS[2])
    v2n = {}
    for d in days:
        v2n.update(M.v2_of("NIFTY", d, expiry, neg))
    weak = world(v2_negative_on=DAYS[2], v2_ratio=0.04)
    v2w = {}
    for d in days:
        v2w.update(M.v2_of("NIFTY", d, expiry, weak))
    pn = M.run_position("NIFTY", expiry, days, "WALL", pick, e["cycle_ts"], e["wall"], data, v2n, prev_of, STOP, 65, rates)
    pw = M.run_position("NIFTY", expiry, days, "WALL", pick, e["cycle_ts"], e["wall"], data, v2w, prev_of, STOP, 65, rates)
    c["R6"] = pos["sign_cycles"]["W3"] == 0 and pn["sign_cycles"]["W3"] > 0 and pw["sign_cycles"]["W3"] == 0 and pw["sign_unknown"]["W3"] > 0
    # R7 read-only, and the registered numbers
    low = RSRC.lower()
    c["R7"] = (M.K_PRIMARY == 2 and M.K_SENS == (1, 3) and M.METHODS == ("WALL", "DELTA-0.30") and P.NEAR_ZERO_R == 0.05 and P.RULE == "PROTECT-1"
               and all(q.lstrip().lower().startswith(("select", "with")) for q in rd.asked)
               and not any(w in low for w in ("insert into", "update public", "delete from", "supabase", "requests")))
    # R9 the slim load (v2): every put is kept, calls only within 1 % of spot (24060 -> 23819.4 .. 24300.6: 23850 .. 24300, 10 strikes),
    #    and each row holds bid, ask and oi only. 21 puts + 10 calls = 31 rows per run; 75 runs from 09:15 to 15:25.
    r915 = data[days[0]][0]["run"]
    kinds = sorted({typ for _, typ in r915["rows"]})
    c["R9"] = (len(data[days[0]]) == 78 and sum(1 for x in data[days[0]] if x["run"] is not None) == 75
               and sum(1 for _, typ in r915["rows"] if typ == "PE") == 21 and sum(1 for _, typ in r915["rows"] if typ == "CE") == 10
               and kinds == ["CE", "PE"] and set(r915["rows"][(Dec(24000), "PE")]) == {"bid", "ask", "oi"} and float(r915["spot"]) == 24060.0)
    # R8 the table and the timeline are produced from the position without error and carry the trigger
    tb = [r for r in M.table([pos]) if r["method"] == "WALL" and r["policy"] == "DEF-EXIT"][0]
    tl = M.timeline(pos)
    c["R8"] = tb["n"] == 1 and tb["fired"] == 1 and any(x["trigger"] and x["ts"] == at(12, 11, 5) for x in tl) and M.jsonable(pos).get("_timeline") is None
    return c


PROTECT_MUTANTS = {
    "PM1 spot exactly on the wall is not a warning": (("return None if wall is None else D(run[\"spot\"]) <= D(wall)", "return None if wall is None else D(run[\"spot\"]) < D(wall)"), ["S1"]),
    "PM2 rising OI at the wall is the warning": (("return None if now is None or before is None else now < before", "return None if now is None or before is None else now > before"), ["S2"]),
    "PM3 the near-zero rule is dropped": (("    if abs(net) / absnet < NEAR_ZERO_R:\n        return None", "    if False:\n        return None"), ["S3"]),
    "PM4 OI up OR IV up is enough": (("facts[\"oi_now\"] > facts[\"oi_prev\"] and facts[\"iv_now\"] > facts[\"iv_prev\"]", "facts[\"oi_now\"] > facts[\"oi_prev\"] or facts[\"iv_now\"] > facts[\"iv_prev\"]"), ["S4"]),
    "PM5 one cycle is enough to trigger": (("            c[\"exit_signal\"] = hit and prev_hit", "            c[\"exit_signal\"] = hit"), ["S5"]),
    "PM6 an unknown sign is counted": (("\"count\": sum(1 for k in SIGNS if s[k] is True)", "\"count\": sum(1 for k in SIGNS if s[k] is not False)"), ["S9"]),
    "PM7 the hedge is bought on the signal cycle": (("            if c.get(\"exit_signal\"):\n                out[\"signal_ts\"] = t\n            continue", "            if c.get(\"exit_signal\"):\n                out[\"signal_ts\"] = t\n            else:\n                continue"), ["S7"]),
    "PM8 the hedge is sold at the ask": (("sell = next(b for leg, b, a in base[\"exit_quotes\"] if leg[\"side\"] == \"LONG\")", "sell = next(a for leg, b, a in base[\"exit_quotes\"] if leg[\"side\"] == \"LONG\")"), ["S7"]),
    "PM9 a cycle with no run breaks the run of two": (("        out.append(c)\n    return out\n\n\ndef hedge_overlay", "        else:\n            prev_hit = False\n        out.append(c)\n    return out\n\n\ndef hedge_overlay"), ["S5"]),
    "PM10 the basket takes strikes at or above spot": (("typ == \"PE\" and k < spot and (k, \"PE\") in prev_last[\"rows\"]", "typ == \"PE\" and (k, \"PE\") in prev_last[\"rows\"]"), ["S4"]),
}
RUNNER_MUTANTS = {
    "RM1 the 'previous session' is the same day": (("        prev = data.get(prev_of.get(d)) or []", "        prev = data.get(d) or []"), ["R2"]),
    "RM2 the hedge's orders are not charged": (("        orders += [{\"side\": \"BUY\", \"price\": hedge[\"buy\"], \"lots\": 1}, {\"side\": \"SELL\", \"price\": hedge[\"sell\"], \"lots\": 1}]\n", ""), ["R4"]),
    "RM3 the sensitivity arms use the primary trigger": (("res[f\"DEF-EXIT-k{k}\"] = (sim(flagged[k], harvest=False, signal=True), None)", "res[f\"DEF-EXIT-k{k}\"] = (sim(f2, harvest=False, signal=True), None)"), ["R3"]),
    "RM4 V2 is read outside the band too": (("and ts < '{hi}' and in_band group by 1", "and ts < '{hi}' group by 1"), ["R6"]),
    "RM6 puts are cut to the call band too": (("and (option_type = 'PE' or abs(strike - spot) <= spot * {CALL_BAND})", "and abs(strike - spot) <= spot * {CALL_BAND}"), ["R9"]),
    "RM5 a closed day is taken as the previous session": (("if r[\"d\"] not in (closed or [])", "if True"), ["R1"]),
}


def main() -> int:
    P = load(PSRC, "protect")
    M = load(RSRC, "pa1b")
    res = cells(P, M)
    bad = [k for k, v in res.items() if not v]
    print("cells:", "all pass" if not bad else f"FAIL {bad}")
    caught = 0
    for group, src, which in ((PROTECT_MUTANTS, PSRC, "protect"), (RUNNER_MUTANTS, RSRC, "pa1b")):
        for name, ((old, new), want) in group.items():
            if src.count(old) != 1:
                print(f"  NOT APPLIED ({src.count(old)} anchors): {name}")
                continue
            try:
                if which == "protect":
                    Pm = load(src.replace(old, new), "protect")
                    Mm = load(RSRC, "pa1b")
                    Mm.P = Pm
                    r = cells(Pm, Mm)
                else:
                    r = cells(P, load(src.replace(old, new), "pa1b"))
                failed = [k for k, v in r.items() if not v]
            except Exception as ex:
                failed = [f"CRASH {type(ex).__name__}"]
            ok = any(w in failed for w in want)
            caught += ok
            print(f"  {'caught' if ok else 'NOT CAUGHT'}: {name} -> {failed}")
    total = len(PROTECT_MUTANTS) + len(RUNNER_MUTANTS)
    good = not bad and caught == total
    print(f"PA1B PROTECT {'PASS' if good else 'FAIL'} ({len(res) - len(bad)}/{len(res)}; {caught}/{total})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
