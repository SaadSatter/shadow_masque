---
handoff_id: HO-RC4-DK-qa
task_id: RC4-DK-qa
date: 2026-12-09
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-DK-qa.md@7f4b3a1; reports/RC4-DK-tech-lead.md@14e4f2a; reports/RC4-DK-r1-tech-lead.md@e1c061e; PLAYTEST-RC4-2026-12-08.md#289-#290@7f4b3a1
source_branch: gate/RC4-DK-qa
source_commit: see the final message (my commit holding tests/test_rc4_dk_qa.py and this report)
reviewed_commit: e1c061e575ec1d0fdf70b3ca061059ce698e3c9b
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the diagonal dive kick, R-V10 per #290
next_action: Gate 2 (Evaluation Specialist) re-check of the AI under revised R-V10 before TR-3
student_decision_required: no (art look check pending, #290.3)
---

# RC4-DK-qa: QA report

Status: done

## Work completed
Read both implementer reports and #289/#290, reviewed the diff 25f7f06..e1c061e, ran the full suite on a clean detached worktree of e1c061e, wrote 16 independent tests (guards, both seats and facings, reach limits, edges, hidden facts), checked they fail on the base, and reproduced the t41 evidence.

## Paths
`tests/test_rc4_dk_qa.py` (new, 16 tests), this report. No production code or existing test touched.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Code matches #290.1 (nearest start, +1 not past flip landing, reach 4/5, hit only beyond landing, no kick from hop) | Met | `pop/versus.py` `_kick_start`/`_kick`: land = `path[1]`, path ends at flip landing. My tests: standing flip, pressed late, lands col 5 (take-off 2), rival col 6 hit and col 7 missed; running flip (take-off col 2 after run-up) lands col 6, col 7 hit (take-off+5), col 8 missed; both facings and both seats land at take-off±3 and hit. Hop test `test_no_dive_kick_from_a_vertical_hop` (implementer) passes. |
| 2 | Independent tests: spikes, gates, walls, guards, downed/protected, edges, both facings | Met | Spikes/gate/wall/downed/next-room: implementer tests re-run, pass. Mine add: guard in the hit cell is knocked down (`knocked_down` set), guard at col 8/9 untouched, guard on the landing cell never stood on, guard already knocked down not reset, A and B seats, left and right, room/world edges (col 9 right, col 0 left, run-jump at col 8) do not crash or leave the grid. 16 passed; 7 of them fail on base 25f7f06 (the tests bite). |
| 3 | Existing-test edits contradict #290 and weaken nothing; t41 evidence reproduced; 3 environment failures pass clean | Met | t44/t44c1: only `VERSUS_REPIN` 5b7b54b to 14e4f2a, and `git diff 14e4f2a e1c061e -- pop agents render play.py server web` is empty, so the pin is the final file. pt6: kill test now places spikes on the landing cell and still asserts death; a new test asserts flight over spikes. t41: only seed 0 to 1, assertion unchanged. Reproduced with the same driver on base vs branch (observations, distinct windows): seed 0 A 42/10 to 18/4, B 42/6 to 18/1; seeds 1 and 3 identical (78/12, 78/15, 42/4, 42/3). No camera code changed (diff touches only versus, display_view, render, play). Full suite on a clean tree has the three previously failing tests passing. |
| 4 | Observation/wire schema unchanged; TR-2 hash 254690a8… and legacy bots untouched | Met | `git diff 25f7f06 e1c061e` touches no file under `agents/`, `pop/observation.py`, `interface.py`, `seats.py`, `server/`, `web/`. `shasum -a 256 agents/rl/weights/ppo-scroll-run-3.json` = 254690a8e5ab4025…ebab. `observe()` carries no `flip` key and seat view is identical across seeds 0 and 7 (my test). `flip` appears only in the display observation, derived from the seat's own motion (no hidden fact). |
| 5 | Display: one strip frame per tick, no snap, rotation unwinds, old strip in slot | Met by test, not seen | `test_every_kick_tick_shows_its_own_strip_frame...`, placeholder 6-frame strip gives 4 distinct ordered frames, pose-to-kick gap at most 16 px, final tick at the landing cell with spin 0 mod 360, world-pixel track via the real draw path never back more than 3 px and at most 24 px per tick. Slot `DIVE_KICK_STRIP`. No visual capture made. |
| 6 | Full suite on a clean tree | Met | see below |

## Tests run
Clean detached worktree at e1c061e (git status clean; load average 7 to 49 from concurrent suites):
```
SDL_VIDEODRIVER=dummy uv run --extra play --extra train --extra online --extra model pytest -q -p no:cacheprovider
4284 passed, 71 skipped, 49 xfailed, 10 warnings in 605.12s (0:10:05)
```
(matches the implementer's 4284 passed, so no skips hidden.) On the gate branch: `tests/test_rc4_dk.py tests/test_rc4_dk_qa.py`: 41 passed. On base 25f7f06, my file: 7 failed, 9 passed.

## Findings
- [minor, unverified-visually] The first kick frame can differ about 10 px in y from the last flip pose (implementer's own note); within my 16 px bound. Needs a look at real art (#290.3).
- [note] The Tech Lead's report mentions a late kick: the kick lands at the flip's landing, so a late kick only adds the hit cell beyond it. That is as #290 says, and the reach is 4/5 only on a late press. An early press reaches 3 from take-off (standing). Worth Saad knowing when he tunes it.
- [note] The guard-in-reach test shows a guard in the hit cell is knocked down; I did not independently confirm 10-frame knockdown or facing change of the guard beyond `knocked_down > 0`.

No blocker or major finding.

## Not checked
macOS/cocoa rendering, browser or live two-browser play, interactive `play.py`, any frame capture, TR-2 behaviour under the revised rule (Gate 2), CI workflows (no diff under `.github/` or `ci/`).

## Unresolved findings
None.

## Requested next action
Gate 2: Evaluation Specialist re-check of the AI and bots under revised R-V10 (the implementer's 60-seed scratch run saw no KICK played, so TR-2's kick behaviour is unmeasured).

## Student decision required
No new one.
