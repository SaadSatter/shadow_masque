---
handoff_id: HO-T28-fix4-qa
task_id: T28-fix4
date: 2026-11-30
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T28-fix4-tech-lead.md@a1ff8c1 (brief docs/final/orchestration/tasks/T28-fix4.md@21ce102)
source_branch: gate/T28-fix4-qa
source_commit: 4e7239d
reviewed_commit: a1ff8c1 (task/T28-fix4 code at ad005a6)
verdict: ACCEPT WITH NOTES
---

# T28-fix4: QA report (Gate 1)

Status: done. Browser checks below are **automated headless runs, not playtests**.

## Work completed
1. Read the Tech Lead report and diff `d35c2ca..a1ff8c1`; scope is the brief's permitted paths (agents/macros.py, agents/versus_baseline.py, three docs, MACROS.md, three new tests, the proposal, the report). No `agents/rl/**`, `pop/**`, `server/**`, `web/**` change.
2. Checked the four dispatch points (a to d) independently.
3. Applied the timing-test old to new (commit `4e7239d`, `tests/test_qa_T22_probes.py`), keeping `_assert_own_seat`.
4. Full suite on a clean committed tree; automated browser checks against a build of this branch.

## Paths
- `tests/test_qa_T22_probes.py` (the one edit, brief-authorised: old to new below)
- this report. Browser scripts and raw captures were kept in a scratch directory outside the repo (not committed; commands reproduced below).

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Thrown sword at a disguised rival and a guard looks identical to the thrower, gaps 2-8 | Met, with the Tech Lead's re-scoping | Independent: see (a). `tests/test_t28_fix4_sword.py` 14 pass, 1 skip. Browser: same-cell disguised rival vs guard gives byte-identical `figures` and identical draw list to seat B (below). The guard that sees B and walks is the guard acting, not a sword rule |
| 2 | `SIGHT = 4`, MACROS.md consistent, five competence tests pass | Met, with the margin (note N1) | Diff read; `tests/test_t28_fix4_sight.py` passes; the five named tests pass in the full run. `agents/rl/encoder.py` stays 5 (d) |
| 3 | Timing test explained, deterministic version | Met | (c): applied, 3 params pass 4 of 4 runs; Tech Lead's analysis agrees with the code |
| 4 | Docs follow #154-#161, branch-marked | Met | VERSUS_SPEC branch note and rows, GDD two sentences, rule-map R-V13/R-V14, all marked `experiment/scroll` with `main` text kept. Read, not rewritten |
| 5 | Retrain proposal written, not executed | Met (existence); soundness is Gate 2 | `docs/final/orchestration/proposals/T28-retrain.md` exists; no training was run by me |
| 6 | Browser checks | Met (automated) | below |

## (a) Sword tell, independently
`PYTHONPATH=. uv run python evaluation/t28fix3/n1_sword_tell.py`: frames where B's `swords` differ are 0 at gaps 2, 3, 5, 6, 7, 8 and 38 at gap 4. A second probe (cell positions after the 40 wait frames):

```
gap 4: guard post col 3 (walked from 4), disguised rival col 4
gap 5: guard col 5 (stayed), disguised rival col 5
B sheathed, idle 40 frames:  gap 4 guard 4 -> 3 and armed True;  gap 5 guard stays, not in B's figures
```
So the Tech Lead's attribution holds: at gap 4 the guard is inside its own sight (4), draws and steps, so the throw lands one cell earlier. At gap 5 and beyond the target is the same cell and the observations match. No sword-landing rule differs between guards and disguised rivals.

Is an exploitable tell left? Yes, one, but it is the designed one and not new: a real guard facing B inside 4 columns draws within 3 frames (R-V15); a disguised rival does not. B sees both within 4 columns (symmetric rule, #161), so a thrown sword at gap 4 shows a drawn, stepping guard against a still, sheathed rival. A human sees that without any throw (the baseline already uses it as its NOREACT tell). Facing away, the two are identical (browser run below). I rate it minor, for Gate 2 to weigh against the design intent; it is not a leak of hidden state.

The 6 xfails are unchanged (the gap-4 strict xfail stays an xfail; I did not rewrite it).

## (b) AVOID_MARGIN
Read the diff: `FieldView` avoids `SIGHT + AVOID_MARGIN` cells (5) on a guard's row; the assumed sight in `_in_sight`, tells and `SIGHT` is 4. This reproduces the sight-5 planned paths exactly, so the baseline plans exactly as before and only its model of the guard changed in the tell code. It is a conservative planning choice, harmless to hidden information (a guard's sight is a published rule) but it is not the "4 columns" of the brief in the path cost, and the Tech Lead did not find why margin 0 breaks five tests. I did not investigate either: I note it as N1. Gate 2 should say whether baseline results at "sight 4" are fair labelling given the 5-cell avoidance.

## (c) Timing test, old to new
Old (`tests/test_qa_T22_probes.py`, `test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent[ai|baseline]`): policy `time.sleep(0.30)`, assert `max(advance()) < 0.15`.
New (same test name, same file, commit `4e7239d`): the policy blocks on a `threading.Event`; the test asserts `advance()` has returned while the policy is provably still blocked (`started` set, `release` and `finished` not set), `rival.slow` rose, five more ticks do not finish it, then releases it and checks the late answer is dropped, the fallbacks are `source: fallback`, seat B, reason `slow_answer_replaced_by_wait`, and no fallback word reaches seat A's wire. `_assert_own_seat` is kept and runs on every real and blocked call; because an assertion in the worker thread would be swallowed as a policy error, the helper's failures are collected and asserted on the main thread. No wall-clock assertion remains (a 10 s safety timeout only ends a hung run).
Evidence: 3 params pass in 0.5 s, run 4 times. If `advance()` waited for the policy, `started` would be set but the policy would never be released until the 10 s timeout, so the test would fail, not pass. I did not run that mutation.
Tech Lead's `tests/test_t28_fix4_timing.py` (2 params) stays as well; the two overlap.

## (d) `agents/rl/encoder.py`
`SIGHT = 5` at line 29, used at line 123 for the "a guard can see me" feature of the shipped PPO. Correctly untouched (the weights were trained with it; changing it changes the input meaning). The engine now shows figures and guards see only within 4, so the feature is one column wider than the rule: conservative, and it is the item the retrain proposal lists. Note N2.

## Automated browser checks (headless Chromium, not playtests)
Setup: this branch's code (`gate/T28-fix4-qa`, same code as `task/T28-fix4` ad005a6), the real web build and real `server.app.OnlineServer`. Playwright 1.57 from a scratch directory (not installed into the project) driving the cached Chromium 1243, two independent browser contexts, one per seat, over the real WebSocket. The Pyodide and Phaser CDN files were fetched from the internet. For scenarios needing chosen start cells I ran the same `OnlineServer` and page from a scratch script that only supplies a custom starting `VersusEpisode` (no production code modified). Each seat's every received WebSocket `state` message was captured and analysed. Absolute cell = `view.left/top` plus window cell.

| Check | Result |
| --- | --- |
| Camera continuity across a former room seam | Seat A ran right from absolute col 16 to 28 across the seam at col 20: `view.left` moved 1 per message, never more, A's absolute column 1 per message (81 messages). Window clamps at the world's right edge at `left = 20` |
| Independent cameras | While A moved from `left` 12 to 20, B's `view` stayed `{left 0, top 3}` for every message and B saw no figure |
| 4 columns / 1 row mutual visibility | `vis` (same row, B walks from 7 to 1 columns away), `vis_dy1`, `vis_dy2`: 122 message pairs, 0 mismatches against "visible iff dx <= 4 and dy <= 1", both seats, switching on at dx = 4 on the same tick for both. dy = 1 visible, dy = 2 not |
| Disguised rival vs guard | Same cell, same facing (facing away from B, so the guard does not react): B's `figures` is byte-identical and the draw lists are identical (175 entries each). A first attempt put the guard in sight of B: the guard drew and attacked, the disguised rival stood still. That is the R-V15 reaction tell above; it also killed B in that run, so the guard is not a passive stand-in |
| Sword throw, land, retrieve | B drew and threw along a row: flying sword seen by B within 4 columns, then not seen (landed beyond B's window), seen again as B walked in, B stood on the cell, pressed down, `took_sword` motion, `armed` became true, sword gone. A, out of range, never saw it. A nearer duel: both seats saw the flight, the landed sword appeared in A's window and A lost a heart. Rule check over every message: flying swords only within 4 columns and 1 row of the receiving seat, landed ones only inside the 10 x 3 window: 0 violations |
| Trap placement and visibility | There is **no human key for RIG** in the page or `play.py` (`seat_input` has none), so a human cannot place a trap from the keyboard; I injected `RIG` into the engine from the scratch server (not through the browser). A's payload then had `my_traps = [{row 1, col 5, kind loose}]`; B's `my_traps` stayed empty, B's tiles never changed, A's own tile grid did not change either (own trap is an overlay). Whether trap placement should be human-reachable is a design question (N3) |
| Combat at viewport and world edges | Both rivals drawn, lunging, at the world's left edge (`left` 0, columns 1 and 4) and right edge (`left` 20, columns 24 and 28): visible both ways every tick, every figure inside the 10 x 3 window, `lunge` and `drew` motions arrive, no hit landed in 6 exchanges each side (parried or out of reach; not a defect claim) |
| Leakage in client payloads | Scanned the captured payloads of eight runs (all keys, recursively): no key named seed, owner, rigged_by, trap_owner, rng, token, layout, arena, world, rooms, posts, script, identity, fallback, weights. `disguised` appears only inside each seat's own `me`. `view` is exactly `{left, top}` in every message. Top-level keys: `type, seat, seat_view, draw, hud, outcome`. `room` is an opaque hash of the room number (existing behaviour; vestigial next to `view`) |
| Leakage in the served bundle | The two-seat server answers 200 for `online.js`, `manifest.json`, art, `keys.js`, `ui.js`, `draw.js` and 404 for `game.zip`, `main.js`, `art.json`. None of the served text names the arena layout, trap ownership or guard posts. The hosted static page (Pyodide) holds the engine by design (#12) and was not part of this check |
| Official smoke (`tools/web/smoke.cjs`) | Passes against a static server of the build: `frames 1 -> 28`, position room-8c0174/1/2 to room-0e0f0e/1/4 (D reached the engine), no console errors |
| Local two-player page | `?play=human` reaches `ready`, no console or page errors, both panels draw, both seats move |

Browser console and page errors across all runs: none.

## Tests run
```
git status: clean (committed 4e7239d) before each run
uv run --frozen --all-extras pytest -q -rfs      (run 2, tree 4e7239d, machine also running my browsers)
1 failed, 2471 passed, 33 skipped, 6 xfailed, 2 warnings in 989.86s (0:16:29)
  FAILED tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back  (assert time.time() - t0 < 60: 79.6 s under load)
uv run --frozen --all-extras pytest -q tests/test_rl_train.py   (alone; first try, machine still busy)
1 failed, 7 passed in 91.57s
uv run --frozen --all-extras pytest -q tests/test_rl_train.py   (alone, quiet machine)
8 passed in 57.87s     (smoke test 38.5 s)
uv run --frozen --all-extras pytest -q -rfs      (run 3, tree 4e7239d, nothing else running)
2472 passed, 33 skipped, 6 xfailed, 2 warnings in 520.56s (0:08:40)
```
The one failure is a wall-clock bound, `time.time() - t0 < 60`, on a training smoke test that is itself bounded by `total_seconds=40`. Same file at the base (d35c2ca, via `git archive`) 8 passed, smoke test 39.9 s; at this head quiet, 38.5 s. So it is load sensitivity, not a regression from the margin, but it is the same class as the item-3 test: finding N4.

## Findings
Reproduced:
- [minor] N1. `agents/macros.py:43-47` `AVOID_MARGIN = 1`: the avoidance cost still uses 5 cells, so the baseline is "sight 4" only in its tell logic. Cause of the five failures at margin 0 unexplained. Repro: set `AVOID_MARGIN = 0` and run the five tests the Tech Lead names (I did not). Expected: baseline plans with the published rule; actual: with a margin that reproduces the old paths.
- [minor] N4. `tests/test_rl_train.py:76` `assert time.time() - t0 < 60`: fails (79.6 s, 91.6 s) while another heavy process runs, passes at 38 to 40 s when quiet, same at base. Repro: run the file while a browser or second pytest is running. Expected deterministic or generous bound for a 40 s-budget run; actual a load-dependent failure. Not modified (existing test); the brief's item 3 logic applies.
- [minor] N5 (design residue of a): a guard facing B inside 4 columns draws and steps; a disguised rival does not. Reproduced in the browser (guard drew, attacked and killed B; disguised rival stood still).

Observations, not defects of this task:
- [note] N2. `agents/rl/encoder.py:29,123` `SIGHT = 5` is one column wider than the rule for the shipped rival. Proposed in the retrain diff, left alone correctly.
- [note] N3. No human key places a trap in the web page or `play.py`; the browser trap check had to inject `RIG` into the engine. Decide whether human trap placement is wanted.
- [note] The `room` string in `seat_view` is a hash of the seat's own room number; harmless, vestigial.

Unverified: nothing about baseline competence at sight 4 (Gate 2), nor the proposal's numbers.

## Known limitations / Not checked
- Not a playtest. No human tested feel, readability or the rendering of the new window; screenshots were looked at only for sanity (A and B panels draw, window scrolls, figures drawn in range).
- Chromium only (the Playwright-bundled build, headless); no Safari or Firefox, no CDN-failure test.
- The hosted Pyodide page was checked only by the official smoke and the local-human page, not for camera continuity in Pyodide (same `render/draw_list.py` and engine).
- `AVOID_MARGIN` cause not investigated. The retrain proposal was not reviewed (Gate 2). No mutation run for the timing test. No H6, no training, no paid calls.
- `tests/test_web_build.py:122` skips: PIL not installed.

## Launch commands for Saad's own playtest
From a checkout of `task/T28-fix4` (`git switch task/T28-fix4`, code ad005a6; this QA branch has the same code plus the one test edit). Both need internet (Phaser and Pyodide load from a CDN).

Local, one person, one keyboard (static page, human vs AI or baseline):
```sh
uv run python tools/web/build.py                 # writes web/dist/
cd web/dist && python3 -m http.server 8000
# open http://localhost:8000/  then pick AI Model, Baseline or Human vs Human
# http://localhost:8000/?play=baseline   (add &label=neutral for a blind session)
```
Two seats (authoritative server, one browser per rival):
```sh
uv run python -m server --host 127.0.0.1 --port 8765          # two tabs/windows on this machine
# open http://127.0.0.1:8765/ in two windows: Human vs Human -> Create room in one, Join with the 4-letter code in the other
uv run python -m server --port 8765                            # across the LAN: it prints the "Players open" URL for the other machine
uv run python -m server --rival baseline                       # or --rival ai: a one-click private match against that rival
# add --playtest to write telemetry logs (docs/final/playtest/TELEMETRY.md)
```
Keys: seat A WASD with F attack, G draw, T take; seat B arrows with `.`, `/`, `'`. Online either set drives your own seat. Up plus attack throws; down kneels to pick up a sword or take a uniform.

## Unresolved findings
N1, N4, N5 (minor), N2, N3 (notes).

## Requested next action
Evaluation Specialist (Gate 2): read this report at its commit, the Tech Lead report (a1ff8c1), `evaluation/t28fix3/n1_sword_tell.py`, and decide on N1 (is a margin-5 avoidance fair labelling for "baseline at sight 4") and N5. Review `proposals/T28-retrain.md`. Orchestrator: owns N4 (a wall-clock bound in `tests/test_rl_train.py`) and N3.

## Student decision required
none from QA. N3 (should a human be able to place traps) is a design question for Saad; I do not answer it.
