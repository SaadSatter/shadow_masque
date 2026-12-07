---
handoff_id: HO-PT-9-fix
task_id: PT-9
date: 2026-12-06 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-9-qa-defects.md@b25f0f2
source_branch: fix/PT-9
reviewed_commit: 89a85c30e394bf44a02f43c7488fe4345302bdcd
status: done
---

# PT-9-fix

Branch `fix/PT-9` is on gate/PT-9-qa b25f0f2 (descends from task/PT-9 89a85c3), so QA's `tests/pt9_qa_layout_probe.cjs` is present unchanged.

## PT9-QA-1 (fixed)
Root cause: `#help td:not(:first-child) { white-space: nowrap }` (web/index.html:36, web/online.html:50) forced a 706 px table into a 520 px panel. Separately the Phaser canvas had an inline 1056x600 style with no cap, so it overflowed narrow viewports (#260).

Repair (CSS only, index.html and online.html; no JS, engine, input or server change):
- removed `nowrap`; added `overflow-wrap: anywhere` on `#help th, td`
- `#help` min-width `min(280px, 100%)`; `#stage` min-width `min(360px, 100%)`, `max-width: 100%`
- `#stage canvas { max-width: calc(100vw - 32px) !important; height: auto !important }` so the canvas scales down with aspect kept only when the window is narrower than it. The selector is `#stage canvas`, so the existing `test_pages_have_a_panel...` regex (no width rule on `#game canvas`) still holds.

## Verification
- `python3 -m pytest -q tests/test_pt9_help_panel.py tests/test_pt9_qa_probes.py`: 16 passed, 1 xfailed (the PT9-QA-2 strict xfail; unchanged, resolved by fix/PT-DK). Full suite not run (targeted tests only).
- QA probe (built with tools.web.build, Chrome via playwright, port 8231 because a stale server held 8217 and first served old content), `?play=baseline`:
  1920/1440/1280: canvas 1056x600; 900: 868x493; 480: 448x255. No overlap, scrollWidth == innerWidth at every width.
  `?play=human` (two-seat canvas is 2124 px natural): 1920: 1888; 1440: 1408; 1280: 1248; 900: 868; 480: 448, all scaled to fit, no horizontal overflow, aspect kept.
- Panel table right edge inside the panel at 1440 (sidebar) and 480 for index.html and online.html (table 1412 <= panel 1424; 452 <= 464). Online page checked for panel layout only (lobby, no game canvas).

## Notes for QA
The human-mode canvas does not reach 2124 px at 1920 px because it does not fit; it is scaled to the viewport instead of overflowing. PT9-QA-2 not touched.
