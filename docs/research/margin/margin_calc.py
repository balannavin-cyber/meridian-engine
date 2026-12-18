# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/margin_calc.py -->
"""Margin lane, Stage 2: exchange margin for a portfolio of index option legs.

Pure function, standard library only, no network, no file access.

    margin(legs, date, day, lot_sizes, *, elm_base="underlying",
           expiry_day_split=True) -> dict

legs       list of dicts: {"index": "NIFTY"|"SENSEX", "expiry": "YYYYMMDD",
           "strike": float, "type": "C"|"P", "lots": int (+ long, - short)}
date       "YYYYMMDD", the trading day the margin is for
day        one parsed record from margin_parse.py (one index, one file)
lot_sizes  {"NIFTY": [{"from_expiry": "YYYYMMDD", "lot": 65}, ...], ...}
           the row with the latest from_expiry <= the leg's expiry applies
elm_base   "near_future" (default), "underlying" or "strike": what the ELM
           percentages are taken on. Settled in Stage 3 (17 Dec 2026): the
           price of the nearest index future expiring on or after the date,
           from the same file, matches Dhan to Rs 20 on four readings. The
           deep-OTM test still measures the strike against the underlying.
expiry_day_split  on the index's expiry day, contracts expiring that day are
           margined as a separate portfolio (no offset against other expiries)

Returns components in rupees, the rules applied, and the source file.
total            exchange margin = SPAN requirement + ELM
premium_payable  cash for long legs (units x price); not exchange margin
broker_view      total + premium_payable: what a broker's order window shows
                 as the margin needed for the basket (Dhan, 17 Dec 2026)

SPAN steps (standard SPAN, as read from the files' structure):
  1. scan risk: for each of the 16 scenarios, the portfolio loss is the sum
     over legs of units x risk-array value (array = loss per unit for a long
     position; units = lots x lot size, signed). Scan risk = the largest loss,
     floored at 0. Scenarios 15 and 16 arrive already weighted in the arrays.
  2. calendar spread charge: net composite delta per expiry; spreads formed in
     the file's priority order wherever two expiries hold opposite-signed
     delta; charge = rate x spread quantity.
  3. short option minimum: rate x short option units (rate is 0 in the files
     seen so far, kept for completeness).
  4. SPAN risk = max(scan + spread charge, short option minimum).
  5. net option value (NOV) = sum of units x option price (long +, short -).
  6. SPAN requirement = max(SPAN risk - NOV, 0), per portfolio: a short's
     premium value is added, a long's value is credited, and a portfolio is
     never below zero. Settled in Stage 3 against Dhan, 17 Dec 2026 pre-open
     (stage 3 record): this matches, SPAN risk alone does not.
ELM (published rule; the base price is in the files): on short legs only,
  2 % of the base; 3 % if the strike is more than 10 % out of the money from
  the underlying price in the file; 5.25 % if the expiry is more than 9 months
  after the date; plus 2 % extra on the contract's own expiry day.
"""

ELM_NORMAL, ELM_DEEP_OTM, ELM_LONG_DATED, ELM_EXPIRY_EXTRA = 0.02, 0.03, 0.0525, 0.02
DEEP_OTM_FRACTION = 0.10
LONG_DATED_MONTHS = 9


class MarginError(ValueError):
    pass


def _add_months(ymd, months):
    y, m, d = int(ymd[:4]), int(ymd[4:6]), int(ymd[6:])
    m += months
    y += (m - 1) // 12
    m = (m - 1) % 12 + 1
    dim = [31, 29 if (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)) else 28,
           31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]
    return f"{y:04d}{m:02d}{min(d, dim):02d}"


def lot_size(lot_sizes, index, expiry):
    rows = sorted(lot_sizes.get(index, []), key=lambda r: r.get("from_expiry", ""))
    chosen = None
    for r in rows:
        if r.get("from_expiry", "") <= expiry:
            chosen = r["lot"]
    if chosen is None:
        raise MarginError(f"no lot size for {index} expiry {expiry}")
    return chosen


def _find_option(day, expiry, strike, typ):
    for s in day["product"]["series"]:
        if s["pe"] == expiry:
            for o in s["opts"]:
                if o["o"] == typ and abs(o["k"] - strike) < 1e-6:
                    return o
            raise MarginError(f"{day['index']} {expiry} {typ} {strike} not in {day['source_file']}")
    raise MarginError(f"{day['index']} expiry {expiry} not in {day['source_file']}")


def _resolve(legs, day, lot_sizes):
    # net legs in the same contract first: a long and a short of one contract cancel
    netted = {}
    for lg in legs:
        if lg["index"] != day["index"]:
            raise MarginError(f"leg index {lg['index']} but file is {day['index']}")
        key = (lg["expiry"], float(lg["strike"]), lg["type"])
        netted[key] = netted.get(key, 0) + int(lg.get("lots") or 0)
    out = []
    for (expiry, strike, typ), lots in netted.items():
        if not lots:
            continue
        lg = {"index": day["index"], "expiry": expiry, "strike": strike, "type": typ, "lots": lots}
        o = _find_option(day, lg["expiry"], float(lg["strike"]), lg["type"])
        units = lg["lots"] * lot_size(lot_sizes, lg["index"], lg["expiry"])
        out.append({**lg, "units": units, "ra": o["ra"], "delta": o["ra_d"], "price": o["p"]})
    return out


def _span(rlegs, ccdef):
    """SPAN components for one portfolio (already resolved legs)."""
    if not rlegs:
        return {"scan": 0.0, "spread": 0.0, "som": 0.0, "span": 0.0, "nov": 0.0,
                "req": 0.0, "worst_scenario": None}
    losses = [sum(l["units"] * l["ra"][s] for l in rlegs) for s in range(16)]
    worst = max(range(16), key=lambda s: losses[s])
    scan = max(0.0, losses[worst])
    # calendar spread charge on net composite delta per expiry
    net = {}
    for l in rlegs:
        net[l["expiry"]] = net.get(l["expiry"], 0.0) + l["units"] * l["delta"]
    spread = 0.0
    for sp in sorted(ccdef["dSpread"], key=lambda x: x["spread"]):
        a, b = sp["legs"][0], sp["legs"][1]
        da, db = net.get(a["pe"], 0.0), net.get(b["pe"], 0.0)
        if da == 0 or db == 0 or (da > 0) == (db > 0):
            continue
        n = min(abs(da) / a["i"], abs(db) / b["i"])
        spread += n * sp["rate"]
        net[a["pe"]] = da - (1 if da > 0 else -1) * n * a["i"]
        net[b["pe"]] = db - (1 if db > 0 else -1) * n * b["i"]
    som_rate = 0.0
    tiers = ccdef.get("somTiers", {}).get("tier")
    tiers = tiers if isinstance(tiers, list) else [tiers] if tiers else []
    for t in tiers:
        rate = t.get("rate") if isinstance(t, dict) else None
        if isinstance(rate, dict):
            som_rate = max(som_rate, float(rate.get("val") or 0))
    short_units = sum(-l["units"] for l in rlegs if l["units"] < 0)
    som = som_rate * short_units
    nov = sum(l["units"] * l["price"] for l in rlegs)
    risk = max(scan + spread, som)
    return {"scan": scan, "spread": spread, "som": som, "span": risk, "nov": nov,
            "req": max(risk - nov, 0.0), "worst_scenario": worst + 1}


def _elm(rlegs, date, underlying, elm_base, fut=None):
    total, rows = 0.0, []
    long_dated_after = _add_months(date, LONG_DATED_MONTHS)
    for l in rlegs:
        if l["units"] >= 0:
            continue
        k = float(l["strike"])
        if l["type"] == "P":
            deep = k < underlying * (1 - DEEP_OTM_FRACTION)
        else:
            deep = k > underlying * (1 + DEEP_OTM_FRACTION)
        rate = ELM_NORMAL
        rule = "normal"
        if l["expiry"] > long_dated_after:
            rate, rule = ELM_LONG_DATED, "long_dated"
        elif deep:
            rate, rule = ELM_DEEP_OTM, "deep_otm"
        extra = ELM_EXPIRY_EXTRA if l["expiry"] == date else 0.0
        base = {"near_future": fut, "underlying": underlying, "strike": k}[elm_base]
        amt = (rate + extra) * base * (-l["units"])
        total += amt
        rows.append({"expiry": l["expiry"], "strike": k, "type": l["type"], "rule": rule,
                     "rate": rate, "expiry_extra": extra, "amount": amt})
    return total, rows


def near_future(day, date):
    """Price of the nearest index future expiring on or after date."""
    futs = sorted((x for x in day.get("futures") or [] if x.get("pe", "") >= date and x.get("p")),
                  key=lambda x: x["pe"])
    if not futs:
        raise MarginError(f"no futures price in {day['source_file']} (re-parse with the current margin_parse.py)")
    return futs[0]["p"]


def margin(legs, date, day, lot_sizes, *, elm_base="near_future", expiry_day_split=True):
    if elm_base not in ("near_future", "underlying", "strike"):
        raise MarginError("elm_base must be 'near_future', 'underlying' or 'strike'")
    underlying = day.get("underlying_price")
    if not underlying:
        raise MarginError(f"no underlying price in {day['source_file']}")
    fut = near_future(day, date) if elm_base == "near_future" else None
    rlegs = _resolve(legs, day, lot_sizes)
    expiring = [l for l in rlegs if l["expiry"] == date]
    split = expiry_day_split and expiring and len(expiring) < len(rlegs)
    if split:
        parts = [_span(expiring, day["ccdef"]),
                 _span([l for l in rlegs if l["expiry"] != date], day["ccdef"])]
    else:
        parts = [_span(rlegs, day["ccdef"])]
    span = {k: sum(p[k] for p in parts) for k in ("scan", "spread", "som", "span", "nov", "req")}
    elm, elm_rows = _elm(rlegs, date, underlying, elm_base, fut)
    premium = sum(l["units"] * l["price"] for l in rlegs if l["units"] > 0)
    total = span["req"] + elm
    return {
        "index": day["index"], "date": date,
        "source_file": day["source_file"], "file_kind": day["kind"],
        "clearing_file": day["exchange_file"],
        "scan_risk": round(span["scan"], 2),
        "calendar_spread_charge": round(span["spread"], 2),
        "short_option_minimum": round(span["som"], 2),
        "span": round(span["span"], 2),
        "net_option_value": round(span["nov"], 2),
        "span_requirement": round(span["req"], 2),
        "elm": round(elm, 2),
        "total": round(total, 2),
        "premium_payable": round(premium, 2),
        "broker_view": round(total + premium, 2),
        "expiry_day_split": bool(split),
        "worst_scenarios": [p["worst_scenario"] for p in parts],
        "elm_rows": elm_rows,
        "elm_base": elm_base,
        "elm_base_price": round(fut if elm_base == "near_future" else underlying, 2) if elm_base != "strike" else None,
    }
