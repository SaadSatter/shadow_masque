---
handoff_id: HO-PT-3-c1-qa
task_id: PT-3-c1
date: 2026-12-05
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-3-c1-bug-fix.md@6b60d3a
reviewed_commit: 6b60d3a
source_branch: gate/PT-3-c1-qa
verdict: ACCEPT WITH NOTES
---

# PT-3-c1 QA (Gate 1)

Targeted tests only. `python -m pytest -q -p no:cacheprovider tests/test_pt3_c1_qa.py tests/test_pt3_c1_guards.py` -> `10 passed, 2 xfailed`. Load average 6.88 (not timing-sensitive). Full suite not run (another worker).

## Acceptance criteria -> evidence

| Criterion | Met | Evidence |
| --- | --- | --- |
| Import guard cannot be bypassed by aliasing | met | `import render.draw_list as d`, `from web import bridge as b`, and a function-local `from render import ...` are all seen (`test_guard_sees_plain_alias_and_from_imports`). The guard checks the module name, not the alias. |
| ... by `importlib` | NOT met (minor) | `importlib.import_module('render')` is invisible to the AST scan. Strict xfail `PT-3-c1-QA-2`. Today no AI-side file uses `importlib`, `import_module` or `__import__` (`test_no_dynamic_import_in_ai_side_code_today` passes), so this is a latent gap. |
| ... by relative imports | NOT met (minor) | `from .. import render` has `level>0` and `module=None`, so it is skipped. Strict xfail `PT-3-c1-QA-1`. A relative import reaching `render` or `web` from `agents/`, `pop/` or `tools/rl` needs `..`, which leaves the package root, so this is practically unreachable. |
| Allowlist is exact | met with a note | It matches (file, module), so a second `from web.bridge import X` in `agents/modes.py` would also pass. Minor. |
| Shape test covers AI, baseline, human-vs-human, both seats, restart | partly | Covers both modes x both seats x hp 3..0 x 3 ticks. It does not cover restart and does not name the baseline. Baseline is a rival, not a mode, and the payload comes from the same `WebGame`. I added `test_hud_keys_present_after_restart` (via `rematch()`), which passes. Types and ranges after a restart are not asserted. |

## The allowlisted edge: `agents/modes.py:152` -> `web.bridge.SeatControllerRival`

Trace (code read, plus a runtime spy test):

- The import is lazy, inside `_rival_class()` (`test_known_edge_is_lazy_not_module_level`).
- `ModeRival` subclasses `SeatControllerRival`. Its state is `controller`, `every`, `fallbacks`, `_tick`, `mode_id`, `fallback_log`, `_calls` and `_seen`. It holds no reference to `WebGame`, the episode or the duel (asserted).
- `WebGame.tick` (`web/bridge.py:311`) calls `self.rival(ep.observe(seat), ep.legal_actions(seat))`, so the controller sees only its own observation and its legal list. A `_Spy` controller recorded 12 ticks per seat. Its observations and legal lists contained none of `opponent_hp`, `opponent_max_hp`, `hud`, `episode_hearts` or `_duel`.
- `_seat_payload`, `hud`, `episode_hearts` and the new keys are built in `render/draw_list.py` (`with_opponent_hearts`) after the rival has acted, and only for the outgoing page payload. No path from the adapter or the controller reaches them. `opponent_hp` appears nowhere in `pop/`, `agents/` or `tools/rl/`.

So the edge is a code-structure smell (AI-side code depends on `web/`), not a leak path today.

Correction to record: the Gate 2 report (330feb3) said no AI module imports `render` or `web`. That was incorrect, because `agents/modes.py:152` does. The Bug Fix report found and disclosed it.

Recommendation: accept the allowlist for this task. The edge is lazy, exact and read-only, and the runtime evidence is clean. Relocating `SeatControllerRival` to `pop/` or `agents/` is a production change, so it belongs in a separate brief. `web.bridge` imports `modes` as well, so this is a circular dependency that already works. If the orchestrator wants to remove the edge later, move the class to `agents/` and re-export it from `web.bridge`. In either case, extend the guard to cover relative imports and `importlib` (QA-1, QA-2).

## Findings

- PT-3-c1-QA-1 (minor, reproduced): `tests/test_pt3_c1_guards.py:_imported_roots` skips `from .. import render` (`level>0`, `module=None`). Expected: the edge is reported. Actual: it is ignored. Practically unreachable.
- PT-3-c1-QA-2 (minor, reproduced): the guard cannot see `importlib.import_module("render")`. No such call exists today.
- PT-3-c1-QA-3 (cosmetic): the shape test does not exercise a restart (`rematch`).

No blocker or major findings. No production change in the diff (`6b60d3a` adds only `tests/test_pt3_c1_guards.py`).

## Not checked

Full suite, CI workflows, browser build and Playwright (no web or render change in scope), live model calls.
