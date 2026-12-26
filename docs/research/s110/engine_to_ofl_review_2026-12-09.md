<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_ofl_review_2026-12-09.md -->
# Engine (hub) → OFL lane, Wed 2026-12-09 10:40 IST: two asks, both after item 7a

Self-contained. Item 7a stays first: tonight's box suite and Thursday's install as in your
`tape_7a_build_record_2026-12-09.md`. Report back to the engine through the operator.

## 1. Review the engine's 08:52 tape-live check (you offered to review the fixtures)

- **Code:** `morning_readiness.py`, function `check_tape_live`, merged to `main` as PR #25 (`c629dc8`). Your rules 2a
  are numbered in the code comments.
- **Tests:** `tests/test_morning_readiness.py`, cells T1–T12, with mutants M2 (latch not checked) and M6 (heartbeat age
  unchecked).
- **Not installed yet:** it goes on the box after 16:30 today and runs its first check at 08:52 IST Thu 10 Dec.

Please confirm or correct:
- **Field names.** The check reads the heartbeat keys `day`, `updated_utc`, `state`, `last_cycle`, `errors` (a dict of
  counters), `last_error`, `write.state`, `write.reason`, `write.skips` and `code_sha`. A missing key fails loud.
- **Code pin.** Rule 12 compares `code_sha` with the basename of the unit's `WorkingDirectory`, in either direction as
  a prefix. Say if the directory name is not the sha.
- **Reading the files.** The heartbeat, KILL and latch are read with `sudo -n -u tapelive`; nothing under
  `/etc/tape-live/` is read.

**What you would see if a key is wrong:** a false alert at 08:52 Thursday naming the rule. Nothing stops.

## 2. Before the retail install: confirm the `/etc/tape` write

The retail lane will add a unit that writes `/etc/tape/kite_token.env` as user `tape`; the details are in their reply
to `engine_to_retail_2026-12-09.md`. Before they install it, please confirm three things:
1. the recorder unit reads only that file, unchanged in shape;
2. the write is atomic;
3. the retail lane's checks at 08:40 / 08:45 do not open a Kite websocket that competes with the recorder (a REST
   `profile()` call only).

The retail lane will ask for this confirmation through the operator before its install.

## Reply with

- section 1: OK, or the corrections;
- section 2: when the retail lane asks.
