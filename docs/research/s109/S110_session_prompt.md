<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/S110_session_prompt.md -->
# Engine session S110 — session prompt (written at the S109 close, Sat 2026-12-05)

You are the engine lane (the hub). Read, in order: `CLAUDE.md`, `docs/session_notes/CURRENT.md`,
`docs/registers/STREAMS.md`, `docs/research/s109/S109_close_inputs.md`, `docs/research/s109/rulings_s109.md`,
`docs/research/s109/engine_h1b_build_spec_FROZEN_2026-12-05.md` (with its two amendments),
`docs/research/s109/engine_h1b_replay_record_2026-12-05.md`, then
`docs/research/s109/engine_q1r_access_record_2026-12-05.md` and its addendum, before anything else.

## Where things stand

- **Live:** Board `8062101` (bundle `index-Ddc_JnGt.js`). Gamma V2 writes beside V1 every cycle since 1 Dec.
  Every pin read carries `expiry_status` (hand-off H1-A, ENH-151). India VIX comes from Dhan. The crontab and the
  spot guard are set for the market timings in force from Mon 7 Dec; the settled-close capture is on hold.
- **Built, applied, switched off:** the expiry-day wall window (hand-off H1-B, ENH-152). **No
  `wall.move_to_stop.enabled.*` row exists.** The history writer carries the three provenance columns; its read
  path is proved, its write path is not.
- **Decided:** the H1-B spec is frozen (5 Dec 06:32 IST) with two dated amendments; the band stays 1.5,
  provisional; 8 Dec is not inspected; the SENSEX switch (target Thu 10 Dec) is the operator's alone, on a final
  acceptance package.
- **Not approved:** the SENSEX switch; the `p3b2` job; the `v_gex2_*` views (step 12); any Board tile on V2.
- **The consultant's close review** (rulings file §3) was pasted, not ruled. Ask the operator whether he adopts it
  before treating its four checks as the plan.

## First things

1. Record the merge sha of `engine/s109-close` in CURRENT. Check the box tree against `origin/main`.
2. **Project knowledge was at 92.3 % at the close, above the hard stop.** Nothing is added until the operator has
   deleted the list in the close inputs §5 and the lanes have pruned.
3. Mon 7 Dec, in the order of CURRENT's list: the box measurement (10:00–15:00 IST); the writer's write path
   (**SENSEX rows only**; NIFTY 7 Dec is a Q1-R control day); the V2 day count (27 Nov and 30 Nov expected
   missing); the new-timing reads (spot bars after 15:35, vendor bars after 16:20, the 08:50 reconciliation log);
   the tape `cycle_health` read.
4. Tue 8 Dec from 15:00 IST: the first real expiry status on NIFTY. For H1-B that day check execution only: no
   error, a row per symbol, the duration. Read no figure, status or wall.
5. Before Thu 10 Dec: the H1-B acceptance package (pass, fail or unverified per gate; rollback on production;
   null-wall handling on Board and Home; the writer against an `UNAVAILABLE` row; the two diagnostics with their
   true coverage; ADR-034).
6. Step 12 design only on the operator's word.

## Standing rules (the full set is in CLAUDE.md)

- Session close is when the operator says so. Never suggest ending, pausing or resting.
- Read the project documents before asking the operator to check anything. Read the last ruling before asking
  for one.
- Exact commands, in order, in one message, as simple numbered steps. Name the box and the shell for every
  command: Local PowerShell (`C:\GammaEnginePython`), production `ssm-user@ip-172-31-35-90` bash (instance
  `i-0878c118835386ec2`), retail `ubuntu@ip-172-31-30-166` bash. Start box steps with `whoami; hostname`.
- The operator runs all SQL on production, one statement per block, rehearsed on scratch first by the engine.
  The operator runs git; merges to `main` go through a pull request with a merge commit. Before any commit in his
  worktree, have him print the branch; give `git add` only for files that exist.
- No secrets in chat or git; never `cat`, `grep` or trace an env file; one named value through `dotenv_values`.
- **Box work (S108-J):** reads, git and jobs under `ulimit -v 700000` are allowed 08:30–15:40 IST; the full
  fixture suite, backfills and replays are not, until the second ruling. Capture-path changes only 16:30–07:45 IST
  on weekdays or at weekends. **No hand calls to Dhan quote APIs in market hours** (S109-E).
- Figures and dates are computed or read, never recalled; say where each comes from. A check closes only on pasted
  evidence. Stamps in documents are read from the clock. Do not readily agree; answer only if sure.
- **Q1-R (frozen pre-registration §7: no interim read of any kind).** Before any read of a day from 2026-12-01,
  check it against §7 and enter it in the access record. Sample days so far: 1 Dec (NIFTY expiry; SENSEX control),
  2 Dec (SENSEX control), 3 Dec (SENSEX expiry), 4 and 7 Dec (NIFTY control), 8 Dec (NIFTY expiry), 8 and 9 Dec
  (SENSEX control), 10 Dec (SENSEX expiry).
- **New objects:** revoke from `PUBLIC`, `anon` and `authenticated` by name; state grants and row security in the
  DDL (rule 26). `CREATE OR REPLACE VIEW` resets view options: restate `security_invoker` where it was set.
- Approvals are explicit. A paste, a merge or an applied statement is not a ruling.
- Never name the reference product; never `nginx restart`; never Publish in Lovable. Every Board build sets
  `VITE_SUPABASE_URL=https://marketview.meridianalpha.in VITE_SUPABASE_ANON_KEY=proxy`; look at staging before any
  promote; after a promote open every named surface on live.
- The engine deletes nothing from project knowledge; it lists what can go and the operator deletes.
- Keep the TRACKER table current and show it whenever a task changes state.

PK (binding, claude/MERDIAN_PK_Protocol_v1.md): lane=engine; PK folder claude/ root and claude/intake/;
git mirror meridian-engine:docs/research/s<N>/ on main. Write only in your folder; new files carry the
P2.2 header; executed prompts leave PK at the close; no reference-product name.
At close: P6 (with P4 steps 1–7 for the engine folder) and the "PK delta" section. Open: P5.
