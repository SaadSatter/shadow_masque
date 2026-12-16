---
handoff_id: HO-WEB-PARITY-tech-lead
task_id: WEB-PARITY
date: 2026-12-16 ET
from: tech-lead
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/WEB-PARITY.md@a9c58fb
source_branch: task/WEB-PARITY
source_commit: a9c58fb
reviewed_commit: n/a
verdict: n/a
scope: browser-only page parity with the online lobby
next_action: Saad approves one existing-test edit (below); orchestrator re-dispatches the build
student_decision_required: no
---

# WEB-PARITY: tech-lead report

Status: blocked (no code written; stopped before building, as the brief requires when an existing test blocks)

## Work completed
Read the brief, the page (`web/index.html`, `web/main.js`, `web/keys.js`), the online lobby
(`web/online.html`, `web/online.js`), `tools/web/build.py`, `server/ai_trio.py`,
`server/baseline_trio.py`, `server/tutorial.py`, `server/tutorial_room.py`, `server/match.py`, and the
tests that pin the hosted page. Found one hard conflict with an existing test. Nothing was changed
except this report.

## Paths
`docs/final/orchestration/reports/WEB-PARITY-tech-lead.md` (this file) only.

## Findings
[blocker] `tests/test_tut1_tutorial.py:514-516`, `test_the_hosted_static_page_and_play_py_are_untouched_by_the_tutorial`:

    assert "tutorial" not in (WEB / "index.html").read_text().lower()
    assert "tutorial" not in (WEB / "main.js").read_text().lower()

The brief asks for a Tutorial button and lesson panel on the hosted page, which must put the word in
`web/index.html` and `web/main.js`. The test asserts the opposite, by design (TUT-1 was "web only,
online server only"). I did not hide the word (a different file name, string splitting, an injected
page) because that would pass the test while defeating what it protects. Saad must approve editing it.

Proposed edit, for Saad to approve or change: drop the two `index.html` / `main.js` lines and keep the
`play.py` line (the pygame frontend stays tutorial-free), renaming the test to
`test_play_py_is_untouched_by_the_tutorial`.

Other constraints found, none blocking (the build would satisfy them):
- `tests/test_qa_T22_probes.py:~250`: the zip must hold no path starting with `server`, `evaluation` or
  `tools/rl`. So the picker modules (`server/ai_trio.py`, `server/baseline_trio.py`,
  `server/tutorial.py`, `server/tutorial_room.py`) would be copied into the zip verbatim under `web/`
  (same code, new path; `server/match.py` is not needed). Needs a small import shim.
- `tests/test_qa_T22fix1_probes.py`: `main.js` must keep `needsChooser` returning before `startPython`;
  `smoke.cjs` must keep `modeCount !== 3` and `href="?play=baseline"`. A reload-per-choice design keeps this.
- `tests/test_online_web.py`: `main.js` must keep the drawer fragments and `SMUi`/`rematch`; the
  online page must not mention pyodide or game.zip.
- `tests/test_gate_t14_qa_main_contract.py` runs `main.js` in a Node vm with stubs; new fields must be
  guarded.
- `tests/test_tr3_default.py`, `test_p02_tr3_build.py`, `test_tr4_tactics.py`: `build(rival=...)` and
  `python_files(rival)` must keep their output for every `--rival` value, so the lazy files are extra.
- The server's 0.04 s budget uses a worker thread (`server/rival.py`), and Pyodide cannot start
  threads. In the browser the budget would be a measured one (time the answer, drop it to a labelled
  WAIT fallback if over 0.04 s), not a pre-empting thread. This is a behaviour difference to confirm.

## Plan (so approval is one step)
1. Tests first: build test (zip/page hold picker, baseline trio, tutorial, lazy weight files with
   their SHA-256s in the manifest); `web/*.test.js` for the choice lists; bridge test for the three AI
   ids, three baselines, tutorial, fallback labelling and no leak.
2. `index.html`: online.html's stone-button CSS, "Pick a game mode", CONTROLS dialog, AI and Baseline
   pickers, Tutorial button and panel. `main.js` picks `?play=<mode>&choice=<id>` (reload per choice,
   so Python and weights load only after a pick). Keep `?mode=ai&rival=idle|random` and the online link.
3. Lazy weights: `tr4-run-1.json` (2.79 MB), `tr4-melee.json`, `tr4-pressure.json`, `tr4-throw.json`
   (46 KB, 46 KB, 1.5 KB) go out as separate files next to the page, fetched by `main.js` only for the
   picked rival and written into Pyodide's file system; Python checks each SHA-256 before use. Easy and
   plain `ai` use the TR-3 file already in `game.zip`. `--rival` is kept as the choice for plain `?play=ai`.
4. Tutorial: reuse `TutorialMatch`'s step list and detectors through a thin in-page room, same engine.

## Page download size
Before (measured from `python3 tools/web/build.py`, the page's own files, CDN Pyodide and Phaser excluded):
`game.zip` 355,349 B, `main.js` 11,191 B, `keys.js` 22,452 B, `online.js` 19,773 B, `ui.js` 6,504 B,
`index.html` 3,971 B, `online.html` 9,707 B, `draw.js` 3,133 B, `art/` about 316 KB on disk.
The page itself loads about 400 KB of its own files plus art. After: not built. Estimate for a
visitor who never picks Aggressive or Average: about the same plus a few KB of code. Aggressive or
Average adds about 2.88 MB, Easy adds nothing.

## Tests run
None. No code changed, so no suite result is claimed.

## Known limitations
Not built (see blocker).

## Unresolved findings
The test conflict above.

## Requested next action
Commit to review: a9c58fb on task/WEB-PARITY (no code commit; this report only)
What changed: nothing in code
How to check it: `grep -n tutorial tests/test_tut1_tutorial.py | sed -n '/hosted_static/,+3p'`
What I am unsure about: the browser time budget (measured, not pre-empting); whether Saad wants the
`play.py` assertion kept as proposed.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies once built: AI and baseline controllers
reach the seat on a new, in-browser path)

Orchestrator: ask Saad to approve the one test edit, then re-dispatch WEB-PARITY with that approval
quoted in the brief.

## Student decision required
none
