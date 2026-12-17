# WEB-PARITY: bring the browser-only (GitHub Pages) page up to date with the online lobby

Branch: task/WEB-PARITY from main @ 24a0452 (after PR #106).
Worker: Tech Lead. Gates: QA (Gate 1), Evaluation Specialist (Gate 2: AI and baseline controllers delivered
on a new path, in-browser), then orchestrator (Gate 3).

Saad's request (2026-12-16, quoted): "Why does that github site look this [...] but the cloudflare looks
properly like this [...], also the github site so far is not letting me pick baselines or AI models".
Offered three options; Saad chose: "1. bring the browser-only page up to date".

Current state:
- https://saadsatter.github.io/shadow_masque/ serves `web/index.html` + `web/main.js` (Pyodide, engine in the
  browser, built by `tools/web/build.py`). Plain link-style mode buttons, no Tutorial, "AI Model" is one
  rival baked in at build time, "Baseline" is only Default.
- The server lobby (`web/online.html`, `web/online.js`, `server/`) has the stone-button styling, CONTROLS
  button, Tutorial, Baseline picker (Default + Hunter/Skirmisher/Disarmer, `server/baseline_trio.py`) and AI
  picker (Aggressive = TR-4 Pressure, Average = TR-4 Tactics, Easy = TR-3, `server/ai_trio.py`).

Build (browser-only page, no server):
- Same look as the online lobby: stone buttons, "Pick a game mode", CONTROLS button. Reuse the existing art
  and CSS; do not invent new art.
- Modes: AI Model (trained) opens the Aggressive / Average / Easy choice; Baseline (scripted) opens the same
  baseline choice as the lobby; Human vs Human (local two-seat, as today); Tutorial (the guided practice
  room, running in the browser).
- Each choice uses the same controller code and the same pinned weights (SHA-256 checked) as the server,
  pure-Python inference, the same 0.04 s budget where applicable, labelled fallbacks
  (`"source": "fallback"`). Seats see only their own observation; nothing new leaks to the page.
- Weights: tr4-run-1.json is about 2.8 MB, tr3 about 0.45 MB, the rest small. Load a rival's files only
  when that rival is picked (lazy load), not all up front. Report the page's download size before and after.
- Keep the `?mode=ai&rival=idle|random` test links and the online-play link working. Keep the
  `--rival` build option working or replace it with a clear equivalent, and say which.
- Do not change `agents/`, `pop/`, TR-3 pins, the frozen evaluation set or existing tests. If a pin or an
  existing test blocks you, stop and report it (as BL3 and SPK-DEATH did); Saad approves test edits.
- No training, no H6/H7 runs, no performance claims.
- Tests first: a build test that the zip/page contains the picker, the baseline trio and the tutorial;
  browser-side JS tests in the existing `web/*.test.js` style; the web smoke (Playwright) workflow should
  still pass. Run the full suite on a clean tree
  (`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`), wait for it to
  finish, then commit `docs/final/orchestration/reports/WEB-PARITY-tech-lead.md` and push (no force).
- Do not deploy. Pages deploys only when Saad merges to main.

## Saad's decisions after the tech-lead's blocker report (2026-12-16)

- Test edit, quoted answer: "Yes, edit the test". In `tests/test_tut1_tutorial.py`, drop the `index.html`
  and `main.js` assertions, keep the `play.py` assertion, rename the test to
  `test_play_py_is_untouched_by_the_tutorial`. No other existing test edits are approved.
- Browser AI time limit, quoted answer: "Yes, that's fine". In the browser, a move that takes over 0.04 s is
  finished and then replaced by a labelled WAIT fallback (`"source": "fallback"`); no pre-emption.
- AI3 pin test, quoted answer (2026-12-16): "Yes, move its base". In `tests/test_ai3_difficulty.py`, change
  `test_frozen_files_and_existing_tests_are_unchanged` to compare against `24a0452` (main after PR #106)
  instead of `d0c6623`. No other change to that test.
- AI3 pin test, second decision (2026-12-16). The 24a0452 base still failed, because the test counts this
  task's own approved edits as violations. Saad's quoted choice: "Allow the approved edits (Recommended)".
  Keep the guard and its 24a0452 base, and list exactly these as allowed changes: `tools/web/build.py`,
  `tests/test_tut1_tutorial.py`, `tests/test_ai3_difficulty.py`. Nothing else is exempted.
