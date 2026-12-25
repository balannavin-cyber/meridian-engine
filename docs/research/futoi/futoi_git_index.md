<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_git_index.md -->
# FOI lane: where pruned PK files live in git

**Lane:** FOI (futures OI, series MR-FOI) · **Repo:** `balannavin-cyber/meridian-engine`, branch `main` · **Folder:** `docs/research/futoi/`

**Rule:** every FOI record that has left project knowledge is in git at `docs/research/futoi/<same file name>` on `main` (a few older ones under `docs/research/futoi/stage1/`, where their `pk:` header says so). Nothing of this lane is held only in PK. Read a pruned file with `git show origin/main:docs/research/futoi/<file>`.

## Prune of Fri 2026-12-25 (MR-FOI5; operator approval 08:22 IST)

| PK file deleted | Git path on `main` | Git copy from | Why it left PK |
|---|---|---|---|
| `claude/futoi/futoi_board_view_FINAL_2026-12-09.md` | `docs/research/futoi/futoi_board_view_FINAL_2026-12-09.md` | `68fd03d` | H2 applied 10 Dec; closed by the engine (R5-A). The view SQL and read-backs |
| `claude/futoi/futoi_h3_postclose_gap_report_2026-12-09.md` | `docs/research/futoi/futoi_h3_postclose_gap_report_2026-12-09.md` | `dc7dd82` | H3 closed "not needed" (R3-I). §5 holds the 15:45 vs 15:55 comparison query |
| `claude/futoi/futoi_view_brief_for_designer_v3_2026-12-08.md` | `docs/research/futoi/futoi_view_brief_for_designer_v3_2026-12-08.md` | `400413d` | Superseded for the page by `futoi_to_ofl_futures_block_2026-12-20.md`, which carries its display rules |
| `claude/futoi/cc_prompt_futoi_eod_ledger_label.md` | `docs/research/futoi/cc_prompt_futoi_eod_ledger_label.md` | branch `foi/foi5-prune` (PR to `main`) | Executed: `fb409ba`, deployed 10 Dec, proven live 11 Dec |

## Kept in PK at this prune (working context)

`MR_FOI5_session_prompt.md`, `MR_FOI4_close_inputs.md`, `rulings_mr_foi5.md`, `rulings_mr_foi3.md`, `futoi_close_oi_check_record_v2_2026-12-08.md`, `futoi_h2_apply_and_e4_first_auto_record_2026-12-10.md`, `futoi_to_ofl_futures_block_2026-12-20.md`, and this index. All have a git copy at the same name under `docs/research/futoi/` from the same PR.
