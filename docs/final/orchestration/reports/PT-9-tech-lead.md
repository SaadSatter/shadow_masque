---
handoff_id: HO-PT-9-tech-lead
task_id: PT-9
date: 2026-12-06 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-9.md@d6615a1
source_branch: task/PT-9
source_commit: b37ee2655473ef7bcd2555ce38104d78b60e2a4b
reviewed_commit: n/a
verdict: n/a
scope: persistent gameplay instructions panel (web pages only), key table tested against real mappings
next_action: QA the panel in a real browser at several widths; orchestrator schedules the PT-6/PT-7 text sync
student_decision_required: no
---

# PT-9: tech-lead report

Status: done

## Work completed
Added a persistent instructions panel (`<aside id="help">`) to `web/index.html` and `web/online.html`, outside the `#game` canvas element. Content is data in `web/keys.js` (`HELP`, `helpHtml()`): both key schemes, 17 control rows, and five rule sections. Spikes, guards and disguise are marked "Current behaviour, to be updated once PT-6 and PT-7 are approved." The dive-kick hint uses the #255 wording ("During a flip, press F to dive kick."; "." for the arrow set) plus "Vertical hops do not support dive kicks." Failing tests were committed first.

## Paths
- `tests/test_pt9_help_panel.py` (new, first commit)
- `web/keys.js`, `web/index.html`, `web/online.html`
- Content is in `keys.js`, not a new file, because `server/app.py` `ONLINE_FILES` serves only a fixed list and the brief forbids server changes.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Panel outside the canvas, right on desktop, below on narrow | Yes | CSS flex-wrap; headless Chrome stub with a 1056x600 canvas: panel right at 1920 and 1440 wide, below at 1280, 900, 480 |
| 2 | Canvas not obscured or shrunk | Yes | Same stub: canvas measured 1056x600 at all five widths. `#stage` is `flex: 0 0 auto`; test asserts it. Real Phaser page not run (CDN needed) |
| 3 | All controls, both schemes | Yes | `HELP.controls`; test_required_controls_are_listed |
| 4 | Key table matches real mappings | Yes | tests compare `HELP.schemes` to `bridge.KEY_MAP`/`RIG_KEYS` and `play.VERSUS_KEYS`; each row's `action` equals `bridge.seat_input(...)` (and mirrored) |
| 5 | Rules, pending sections marked | Yes | test_rules_sections_are_marked_pending_pt6_pt7; spike text from `pop/engine.py` `_enter`/`_land` (R-C13) |
| 6 | Dive-kick wording | Yes | test_dive_kick_wording_and_air_conversion |

## Tests run
```
uv run pytest -q tests/test_pt9_help_panel.py tests/test_web_js.py tests/test_web_build.py tests/test_online_web.py tests/test_web_bridge.py tests/test_gate_t14_qa_main_contract.py tests/test_t25_online_polish.py tests/test_t22_modes.py tests/test_qa_T22fix1_probes.py tests/test_gate_w3_qa_T14fix1_web.py
158 passed, 17 skipped in 10.02s
node web/keys.test.js -> 9 passed; node web/ui.test.js -> ok
```
Targeted only, as briefed; the full suite was not run.

## Findings
No findings. Notes: (a) the existing in-game hint line in `keys.js` still says "in the air: dive kick"; fix/PT-DK changes it and I left it to avoid a merge conflict. (b) The panel states dive kicks need a flip; on this base the engine allows KICK in any airborne jump (`Duel.airborne_jump`), so the text is correct only once fix/PT-DK is merged. The brief gave the wording, so I used it. (c) Guards and spike immunity for guards are not stated, as current rules say nothing.
(d) The brief's base 4568dbf is not an ancestor of the current `experiment/scroll` tip (c604be6); I used 4568dbf as written.

## Known limitations
No browser test of the real Phaser page (pins are CDN). Rules text is hand-written from RULE_SOURCE_MAP and the engine, with only key and action facts mechanically tested.

## Unresolved findings
None.

## Requested next action
QA: review `task/PT-9` at the source commit; open the built `index.html` in a browser at 1920, 1440, 1280, 900 and 480 wide, in both modes (including local two-player, canvas 2116 wide), and check the panel never overlaps the canvas.
Commit to review: b37ee2655473ef7bcd2555ce38104d78b60e2a4b on task/PT-9
What changed: new panel with key tables for both schemes and rules sections; no engine, agent or server change.
How to check it: the test command above; `uv run python -m tools.web.build` then open index.html.
What I am unsure about: dive-kick sentence vs base engine (note b); the 1420px sticky breakpoint; accuracy of the rules paragraphs beyond spikes.
Touches the knowledge boundary or AI seat: no

## Student decision required
none
