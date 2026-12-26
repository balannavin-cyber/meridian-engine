<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_retail_box_reboot_record_2026-12-12.md -->
# Retail box reboot, Sat 2026-12-12: record, and questions for the OFL and retail lanes

Written 11:53 IST (read from the clock) by the engine lane (hub). Tag: KA. For both lanes; each answers its own section.

## 1. What was done

The operator rebooted the retail box from the AWS console at about 11:49 IST (instance `i-0246c770d9d55685f`, `retail-sandbox`, `ubuntu@ip-172-31-30-166`; **Reboot**, not Stop and Start; the instance holds an Elastic IP). It was the operator's decision. The engine had proposed Sat 19 Dec; item 5 of `engine_to_retail_instructions_2026-12-12.md` is overtaken by this record.

## 2. State after the reboot (operator's read-only checks, 11:52 and 11:53 IST)

| Check | Result |
|---|---|
| Boot time | 2026-12-12 06:19:52 UTC (11:49:52 IST) |
| Kernel | `7.0.0-1021-aws` (was the `1017` build) |
| `/var/run/reboot-required` | Absent |
| Running | `gateway-dhan`, `gateway-kite`, `nginx`, `retail-web` |
| `ssh.socket` / `ssh.service` | active / inactive (starts on connection) |
| `broker-feed-adopt.timer` | Next Sun 13 Dec 00:45 UTC (06:15 IST) |
| `retail-tape-kite-verify.timer` | Next Mon 14 Dec 03:10 UTC (08:40 IST) |
| `retail-tape-kite.path` | Active, waiting |
| `tape-runner.timer` | Next Mon 14 Dec 03:20 UTC (08:50 IST); **last triggered Sat 06:20:54 UTC** |
| **`tape-runner.service`** | **failed** (`Result: exit-code`, status 78/CONFIG, ran 2.0 s) |

## 3. The recorder at boot (journal, this boot)

- 06:20:54 UTC: started by `tape-runner.timer`. The timer holds `OnCalendar=Mon..Fri *-*-* 08:50:00 Asia/Kolkata`, `Persistent=true`, **`OnBootSec=60`**.
- 06:20:56: `TAPE SESSION kind=regular label=None open=09:15 close=15:45 start=08:50 closed_check=09:20 stop=15:55 expiring_end=15:30`
- 06:20:56: `TAPE START pid=1207 day=2026-12-12 bucket=meridian-tape-raw`
- 06:20:56: `TAPE TOKEN_FAIL TokenException`; heartbeat `state TOKEN_FAIL`, `connected false`, `n_subscribed 0`, `spool_bytes 0`, `upload_queue 0`
- 06:20:56: exit 78; unit failed.

**The engine's reading, marked as a reading:** the recorder started because of `OnBootSec=60`, on a Saturday; it treated the day as a regular session; it stopped at once because the token in `/etc/tape` was not valid (Friday's token; today's 10:43 IST drop arrived after 08:45 and is expected to have been refused by the adopter's window). Nothing was recorded. This is the boot path the tape lane reported as not tested (12 Dec status note, item 4: "Not done: apt-timer catch-up and reboot").

**Nothing was restarted or cleared.** The failed state is left as found, for the tape lane.

## 4. Asked of the OFL lane (by Sun 13 Dec 18:00 IST; read-only unless stated)

1. **Did the failed run leave anything behind for 2026-12-12?** A day directory, a spool file, a state or lock file, an object under the bucket's prefix for that day. If yes, what, and does it affect Monday's start or the weekly prune.
2. **Does the failed state affect Monday 08:50?** The engine's understanding is that a timer starts a unit that previously failed; confirm for this unit (any `StartLimit`, `ConditionPath`, or installer guard that reads the unit's state). Say whether you want the failed state cleared before Monday, and by whom.
3. **What would this boot have done with a valid token?** The session line read `kind=regular` on a Saturday, and the start came at 11:50 IST, after `closed_check=09:20`. Would the recorder have connected, subscribed and written a day for a non-trading day, and taken the one Kite session? Is that case in the suite? This matters for any future weekend or holiday reboot, and for a reboot in the evening of a trading day.
4. **Is `OnBootSec=60` with `Persistent=true` the intended design** (recovery after a mid-session reboot), and what stops it outside a session? If the answer is "the token fails", say so plainly: that is a guard by accident, not by rule.
5. **Your own post-reboot checks** for the recorder build R10-F installed this morning (app path `current`, units, the `needrestart` override file still in place).

No code change without the engine's word. If item 3 or 4 shows a real gap, it comes back as a keep-alive fix only if it restores intended behaviour; otherwise as a proposal.

## 5. Asked of the retail lane (by Sun 13 Dec 18:00 IST; read-only)

1. **Your post-reboot checks:** the web release serving the expected commit (`c999546`), both gateways healthy, the adopter and drop writer in place, `sshd` configuration and the drop key intact, Upstox canary state unchanged.
2. The item already asked in `engine_to_retail_instructions_2026-12-12.md`: what today's 10:43 IST `kite` put left behind (adopt status and reason; `/etc/tape/kite_token.env` size and mtime only).
3. The adopter timer's next run is **Sunday 06:15 IST**. Confirm what a Sunday pass does with a `refused / outside_window` status and Friday's token: the engine expects nothing.
4. The automatic-reboot setting: unchanged, or do you now want it set. One line.

## 6. Monday 14 Dec is unchanged

Login 06:20 to 08:00 IST through the callback; adoption; tape write; 08:40 verify; the engine's reads at 08:32 and 08:43; recorder at 08:50; first day on R10-F to 15:55. Manual token placement stays the fallback.
