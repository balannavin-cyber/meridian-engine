<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum98.md -->

# MERIDIAN TRADE experiment register — addendum 98 (Mon 21 Dec 2026, 11:27 IST, read from the clock)

**OPEN-READ-1 (the Open Read) registered. Not frozen, not built, not run.**

Origin: the operator's questions after OPEN-1G. 11:15: were the readings point-in-time or over a period (answer: almost all single snapshots). 11:18: one parameter or all relevant ones together (answer: one at a time). 11:21: "this should be, if validated with some changes should be able to read the positioning the way it is intendd to be. What would this be? how do we define it?" 11:23: no probe of the untouched months; no tape. 11:25: "Yes." to four families (gamma, structure, futures, breadth).

Text: `meridian_trade_OPENREAD1_open_read_v0.1_FOR_FREEZE_2026-12-21.md`, sha256 `b0c72c44eaa290c877ff3545c65ba195d1ca387dd7678eb87dfcd9b2b4014dfd`.

Fixed in it: the window 09:15 to 09:55, rows stored by 10:00; one size rule for every change (larger than the window's own median step); four families each saying CARRIES, FADES or nothing; score = CARRIES less FADES; claim D = gap an entry in the CARRY group less the FADE group is above zero; verdict READS, DOES NOT READ or MIXED; five expectations.

Noted for the record: ENTRY-1 (addenda 39 to 44) was an earlier composite read of three families; it used snapshots, mostly of the previous session, and gave the Board's pin and walls no vote. This is the first read built on look-back over a window.
