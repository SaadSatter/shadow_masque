---
handoff_id: HO-G5-QA-UI-qa
task_id: G5-QA-UI
date: 2026-12-17
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G5-QA-UI.md@e2b5098
source_branch: gate/G5-QA-UI
source_commit: e2b50988f275e48080669e3544c6deca1ca57954
reviewed_commit: 851241a (delivered build; web/ and tests/ at e2b5098 are identical to it for web/)
verdict: ACCEPT WITH NOTES
scope: Controls panel (PR #87) and end screen (PR #99): locate evidence; targeted new check (decision #357)
next_action: orchestrator records; cite this as a NEW check, 2026-12-17, not historical QA
student_decision_required: no
---

# G5-QA-UI: QA report

Status: done

## 1. Existing evidence (historical) found

No dedicated independent QA report exists for either PR. What exists:

| Feature | Evidence | Kind |
| --- | --- | --- |
| Controls panel, PR #87 (merge `c19f500`, tag `gold-controls-panel`) | PR body: focused tests 52 passed 1 skipped; two isolated Chrome seats (focus, Escape/Close, held-input release, four viewports) passed; full suite 4645 passed, 6 failed (3 missing pygame, 3 clean-tree guards, rerun green). CI on the PR: pytest 3.11 and 3.12, Web smoke: all success. `docs/agent-sessions/31-online-controls-panel.md` (builder record). `tests/test_online_controls_panel.py`, `tools/web/controls-smoke.cjs`. | Builder verification. The session record says "Independent review: No; builder verification only." |
| End screen, PR #99 (merge `2841d2a`, tag `gold-end-screen`; popup follow-up `a02058f`) | PR body: `node web/ui.test.js` ok, web/online/rematch tests 258 passed 1 skipped. CI on the PR: pytest 3.11, 3.12 and Web smoke: success. `web/ui.test.js`. `docs/final/RELEASE_ALIGNMENT.md` lines 34-53 (release record). | Author's local run and CI only. No session record, no browser check of the end screen. |

`REVIEW_LOG.md`, `STATUS.md` and `G4_RELEASE_TRIAGE.md` hold no QA entry for either feature. Gap: no independent check of #87, and no browser check of #99 existed.

## 2. New check, 2026-12-17 (not historical)

Build under test: `web/` at `e2b5098`, which has no diff against `851241a` in `web/`. Chrome (system Google Chrome) with Playwright 1.49.1 (the version in `web/versions.json`); the Playwright-managed Chromium 1148 on this machine is broken, so `CHROME_PATH` was used. Servers: `python -m server --lan --rival none` and `python3 -m http.server` on `web/dist` (built by `tools/web/build.py`). Pyodide came from the CDN.

Existing tests, run this session:
- `uv run --extra play pytest -q tests/test_online_controls_panel.py tests/test_t19_controls.py tests/test_online_web.py tests/test_web_build.py tests/test_t25_online_polish.py`: **44 passed, 2 skipped in 3.78 s**.
- `node web/ui.test.js`: ok. `node web/keys.test.js`: 9 passed.
- New `tests/test_g5_qa_ui.py`: **3 passed in 0.09 s**.
- The full suite was NOT run (decision #357 says not to repeat full evaluation).

Browser check (`tests/g5_qa_ui_browser.cjs`, final run PASS, page errors: none, log excerpts below):

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Controls panel shows every CONTROLS row on the Pages page | Met | `hosted-chooser` and `hosted-in-game`: all 17 `SMKeys.HELP.controls` names present in the panel text; Close and Escape both close. |
| 2 | Same on the server lobby | Met | `online-lobby`, `online-lobby-b`, `online-in-game`: 17 of 17 rows; opens, Close and Escape close. |
| 3 | End screen at match end, correct outcome | Met (partly live) | Hosted, idle human vs Baseline: popup "You Lost", outcome line "You lose vs Baseline (scripted) (won:B)". Online, two idle humans: both seats "Draw", outcome "Draw (draw:time_up)", titles equal on both seats. "You Won" and "Game Over" (local two-player) checked only through the shipped `SMUi.rematchView`, not from a real finished match. |
| 4 | Rematch | Met | Hosted: Rematch hides the popup, a second duel runs to its end (You Lost). Online: A presses, A waits, B sees "Rival wants a rematch"; B presses, popup gone, status `playing`, second duel ran to Draw. |
| 5 | Main menu | Met | Hosted: returns to the mode chooser. Online (seat B): returns to the lobby. |
| 6 | Existing tests pass | Met | Counts above. |

Also checked statically (`tests/test_g5_qa_ui.py`): both pages carry the panel elements and fill them from the one CONTROLS table via `SMKeys.helpHtml(true)`, `helpHtml` renders every row name, and both pages wire `SMUi.createRematch` with Rematch and Main menu.

## Findings

- NOTE-1 (Low, evidence gap): no historical independent QA exists for #87 or #99. This report is the only independent check, dated 2026-12-17.
- NOTE-2 (Low, coverage): a live "You Won" was not produced; the win title is covered only by `SMUi.rematchView` and `web/ui.test.js`. The online result was a time-out Draw, not a kill.
- NOTE-3 (Low, check scope): the end-screen popup is a CSS-styled `div`, not a dialog; the Playwright `innerText` shows the title in upper case (CSS), `textContent` is "You Lost". No defect.
- NOTE-4 (Info): `tests/g5_qa_ui_browser.cjs` is not run by pytest or CI; it takes about 11 minutes because each duel runs to its 300 s limit. It needs `CHROME_PATH` when the managed Chromium is not installed.
- No defects found. No production code changed.

## Paths
- `docs/final/orchestration/reports/G5-QA-UI-qa.md` (this file)
- `tests/test_g5_qa_ui.py` (new, static)
- `tests/g5_qa_ui_browser.cjs` (new, manual browser check)
- No screenshots were taken or committed.

## Browser log excerpt (final run, 2026-12-17 07:48-07:58 local)
```
hosted-chooser / hosted-in-game / online-lobby / online-lobby-b / online-in-game: controls panel lists all 17 rows; Close and Escape both close
hosted: end screen title = You Lost | outcome line = You lose vs Baseline (scripted) (won:B). Press R for a rematch.
hosted: Rematch hides the end screen and a new duel runs
hosted: second duel also ends, title = You Lost
hosted: Main menu returns to the mode chooser
online: end titles A/B = Draw / Draw | outcome A = Draw (draw:time_up)
online: A pressed Rematch -> waiting for rival; B note = Rival wants a rematch
online: both pressed Rematch -> end screen gone, status playing
online: second duel ended Draw/Draw ; Main menu on B returns to the lobby
PASS (page errors: none)
```
