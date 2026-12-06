---
handoff_id: HO-PT-DK-qa2-defects
task_id: PT-DK-qa2
from: qa
to: bug-fix
reviewed_commit: 226c499b371f5a4d22ae3fb2dbe599a6c6696e19
status: open defects
next_action: Bug Fix repairs DK-4 (input mapping only); QA un-xfails tests/test_pt_dk_qa2.py::test_dk4*
---

# DK-4: an attack key still held after the dive kick starts fires a follow-up attack

Required by amendment #255: "no sword throw queued after a successful dive kick; holding attack through landing triggers no follow-up attack".

- Where: `web/bridge.py air_attack` / `WebGame.tick`, `play.py` loop, `server/match.py` (all three). `air_attack` maps to KICK only while KICK is legal. The tick after the kick starts, KICK is no longer legal, so THROW/LUNGE (held keys) pass through, are legal for an armed rival and are queued; they fire after the kick.
- Repro (seed 0, `tests/test_pt_dk_qa2.py`): draw sword (G), flip D+W at tick 14, hold D+W+F from tick 22. Log: KICK@22, THROW@23..28 (sword thrown). With D+F held: LUNGE@23..29. Unarmed and ground behaviour are fine.
- Expected: after a KICK, attack keys held from the kick produce nothing until released (or until the kick/landing ends). Actual: follow-up THROW/LUNGE.
- Tests: `test_dk4_armed_held_up_attack_through_the_kick_does_not_throw_the_sword_afterwards`, `test_dk4b_armed_attack_held_through_landing_has_no_follow_up_attack` (2 params), strict xfail.
- Constraint: input handling only; ground controls (W+F throw, S+F sweep, F lunge) must not change.
