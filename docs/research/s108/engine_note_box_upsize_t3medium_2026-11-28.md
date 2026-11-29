<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_note_box_upsize_t3medium_2026-11-28.md -->
# Engine note: the production box is now t3.medium (upsized Sat 2026-11-28), and the market-hours rule as ruled on 29 Nov

**Written:** Sun 2026-11-29, 14:10 IST; ruling added 14:15 IST; ruling id added at the S108 close. Engine lane (S108).
**For:** every lane that works on the production box (engine, order flow, pin, futures OI). STREAMS X9 and X12.
**Status:** FACT (section 1) and RULING S108-J (section 2). The registers carry both from the S108 close; a lane whose session prompt still has the old rule follows this note.

## 1. What changed (fact)

| Item | Before | Now |
|---|---|---|
| Instance type | t3.small | **t3.medium** |
| Memory, nominal | 2 GiB (measured 1,910 MB, no swap) | 4 GiB (not re-measured in this note; swap not checked) |
| vCPU | 2 | 2 (unchanged) |
| Instance | `i-0878c118835386ec2`, eu-north-1 (Stockholm) | same |
| Elastic IP | `13.63.27.85` | same |
| Kernel after restart | — | `6.8.0-1070-aws` |
| Fallback image taken before the change | — | `ami-0fdc2f922a5f874e4` (delete later, operator's call) |

Done by the operator in the AWS console on a non-trading day. This is the "resize" option of TD-PIN2-NEW-12; it reverses the "no resize" ruling of 2026-11-24 (S107-E). The move to Mumbai is a separate, later step (box only; the database stays where it is) and is not done.

## 2. Ruling S108-J (operator, Sun 2026-11-29 14:12 IST: "this proposed ruling is fine")

Effective **Mon 2026-11-30**. It annotates CLAUDE.md rule 23 (ruling S91-A) and amends STREAMS X9 and PK Protocol P8.

1. **Box work is allowed in market hours (08:30 to 15:40 IST, trading days) for reads, git, and jobs run under `ulimit -v`.**
2. **CPU-heavy jobs stay outside market hours** (the full fixture suite, backfills, replays) **until one live session on the new size has been measured with the tape writer and the gamma V2 hook both on.** After that measurement the operator rules again on this clause.
3. **`ulimit -v` stays on every box job** (ruling S95-A, unconditional). The figure remains 700000 until ruled otherwise.

## 3. What the ruling does not change

- **The deploy window (S90-J).** Changes to the capture path stay at weekdays 16:30 to 07:45 IST or weekends.
- **One CC session per tree; never root a session in `~/meridian-engine`** (rule 24).
- **Why clause 2 exists:** t3.small and t3.medium both have 2 vCPUs on the same burst-credit model, so the upsize relieves memory, not CPU. The heaviest tape cycle took 156 s of a 300 s grid at `CPUQuota=100%` (order-flow lane, 2026-11-14).
- **Not yet measured on the new size:** free memory during a live session, and the box with the tape 2b writer and the V2 hook both on (earliest Mon 2026-11-30 and Tue 2026-12-01).

## 4. Owed after the S108 close

- The live-session measurement that clause 2 waits on (`free -m` and CPU with both writers on), recorded in the Topology, then the operator's second ruling.
- TD-PIN2-NEW-12: closes or narrows on that measurement (swap, stray-process check).
