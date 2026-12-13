---
handoff_id: HO-PT-1-INT-qa
task_id: PT-1-INT
date: 2026-12-06
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-1-INT-tech-lead.md@e493016
source_branch: gate/PT-1-INT-qa
source_commit: see git log (head of gate/PT-1-INT-qa)
reviewed_commit: e493016e37676d76ef7582c81b7d55b566f85759
verdict: ACCEPT
scope: Gate 1 on the experiment/scroll merge into PT-1
next_action: orchestrator Gate 3 (full suite there)
student_decision_required: no
---

# PT-1-INT: QA report

Verdict: ACCEPT. No findings.

## Acceptance criteria to evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| play.py import union loses neither feature | met | play.py has `from render import draw_list`, `from render.anim import COL_W`, `UNSEEN_ALPHA, FollowCamera, unseen_columns`, `sight_edges(obs)`, `episode_hearts(`, `draw_opponent_hearts(`; pinned by `tests/test_pt1_int_qa.py::test_play_py_keeps_both_features_and_the_import_union` |
| e493016 vs parents is play.py merge plus report only | met | `git diff --name-only bfe2147 e493016` = the tech-lead report only. `git diff --stat fb32de5 bfe2147 -- play.py` = 5 insertions (import line plus PT-3 hearts block); the rest of play.py vs scroll is PT-1's own 25-line diff |
| PT-1 + PT-2 + PT-3 together, desktop | met | dummy-driver screenshot `ARENA --versus --placeholder --seed 3`: dark unseen bands at the far side of each panel and blue opponent hearts bottom right. SHA-256 `1c3d402baab5c166a7a0c273fe80a7fa62a362dad8fc08fd0f37fa79424d383b` (scratchpad, outside git) |
| Web bridge payload | met | `hud.opponent_hp/max = 3/3` and at least one 8-digit-colour band in the draw list (`test_web_payload_has_bands_and_hearts_together`) |
| Online server | met | real `OnlineServer` on OS-assigned port 56073 (not 8000/8765/8431), joined over websocket, then closed: state keys `draw, hud, outcome, seat, seat_view, type`; 191 draws, 3 bands, opponent 3/3, no "seed" in the wire. Both-seat Match wire in `test_server_wire_both_seats_same_features_no_hidden_keys` |
| No hidden information | met | `test_out_of_sight_rival_position_and_disguise_change_nothing_on_the_wire` (rival moved within another room, disguise flipped: byte-identical payload); `test_wire_does_not_carry_seed_identity_or_owner` (own `disguised` flag excluded as own-seat state); server wire keys are a subset of the known set |
| Merge with cf0028c clean | met | `git merge-tree --write-tree e493016 origin/experiment/scroll` returned a tree with no conflict. 989c091..cf0028c touches only reports, new tests and `tests/conftest.py`, no production files |

## Tests run
```
pytest -q -p no:cacheprovider <PT-1, PT-2, PT-3 tests, test_web_bridge, test_online_web, test_pt1_int_qa>
231 passed, 4 xfailed in 11.45s     (load average about 4.6)
tests/test_pt1_int_qa.py: 5 passed
```
The 4 xfailed are existing strict-xfail markers; I did not inspect them individually.

## Not checked
The full suite (orchestrator runs it at Gate 3). No browser render of the hosted page (no Playwright). Flight extrapolation out of sight on screen is covered by existing tests only. I did not run mutation checks on my new tests.
