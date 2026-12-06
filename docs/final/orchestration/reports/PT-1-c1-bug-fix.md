---
handoff_id: HO-PT-1-c1-bug-fix
task_id: PT-1-c1
from: bug-fix
to: qa
consumed: docs/final/orchestration/REVIEW_LOG.md@a2124b0 (PT-1 Gate 3 FAIL row); docs/final/orchestration/reports/PT-1-fix-eval.md@909645e
status: blocked (repair impossible without editing an existing test, per brief)
---
# PT-1-c1: bug-fix report

No code changed. Branch `fix/PT-1-c1` from 909645e.

## Reproduction
`tests/test_online_web.py::test_the_online_page_draws_with_draw_js` (line 110) requires the literal text `setFillStyle(colour(d.color))` in `web/draw.js` (and `web/main.js`).

## Root cause
`web/draw.js:59` is `r.setFillStyle(colour(d.color), alpha(d.color));` (PT-1-fix opacity).

## Why no repair in `web/draw.js` alone
`tests/test_qa_pt1_fix.py::test_draw_js_parses_rrggbbaa_opacity` records every `setFillStyle` call on a Proxy and asserts, in order, exactly four entries: `[0, 1]`, `[0, 0.45...]`, `[0xFF8040, 1]` and the stroke. So each rect must make exactly one `setFillStyle` call, and that call must carry the alpha argument (solid is `[0, 1]`, not `[0]`).

- A real one-argument call `setFillStyle(colour(d.color))` followed by a separate alpha call breaks the `[0, 1]` expectation.
- A second `setFillStyle` call adds entries and breaks the indexes.
- The only way to satisfy both tests is to put the literal string in a comment. That passes the test without it being the call, so I did not do it.

The two existing tests conflict for any real implementation. Resolving it needs one of them edited (for example the test_online_web fragment becomes `setFillStyle(colour(d.color), alpha(d.color))`, or QA's node check relaxes to accept a separate alpha call). I may not edit existing tests.

## Requested next action
Orchestrator: choose (a) update the `test_online_web.py` fragment to the new call, (b) a comment-literal workaround, or (c) change QA's node test. Full suite not run (no change made).

## Resumed (#237): option (a) is insufficient, expansion requested
status: expansion-requested

I applied the approved edit at `tests/test_online_web.py:110` (fragment -> `setFillStyle(colour(d.color), alpha(d.color))`) and ran `tests/test_online_web.py`: 1 failed, 14 passed. The assertion at line 112 is `fragment in drawer and fragment in (WEB / "main.js").read_text()`, so the new fragment must also be in `web/main.js`. `web/main.js:176` still has `r.setFillStyle(colour(d.color));` and `main.js` has no `alpha` helper (the hosted page keeps its own copy of the drawer).

Options: (1) also edit `web/main.js` (add `alpha()` and the two-argument call, as in `web/draw.js`; this also gives the hosted page the 0.45 band), or (2) change the test to check the fragment only in `draw.js`. Both go beyond "no other edit", so I reverted the test edit (tree clean, nothing committed) and did not run the full suite. Recommendation: (1), then the full suite.

## Scope extension r2: done
status: done (to QA)

- `web/main.js`: added `alpha()` (same as `web/draw.js`) and `setFillStyle(colour(d.color), alpha(d.color))`. One further change was needed for it to work: `colour()` read `hex.slice(1)`, which mis-parses `#rrggbbaa`, so it is now `hex.slice(1, 7)` (identical to draw.js).
- `tests/test_online_web.py:110`: the #237 one-line fragment edit only.
- New `tests/test_pt1_c1_main_alpha.py`: main.js `colour`/`alpha` are source-identical to draw.js, and a node run parses `#000000`, `#00000073`, `#ff8040ff` correctly.
- Targeted (new test, test_online_web, test_qa_pt1_fix, test_gate_t14_qa_main_contract): 43 passed.
- Full suite, once, clean committed tree (code commit below), `uv run --extra play --extra train --extra online pytest -q`:
  `3527 passed, 34 skipped, 9 xfailed, 10 warnings in 710.77s (0:11:50)`
