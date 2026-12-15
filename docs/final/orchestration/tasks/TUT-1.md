# TUT-1: Web tutorial mode (guided practice room) for Tech Lead

Base: origin/main @ d9347c5. Branch: task/TUT-1 (own worktree). Gates: QA (Gate 1),
Evaluation Specialist (Gate 2: adds a solo scenario/room and a server mode a seat plays in), then orchestrator Gate 3.

Source: Noah's recommendation #2, docs/final/playtest/COLD_START_NOTES.md.
Saad's decisions (2026-12-15, answered in the orchestrator session):
- Platform: **web only** (hosted build). No play.py changes.
- Format: **guided practice room**. Solo, step-by-step lessons in a safe room. Each step shows a
  prompt and advances only when the player actually performs the move. No rival seat, or an idle one.
- Coverage: **every control in `CONTROLS` (web/keys.js)**. Each row gets a lesson step: movement, hop,
  careful step, climb, strike/block, dive kick, pickup, disguise, traps, and so on, read from the
  table, not hard-coded twice. Close with a short rules recap (hearts, suspicion, how to win).
- Entry: a **"Tutorial" button on the main menu**, plus a link from the Controls panel. Optional and skippable.

Requirements:
- Same engine, same `engine.step`, and the same key mapping (web/bridge.py KEY_MAP). No tutorial-only physics.
- The server owns the only GameState. The client sends input intents and gets only its own seat's observation.
  Step completion is detected **server-side** from engine events or state, never reported by the client.
- The tutorial room is our own layout (never an original level layout). Any rule-relevant addition
  gets a docs/RULE_SOURCE_MAP.md row (label `design`), with a failing test first.
- Do not change rules, tuning or balance numbers. If a lesson needs one changed, stop and report it.
- Write tests first: every CONTROLS row maps to a lesson step (adding a control without a step fails);
  each step's completion detector; no hidden-information leak in tutorial messages.
- Do not edit existing tests' assertions, README.md, Saad-voiced files, the frozen midterm suite,
  pyproject.toml or uv.lock (no new dependencies).
- Run `uv run pytest -q` and report the real result line.
- Commit `docs/final/orchestration/reports/TUT-1-tech-lead.md` (the handoff to QA): what changed,
  locators, tests, and how to try it in the browser. Push the branch. Do not merge, and do not open a PR into main.
