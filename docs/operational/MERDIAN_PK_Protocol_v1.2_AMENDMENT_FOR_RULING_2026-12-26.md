<!-- pk: lane=engine; git=meridian-engine:docs/operational/MERDIAN_PK_Protocol_v1.2_AMENDMENT_FOR_RULING_2026-12-26.md -->

# MERIDIAN Project Knowledge Protocol: amendment v1.2 (housekeeping as you write). FOR RULING

Engine lane, Sat 26 Dec 2026. Asked for by the operator at 06:22 IST: "this needs to be discipline written into protocol and lane discipline ... currently each lane keeps writing files into PK without a plan on housekeeping ... another guiding principle should be to help PK maintain context. While using git as the larger repo." The two principles and eight rules were accepted as the basis at 06:42 IST, with the standing deletion approval. Lane budgets were **not** accepted ("not yet, we dont know the adverse effects") and are not in this text.

**Not in force until the operator rules on this text.** It amends `MERDIAN_PK_Protocol_v1.md` (v1.1). Where the two differ, this text governs once ruled; everything else in v1.1 stands.

## Why

On 26 Dec project knowledge stood at 96 % of its cap. The engine lane alone held 322 files; 192 of them existed nowhere else. v1.1 cleans up only at a lane's close (P4), and lanes now run for weeks without closing. The engine's experiment register had grown to 123 separate addenda, each a file.

## Two principles

1. **Git is the record.** Every note lives there in full, for good.
2. **Project knowledge is the working context.** It holds what a chat needs in order to think today, and a map of where everything else is. A file that is not needed for today's thinking does not belong in it, however important it was.

## The rules

**H1. Git first.** A note is written as a file at its git mirror path (v1.1 P2.1) and uploaded to project knowledge from that file. It goes into the lane's next patch. No note exists only in project knowledge for longer than one patch. A lane that cannot write files (a chat with no workspace) hands the text to the operator for the commit in the same turn.

**H2. One digest for each record that grows.** A register, a series of rulings, a run of day records or of notes to one lane keeps **one** rolling summary in project knowledge. It has one row for each item: what it asked or decided, its state, its result in one line, its git path. The individual entries live in git only. The digest is replaced in place (v1.1 P3.2), never versioned.

**H3. Housekeeping on events, not only at the close.** A file leaves project knowledge, in the same turn, when:
- a newer version of it is written;
- the experiment it defines or freezes has its result recorded;
- the prompt it holds has been run;
- the note it carries to another lane has been answered;
- the session it served has closed and the next session's prompt exists.

**H4. The test before a file leaves.** One question: does a chat still need anything in this file that the newer version, or the digest, does not carry? If yes, that content is carried forward first, into the newer version or the digest. A file is never judged by its name. (On 26 Dec the engine proposed deleting an earlier version on its name alone; the later version turned out to refer back to it for its caveats.)

**H5. One pointer for each lane.** See the next section.

**H6. A sweep by count.** After every ten new files, a lane runs H3 and H4 over its folder without being asked, and says so in one line.

**H7. The hub audits weekly.** The engine lists each lane's file count, its PK-only count and the counter, and names what is overdue. One short table to the operator. The engine never deletes another lane's file.

**H8. Every session prompt carries these rules** in its standing PK block (v1.1 P10), so a new chat inherits them.

## The pointer (H5)

The pointer must not become the next thing that fills project knowledge. The engine's first pointer of 26 Dec listed 124 files one row each and came to 21,000 bytes. So:

1. **One pointer file for each lane, replaced in place:** `claude/<lane>/PK_INDEX_<lane>.md` (the engine's is `claude/PK_INDEX_engine.md`). No addenda. The engine's three index files of 26 Nov, 16 Dec and 26 Dec are merged into the one.
2. **By rule, not by row.** v1.1's mirror rule already fixes where a file goes: the same file name in the lane's mirror directory. The pointer states that rule once, then lists only:
   - the **exceptions** (a file whose git path is not the mirror directory);
   - the **groups** that have left, as ranges (for example "register addenda 1 to 123: `docs/research/s110/`");
   - how to read a moved file (`git show origin/main:<path>`).
3. **What is in project knowledge now, and why.** A short table of the lane's working set: each file, the reason it is held, and the event that will let it go (H3).
4. **The full row-by-row ledger lives in git**, appended at each sweep: `docs/operational/pk_ledger/<lane>.md`, with the date, the commit that was checked, and each file's path and size.
5. **The pointer is the map; the digest is the content.** A chat that needs to know *what* a moved file said reads the digest (H2). A chat that needs the file itself reads the pointer for *where*.

## Deleting

**Standing approval (operator, 26 Dec 2026, 06:42 IST).** A lane may delete one of its own files from project knowledge without asking, when all three hold:

1. the file exists at its mirror path on `origin` of the counting branch, checked after a `git fetch` (v1.1 P2.3);
2. H4 has been applied;
3. the move is entered in the lane's pointer and ledger.

Anything else still needs the operator's word: a file not in git, a file of another lane, a Tier A or Tier B file.

## What this does not solve

1. A chat with no access to git cannot open a moved file by itself. The digest and the pointer must carry enough. This is the main risk, and H4 is the guard.
2. A digest is only as good as its writing. A thin digest loses context as surely as a deletion does.
3. A copy made by reading a file out of project knowledge and writing it again is a faithful copy, not a guaranteed byte-for-byte one. H1 removes the need for such copies from now on.

## Transition

| # | Item | Owner |
|---|---|---|
| T8 | Engine: the 192 PK-only files go to git in one documents patch, then leave under the standing approval | engine |
| T9 | Engine: write the experiment-register digest, the access-register digest and the rulings digest for S110; merge the three index files into `claude/PK_INDEX_engine.md` | engine |
| T10 | Each lane: one pointer in the new form, and digests where a record has grown past ten files | each lane, at its next sweep |
| T11 | The older tape-lane files still at the root (`MR_OFL1` to `MR_OFL9`, `tape_*`, `rulings_mr_ofl*`, prompts) | order-flow lane |

## For the operator's ruling

1. Adopt H1 to H8 and the pointer form as v1.2.
2. Confirm the standing deletion approval in the words above.
3. Lane budgets stay out until their effects are known.
