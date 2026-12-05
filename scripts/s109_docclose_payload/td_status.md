### S109 status changes to existing entries (doc-close run for Session 109; Doc Protocol v5.1 Rule 3: one paragraph, no body edits)

Rulings `docs/research/s109/rulings_s109.md`; intake `docs/registers/intake/I005.md` (no lane closed since I-004).
Ledger: `TDs_NEW=14` (TD-S109-NEW-1…14) · `TDs_CLOSED=0`. **TD-S107-NEW-2** (`data_contracts` rows): four rows for
the two V2 tables were applied 2026-12-05 (`sql/2026-12-05_s109_gamma_v2_contracts.sql`); the two gross-pin views
still have none, so it stays OPEN, narrowed. **TD-S108-NEW-4** (expiry-day runs after 15:30): from 2026-12-04 every
pin view carries `expiry_status`, and the Board hides the diagnostic pins on `LATE_EXPIRY` and `POST_STOP` (ENH-151);
the runs are still stored and still what a latest-run view returns, so it stays OPEN, narrowed. **TD-S107-NEW-6**
(`script_execution_log` by host and sha): a duration read of that table was made on 5 Dec (run list D8); the
host-and-sha read was not, so it stays OPEN. **TD-PIN2-NEW-12** (box memory): the measured live session (D9) is
still owed, now Mon 2026-12-07. **TD-S107-NEW-1** (Board guard and promote settings): both S109 rounds were built
with the proxy settings by hand-run lines; see TD-S109-NEW-13. **TD-S108-NEW-5** (default ACL): see TD-S109-NEW-9.
Not touched: TD-S107-NEW-3 (PUBLIC grants), TD-PIN2-NEW-10 (signal builder), TD-PIN3-NEW-3 (next Board round).

