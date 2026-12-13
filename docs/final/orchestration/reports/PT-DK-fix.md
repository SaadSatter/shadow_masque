---
handoff_id: HO-PT-DK-fix
task_id: PT-DK-fix
date: 2026-12-06
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-DK-qa-defects.md@6727d01
source_branch: fix/PT-DK
status: complete (DK-1, DK-1b fixed; DK-2 untouched by design, #253)
next_action: QA un-xfails DK-1/DK-1b and re-checks
---

# PT-DK-fix

## Root cause
`seat_input` (web/bridge.py) and `versus_input` (play.py) return THROW for attack+Up and SWEEP for attack+Down. The three call sites only remapped `LUNGE` to KICK, so with the jump key still held (Up) the air attack stayed THROW (DK-1), and when armed THROW is legal mid-flip so it was queued instead of KICK (DK-1b). server/match.py `_note_refused` had the same LUNGE-only remap.

## Repair (input mapping only; no pop/ change)
- `web/bridge.py`: new `air_attack(act, legal)`: LUNGE/THROW/SWEEP become KICK when "KICK" is legal; everything else unchanged. Used in `WebGame.tick`.
- `play.py`: imports and uses it (desktop loop).
- `server/match.py`: `_note_refused` uses it, so refusals stay mirrored.
- `web/keys.js`: hints now say "in the air, F kicks" / "in the air, . kicks".
- New `tests/test_pt_dk_fix.py` (11 tests). No existing test edited.

## Tests
- `tests/test_pt_dk_qa.py`: DK-1 (x2 params), DK-1 online and DK-1b now XPASS(strict), so they show as FAILED until QA removes the xfail markers. The desktop DK-1 test still reports xfailed here: pygame is not installed in this worktree, so I could not confirm it. QA should check it with pygame.
- Targeted run (pt_dk_qa, t20 refused mirror, web_bridge, server, web_js, t25, and every test importing play/seat_input): 8 failed, 458 passed, 41 skipped, 1 xfailed. The 8 failures are the 4 XPASS(strict) above plus 4 environmental ones (missing `pygame` x3 in test_t38_rig_key, missing `websockets` x1 in test_t22fix2_overlap; the latter fails the same without my change).
- Full suite not run (targeted only, per the task).

## Not changed
DK-2 (hop cannot dive-kick), per Saad #253.
