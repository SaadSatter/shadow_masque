---
handoff_id: HO-BL3-EVAL-1-qa
task_id: BL3-EVAL-1
date: 2026-12-15
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/BL3-EVAL-1-bugfix.md@823b131 and reports/BL3-eval.md@e5ef082 (origin/gate/BL3-eval)
reviewed_commit: 823b131 (origin/task/TUT-1)
verdict: ACCEPT WITH NOTES
---

# BL3-EVAL-1 QA (Gate 1, corrective cycle 1)

I wrote no tests and changed no production code. My measurements are scratch scripts outside git. No H6/H7, no training, no paid calls.

## Full suite (clean worktree at 823b131)
`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`, waited for completion:
`4839 passed, 72 skipped, 49 xfailed, 30 warnings in 818.84s (0:13:38)`.
The bug-fix report quotes 4846/71 with `--all-extras`; the 7-test and 1-skip difference is the extras set, not a failure. No failures.

## Acceptance rows
| Point | Result | Evidence |
| --- | --- | --- |
| Only `server/baseline_trio.py` and `tests/test_bl3_baselines.py` changed since a3753e3 | Met | `git diff --stat a3753e3 823b131`: those two files plus the bug-fix report. |
| No existing assertion weakened | Met | `git diff a3753e3 823b131 -- tests` has 0 deleted lines; only appended tests. |
| Flee branch live, dead code gone | Met | `if False and disarmed` is now `if disarmed(...) and self._ok("FLEE")`; `_back_away` removed (no remaining reference). My trace of the Skirmisher's choices over 40 duels each: 110 FLEE (vs default), 197 FLEE (vs spk4). The new AST test also passes. Docstring now says two to four cells, matching `KEEP_MIN, KEEP_MAX = 2, 4`. |
| Hunter and Disarmer unchanged | Met | All hunks in the diff are in the module docstring (Skirmisher entry), `THREAT`/`SkirmisherBaseline` and `SkirmisherExecutor`. `make_hunter`, the Hunter and Disarmer classes are untouched. `THREAT` is used only by the Skirmisher. My fresh-seed results for both are in line with the Evaluation Specialist's (below). |
| Arena win rates on unused seeds (60 to 79), both seats | Met for the "at least half in both seats together" test; one cell is under half | Table below. |
| Style (throw, keep clear, fetch) kept | Partly; see note N1 | Counts below. |

## Arena results, seeds 60 to 79 (not used by either worker), 1800 frames, wins/losses/draws
| Style | vs `baseline`, seat A | seat B | vs `baseline-weapon-spk4`, seat A | seat B |
| --- | --- | --- | --- | --- |
| Skirmisher | 16/4/0 | 17/3/0 | 13/7/0 | 12/8/0 |
| Hunter | 17/3/0 | 18/2/0 | 8/11/1 | 19/1/0 |
| Disarmer | 20/0/0 | 19/1/0 | 14/5/1 | 17/3/0 |

Skirmisher: 33/40 and 25/40, above half in each seat against each opponent (the Evaluation Specialist had 5/15 as seat B against the default; now 17/20). Seat B against spk4 is 12/20 here, whereas the bug-fix report saw 8/12 on seeds 40 to 59 and 9/11 on 20 to 39, so seat B against spk4 is near parity and varies with the seed range. The added test (seeds 40 to 59, both seats together) passes.

## Is the style effectively lost?
Counting `decide()` outputs over 40 arena duels (seeds 60 to 79, both seats) against the default and against spk4:
| Commit | THROW vs baseline | THROW vs spk4 |
| --- | --- | --- |
| a3753e3 (before) | 0 | 2 |
| 823b131 (after) | 2 | 11 |

So the repair did not remove the throw; throws are as rare before as after (rare in both), and a little more frequent after, because the Skirmisher now survives long enough to reach the band. The style is not newly lost, but it is mostly not visible in arena duels: the Skirmisher wins by FLEE (110 to 197 choices) and by fighting like spk4 at one cell, not by throwing. The bug-fix report says this itself ("Capability here comes mostly from the live flee..."). The Gatehouse four-cell test still throws.

## Findings
| ID | Severity | Finding |
| --- | --- | --- |
| N1 | Minor (note) | The throw is rare in the arena (2 and 11 in 40 duels). "Avoids melee, throws, fetches" is true in the code and in the Gatehouse test but is weakly visible to a player in the arena. Saad should know the Skirmisher's strength in the arena comes from fleeing and then fighting at one cell. No defect. |
| N2 | Minor (note) | Seat B against spk4 is close to half (12/20 on 60 to 79; 8/12 and 9/11 earlier). The added test pools both seats (>= 20 of 40), so it would not catch a seat-B-only regression. Hunter is also weak as seat A against spk4 (8/19 wins), which is unchanged code and outside this task. |
| N3 | Info | The four-cell standoff (QA-1) remains, as the bug-fix report discloses (strict xfail). Test count difference with the report (4846/71) is the extras choice. |

## Not covered
No browser or Pyodide run, no H6/H7, no training, no paid calls. Measurements are single runs on one seed range per cell, 20 duels per cell, so a cell can move a few wins on another range.

## Verdict
ACCEPT WITH NOTES. BL3-EVAL-1 and BL3-QA-4 are fixed: flee live, dead code gone, Skirmisher above half against both opponents on fresh seeds, Hunter and Disarmer untouched, scope clean, suite green. Evaluation Specialist should re-run Gate 2 for the Skirmisher.
