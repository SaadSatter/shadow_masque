---
handoff_id: HO-H7-INC2-requirements-auditor
task_id: H7-INC2
date: 2026-12-03 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/H7-INC2.md@059e008; reports/H7-INC-audit.md@fb8675a
source_branch: audit/H7-INC2
source_commit: fb8675a
reviewed_commit: n/a
verdict: CONFINED
scope: read-only H7 start-identifier containment count, aggregate output only (decision #203)
next_action: orchestrator retains H7 and drafts the incident-and-resolution record; confirm the two seal-record digest citations (section 4)
student_decision_required: no
---

# H7-INC2: H7 containment count (requirements-auditor)

Status: done

## Verdict: CONFINED

No H7 start identifier appears in any target. Meaningful matches on start
identifiers (seed, cell, pair): 0 in about 1,970 file scans (groups overlap) across all target groups. The
only meaningful matches are 4 hits of one manifest digest prefix in the
orchestrator's own seal records (section 4), which is not start data.
Therefore: retain H7. This closes item 3 left open in `H7-INC-audit.md`.

Isolation: nothing in this report or the script's output is an H7 value. Output
is paths and counts. I read H7.json and H7.manifest.json only inside the script,
from git objects at the seal `aa2c0dd`, in memory. I ran no games, no `run_h7`,
no `h7_decision`. H7, its manifest, the ledger and `aa2c0dd` were not modified
(no write to `evaluation/`; the only commits are on `audit/H7-INC2`).

## 1. Method (script committed before it was run)

`docs/final/orchestration/reports/h7inc2/contain.py`. The rule for kinds and
classes is the script's docstring. Runs:

| Run | Script commit | What it was | Outcome |
| --- | --- | --- | --- |
| 1 | 149c2ff | first version, committed before running (brief item 1) | cell matches: 125 meaningful / 132 incidental; seed 0; pair 0; digest 2. Many were short coordinate tuples that occur in ordinary prose. I did not rely on them. |
| 2 | 7a06bab | added class CONTROL and a shape census | cell matches all CONTROL; digest 2 meaningful. |
| 3 | b3b5e1c | added group 6 (`docs/final/**` on main) and digest source counts | **final result below.** Full output: `reports/h7inc2/output-b3b5e1c.txt` (paths and counts only). |

Why CONTROL: the tree at `58b6115` (the frozen commit, parent of the seal) cannot
contain H7, since H7 was first committed in `aa2c0dd`. 971 text files there were
scanned with the same matcher. An identifier that also matches in that tree is a
demonstrated coincidence. Of 25 loaded cell tuples, 6 occur in that pre-seal
tree; every cell match in every target is one of those 6.

What was loaded (counts only): seeds 0, cell tuples 25 (lengths: 1 of 2,
16 of 4, 8 of 8), string pairs 2, digests 1 (from `H7.manifest.json`; none from
`H7.json`), records 18. H7.json shape: 161 integers, 14 strings, 16 booleans,
43 objects, 50 lists, depth 8.

## 2. Counts by group (meaningful / incidental / control)

| Group | Files scanned | Files with a match | seed | cell | pair | digest |
| --- | --- | --- | --- | --- | --- | --- |
| 1 `E1-revised.md`, `E1-P-eval.md` @f05a7ab | 2 | 2 | 0/0/0 | 0/0/4 | 0/0/0 | 0/0/0 |
| 2 `tasks/` on main | 133 | 1 | 0/0/0 | 0/0/3 | 0/0/0 | 0/0/0 |
| 3a `reports/` on main (all roles; superset of ML/TL/Bug Fix) | 132 | 11 | 0/0/0 | 0/0/11 | 0/0/0 | 0/0/0 |
| 3b `proposals/` on main | 1 | 0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| 3c `backlog/` on main | 2 | 0 | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| 4 `experiment/scroll` tree (852d1d7; sealed H7 files and ledger excluded) | 1073 | 74 | 0/0/0 | 0/0/150 | 0/0/0 | 0/0/0 |
| 6 `docs/final/**` on main (seal and status records) | 354 | 16 | 0/0/0 | 0/0/18 | 0/0/0 | 2/0/0 |
| 5 worker branches (files changed vs merge-base) | 274 | 45 | 0/0/0 | 0/0/98 | 0/0/0 | 2/0/0 |

Per file, the two E1-P files and the task files (brief item 2):

| File | seed | cell | pair | digest |
| --- | --- | --- | --- | --- |
| `proposals/E1-revised.md@f05a7ab` | 0/0/0 | 0/0/3 | 0/0/0 | 0/0/0 |
| `reports/E1-P-eval.md@f05a7ab` | 0/0/0 | 0/0/1 | 0/0/0 | 0/0/0 |
| `tasks/T41.md` (the only task file with a match) | 0/0/0 | 0/0/3 | 0/0/0 | 0/0/0 |
| every other file in `tasks/` (132), including the H7, E1-I, M3-F, M4, M5 and D1-cP briefs | 0 | 0 | 0 | 0 |

Per-file counts for all other matching files (149 lines, all cell/control except
the two digest files) are in `reports/h7inc2/output-b3b5e1c.txt`. Class
"meaningful" cell hits by tuple length: none.

Worker branch tips scanned (27 distinct tips; local and `origin/` merged by tip):
`eval/E1-P`, `task/E1-I`, `task/E1-I-T2`, `fix/E1-I-c1`, `fix/E1-I-c2`,
`gate/E1-I-qa`, `gate/E1-I-eval`, `gate/E1-I-c1-qa`, `gate/E1-I-c2-qa`,
`ml/M3-F`, `gate/M3-F-qa`, `gate/M3-F-eval`, `ml/M4-T`, `gate/M4-T-eval`,
`ml/M4`, `gate/M4-eval`, `task/D1-cP`, plus the M1/M2/M3 branches matching the
pattern. Branches with no match are not itemised in the output. `ml/M2` and
`ml/M3` (and their gates) were included by the name pattern; the output lists
only branches with a match.

## 3. Meaningful versus incidental

- Meaningful (rules in the script): 0 seed, 0 cell, 0 pair; 4 digest.
- Incidental: 0.
- Control (coincidence shown by the pre-seal tree): 284 cell line-matches.
- Matched files that I looked at by path only: all E1-P files and `T41.md`
  are in the control class, so these are ordinary coordinate pairs and tuples
  also present before H7 existed. I did not print them.

## 4. The only meaningful matches: digest, 4 hits in 2 files

The loaded digest comes from `H7.manifest.json`. It appears in
`docs/final/orchestration/REVIEW_LOG.md` and
`docs/final/orchestration/RESTART-CHECKPOINT-2026-12-02.md` on main (1 hit
each), and in the copies of the same two files on `eval/E1-P` (1 hit each).
Neither is a task brief, ML/Tech Lead/Bug Fix report, proposal or backlog.
I did not display the lines. A digest of the sealed file reveals no start,
seed or pair. These are orchestrator-owned seal records, so I judge the
citation to be the intended record of the seal, but I did not verify that
reading. The orchestrator should confirm it. It is not in `E1-revised.md`,
`E1-P-eval.md` or any file in `tasks/`.

## 5. Limits

- Seeds: no key in H7.json contains "seed", so 0 seed values were loaded. If
  seeds are stored under other keys they are among the 161 integers and were
  matched only as part of a record's whole integer tuple. A bare seed number
  quoted alone in prose would not be found.
- Cells: only ordered integer tuples within one record. A start written in words
  or in another order is not matched. Single integers are not counted by design.
- Pairs: 2 string tuples; they match common role words, so 0 hits is expected
  to be uninformative on its own. A pair counts as meaningful only with a cell
  or seed on the same line.
- Text only. Binary files, images and git commit messages were not scanned.
  Worker branches were scanned by changed files against the merge-base with
  `origin/experiment/scroll`, not by their whole trees (group 4 covers that tree).
- The CONTROL class assumes H7 first appeared in `aa2c0dd`. The history of
  `58b6115` was not searched for an earlier draft of H7. If one exists, a CONTROL
  match would not be a coincidence; the 6 control tuples would then need a look.
  (This is also why the per-tuple result of "no meaningful cell hit" rests on the
  other 19 tuples, which matched nowhere, including in the E1-P files.)
- Transcripts of the earlier `H7-INC` findings are not re-audited here.
- The tip count rose from 25 (run 1) to 27 (runs 2 and 3); other agents were
  pushing branches while I ran. Groups 1 to 4 and 6 are fixed refs and did not change.

## 6. Resolution text for the incident record

> H7-INC2, 2026-12-03. With Saad's authorisation (#203) the independent
> Requirements Auditor loaded the sealed H7 start identifiers in memory only and
> counted matches in `E1-revised.md` and `E1-P-eval.md` at f05a7ab, every task
> brief on main, all reports, proposals and backlogs on main, the
> `experiment/scroll` tree and the E1-I, M3-F, M4-T, D1-cP, M2, M3 and M4
> worker branches. Result: zero seed, cell-tuple and pair matches that survive a
> pre-seal control; the only meaningful matches are 4 mentions of the manifest
> digest in the orchestrator's seal records. Verdict: CONFINED. H7 is retained.
> Script: `reports/h7inc2/contain.py`. Limits: section 5 of the audit.

## Handoff
Branch `audit/H7-INC2`. Receiver: orchestrator (retain H7; draft the record).
