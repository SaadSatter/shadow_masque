---
handoff_id: HO-PT-DK-qa-defects
task_id: PT-DK-qa
date: 2026-12-06 16:25 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-DK-qa.md@ba9d970
source_branch: gate/PT-DK-qa
source_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36
reviewed_commit: 4568dbff5a10e0ce5e3db8bee5fe8a70dc24be36
verdict: REJECT
scope: defects DK-1, DK-1b (major), DK-2 (minor, owner call); do not start without the orchestrator relaying Saad's approval
next_action: Bug Fix Agent repairs the input mapping once approved; QA re-checks
student_decision_required: yes (approve the input fix; DK-2 is a design question)
---

# PT-DK-qa defects

Tests: `tests/test_pt_dk_qa.py` on `gate/PT-DK-qa` (strict xfail; QA un-xfails after the repair).

| id | sev | where | repro | expected vs actual |
| --- | --- | --- | --- | --- |
| DK-1 | major | `web/bridge.py` `WebGame.tick` (~:303), `play.py:332-333`, `server/match.py:141-143`; `versus_input` / `seat_input` return THROW for attack+Up | `test_dk1_attack_while_jump_keys_still_held_should_kick` (both key sets), `test_dk1_online_...`, `test_dk1_desktop_...` | attack pressed in the air with Up held should dive-kick; actual: no kick |
| DK-1b | major | same | `test_dk1b_armed_attack_with_up_held_in_the_air_should_kick_not_queue_a_throw` | armed: should KICK; actual: THROW is queued (sword thrown on landing if held) |
| DK-2 | minor, owner call | `pop/versus.py:91` JUMPS excludes a hop | `test_dk2_vertical_jump_should_allow_a_dive_kick` | rule question; leave unless Saad decides |

Proposed repair (input mapping only, no rule change): one shared helper used by the three call sites that turns an attack key (LUNGE, THROW or SWEEP) into KICK whenever `"KICK" in legal`; keep ground behaviour unchanged; add the hint "in the air, F kicks". Keep the three call sites in step (server/match.py `_note_refused` must mirror it or refusals are miscounted).
