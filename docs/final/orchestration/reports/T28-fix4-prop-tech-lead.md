---
handoff_id: HO-T28-fix4-prop-tech-lead
task_id: T28-fix4-prop
date: 2026-11-30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix4.md@fe1c95d ("Proposal amendment"); reports/T28-fix4-eval.md@31522d7
source_branch: task/T28-fix4-prop
source_commit: 31522d7 (base) plus the amendment commit on this branch
reviewed_commit: n/a
verdict: n/a
---

# T28-fix4-prop: tech-lead report

Status: done. Docs only: `docs/final/orchestration/proposals/T28-retrain.md` amended, plus this report. No code, test, training, start generation or paid call. Nothing in PROTOCOL.md, the manifest or any held-out file was touched.

## Work completed
Answered the Gate 2 "Retrain proposal" items 1 to 8 in the proposal. Added an amendment header and the label definition "baseline-4 (path margin 1)", applied throughout.

## Paths
`docs/final/orchestration/proposals/T28-retrain.md` (changed), this report.

## Acceptance criteria to evidence
| # | Eval item | Met? | Where in the proposal |
| --- | --- | --- | --- |
| 1 | Written H7 rule for the 30x6 world, committed before any start | Yes (rule written; "Step 0" commits it as PROTOCOL.md 3.2 before generation) | 5.2, 5.3 |
| 2 | Validation does double duty; mandatory 16-duel batch if two arms; tie-break | Yes | 3, 5.1, 7 (criterion 2 now a screening gate) |
| 3 | Criterion 3 with interval, effective n; one run, one arm, engine frozen | Yes | 5.3 item 4, 7 |
| 4 | Exact opponent mix | Yes (50/50 baseline vs snapshot after first snapshot, pool 6, every 5 updates, from `tools/rl/train.py`) | 6 |
| 5 | Position memorisation disclosure, encoder read test | Yes | 1 |
| 6 | Cost 0.5 to 1.5 M steps | Yes | 4 |
| 7 | Encoder diff facts | Unchanged (Gate 2 confirmed) | 1 |
| 8 | D1 "on screen" blocker with proposed definition | Yes; two options, Saad decides | 6 |
| - | Label "baseline-4 (path margin 1)" | Yes | header, all uses |

## Tests run
None; docs only. The one number I computed, the Wilson 95 % interval for 10 of 16 (38.6 % to 81.5 %), was checked with a short script.

## Findings
- The H7 rule uses the world's floor-cell test, the room-to-world offset for mapping H6 and the existing starts, and the separation value 9 columns. None of these is read from code in this task; the proposal says the offset and test are stated in the rule commit, and 9 is marked proposed. The Evaluation Specialist should check that a floor cell, a 2 to 4 column post and 8 pairs at column distance 9 or more are satisfiable on the 30 x 6 map (candidate exhaustion would fail the build in step 4, by design, rather than adjust).
- The proposed D1 definition (inside the 10 x 3 window) versus "within figure sight" is left for Saad.
- The tie-break margin of 2 and the Wilson wording are proposals.

## Known limitations
Not run: no tool, no start list, no timing. The amended rule is untested until the tool and its test exist.

## Unresolved findings
none beyond those above.

## Requested next action
Evaluation Specialist: re-review `proposals/T28-retrain.md` only, at this branch's tip. Then the orchestrator asks Saad.

## Student decision required
none
