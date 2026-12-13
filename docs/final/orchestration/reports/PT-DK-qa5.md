---
handoff_id: HO-PT-DK-qa5
task_id: PT-DK-qa5
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/PT-DK-fix5.md@fa82dcf
reviewed_commit: fa82dcf (code 23312f3)
source_commit: head of gate/PT-DK-qa5 (this report's commit)
verdict: ACCEPT
status: done
---

# PT-DK-qa5

Verdict: **ACCEPT**. No findings.

## Acceptance criteria -> evidence

| Criterion | Met | Evidence |
| --- | --- | --- |
| play.py has a real executable `air_attack` call | met | `play.py:335-336`: `latched = kick_latch.apply(...)`, then `act = air_attack(act, legal) if latched is not None else None`; import at line 46. The comment-only mention is gone. qa4 `test_play_py_has_a_real_air_attack_call` (ast) now passes. |
| Behaviour unchanged (latch semantics) | met | `KickLatch.apply` returns None only on suppression, else `air_attack(act, legal)`; the latch still sees the original act. New `tests/test_pt_dk_qa5.py` compares the play.py form with `apply` over 9 acts x kick legal x attack held x latched: identical result and identical latch state. qa2/qa3 held-attack and no-follow-up tests still pass. |
| #257 test checks executable calls via ast at all three sites, not satisfiable by a comment | met | `tests/test_pt_dk_fix.py::test_three_input_sites_use_the_helper` parses play.py, web/bridge.py, server/match.py with `ast.walk` for `ast.Call` named `air_attack` (Name or Attribute). A comment or string cannot create an `ast.Call`. |
| DK-6 strict xfail removed | met | Decorator deleted in `tests/test_pt_dk_qa4.py`; test passes. |
| #255 items re-checked | met | qa2, qa3, qa4 files all pass (latch through landing, fresh press after release, online refusal log). |
| Full suite, extras, clean committed tree | met | `uv run --all-extras pytest -q` on the committed tree (before the hop tests were added): `3865 passed, 34 skipped, 12 xfailed, 10 warnings in 638.62s (0:10:38)`. Load average 8.5 at start (machine busy). The 34 skips are as reported by the suite, not examined individually. |
| Extra, #260: a vertical hop (Up only) never dive-kicks | met | `tests/test_pt_dk_qa5_hop.py` (33 tests, all pass). Engine: after `UP`, `KICK` is never legal over 30 ticks and a forced `KICK` submit is refused. Real key paths, 8 key scripts each (Up alone, Up then release, Up then F during, F held first, Up+F together, Up+Down+F, ...): web bridge (`WebGame.press/tick`), online `Match.receive/advance`, and the desktop `play.py versus_main` loop with scripted `pygame.key.get_pressed`: no KICK legal, no dive_kick motion, no KICK in the log. A column sweep (cols 1-8, excluding col 2 which is a ledge climb) confirms the hop motion (effect `none`) actually ran, so the test is not vacuous. Flips still kick (existing tests). Cause: `airborne_jump` requires effect in JUMPS = jumped/flipped (`pop/versus.py:91,695`); a hop is `none`, in HOPS. This matches the flips-only design; DK-2 (the old xfail asking hops to kick) stays an xfail by design. No discrepancy. |

## Notes

- `test_pt_dk_qa5_hop.py` ran only the bridge in `human_vs_ai`; local-two-player on the bridge is covered through the desktop loop (the shared `play_web` helper cannot read the two-seat payload, a harness limit, not a game defect).
- The hop tests were run after the full suite; the 25 + 8 hop tests plus qa4/qa5 pass (36 in the targeted run).

## Not checked

Manual desktop and browser play-through; Playwright smoke; CI files (no workflow changes in the diff c2fa34a..fa82dcf: play.py, tests, report only).
