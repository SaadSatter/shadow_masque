---
handoff_id: HO-T43-browser-qa
task_id: T43-browser
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/T43-c1-qa.md@ec1267c, docs/final/orchestration/reports/T44-qa.md@d984ab2
source_branch: gate/T43-browser
source_commit: the branch head that adds this file
reviewed_commit: 07a141e
verdict: PASS
scope: real-browser check of ?play=baseline-disguise (open item from T43-c1-qa); no code, no tests, no full suite
next_action: none; closes the T43-c1 "no real browser run" note
student_decision_required: no
---

# T43-browser: `?play=baseline-disguise` in headless Chromium

Verdict: **PASS**.

Method: at 07a141e, `python3 -m tools.web.build --out <scratch>/dist` (77 files; `game.zip` contains `agents/disguise_baseline.py`). Served with `python3 -m http.server 8917` (not 8000/8765), loaded `/?play=baseline-disguise` in headless Chromium via cached Playwright, using the same flow as the T44 check (wait for status, click `#game`, hold D for 2 s). The server was stopped afterwards (no listener on 8917). Pyodide and Phaser came from the CDN (network was available this time).

| Check | Result |
| --- | --- |
| `#status` | `data-state="ready"`, text `ready` |
| Console and page errors | none (`[]`) |
| Rival label | "Baseline, disguise specialist (scripted)" |
| Frame counter | advanced 1 -> 26 in 2 s with D held |
| HUD | "hearts 3/3 · 4 min left · sword not drawn", seat A, build 3baf11d3 |
| Screenshot | `docs/final/orchestration/evidence/T43/browser-baseline-disguise.png` |

The page ran the duel against the disguise rival inside Pyodide, so `agents/disguise_baseline.py` imported from the archive: the QA-F1 fix (build.py module list) works in a real browser.

Not done: the stock `tools/web/smoke.cjs` (it hard-codes `?play=baseline`; I used an equivalent script), the position-changed and pixel-diff checks, and the full suite (not requested). Nothing here judged the rival's behaviour in play.
