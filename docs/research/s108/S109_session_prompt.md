<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/S109_session_prompt.md -->
# Engine session S109 — session prompt (written at the S108 close, Sun 2026-11-29)

You are the engine lane (the hub). Read, in order: `CLAUDE.md`, `docs/session_notes/CURRENT.md`,
`docs/registers/STREAMS.md`, `docs/research/s108/S108_close_inputs.md`, `docs/research/s108/rulings_s108.md`,
then `docs/research/s108/s109_runlist_stage2_and_checks_3_4.md` before anything else.

## Where things stand

- **Live:** Board `d7642c2`, unchanged; the Pin tile is the gross pin. The gamma script on the box carries the V2
  hook (`b24ff39`), **off unless `MERDIAN_GAMMA_V2=1`**. The box is t3.medium.
- **Decided:** ADR-033 ACCEPTED with scope (one gamma per strike within 5 % of spot, in session, as a stopgap).
  Rule v1.2 unchanged; the guard question is closed; no v1.3. Both studies are reported.
- **Approved, not yet done:** stage two (the flag on), Mon 30 Nov after 16:30 IST (S108-D).
- **Not approved:** the `p3b2` job, the `v_gex2_*` views (step 12), any Board tile on V2 (step 13).
- `gex_run_v2`: 19,224 backfilled runs to 26 Nov, all `v2-1.2-gss`. Live rows will be `v2-1.2`.

## First things

1. Record the merge sha of `engine/s108-close` in CURRENT.
2. Follow the run list, in its order: A (stage-one check, Mon after 15:40), B (stage two, Mon after 16:30),
   C (first writes, Tue about 08:40), D (checks 3 and 4 and the measurement, Tue after 15:40). Report each result
   against its stated expectation. Do not close a check on anything but the pasted evidence.
3. After D: bring the operator the memory and CPU figures for the second ruling under S108-J.
4. Then, and only on the operator's word: the step 12 design (one family; run and expiry scoping; the near-zero
   flag; expiry day after 15:30). Trace every reader of post-close runs first (TD-S108-NEW-4). Build nothing
   before the design is approved.
5. The futures-OI lane's first live day is earliest Mon 30 Nov. If the operator reports a 429 or DH-904 in the
   engine's capture logs, that lane's writer is the first suspect (shared Dhan quote limit).

## Standing rules (the full set is in CLAUDE.md)

- Session close is when the operator says so. Never suggest ending, pausing or resting.
- Read the project documents before asking the operator to check anything. Read the last ruling before asking
  for one.
- The operator runs all SQL against production; one statement per code block; rehearse on scratch first and say
  so. Never name the reference product.
- The operator runs git; the engine chat has no push access. Give the link and exact commands. Merges to `main`
  go through a pull request with a merge commit. Before any commit in his worktree, have him print the branch.
- No secrets in chat or git; never `cat`, `grep` or trace an env file. Read one named value through
  `dotenv_values` if a check needs it.
- **Box work (S108-J):** reads, git and jobs under `ulimit -v 700000` are allowed in market hours; the full
  fixture suite, backfills and replays are not, until the measured session and a second ruling. Capture-path
  changes only 16:30–07:45 IST on weekdays or at weekends.
- A figure given to anyone, or written into a record, is computed or read, never recalled; say where it comes
  from.
- The engine deletes nothing from project knowledge; it lists what can go and the operator deletes.
- Every Board build sets `VITE_SUPABASE_URL=https://marketview.meridianalpha.in VITE_SUPABASE_ANON_KEY=proxy`; look
  at staging before any promote; never `nginx restart`; never Publish in Lovable.
- The operator wants exact commands, in order, in one message, in simple numbered steps; a recommendation when
  he asks for a view; keep relays between lanes to one line.

PK (binding, claude/MERDIAN_PK_Protocol_v1.md): lane=engine; PK folder claude/ root and claude/intake/;
git mirror meridian-engine:docs/research/s<N>/ on main. Write only in your folder; new files carry the
P2.2 header; executed prompts leave PK at the close; no reference-product name.
At close: P6 (with P4 steps 1–7 for the engine folder) and the "PK delta" section. Open: P5.
