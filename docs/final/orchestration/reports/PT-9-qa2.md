---
handoff_id: HO-PT-9-qa2
task_id: PT-9
date: 2026-12-06 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-9-fix.md@bb84ab4
reviewed_commit: bb84ab4b9ed5066cb0d2f8af67b75ece915b5987
status: done
verdict: ACCEPT WITH NOTES
---

# PT-9-qa2

Built the real page (`tools/web/build.py`, served on port 8317, now stopped), Chrome via Playwright, viewport height 1000, 0 page errors in every run.

## Layout at five widths (canvas px)

Every one of the 20 runs had the help table inside the panel, no horizontal overflow and no canvas/panel overlap.

| page | 1920 | 1440 | 1280 | 900 | 480 | panel |
|---|---|---|---|---|---|---|
| ?play=baseline | 1056x600 | 1056x600 | 1056x600 | 868x493 | 448x255 | beside at 1920/1440, below at 1280 and narrower |
| ?play=ai | same | same | same | same | same | same |
| ?play=human (2 seats) | 1888x533 | 1408x398 | 1248x353 | 868x245 | 448x127 | below at every width |
| online.html (lobby canvas) | 1056x600 | 1056x600 | 1056x600 | 868x493 | 448x255 | beside at 1920/1440, below after |

Aspect kept in every row (1.760 single, 3.540 two-seat, matching the 352x200 and 708x200 natural sizes). Table right edge <= panel right edge everywhere (for example 1412 <= 1424 at 1440, 452 <= 464 at 480). Screenshots are in the QA scratchpad, not committed.

## Input on a scaled canvas
Clicked the canvas centre, then held D 1.5 s: seat position moved (col 2 to 4) at baseline 900 (868 px), baseline 480 (448 px), human 1280 (1248 px) and unscaled baseline 1920. Input is keyboard only (no pointer or focus handlers in `web/*.js`), so scaling cannot affect it. The canvas keeps `image-rendering: pixelated`.

## Criteria -> evidence
| Criterion (#260) | Met | Evidence |
|---|---|---|
| Single-player canvas full 1056x600 wherever it fits | met | 1920/1440/1280 all 1056x600 |
| Scaled, not clipped, aspect kept, when narrower | met | 868x493 at 900, 448x255 at 480 |
| Help table inside panel | met | table right <= panel right, all 20 runs |
| No horizontal overflow | met | scrollWidth <= innerWidth, all 20 runs |
| Input works on a scaled canvas | met | keyboard probe above |
| Targeted and web tests | met | below |

## Tests
- `python3 -m pytest -q tests/test_pt9_help_panel.py tests/test_pt9_qa_probes.py tests/test_pt9_qa2_css.py`: 18 passed, 1 xfailed (the PT9-QA-2 strict xfail, owned by fix/PT-DK, untouched).
- `python3 -m pytest -q tests -k "web or online or page or build"`: 274 passed, 1 skipped (load average about 4.1). Full suite not run.
- New `tests/test_pt9_qa2_css.py`: static guards (canvas capped by viewport with `height:auto` and no fixed width, no `nowrap`, cell wrap rule). The `nowrap` guard fails on 89a85c3. The layout itself is verified only by the browser probe, not by CI.

## Findings (no blocker or major)
- F1 (note for Saad): the two-player canvas is 2124 px natural (708x200 at 3x). It now scales to 1888 px at 1920 (viewport minus 32 below that), a 2.667x non-integer scale with pixelated rendering, so pixel widths are uneven. It previously overflowed the window. Scaling is not the only way to avoid clipping: an integer scale (2x = 1416 px fits at 1920 only, 1x = 708 px elsewhere) or stacking the two seats vertically would keep pixels crisp. Some fit-down or layout change is unavoidable, because 2124 px exceeds every common desktop width. At 480 px the two-seat view is 448x127, small but unclipped. Design call for Saad.
- F2 (minor): at 1280 the single-player canvas is full size but the panel wraps below it, so instructions need scrolling. Side-by-side needs about 1420 px. This matches the stated design.
- F3 (cosmetic): the `web/index.html` comment "never shrinks (flex 0 0 auto)... canvas keeps its size at every window width" is stale now that #260 scales the canvas.

## Stray processes
Nothing listens on 8217 or 8231 now. My 8317 server is stopped. Not mine, left alone: 8000 and 8765 (excluded by the prompt) and 8452 (python, pid 9677).

## Not checked
A real two-browser online match, touch devices, Firefox/Safari, heights other than 1000, and the full suite.
