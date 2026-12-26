<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/operator_reads_task_order_2026-11-28.md -->
# Operator reads: task order by dependency (MR-OFL, Sat 2026-11-28 ~10:25 IST)

Status: PLAN, operator asked for it 2026-11-28. Nothing built. This file is the working order for item 8 of `claude/ofl/MR_OFL10_session_prompt.md`; **every MR-OFL session opens it at P5 and reports which task is next and who holds it.** Dates are targets, IST. A task is DONE only on pasted PASS evidence.

Stance: `/tape` is operator-only, so reads may be predictive and prescriptive. The scoring wall is unchanged: the scorer never reads live tables or reads; no read-vs-outcome comparison on days from 2026-11-05 before the one December run.

| # | Task | Holder | Blocked by | Target | DONE when |
|---|---|---|---|---|---|
| R1 | Read spec v0.1: read types (`wall_test`, `expiry_afternoon`, `between_runs`, `risk`, `summary`), firing conditions, templates, inputs, outcome-rule ids, vectors, `tape_live_read` shape | advisor | none | Sat 11-28 | file in `claude/ofl/` |
| R2 | Ruling on R1 and the table shape | operator | R1 | Sun 11-29 | ruling recorded in `rulings_mr_ofl10.md` |
| R3 | `tape_live_read` DDL, grant, today-only RLS, `data_contracts` row | engine stream authors; operator applies; advisor writes the instruction | R2 | Tue 12-01 (outside 08:30-15:40) | read-back pasted: table, grants, policies |
| R4 | CC build on Local: read generator and writer change, vectors, guards, mutants | CC; advisor writes the prompt | R2 | Tue-Thu 12-01..03 | Local gates PASS, pushed to `tape/*` on operator's word |
| R5 | CC build on Local: daily episode catalogue, spot-only, with control windows | CC; advisor writes the prompt | R4 (one CC session at a time) | Fri 12-04 | catalogue for 3 past days equals the exploration output |
| R6 | Production box: suite, weekend re-dated run writing reads, cleanup, install | operator; advisor gives commands | R3, R4, a passed first live 2b day | Sat 12-05 | suite PASS, reads written, tables clean, unit installed |
| R7 | `/tape` page: Read, Changes, Deep dive; plus the owed newest-epoch update | Lovable; advisor writes the prompt | R2, R3 | promote by Sat 12-05, after 15:45 | staging counts equal the box counter; promoted |
| R8 | First live day with stored reads | operator | R6, R7 | Mon 12-07 | a read row per fired condition; page shows them |
| R9 | Read pre-registration hashed: outcome rule per read type, control-window base rate, sample rule | advisor drafts; operator hashes | R2, R5 | before any comparison; earliest comparison after the December run | hash committed |
| R10 | Paper book: rules, ledger design, build | operator gives rules; advisor designs; CC builds | operator's rules, R8 | after 12-07 | ledger rows written daily |

Critical path: R1 -> R2 -> (R3, R4) -> R6 -> R8. R7 runs beside R4. R5 and R9 do not delay R8. The first live 2b day (Mon 2026-11-30 earliest) gates R6, not R1-R5.

What slips the dates: R2 not ruled by Sunday; the first live 2b day failing; a CC gate failing; the engine stream not available Tuesday.
