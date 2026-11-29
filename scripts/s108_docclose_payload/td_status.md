### S108 status changes to existing entries (doc-close run for Session 108; Doc Protocol v5.1 Rule 3: one paragraph, no body edits)

Rulings `docs/research/s108/rulings_s108.md`; intake `docs/registers/intake/I004.md` (no lane closed since I-003).
Ledger: `TDs_NEW=7` (TD-S108-NEW-1…7) · `TDs_CLOSED=0`. **TD-PIN2-NEW-12** (box memory, S2): the operator resized the
box to t3.medium on 2026-11-28, which is the entry's third option; it stays OPEN until one live session is measured
with the tape writer and the V2 hook both on (ruling S108-J), because swap was not checked and the stray-process
check is not built. **TD-PIN1-NEW-1**: ADR-033 is ACCEPTED (S108-G) and the V2 writer hook is deployed with its flag
off; the entry stays OPEN until V2 rows are written live and read. **TD-PIN2-NEW-1** (where the stored gamma's
precision comes from): two reads in S108 found every vendor gamma examined to be an exact multiple of 1e-5 (the
27 Nov medians; all 15,682 far legs of the vendor-greeks study), which says the precision is five decimals at the
source or at ingest, not which; the read against `raw` is still owed. **TD-S107-NEW-6** (`script_execution_log`
read): not returned in S108; OPEN. **TD-S107-NEW-2** (`data_contracts` rows for the V2 tables): OPEN. **TD-S79-NEW-8** is not edited; the guard it bounds was studied on all stored runs in S108
and ruled unchanged (S108-L). Nothing else changed status. **Tracker rows:** §2.2 unchanged; version v2.24.

