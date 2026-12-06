---
handoff_id: HO-PT-DK-fix3
task_id: PT-DK-fix3
from: bug-fix
to: qa
consumed: docs/final/orchestration/reports/PT-DK-qa2-defects.md@654cd99
base_commit: 226c499
status: fixed
---

# PT-DK-fix3 (#255)

Branch `fix/PT-DK-c3` (from 226c499).

Root cause: `web/bridge.py air_attack` maps an attack to KICK only while KICK is legal. The tick after the kick starts, KICK is no longer legal, so the still-held attack (LUNGE/THROW/SWEEP) passed through and was queued (stateless mapping).

Fix (input mapping only): new `KickLatch` in `web/bridge.py`. When a held attack becomes a KICK, the seat is latched. While latched and attack is still held, attack actions map to nothing. Releasing attack clears the latch, so a fresh press behaves as before (ground controls unchanged). Used by `WebGame.tick` (`kick_latch`, reset on rematch), the `play.py` versus loop (reset on R), and `server/match.py _note_refused` (read-only `suppresses`, so suppressed input is not logged as refused). No pop/, agents/, render/ change.

Results (extras installed):
- `tests/test_pt_dk_qa2.py` (QA's, from 654cd99, not edited or committed here): DK-4 and DK-4b (2 params) now XPASS(strict), so QA should un-xfail them; the other 27 pass.
- New `tests/test_pt_dk_fix3.py`: 2 pass.
- Targeted (test_web_bridge, test_server_match, test_server_ws, test_t20_play, test_swordplay, test_pt_dk_fix3, test_pt_dk_qa2): `3 failed, 138 passed`; the 3 "failed" are exactly the strict XPASS above.
- tests/test_pt_dk_qa.py has 5 strict XPASS (DK-1/1b) that also occur at 226c499 without my change (stale xfails for QA to remove).
- Full suite not run (brief: targeted tests only).
