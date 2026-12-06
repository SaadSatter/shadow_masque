---
handoff_id: HO-PT-3-c1-fix
task_id: PT-3-c1
date: 2026-12-05
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-3-eval.md@330feb3
source_branch: fix/PT-3-c1
status: done-with-finding
---

# PT-3-c1: follow-up hardening (#232)

New file only: `tests/test_pt3_c1_guards.py`. No production change.

1. `test_ai_side_code_never_imports_the_display_layer` (AST scan of agents/, pop/, tools/rl/ for `render`/`web` imports).
   **Finding:** the evaluation report said no AI module imports render/web. That is not quite true: `agents/modes.py:152` (inside `_rival_class`, lazy) does `from web.bridge import SeatControllerRival` to subclass the seat adapter. It reads no HUD payload and no `opponent_*` data, so it is not a leak path today. I did not change production code. The test allowlists exactly this one edge (`KNOWN_EDGES`); any other edge fails. Orchestrator decision: accept the allowlist, or move `SeatControllerRival` out of `web/` (production change, out of this brief).
2. `test_opponent_hud_values_are_small_non_negative_ints` (4 cases: both modes x both seats, hp 3..0, 3 ticks each, every seat payload): `opponent_hp` and `opponent_max_hp` are plain ints (not bool), 0..3, hp <= max.

Tests: `python -m pytest -q -p no:cacheprovider tests/test_pt3_c1_guards.py` -> 5 passed. Full suite not run (another worker).
