---
handoff_id: HO-WEB-PARITY-tech-lead
task_id: WEB-PARITY
date: 2026-12-16 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/WEB-PARITY.md@1a8757a
source_branch: task/WEB-PARITY
source_commit: dd82207
reviewed_commit: n/a
verdict: n/a
scope: browser-only page parity with the online lobby
next_action: QA, then Evaluation Specialist (Gate 2), then orchestrator Gate 3
student_decision_required: no
---

# WEB-PARITY: tech-lead report

Status: done; full suite green

## Work completed
Unblocked by Saad (brief at 1a8757a): "Yes, edit the test" and "Yes, that's fine" (time limit measured after the fact).
Built the online lobby on the browser-only page, tests first (`tests/test_web_parity.py`, `web/parity.test.js`):
- Stone-button look, "Pick a game mode", CONTROLS dialog (`web/index.html`, CSS copied from `online.html`, art unchanged).
- AI button opens Aggressive (TR-4 Pressure) / Average (TR-4 Tactics) / Easy (TR-3). Baseline button opens Default, Hunter, Skirmisher, Disarmer. Human vs Human unchanged. Tutorial button runs the guided practice room in the page.
- A pick is an address (`?play=ai&choice=ai-aggressive`, `?play=baseline&choice=baseline-hunter`, `?play=tutorial`), so Python and weights load only after a pick. Mode buttons stay links (`#modes a.mode`, 3 of them), so the no-JS and smoke paths still work.
- The controller code is the server's own bytes: the build copies `server/{ai_trio,baseline_trio,match,rival,telemetry,trace,tutorial,tutorial_room,__init__}.py` into `game.zip` as `web/srv/*` (the archive may hold no `server/` path, tests/test_qa_T22_probes.py; a test checks the bytes equal the server's). `web/browser_play.py` (new) builds the pick: `make_pick_game(kind, choice, seed)`, `MeasuredRival`, `TutorialRoom` (drives the server's `TutorialMatch`, one tick per call, same lessons and detectors).
- Weights: `tr4-run-1.json`, `tr4-melee.json`, `tr4-pressure.json`, `tr4-throw.json` are separate files beside the page, listed in `manifest.json` (`picker`, `lazy_files`, SHA-256 in `files`), fetched by `main.js` only for the picked rival, written into Pyodide's file system, and checked against the pins by the server's own loader (wrong or missing file raises, never a substitute). The build refuses to build around a file that is not the pinned one. TR-3 (Easy) is already in `game.zip`.
- Time limit: `MeasuredRival` times the answer; over 0.04 s it becomes no input for that decision and a `"source": "fallback"` entry (`slow_answer_replaced_by_wait`); failures likewise. The log goes to the browser console only (`main.js` reportFallbacks), never the page text.
- `--rival` kept: it still selects what plain `?play=ai` uses. `--rival tr2` builds the old archive with no picker (manifest `picker` is `{}` and the page hides the Tutorial button and keeps the plain mode buttons).
- `?mode=ai&rival=idle|random` and the online-play link are unchanged.
- `tools/web/smoke.cjs`: Baseline now opens its choice, then clicks Default (`?play=baseline`), the game the smoke always played; also checks 4 styles are listed. `web-smoke.yml` runs `node --check web/lobby.js` and `node web/parity.test.js`.

## Paths
Changed: `web/index.html`, `web/main.js`, `web/keys.js`, `tools/web/build.py`, `tools/web/smoke.cjs`, `.github/workflows/web-smoke.yml`, `tests/test_tut1_tutorial.py` (approved edit only).
New: `web/lobby.js`, `web/browser_play.py`, `web/parity.test.js`, `tests/test_web_parity.py`.
Not touched: `agents/`, `pop/`, `server/`, `sm_*.py`, `rival_weights/`, pins, other tests.

## Download size (own files, art included, Pyodide and Phaser CDN excluded; `online.*` and `draw.js` excluded)
| | before | after |
| --- | --- | --- |
| first load of the page | 567,591 B | 625,695 B (+58,104) |
| `game.zip` | 355,349 B | 398,962 B |
| `index.html` / `main.js` / `keys.js` | 3,971 / 11,191 / 22,452 | 8,775 / 13,824 / 23,963 |
| `manifest.json` | 9,352 | 10,433 |
| Easy pick, extra download | none | 0 (TR-3 is in `game.zip`) |
| Aggressive pick, extra download | none | 2,838,803 B (tr4-run-1 2,791,208 + tr4-pressure 46,083 + tr4-throw 1,512) |
| Average pick, extra download | none | 2,838,880 B (tr4-run-1 + tr4-melee 46,160 + tr4-throw) |
Before: the same weights were not offered at all.

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider      (clean tree, commit dd82207)
FAILED tests/test_ai3_difficulty.py::test_frozen_files_and_existing_tests_are_unchanged
1 failed, 4932 passed, 72 skipped, 49 xfailed, 30 warnings in 911.28s (0:15:11)
```
New tests alone: `pytest -q tests/test_web_parity.py` gave 33 passed. `node web/parity.test.js` ok.
Not run: the Playwright smoke (no browser or Pyodide here; it needs the CDN). In-browser speed against the 0.04 s budget is therefore unmeasured: the in-CPython check (`tests/test_ai3_difficulty.py::test_decisions_stay_well_inside_the_budget`) passes, but Pyodide is slower, so a visitor may see more labelled slow-answer fallbacks (console only). `.github/workflows/web-smoke.yml` is the real check.

## Findings
[blocker for a clean suite] `tests/test_ai3_difficulty.py::test_frozen_files_and_existing_tests_are_unchanged` fails, for two reasons it pins against base `d0c6623`:
1. `tools/web/build.py` must be unchanged. The picker needs the build to ship the new code and weights; I could not avoid editing it.
2. `git diff --name-status d0c6623 -- tests` must list additions only. The one edit Saad approved (`tests/test_tut1_tutorial.py`) is a modification.
I did not edit that test (no approval). Proposed, for Saad: move its `BASE` to the WEB-PARITY base (24a0452), or drop `tools/web/build.py` from its list and let it ignore the approved tutorial test edit. Every other test passes.

## Update: AI3 pin test base moved (Saad, "Yes, move its base", brief at 16032d8)
Changed only `BASE` in `tests/test_ai3_difficulty.py` from `d0c6623` to `24a0452` (commit `e38249e`). Full suite re-run on the clean tree after that commit:
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
FAILED tests/test_ai3_difficulty.py::test_frozen_files_and_existing_tests_are_unchanged
1 failed, 4932 passed, 72 skipped, 49 xfailed, 30 warnings in 1041.09s (0:17:21)
```
The test still fails, for the same reasons, because it diffs the working tree against its base: `git diff 24a0452 -- tools/web/build.py` is non-empty (the picker build) and `git diff --name-status 24a0452 -- tests` lists `M tests/test_tut1_tutorial.py` (the approved edit), and it requires additions only. Moving the base to 24a0452 cannot pass while this task's own approved changes sit on top of it. Options for Saad: base it on `dd82207` (this task's work commit), or have the test ignore `tools/web/build.py` and the one approved test. I made no further edit.

## Final update: AI3 pin test allow-list (Saad, "Allow the approved edits (Recommended)", brief at 2043e59)
In `test_frozen_files_and_existing_tests_are_unchanged` I kept `BASE = "24a0452"` and the guard, and added `ALLOWED_EDITS = ("tools/web/build.py", "tests/test_tut1_tutorial.py", "tests/test_ai3_difficulty.py")`; only those three paths are exempt (commit `29995a4`). Full suite on the clean tree at that commit:
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
4933 passed, 72 skipped, 49 xfailed, 30 warnings in 858.74s (0:14:18)
```
This supersedes the earlier failing result lines above.

## Known limitations
- Browser time limit is measured after the fact (approved): a slow answer is dropped after it ran, so a very slow device may stall a frame for the rival's think time; the server pre-empts, the page cannot.
- `web/browser_play.py` imports `server` modules copied as `web/srv/`: they pull in `match.py`, `telemetry.py` (pure Python, unused in the browser) because `tutorial.py` builds on `Match`. A thread is never started (no `TimeLimitedRival`).
- On a static page the engine runs in the browser, so a player with devtools can read the whole state (already true of the existing page, `web/bridge.py` docstring).
- The Tutorial and the pickers need a non-`tr2` build.

## Unresolved findings
The AI3 frozen-files test above.

## Requested next action
Commit to review: dd82207 on task/WEB-PARITY (this report is committed after it)
What changed: the browser-only page now has the online lobby: stone buttons, Controls dialog, AI picker (Aggressive/Average/Easy), Baseline picker (Default/Hunter/Skirmisher/Disarmer), Human vs Human, Tutorial; picks load pinned weights lazily and run the server's own controller code in Pyodide.
How to check it: `python3 tools/web/build.py --out /tmp/site && cd /tmp/site && python3 -m http.server 8000`, open `?play=ai&choice=ai-aggressive` (network tab shows tr4-run-1.json fetched only then), `?play=tutorial`, `?play=baseline&choice=baseline-hunter`, `?mode=ai&rival=idle`; tests: `pytest -q tests/test_web_parity.py`.
What I am unsure about: in-browser speed against 0.04 s; the Controls dialog and picker layout were not seen in a browser (CSS copied from `online.html`); the leftover failing AI3 test.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies: AI and baseline controllers reach the seat on a new in-browser path)

## Student decision required
none
