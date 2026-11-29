<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_box_move_plan_stockholm_to_mumbai_2026-11-28.md -->
# MERIDIAN production box: upsize to t3.medium and move Stockholm to Mumbai

**Lane:** engine. **Written:** Sat 2026-11-28 IST. **Scope:** the EC2 box only (`meridian-server`, `i-0878c118835386ec2`, eu-north-1, Elastic IP `13.63.27.85`). Supabase does not move. Nothing here has been done; every step is the operator's.
**Sources:** Deployment Topology; repo search at `b24ff39`; box reads by the operator on 2026-11-28 (crontab, systemd, ports, grep for IP/region/hostname, `cron.job`).

## 1. Upsize (independent of the move; any weekend)

1. Create an image of the instance (no-reboot unticked).
2. Stop the instance (not terminate). Change type to **t3.medium** (not t4g: ARM, the image will not boot). Start.
3. Check: `uptime; free -m; uname -r; systemctl is-active nginx oauth2-proxy; crontab -l | grep -vc '^#'; systemctl list-timers --no-pager | grep wsfeed; curl -sI https://marketview.meridianalpha.in | head -1`. Expect about 3,900 MB, `6.8.0-1070-aws`, both `active`, 44 cron lines, three wsfeed timers, 200 or 302.
4. **Risk:** the boot is the first on kernel `1070`. If SSM does not return in about 5 minutes: stop, set type back, start; the image is the fallback.

## 2. Dependencies found

| # | Dependency | What it needs at the move |
|---|---|---|
| D1 | Dhan static-IP whitelist (order placer and, likely, token API) | New Mumbai IP whitelisted **before** cutover; keep the old IP until rollback is no longer needed |
| D2 | Kite: `ws_feed_zerodha.py` on the box (wsfeed timers) | Check whether Kite requires a whitelisted IP for the feed; not verified |
| D3 | DNS A record `marketview.meridianalpha.in` | Point at the new IP at cutover; certbot renews once DNS points there |
| D4 | Retail box `16.4.29.153`: token push as `retaildrop` | Security group and any `from=` in authorized keys to allow the new IP |
| D5 | MALPHA hop | Same as D4 on the MALPHA box |
| D6 | S3 buckets `meridian-tape-raw`, `meridian-engine-deploy` (eu-north-1) | Stay; tape unit keeps `AWS_DEFAULT_REGION=eu-north-1`. Cross-region transfer is now charged |
| D7 | Exchange websites (participant positioning, breadth, EOD, scripmaster) | New AWS IP may be treated differently; dry-run each from the new box before cutover |
| D8 | Instance ID changes | Windows scripts using SSM by ID (`sync_token_to_aws.py` style), docs |
| D9 | Hostname and private IP change | Nothing found that binds to them (search 2026-11-28) |
| D10 | apt mirror `eu-north-1.ec2.archive.ubuntu.com` | Switch to the ap-south-1 mirror |
| D11 | IAM role `meridian-ssm-ec2-role-v2` | Global; check its policies for `eu-north-1` ARNs (not yet read) |
| D12 | Security group | New one in Mumbai: 80, 443; **22 closed** (SSM is the path) |
| D13 | AWS CLI / boto3 default region on the box | **None configured** (read 2026-11-28: no `region` in `~/.aws/config` for `ssm-user` or `tapelive`). Scripts that name no region may take it from the instance on a Mumbai box (not verified). Add `AWS_DEFAULT_REGION=eu-north-1` for anything that touches the buckets, or confirm each script names its region; S3 is checked in step 5 |
| D14 | Windows-side references to `13.63.27.85` / the instance ID | Operator to search; Claude cannot see them |

Checked and **not** a dependency: Supabase `cron.job` (calls only Supabase's own functions; all ingest jobs inactive); the order placer port 8767 (not listening); nginx config (IP only in a comment); `box_commit.sh` (one-off, explicit region).

## 3. What must be frozen on the source box before imaging

Otherwise the copy starts writing on its first boot.
- `ssm-user` crontab (44 lines): `crontab -l > ~/crontab.pre_mumbai && crontab -r`
- wsfeed timers: `sudo systemctl stop merdian-wsfeed-start.timer merdian-wsfeed-retry.timer merdian-wsfeed-stop.timer`
- tape unit: `sudo systemctl stop tape-live.service`
- optional: `sudo systemctl disable --now postgrest-mv` (unused, TD-S104-NEW-6)

On the **copy** these stay off until cutover. On the **source** they are restored immediately after the image is taken: `crontab ~/crontab.pre_mumbai` and `sudo systemctl start merdian-wsfeed-start.timer merdian-wsfeed-retry.timer merdian-wsfeed-stop.timer` (and the tape unit if it was running).

**Image detail:** the image captures timers as *enabled*. A stopped timer that is enabled starts again at boot. So on the copy, the freeze must be `disable`, done on the copy right after its first boot, before 03:00 UTC on a weekday:
`sudo systemctl disable --now merdian-wsfeed-start.timer merdian-wsfeed-retry.timer merdian-wsfeed-stop.timer tape-live.service`
Safer: take the image on a Saturday so the copy has no weekday run before you disable them.

## 4. Sequence

**Before (any time):** allocate the Mumbai Elastic IP; D1 whitelist request; D4, D5 allow the new IP; read D11, D13; operator searches Windows (D14).

**Move day (Saturday):**
1. Freeze the source (section 3). Create the image. Restore the source.
2. Copy the image to ap-south-1. Launch t3.medium, same IAM role, new security group, attach the Mumbai IP.
3. On the copy, at once: disable the timers and the tape unit (section 3); confirm `crontab -l` is empty.
4. Switch the apt mirror (D10).
5. Dry-run from the copy, with the schedules still off: token refresh (dry-run mode if it has one), one chain ingest dry-run, each exchange-website script in dry-run (D7), an S3 read of the tape bucket.

**Cutover (same weekend or the next):**
6. Source: freeze (section 3). Leave it running.
7. DNS A record to the Mumbai IP; wait until `dig +short marketview.meridianalpha.in` returns it.
8. Copy: `crontab ~/crontab.pre_mumbai`; `sudo systemctl enable --now merdian-wsfeed-start.timer merdian-wsfeed-retry.timer merdian-wsfeed-stop.timer`; tape unit as it was.
9. Board signed in; `sudo certbot renew --dry-run`.
10. Stop the source (do not terminate). Keep it two weeks.

**First live test:** Monday 08:20 IST token mint, 09:10 wsfeed start, first ingest cycle.

## 5. Rollback

Copy: freeze. Start the source; restore its crontab and timers. DNS back to `13.63.27.85`. Requires the old IP to still be whitelisted (D1).

## 6. After

Topology, System Map, CLAUDE.md and the reference JSON carry the new region, instance ID and IP at the next engine close. TD rows: the deploy tree was a week behind `main` without detection (found 2026-11-28); kernel upgrades installed but not booted.
