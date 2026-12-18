# <!-- pk: lane=margin; git=meridian-engine:docs/research/margin/test_margin_calc.py -->
"""Tests for margin_calc.margin, on a synthetic day whose numbers are chosen
so every expected value can be worked by hand (shown beside each test).
Run:  python -I -m unittest test_margin_calc -v     (from the folder holding both files)
"""
import unittest
import margin_calc as mc

E1, E2, LONG = "20260901", "20260908", "20270901"
P950 = [1, 1, -2, -2, 4, 4, -3, -3, 8, 8, -5, -5, 12, 12, -6, 9]     # loss per unit, long
P900 = [x / 2 for x in P950]
P950_E2 = [x + 1 for x in P950]                                         # E2 minus E1 = +1 everywhere
C1050 = [-x for x in P950]

def opt(o, k, ra, d, p=10.0):
    return {"cId": "x", "o": o, "k": float(k), "p": p, "d": d, "ra": ra, "ra_d": d}

DAY = {
    "index": "NIFTY", "source_file": "synthetic.zip", "kind": "bod", "exchange_file": "nse",
    "underlying_price": 1000.0,
    "futures": [{"pe": E1, "p": 1010.0}, {"pe": E2, "p": 1020.0}],
    "product": {"series": [
        {"pe": E1, "opts": [opt("P", 950, P950, -0.3), opt("P", 900, P900, -0.1),
                            opt("P", 880, P900, -0.05), opt("C", 1050, C1050, 0.3)]},
        {"pe": E2, "opts": [opt("P", 950, P950_E2, -0.35)]},
        {"pe": LONG, "opts": [opt("P", 950, P950, -0.3)]},
    ]},
    "ccdef": {"dSpread": [{"spread": 1, "chargeMeth": "F", "rate": 5.0,
                           "legs": [{"pe": E1, "rs": "A", "i": 1.0}, {"pe": E2, "rs": "B", "i": 1.0}]}],
              "somTiers": {"tier": {"tn": "0", "rate": {"r": "1", "val": "0"}}}},
}
LOTS = {"NIFTY": [{"from_expiry": "20260101", "lot": 10}],
        "SENSEX": [{"from_expiry": "20260101", "lot": 20}, {"from_expiry": "20270101", "lot": 25}]}
DATE = "20260826"

def leg(k, typ, lots, exp=E1):
    return {"index": "NIFTY", "expiry": exp, "strike": k, "type": typ, "lots": lots}

def run(legs, date=DATE, **kw):
    # the arithmetic tests below work ELM on the underlying (1000); the
    # near-future base has its own tests
    kw.setdefault("elm_base", "underlying")
    return mc.margin(legs, date, DAY, LOTS, **kw)


class TestMargin(unittest.TestCase):
    def test_naked_short_put(self):
        # units -10; loss_s = -10 x P950_s; worst = -10 x (-6) = 60
        # ELM 2 % x 1000 x 10 = 200 ; NOV -10 x 10 = -100 -> requirement 160
        r = run([leg(950, "P", -1)])
        self.assertEqual(r["scan_risk"], 60.0)
        self.assertEqual(r["worst_scenarios"], [15])
        self.assertEqual(r["calendar_spread_charge"], 0.0)
        self.assertEqual(r["elm"], 200.0)
        self.assertEqual(r["span_requirement"], 160.0)
        self.assertEqual(r["total"], 360.0)
        self.assertEqual(r["premium_payable"], 0.0)

    def test_put_credit_spread_is_netted(self):
        # loss_s = -10 P950 + 10 P900 = -5 P950; worst = 30. ELM on the short only: 200
        r = run([leg(950, "P", -1), leg(900, "P", 1)])
        self.assertEqual(r["scan_risk"], 30.0)
        self.assertEqual(r["elm"], 200.0)
        self.assertEqual(r["total"], 230.0)          # NOV 0
        self.assertEqual(r["premium_payable"], 100.0)
        self.assertEqual(r["broker_view"], 330.0)

    def test_iron_condor(self):
        # short C1050 (= -P950 arrays) cancels short P950 exactly in every scenario,
        # long P900 adds -(-10 x 0.5 P950)... combined loss = -10P950 + 10C... see:
        # -10*P950 - 10*C1050 + 10*P900 = -10P950 + 10P950 + 5P950 = 5 P950; worst 5*12 = 60
        # ELM: two shorts x 200 = 400
        r = run([leg(950, "P", -1), leg(900, "P", 1), leg(1050, "C", -1)])
        self.assertEqual(r["scan_risk"], 60.0)
        self.assertEqual(r["elm"], 400.0)

    def test_deep_otm_short_put(self):
        # 880 < 900 (10 % below 1000): ELM 3 % x 1000 x 10 = 300
        r = run([leg(880, "P", -1)])
        self.assertEqual(r["elm"], 300.0)
        self.assertEqual(r["elm_rows"][0]["rule"], "deep_otm")

    def test_otm_boundary_is_not_deep(self):
        # 900 is exactly 10 % below: not more than 10 %, so normal 2 %
        r = run([leg(900, "P", -1)])
        self.assertEqual(r["elm"], 200.0)

    def test_long_dated(self):
        # expiry more than 9 months after 2026-08-26: 5.25 % x 1000 x 10 = 525
        r = run([leg(950, "P", -1, LONG)])
        self.assertEqual(r["elm"], 525.0)

    def test_two_expiry_calendar(self):
        # short P950 E1 (delta +3 units), long P950 E2 (delta -3.5)
        # scan: 10 x (P950_E2 - P950) = 10 every scenario -> 10
        # spread: min(3, 3.5) x 5 = 15 ; ELM 200 ; total 225
        r = run([leg(950, "P", -1, E1), leg(950, "P", 1, E2)])
        self.assertEqual(r["scan_risk"], 10.0)
        self.assertAlmostEqual(r["calendar_spread_charge"], 15.0)
        self.assertEqual(r["span"], 25.0)
        self.assertEqual(r["total"], 225.0)
        self.assertFalse(r["expiry_day_split"])

    def test_expiry_day_split_and_extra_elm(self):
        # on E1's own expiry day: expiring short P950 alone -> scan 60;
        # long P950_E2 alone -> worst 10 x 13 = 130; no spread across the split.
        # requirements: (60 + 100) + (130 - 100) = 190 ; ELM (2 % + 2 %) x 1000 x 10 = 400
        # total 590
        r = run([leg(950, "P", -1, E1), leg(950, "P", 1, E2)], date=E1)
        self.assertTrue(r["expiry_day_split"])
        self.assertEqual(r["scan_risk"], 190.0)
        self.assertEqual(r["calendar_spread_charge"], 0.0)
        self.assertEqual(r["elm"], 400.0)
        self.assertEqual(r["total"], 590.0)

    def test_long_only_requirement_floored(self):
        # long P900: scan 10 x 0.5 x 12 = 60, NOV +100 -> requirement max(-40, 0) = 0
        r = run([leg(900, "P", 1)])
        self.assertEqual(r["scan_risk"], 60.0)
        self.assertEqual(r["span_requirement"], 0.0)
        self.assertEqual(r["total"], 0.0)
        self.assertEqual(r["broker_view"], 100.0)

    def test_requirement_floored_per_portfolio(self):
        # on E2's expiry day: short P950_E2 alone -> scan -10 x (-5) = 50, + 100 = 150;
        # long P900 E1 alone -> 60 - 100 floored to 0 (not -40 set against the 150).
        # ELM 4 % x 1000 x 10 = 400 ; total 550
        r = run([leg(950, "P", -1, E2), leg(900, "P", 1, E1)], date=E2)
        self.assertTrue(r["expiry_day_split"])
        self.assertEqual(r["span_requirement"], 150.0)
        self.assertEqual(r["total"], 550.0)

    def test_scan_floored_at_zero(self):
        # long P950 E1, short P950 E2: loss = 10 x (P950 - P950_E2) = -10 in every
        # scenario (a gain everywhere) -> scan risk 0, never negative
        r = run([leg(950, "P", 1, E1), leg(950, "P", -1, E2)])
        self.assertEqual(r["scan_risk"], 0.0)

    def test_same_contract_nets_to_nothing(self):
        r = run([leg(950, "P", -1), leg(950, "P", 1)])
        self.assertEqual((r["scan_risk"], r["elm"], r["total"]), (0.0, 0.0, 0.0))

    def test_elm_base_strike_option(self):
        r = run([leg(950, "P", -1)], elm_base="strike")
        self.assertEqual(r["elm"], 190.0)  # 2 % x 950 x 10

    def test_elm_default_is_near_future(self):
        # default base: nearest future expiring on/after the date = E1 at 1010
        r = mc.margin([leg(950, "P", -1)], DATE, DAY, LOTS)
        self.assertEqual(r["elm_base"], "near_future")
        self.assertEqual(r["elm_base_price"], 1010.0)
        self.assertEqual(r["elm"], 202.0)            # 2 % x 1010 x 10

    def test_near_future_rolls_after_expiry(self):
        # date after E1: the near future is E2 at 1020 (E2's own expiry day: +2 % extra)
        r = run([leg(950, "P", -1, E2)], date=E2, elm_base="near_future")
        self.assertEqual(r["elm_base_price"], 1020.0)
        self.assertEqual(r["elm"], 408.0)            # 4 % x 1020 x 10
        r = run([leg(950, "P", -1, E2)], date="20260902", elm_base="near_future")
        self.assertEqual(r["elm_base_price"], 1020.0)

    def test_near_future_missing_raises(self):
        day = dict(DAY, futures=[])
        with self.assertRaises(mc.MarginError):
            mc.margin([leg(950, "P", -1)], DATE, day, LOTS)

    def test_deep_otm_measured_on_underlying_not_future(self):
        # 905 is 9.5 % below the underlying 1000 (not deep), but 10.4 % below the
        # future 1010 (deep if wrongly measured on the future)
        day = dict(DAY)
        day["product"] = {"series": [{"pe": E1, "opts": [opt("P", 905, P900, -0.1)]}]}
        r = mc.margin([leg(905, "P", -1)], DATE, day, LOTS)
        self.assertEqual(r["elm_rows"][0]["rule"], "normal")

    def test_nov_reported(self):
        r = run([leg(950, "P", -1), leg(900, "P", 1)])
        self.assertEqual(r["net_option_value"], 0.0)  # -10x10 + 10x10

    def test_missing_contract_raises(self):
        with self.assertRaises(mc.MarginError):
            run([leg(975, "P", -1)])

    def test_wrong_index_raises(self):
        with self.assertRaises(mc.MarginError):
            run([{"index": "SENSEX", "expiry": E1, "strike": 950, "type": "P", "lots": -1}])

    def test_lot_size_by_expiry(self):
        self.assertEqual(mc.lot_size(LOTS, "SENSEX", "20261231"), 20)
        self.assertEqual(mc.lot_size(LOTS, "SENSEX", "20270107"), 25)

    def test_add_months(self):
        self.assertEqual(mc._add_months("20260531", 9), "20270228")


if __name__ == "__main__":
    unittest.main()
