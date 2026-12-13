---
handoff_id: HO-PT-9-qa
task_id: PT-9
date: 2026-12-06 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-9-tech-lead.md@89a85c3
source_branch: gate/PT-9-qa
source_commit: 89a85c30e394bf44a02f43c7488fe4345302bdcd (reviewed base; the gate branch head holds tests and this report)
reviewed_commit: 89a85c30e394bf44a02f43c7488fe4345302bdcd
verdict: REJECT
scope: instructions panel layout in a real browser, control and rule accuracy, dive-kick claim
next_action: Bug Fix Agent fixes PT9-QA-1 (table overflows the panel); QA re-checks
student_decision_required: no
---

# PT-9: QA report

Status: done

## Work completed
Built the real page (`tools.web.build`, CDN reachable), served it on port 8217 and drove Google Chrome through Playwright 1.49.1 at 1920, 1440, 1280, 900 and 480 px, for `?play=baseline` and `?play=human` (2124 px canvas). online.html was loaded statically from the same build (the online server could not start here: `websockets` is not installed in the venv), so only its layout was checked. Compared the key rows to `web/keys.js` mappings and the engine. Settled the dive-kick conflict with an engine test.

## Paths
`tests/test_pt9_qa_probes.py` (new), `tests/pt9_qa_layout_probe.cjs` (Playwright probe, not collected by pytest; expects a build served on port 8217). Screenshots (outside git): `/private/tmp/claude-501/s/244113509349/scratchpad/pw/shot_{baseline,human}_{1920,1440,1280,900,480}.png`, `shot_online_*.png`.

## Dive-kick conflict: which is true
PT-DK-qa is right. On this base `UP` (vertical hop) never makes `KICK` legal on any of 40 ticks, and `step("A","KICK")` is refused on every tick of a hop (`test_vertical_hop_never_offers_kick`, `test_kick_submission_during_a_hop_is_refused`, both pass). A flip offers KICK only in its second half (`test_flip_does_offer_kick_in_its_second_half_only`). So the panel's "Vertical hops do not support dive kicks." is accurate, and the TL's note (b) is wrong. One accuracy gap: "During a flip, press F" is not enough, because F with W held resolves to THROW (PT-DK-qa DK-1); the panel does not say to release the jump keys first (PT9-QA-2).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Panel outside canvas; sidebar on desktop, below on narrow | Met | Chrome: panel right of the canvas at 1920 and 1440 (help left 1096, canvas right 1072); below at 1280, 900, 480. Bounding boxes never overlap. Two-player page: below at every width (2124 px canvas leaves no room); page scrolls horizontally, as before |
| 2 | Canvas not obscured or shrunk | Met | canvas CSS size 1056x600 (two-player 2124x600) at all five widths; backing store 352x200 / 708x200; no page errors |
| 3 | Every control and rule matches the code, both schemes | Met for content | `tests/test_pt9_help_panel.py` passes; 17 rows re-read against `CODE_TO_KEY` and `SCHEMES`; rule text spot-checked |
| 4 | Dive-kick claim accurate | Met for hops; wording gap | section above, PT9-QA-2 |
| 5 | Panel readable beside and below the game | Not met | PT9-QA-1 |

## Findings
**PT9-QA-1 [major, reproduced] `web/index.html` and `web/online.html`, the `#help` CSS block.** The key table is wider than the panel. `#help td:not(:first-child) { white-space: nowrap }` makes the two key columns about 700 px wide in total, while `#help` is at most 520 px (328 px at 1440 wide). Chrome: table width 706, panel width 520, 17 cells extend past the panel. Desktop sidebar (1920, 1440): the arrow-set column is cut off (`Right Shift + ←` is clipped) and the Action column is squeezed to about 60 px, so notes wrap one word per line. Below the game (1280, 900, 480): the table spills past the panel's dark background; at 480 it reaches x=734 in a 480 px viewport. Repro: serve a build and run `node tests/pt9_qa_layout_probe.cjs`, or open the built page at 1920 px. Expected: all columns inside the panel. Suggested fix, CSS only: drop `nowrap`, or stack rows below about 700 px, and let the panel grow past 520 px when room allows.

**PT9-QA-2 [minor, strict xfail `test_panel_tells_the_player_to_release_the_jump_keys`]** The panel does not say to release the jump keys before pressing attack in a flip. The wording may depend on fix/PT-DK.

**Notes.** (1) The in-game hint still says "in the air: dive kick"; fix/PT-DK will change it. (2) The two-player page has no sidebar at any width, by necessity; worth an owner glance. (3) The sticky breakpoint at 1420 px works.

## Tests run
```
uv run pytest -q tests/test_pt9_qa_probes.py tests/test_pt9_help_panel.py tests/test_web_js.py tests/test_web_build.py tests/test_online_web.py tests/test_web_bridge.py
82 passed, 1 skipped, 1 xfailed in 7.39s      (load average 8.76)
node web/keys.test.js -> 9 passed; node web/ui.test.js -> ok
```
Targeted only, as briefed; the full suite was not run. The xfail is PT9-QA-2. PT9-QA-1 has no pytest test (it needs a browser); its probe is the `.cjs` file.

## Not checked
Live online server and a real two-browser match (no `websockets` in the venv); the PT-DK fix; Firefox and Safari; touch devices; rule paragraphs beyond spot checks.

## Requested next action
Bug Fix Agent: repair PT9-QA-1 in `web/index.html` and `web/online.html` (CSS only). QA re-checks in Chrome at the five widths.
Touches the knowledge boundary or AI seat: no

## Student decision required
none
