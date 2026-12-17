---
handoff_id: HO-WEB-PARITY-qa
task_id: WEB-PARITY
date: 2026-12-16 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/WEB-PARITY-tech-lead.md@4cd783e (work commit 29995a4)
source_branch: gate/WEB-PARITY-qa
source_commit: 4cd783e
reviewed_commit: 4cd783e
verdict: ACCEPT
scope: browser-only page parity with the online lobby (Gate 1)
next_action: Evaluation Specialist Gate 2 (controllers on a new in-browser path), then orchestrator Gate 3
student_decision_required: no
---

# WEB-PARITY: QA report

Status: done

## Work completed
Checked out 4cd783e, built the page (`python3 tools/web/build.py --out <dir>`, 82 files), ran the Playwright smoke and my own Playwright script against the built page served locally in headless Chromium, ran the JS tests, probed tampered weights, and ran the full suite. Browser WAS available (Node 26.9, Playwright 1.49.1 client from the pinned version, Chromium headless shell 1255 already cached; the pinned 1148 download was not needed, I pointed `executablePath` at the cached one). Pyodide and Phaser came from the real CDN.

## Paths
New: `tests/test_web_parity_qa.py` (5 tests). Edited: `docs/final/orchestration/evidence-artifacts.tsv` (3 lines). Images stay outside git in `../shadow_masque_evidence_images/WEB-PARITY/` (scratchpad sibling of the worktree).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Stone-button look, "Pick a game mode", CONTROLS button and dialog | met | screenshot qa_lobby_controls.png; dialog opens (`open===true`), contains the controls table and "Try the tutorial" |
| 2 | AI picker Aggressive / Average / Easy | met | browser: 3 choices with blurbs; each `?play=ai&choice=...` reaches `ready`, frames advance (6->37, 2->33, 6->36), 0 console errors |
| 3 | Baseline picker Default/Hunter/Skirmisher/Disarmer | met | browser: 4 choices; hunter, skirmisher, disarmer, plain `?play=baseline` all ready, frames advance |
| 4 | Human vs Human | met | `?play=human_vs_human` ready, 31 frames in 2.5 s |
| 5 | Tutorial | met | `?play=tutorial` ready; lesson panel and room drawn (qa__play_tutorial.png); Back/Skip/Exit present |
| 6 | Lazy weights with SHA-256 checks | met | network log: aggressive fetches tr4-run-1, tr4-pressure, tr4-throw; average fetches tr4-run-1, tr4-melee, tr4-throw; easy, baselines, tutorial, plain modes fetch only game.zip. Manifest `files` SHA == pins for all 4 lazy files (test). Tamper probe: a missing tr4-throw gives page error "could not load ... (404)"; a byte-edited tr4-pressure gives a PythonError from `make_seat_rival` (refused, not substituted); the untouched Average pick still starts |
| 7 | Labelled fallbacks | met (code and tests); no fallback occurred in browser runs | `MeasuredRival` logs `"source": "fallback"`, goes to console.warn only; my grep of the page text for "fallback" found none; zero fallback console warnings in the 2.5 s runs on this machine |
| 8 | `?mode=ai&rival=idle|random` and online link | met | both load ready, only game.zip fetched; `online.html` link present; online.html still built |
| 9 | `--rival` | met | kept; `tr2` build has empty `picker`, hides Tutorial (TL tests), others build; the tech lead's tests cover tr2 |
| 10 | Vendored server modules byte-identical | met | independently compared all 9 `web/srv/*.py` in game.zip with `server/*.py`: all equal; zip has no `server/` path |
| 11 | Nothing new leaks to the page | met | page gets the human seat payload; rival object not exposed; fallback log console only; TL probe test passes; I did not find extra payload keys |
| 12 | Only approved existing-test edits | met | `git diff 24a0452..4cd783e` on existing tests: `test_tut1_tutorial.py` (renamed, drops index/main assertions, keeps play.py) and `test_ai3_difficulty.py` (BASE 24a0452 plus ALLOWED_EDITS of exactly the three approved paths). Nothing in `agents/ pop/ server/ rival_weights/ sm_*.py` changed |
| 13 | Download sizes before/after reported | met | I rebuilt: game.zip 398,962 B, index 8,775, main 13,824, keys 23,963, manifest 10,433 (match the report) |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider      (full, from 4cd783e)
2 failed, 4931 passed, 72 skipped, 49 xfailed, 30 warnings in 910.22s (0:15:10)
```
The 2 failures (`tests/test_qa_T08_probes.py::test_the_ledger_is_not_bypassed...`, `::test_the_ledger_line_is_written_before_the_first_trial`) are self-inflicted: both refuse a dirty tree ("a real held-out run needs a clean tree"), and I added my test file and a tsv line while the run was in progress. After committing, re-run on the clean tree:
```
pytest -q -p no:cacheprovider tests/test_qa_T08_probes.py tests/test_web_parity_qa.py
19 passed, 1 xfailed in 1.95s
```
So no failure comes from the change; the Tech Lead's own clean-tree result (4933 passed, 72 skipped, 49 xfailed) is consistent with this. I did not re-run the whole suite a second time after committing.
```
node --check web/main.js web/keys.js web/lobby.js: ok;  node web/keys.test.js: 9 passed;  node web/parity.test.js: ok
NODE_PATH=pw/node_modules node smoke (tools/web/smoke.cjs via cached Chromium): frames 5 -> 32; position room-8c0174/1/2 -> room-0e0f0e/1/4; exit 0, no errors
```

## Findings
No blocker, major or minor findings.
- [cosmetic, unverified against the online page] In the lobby the AI/Baseline choice lists render below "Human vs Human", not directly under their own mode button (qa_lobby_controls.png). Likely the same arrangement as the online lobby; not compared.
- [note] The in-browser 0.04 s budget was measured only indirectly: in two 2.5 s runs per AI pick no slow-answer warning appeared in the console. This is one fast Apple-silicon machine; slower devices may see labelled slow-answer fallbacks. Gate 2 may want a longer run. I did not claim performance.
- [note] An unknown `choice` (`?play=ai&choice=ai-bogus`) quietly starts the plain AI game rather than erroring; consistent with "only ids on the fixed lists count" in `parsePick`.
- [note] Playwright 1.49.1 expected Chromium 1148, not cached; I used the cached 1255 build, so CI's exact browser was not exercised.

## Evidence images (not committed)
Dir: `../shadow_masque_evidence_images/WEB-PARITY/` (scratchpad `/private/tmp/claude-501/s/307667917809/scratchpad/shadow_masque_evidence_images/WEB-PARITY/`), build commit 4cd783e, all 1280x720 except smoke.png (1280x2704):
- qa__play_ai_choice_ai_aggressive.png f88d67ea92ecafd1f4f4c57fb1dc53cef5db54743eb272256a7d8c60a62af88c: Aggressive pick running
- qa__play_tutorial.png ff1fb33f7aac6758beb90ea73a8b0fd30599e91018a26e3af62dd9b784efce40: tutorial lesson panel and room
- qa_lobby_controls.png cf55345c570dad60ec94ca0112d6bc23577e6bfdedc3f9aea7662434c034586c: lobby, Baseline choice open, CONTROLS dialog
- smoke.png fb7b4a97834cdfb29b5a23c86ef3b9dfcb3b2910ce43d329c6cc7f868f2e60fb: smoke script output
Indexed in `evidence-artifacts.tsv` (first three).

## Requested next action
Commit to review: this report's commit on gate/WEB-PARITY-qa.
What changed: nothing in production; 5 QA tests added.
How to check it: `python3 tools/web/build.py --out /tmp/s && python3 -m http.server -d /tmp/s 8000`, open `?play=ai&choice=ai-aggressive`.
What I am unsure about: in-browser 0.04 s budget on slow hardware.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies).

## Student decision required
none
