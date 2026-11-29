
## §S108 — Session 108 (2026-11-26 → 11-29): the production box is t3.medium; its deploy tree had been a week behind `main`; the market-hours rule for box work is changed; a move of the box to Mumbai is planned, not started

Doc Protocol v5.1: hosts, schedules and credential paths only. Detail: `docs/research/s108/`. Recorded at the S108
doc-close (2026-11-29).

**Production box, size.** `meridian-server`, `i-0878c118835386ec2`, eu-north-1, Elastic IP `13.63.27.85`: **t3.medium
from 2026-11-28** (was t3.small; operator, AWS console, non-trading day). 2 vCPU as before; memory nominally 4 GiB
(the post-upsize `free -m` is not recorded here; swap not checked). Kernel after the restart `6.8.0-1070-aws`, its
first boot. Fallback image `ami-0fdc2f922a5f874e4` (TD-S108-NEW-2, -7). This supersedes "no resize" in §S107.

**Production box, deploy tree.** `~/meridian-engine` was at `0b9aa10` until 2026-11-28, when it was pulled to
**`b24ff39`** (fast-forward). TD-S108-NEW-1. Stage one left `MERDIAN_GAMMA_V2` unset;
stage two adds the line `MERDIAN_GAMMA_V2=1` (the script calls `load_dotenv()`; no restart). Rollback is removing
the line.

**Production box, other trees.** `~/v2-hook-test` (shallow clone of `engine/v2-hook-timeout` at `cee6654`, used to
run the two hook tests under `ulimit -v 700000`); `~/v2-backfill` (§S107) also ran the 26 Nov backfill and the
gate's kill-and-recover run on 2026-11-27. Neither is a deploy tree. `~/meridian-foi` is the futures-OI lane's
worktree (branch `foi/live-ingest`).

**Production box, what runs there (read 2026-11-28 for the move plan).** `ssm-user` crontab: 44 job lines. Three
systemd timers for the Kite feed, `merdian-wsfeed-start`, `-retry`, `-stop` (03:00, 03:40, 10:05 UTC).
`tape-live.service` (sets `AWS_DEFAULT_REGION=eu-north-1`). `nginx`, `oauth2-proxy`. `postgrest-mv` installed and
unused (TD-S104-NEW-6). No default AWS region in `~/.aws/config` for `ssm-user` or `tapelive`. The futures-OI lane's
unit and timer `futoi-1m` (one process per session from 09:10 IST, as `ssm-user`; its DSN in its own mode-600 file)
is that lane's to install; whether it is installed at this close is in the lane's records, not read here.

**Rule for box work in market hours (ruling S108-J, from Mon 2026-11-30).** Reads, git and jobs under `ulimit -v`
are allowed 08:30–15:40 IST. The full fixture suite, backfills and replays stay outside those hours until one live
session is measured with the tape writer and the V2 hook both on. `ulimit -v 700000` on every job. The deploy
window for capture-path changes (S90-J) is unchanged.

**Planned, not started: move the box to Mumbai (ap-south-1).** The box only; the database stays (S108-F). Fourteen
dependencies and the freeze, cutover and rollback sequence are in
`docs/research/s108/engine_box_move_plan_stockholm_to_mumbai_2026-11-28.md`. Waiting on the operator: the IAM
role's policy ARNs, a Windows-side search for the IP and instance id, the broker's static-IP whitelist, whether the
Kite feed needs a whitelisted IP.

**Session Manager idle timeout.** The operator's shell sessions were timing out; the setting is to be raised to 60
minutes (and again on a Mumbai box). Not confirmed done at this close.
