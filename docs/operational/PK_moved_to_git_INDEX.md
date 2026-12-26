<!-- pk: lane=engine; git=meridian-engine:docs/operational/PK_moved_to_git_INDEX.md -->
# Files removed from project knowledge: where each one is in git

Engine lane. Started Thu 2026-11-26 (S107 close). One line per file removed from project knowledge, with its
path in `meridian-engine` on `main`. Every file listed was confirmed present at that path on `origin/main`
(`84fbe14`) before it was removed here. To read one: open it in the repository, or ask the engine chat to read it
from its clone.

Repository: `https://github.com/balannavin-cyber/meridian-engine`

## Decisions (ADRs), removed 2026-11-26

The Decision Index (`MERDIAN_Decision_Index.md`, in project knowledge) keeps one row per ADR with its decision,
rationale and source, so the index is the first place to look.

| Removed from project knowledge | In git at |
|---|---|
| `ADR-001-stable-lies-defeat-duration-gates.md` | `docs/decisions/ADR-001-stable-lies-defeat-duration-gates.md` |
| `ADR-002-market-structure-philosophy.md` | `docs/decisions/ADR-002-market-structure-philosophy.md` |
| `ADR-006-aws-migration-scope.md` | `docs/decisions/ADR-006-aws-migration-scope.md` |
| `ADR-008-replay-architecture.md` | `docs/decisions/ADR-008-replay-architecture.md` |
| `ADR-015-per-strike-gex-schema-v2.md` | `docs/decisions/ADR-015-per-strike-gex-schema-v2.md` |
| `ADR-016-parameter-calibration-pattern.md` | `docs/decisions/ADR-016-parameter-calibration-pattern.md` |
| `ADR-017-operator-console-design-principles.md` | `docs/decisions/ADR-017-operator-console-design-principles.md` |
| `ADR-018-breadth-feed-supervision-and-signal-subsystem-disposition.md` | `docs/decisions/ADR-018-breadth-feed-supervision-and-signal-subsystem-disposition.md` |
| `ADR-019-signal-orphan-final-disposition.md` | `docs/decisions/ADR-019-signal-orphan-final-disposition.md` |

## Engine working files, removed 2026-11-26

| Removed from project knowledge | In git at |
|---|---|
| `claude/engine_e1_e3_e10_deploy_and_first_live_drop_2026-11-21.md` | `docs/research/s106/engine_e1_e3_e10_deploy_and_first_live_drop_2026-11-21.md` |
| `claude/rulings_s104.md` | `docs/research/s92_parity/rulings_s104.md` |
| `claude/S104_session_prompt.md` | `docs/research/s104/S104_session_prompt.md` |
| `claude/S103_close_inputs.md` | `docs/research/s103/S103_close_inputs.md` |
| `claude/2026-10-30_s102_gex_per_1pct_views.sql` | `sql/2026-10-30_s102_gex_per_1pct_views.sql` |
| `claude/gex_unit_inventory_S102.md` | `docs/research/s102/gex_unit_inventory_S102.md` |
| `claude/P4_charm_sign_prereg_2026-10-10.md` | `docs/research/s94_priority/P4_charm_sign_prereg_2026-10-10.md` |

## Registers kept here as extracts

Two registers are held in project knowledge as extracts, not in full. The full files are in git.

| In project knowledge | Holds | Full file in git |
|---|---|---|
| `MERDIAN_Enhancement_Register_LATEST.md` | Parts 1 to 3 (the index tables) | `docs/registers/MERDIAN_Enhancement_Register.md` (entry blocks, including ENH-149 and ENH-150) |
| `merdian_reference_LATEST.json` | everything except `_meta`, `change_log`, `session_log` and the per-session `_sNN_addendum` keys | `docs/registers/merdian_reference.json` (including `_s107_addendum`) |
