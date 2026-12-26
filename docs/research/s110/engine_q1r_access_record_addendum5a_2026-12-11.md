<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum5a_2026-12-11.md -->
# Engine lane: Q1-R access register, addendum 5a (results for sections 17 and 18 of addendum 5)

**Written** Fri 2026-12-11 about 16:21 IST, from the OFL lane's relay of about 16:20 IST. Addendum 5 is unchanged;
this file completes two of its entries.

## 17a. Correction to section 17 (the manifest for 2 Nov to 10 Dec)

Rows that touch a reserved prefix: **20, not 24.** 12 rows are reserved on both the index prefix and `session/`;
8 on `session/` only; none on the index prefix alone. That is 10 days × 2 symbols. Every one has the strike range
withheld. The OFL lane states the 24 was never counted, and has corrected its record.

## 18a. Result of section 18 (the manifest for Fri 11 Dec; NIFTY reserved, SENSEX free)

- The three registered prefixes were listed 16:14:31 to 16:14:36 IST, after the entry of 16:07. Four `session/` files
  were downloaded and opened only by the script.
- Returned: both symbols complete (75 of 75 segments, 375 of 375 minutes, 0 gaps, 0 restarts, 0 upload failures);
  strikes subscribed NIFTY 41 and SENSEX 51, ranges withheld on both; front expiries NIFTY 15 Dec and SENSEX 17 Dec.
- No stop fired. CSV sha256 beginning `fb9d0555` and ending `95fc` (as relayed).
- **Exposure: none.** Everything returned is a count, a status or a calendar date.

## Related, not an access

- 13 Nov has no raw data under any prefix. The OFL lane recorded it in
  `claude/ofl/tape_prereg_v0.4_sample_notes.md` (note N1) before scoring. It will not be rebuilt from another source.
- The depth-content check and the backfill load run as one pass over free index-days only, after the recorder build
  reaches its stop. No reserved index-day is in that pass.
