<!-- pk: lane=engine; git=meridian-engine:docs/research/s111/rulings_s111.md -->

# Rulings, S111 (engine lane chat opened Mon 28 Dec 2026, 11:02 IST)

One growing file for the session. The operator has not said that S110 closes; this file holds the rulings given in the S111 chat.

| # | Date, IST | By | Ruling | Effect |
|---|---|---|---|---|
| S111-1 | 28 Dec 11:09 | operator | The engine's mandate as the hub, seven points: project manager of the fix and data lanes and reviewer of all; one complete reply per lane report; gates ruled on the lane's own frozen text; the shared guards (Q1-R, box, capture path, secrets, `main`); the shared record and the weekly project-knowledge audit; owners and order between lanes; MERIDIAN TRADE research; speaks up unasked, always with a recommendation | Standing |
| S111-2 | 28 Dec 11:23, 11:25 | operator | MALPHA's push is retired: "ok"; "I only lohin to Kite and the system does the rest" | Off 11:26 IST; TD-S106-NEW-3 closed |
| S111-3 | 28 Dec 16:29 | operator | "Ok go ahead": the retail box. Automatic reboot stays off; reboots are planned, at a weekend, the order-flow lane told first; until FX-01 is installed, no reboot 08:50 to 15:55 IST on a closed day | Topology §S111; both lanes told |
| S111-4 | 28 Dec ~16:29 | engine | FX-12 accepted and closed after both windows of its first day | access addendum 39 |
| S111-5 | 28 Dec ~16:35 | engine | The seeder fix accepted (PR #180). A follow-up is owed: the open-day upsert runs in any case, then exit 1 | fix lane |
| S111-6 | 28 Dec 16:20 | engine | Data lane: go for step 5, NIFTY June 2025, after 15:40: the table, then two builds; no load and no use before the month is accepted | data lane |
| S111-7 | 28 Dec 16:42 | engine | FX-65: re-pin the 16 rows at 15:30, E1b stands. FX-11 part 3: every failed read logs status and database code, coverage bounded to the session day, one retry on a 5xx, no ANALYZE | PR #183, PR #184 |
| S111-8 | 28 Dec 16:47 | operator | DIM-1R: **"Freeze"** | run 20:06:58 IST; addendum 127 |
| S111-9 | 28 Dec 17:01 | engine | PR #184 and PR #185 accepted | merged |
| S111-10 | 28 Dec ~19:55 | engine | PR #183 held: the full suite failed at step 4, a fault on `main` since 15 Dec and not the change's. Recorded as failed, not waived. Step 4 mended first (PR #187), then one clean run | suite 42 of 42 at 20:49:58 IST; merged `6163381` |
| S111-11 | 28 Dec ~20:00 | engine | Data lane, NIFTY June 2025: the build report accepted; the net sign loaded with its blanks and recorded NOT USABLE by itself (the blanks are not random); W1 before the load; the loader refuses any row of the index and days, whatever the build | data lane plan §19 |
| S111-12 | 28 Dec ~20:10 | engine | DIM-1R judged on its frozen lines: **P9 weakened** (L1, L3). The older-year test is not built on it. Next, DIM-2 | addendum 127 |
| S111-13 | 28 Dec ~20:20 | engine | PR #182 accepted with the corrected alert text | merged `7352bb0` |
| S111-14 | 28 Dec ~20:28 | engine | FX-22: the V2 backfill applied for SENSEX 27 and 30 Nov. NIFTY for those days stays missing until after the Q1-R look | TD-S109-NEW-8 |
| S111-15 | 28 Dec ~20:38 | engine | Gate W1: PASS accepted, three groups. Binding limits: "next" passed narrowly; the window's width on an expiry day is not proven (DX-17) | no new label |
| S111-16 | 28 Dec ~20:43 | engine | PR #188 accepted; **go for the load** of NIFTY June 2025 from the Local PC. The month is accepted when A3 reads ok and the read-back matches | data lane |
| S111-17 | 28 Dec ~20:53 | engine | The offline suite is a gate again: a red step is a finding, never excused as red before | all lanes |
