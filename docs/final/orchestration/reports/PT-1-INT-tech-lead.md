---
handoff_id: HO-PT-1-INT-tech-lead
task_id: PT-1-INT
date: 2026-12-06
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1-INT.md@c5a8368; docs/final/orchestration/reports/PT-1-c1-qa.md@fb32de5
source_branch: task/PT-1-INT
source_commit: bfe21473543e12eca419960b7a1929cf2de872a7
reviewed_commit: n/a
verdict: n/a
scope: merge origin/experiment/scroll (989c091) into gate/PT-1-c1-qa (fb32de5); resolve play.py
next_action: QA reviews the merge and the combined behaviour
student_decision_required: no
---

# PT-1-INT: tech-lead report

Status: done

## Work completed
Branched `task/PT-1-INT` from fb32de5 and merged `origin/experiment/scroll` (989c091). One conflict, in `play.py`; all else auto-merged. No behaviour change beyond the merge, no test edits by me. Verified PT-2, PT-3 and PT-1 together, then ran the full suite once on the clean committed tree.

## Conflict hunks and resolution
`play.py`, `versus_main` import block (the only conflict):
- PT-1 side (HEAD): `from render.anim import COL_W` and `from render.draw_list import UNSEEN_ALPHA, FollowCamera, unseen_columns`.
- scroll side: `from render import draw_list` and `from render.draw_list import FollowCamera`.
- Resolution: the union: `from render import draw_list`, `from render.anim import COL_W`, `from render.draw_list import UNSEEN_ALPHA, FollowCamera, unseen_columns`.

The other `play.py` hunks merged without conflict and both survive: PT-1's `sight` argument to `draw_guard`/`draw_actor`, the `unseen_columns` band loop and `sight_edges` call (lines 254-363), and PT-3's `draw_list.episode_hearts` / `renderer.draw_opponent_hearts` after `draw_hud` (381-382). `render/draw_list.py` auto-merged: PT-1's `UNSEEN_ALPHA`, `unseen_columns`, `unseen_draws`, sight edges and PT-3's `opponent_heart_draws`, `episode_hearts`, `with_opponent_hearts` both present.

## Paths
Merge commit bfe2147 (merge of experiment/scroll; `play.py` resolved). This report. Scope check (`git diff --name-only fb32de5..HEAD`): 60 paths, all arriving from experiment/scroll (PT-2/PT-3/#51/#58 files in `pop/versus.py`, `render/`, `play.py`, `web/`-adjacent tests, docs, reports, CI). I wrote only `play.py` (conflict) and this report. Existing tests changed in that range (e.g. `tests/test_t44c1_qa.py`, `tests/test_web_bridge.py`) are the scroll branch's own edits, not mine.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | play.py conflict resolved, PT-3 hearts and PT-1 extrapolation/bands both survive | yes | grep of play.py after merge: `sight`, `unseen_columns`, `episode_hearts`, `draw_opponent_hearts` all present |
| 2 | PT-2 airborne-lunge window | yes | `tests/test_pt2_fix_window.py`, `test_qa_pt2_fix_window.py`, `test_pt2_jump_over_opponent.py` pass in the combined tree (below) |
| 3 | Desktop draw list | yes | `SDL_VIDEODRIVER=dummy python play.py ARENA --versus --placeholder --seed 3 --screenshot ...`: image shows blue opponent hearts bottom right of each panel and the dark unseen-column band on the far side of each panel |
| 4 | Web bridge payload | yes | `WebGame(human_vs_ai, seed 3)`: 191 draws, 3 unseen bands (8-digit `#rrggbb73` colours), 21 opponent-heart rects, `hud.opponent_hp/opponent_max_hp = 3/3`, `sight_edges (-2, 6)` |
| 5 | Online server | yes | `OnlineServer` on a free port (OS-assigned, 55297), join as seat A over websocket: the `state` message has the same 191 draws, 3 bands, 21 heart rects, hud opponent 3/3; keys `draw, hud, outcome, rival, seat, seat_view, type`. Server closed after |
| 6 | Full suite on a clean committed tree | yes | below |

## Tests run
```
uv run --extra play --extra train --extra online pytest -q -p no:cacheprovider tests/test_pt1_scroll_visibility.py tests/test_pt1_fix_render.py tests/test_qa_pt1_visibility.py tests/test_qa_pt1_fix.py tests/test_pt1_c1_main_alpha.py tests/test_pt2_fix_window.py tests/test_qa_pt2_fix_window.py tests/test_pt2_jump_over_opponent.py tests/test_pt3_opponent_hud.py tests/test_pt3_qa_probes.py tests/test_web_bridge.py tests/test_online_web.py
197 passed, 2 xfailed in 9.24s

uv run --extra play --extra train --extra online pytest -q      (git status clean before the run)
3664 passed, 35 skipped, 11 xfailed, 10 warnings in 531.76s (0:08:51)
```

## Findings
No findings. The verification script and screenshot are in my scratchpad (not committed).

## Known limitations
No browser render of the hosted page (no Playwright). PT-1 flight extrapolation itself was checked through the existing tests and the `sight_edges` value in the payload, not by playing a flight out of sight on screen.

## Unresolved findings
None.

## Requested next action
Commit to review: bfe2147 (merge) plus the report commit on task/PT-1-INT
What changed: experiment/scroll merged into PT-1; one import-block conflict in play.py resolved as the union.
How to check it: `git diff fb32de5..HEAD -- play.py`; `git show bfe2147`; run the targeted tests above and the screenshot command.
What I am unsure about: whether the fixed-seed screenshot is enough to show the sight-aware exit extrapolation on desktop (it shows bands and hearts; the extrapolation is covered by tests).
Touches the knowledge boundary or AI seat: no (display layer only; PT-3 reads hearts from the episode for display, as already approved)

## Student decision required
None.
