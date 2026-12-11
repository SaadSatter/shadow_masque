---
handoff_id: HO-RC4-THROW-tech-lead
task_id: RC4-THROW
date: 2026-12-08
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-THROW.md@dde1810, docs/final/orchestration/DECISIONS-2026-11-28.md@dde1810 (#288, #289), reports/RC4-TRIAGE-tech-lead.md@e831ad4
source_branch: task/RC4-THROW
source_commit: 25f7f068d7137f6ef22757a4fc60ebed5f9d15c3
reviewed_commit: n/a
verdict: n/a
---

# RC4-THROW: tech-lead report

Status: blocked (brief item 1 stop condition met). No code or test changed.

## Work completed
Brief item 1 says: change `THROW_RELEASE` 3 to 4 ONLY if frame 4 of the throw art is the forward
arm swing; otherwise stop and report, and do not pick another number. I checked, and frame 4 is
not the forward swing. I stopped before any engine, display, test or doc change.

## Evidence
- Strip: `assets/generated/rival/throw.png`, 8 frames of 48 px (viewed at 3x). Index 0 ready;
  1, 2 blade raised behind the head (wind-up); 3 arm cocked furthest back, blade trailing behind;
  4 body lunges forward, blade up in front (the forward swing begins); 5 blade forward and
  raised; 6, 7 follow-through.
- Timing mapping, measured with `VersusDuel.motion("A")` after a THROW input (script in the
  session scratchpad, not committed): on tick N the thrower's motion is `throw` frame N, and the
  sword first appears on the release tick (`pop/versus.py:399`, `i == THROW_RELEASE - 1`, so
  release happens on frame `THROW_RELEASE`). Today: sword at cell +2 on tick 3 while frame 3.
- The draw maps frame f to strip index `(f-1)*8//8 = f-1` (`render/versus_view.py:71-72`).
  Release at 3 draws index 2 (wind-up, matches the triage). Release at 4 draws index 3, still the
  back-cocked pose. The forward swing is index 4, which is frame 5, so a match needs
  `THROW_RELEASE = 5` (consistent with triage option B "5 (or 4)").
- Decision #289 conditions the change on "if that matches the forward arm swing". It does not at 4.

## Paths
Only this report.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Release 3 to 4 only if frame 4 is the forward swing, with evidence | Stop | above; frame 4 (index 3) is the cocked-back pose |
| 2 to 5 | Epilogue, display sync, tests, docs | Not started | depend on the release number (the display sync of heart loss and death pose to the visible sword is tied to the release frame; the epilogue touches pop/versus.py and the T44 pin) |

## Tests run
None (no change made).

## Findings
- [major] Brief item 1 and decision #289 cannot be applied as written: release 4 does not match
  the art. Reproduced above.
- Not checked: whether flipping the strip mapping instead (drawing frame f at index f) would be
  acceptable; that is a display choice and I did not try it.

## Known limitations
Measured on engine and strip only, not a browser frame.

## Unresolved findings
The release number.

## Requested next action
Orchestrator: ask Saad one of (a) `THROW_RELEASE = 5`, which does match index 4 (rule number, so
his approval, then re-run this brief with 5); (b) keep 4 and accept it as "the arm is at its
furthest back, the blade leaves as the body starts to move" (against the decision's own condition);
(c) re-time the draw (strip index = frame, so frame 4 shows index 4), a display-only change with
no rule change. Then re-brief; items 2 to 5 can follow once the number is fixed. Read this report
on `task/RC4-THROW`.

## Student decision required
Yes: which of (a), (b), (c) above. The number is Saad's.
