---
handoff_id: HO-RC2-SMOKE-tech-lead
task_id: RC2-SMOKE
date: 2026-12-06
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC2-SMOKE.md@945e649; docs/final/orchestration/reports/PT-1-INT-qa.md@44f5d68
source_branch: task/RC2-SMOKE
source_commit: b3f84ac140ae0e316367a2cdec561deb09fb823e
reviewed_commit: n/a
verdict: n/a
scope: real-browser smoke of PT-1, PT-2 and PT-3 together on the hosted page, plus a visibility recording; no gameplay code changed
next_action: QA reads the observed/not-observed lists; orchestrator decides what goes to Saad
student_decision_required: no
---

# RC2-SMOKE: tech-lead report

Status: done (one observation for Saad's attention, see Findings)

## Work completed
Built `web/dist` with `uv run python tools/web/build.py` at b3f84ac (the merged PT-1 head, branch base as the brief says; main's 945e649 is only orchestration records on top). Served it with `python3 -m http.server 51877 --bind 127.0.0.1` (not 8000/8765/8431), drove the page "Human vs Human" (`?play=human&seed=3`) in real headless Chromium (Chrome for Testing 1255 binary from the local Playwright cache, driven by `playwright@1.49.1`, the version pinned in `web/versions.json`, installed in the scratchpad). Pyodide 0.27.7 and Phaser 3.88.2 loaded from the pinned CDN URLs; status reached `ready`, no console or page errors in any of the three runs. The server was stopped afterwards (port checked empty).

Determinism: the driver (outside git) presses R (same seed, frames 0), then a MutationObserver on `#frames` sets the held keys for the next tick right after each tick, and copies the canvas and the HUD text each tick. The page's own 12 ticks/s clock is untouched; inputs are tick-exact. The frame sequence was checked contiguous (1..N) in all runs. The same key schedules run in CPython on the same `WebGame` gave the same hearts and positions as the browser HUD.

## Paths
Repository: this report only. Everything else is in the scratchpad `/private/tmp/claude-501/s/244113509349/scratchpad/` (outside git): driver `drive.cjs`, helpers `h.py`, `e*.py`, `mk.py`, and `out/`.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Real browser (or report the blocker) | met | headless Chromium via Playwright, page `ready`, no errors |
| 2 | PT-3 opponent hearts | met | blue hearts bottom right of each panel; HUD text `rival hearts 3/3`; after a landed lunge the attacker's panel shows 2 blue hearts and `rival hearts 2/3` (tick 73 of the control run) |
| 3 | PT-1 0.45 shading of the unseen column | met | one darkened column at the far right of each panel in every captured frame (the observer's column + 4 sight; the window is 10 wide, so only the fifth column to the right is unseen). Shading is dark but tiles stay readable |
| 4 | PT-1 exit extrapolation | partly (see Findings) | rival leaves sight by a running flip: one drawn flight frame, then nothing |
| 5 | PT-2 jump-over | met in one scenario | see below |
| 6 | Recording, observer stationary | met | `rc2-visibility.gif`, below |
| 7 | Screenshots of hearts and shading | met | `page-end.png` per run, contact sheets |

PT-2 jump-over (seed 3, A armed and facing B who is adjacent, B unarmed): B jumps left (JUMP_LEFT) at tick 69, A lunges 5 ticks later (tick 74, a lunge active on flip frames 7+). Result in the browser: B flies over A, lands behind, A's panel stays `rival hearts 3/3`. Control, same setup but A lunges 1 tick after the jump (a take-off frame): B is hit, `rival hearts 2/3` from tick 73. Both match the CPython run of the same schedule.

Visibility recording (`visibility` scenario; A stationary and unarmed from tick 57, B scripted): ticks 57-64 B steps left, 65-72 turns and runs right, 73-84 B run-jumps right from column 7 (in A's window columns), ticks 85-106 B is out of sight, ticks 107-114 B run-jumps back in from the right and lands at column 5, then stands next to A.
- Exit (ticks 73-85): B visible running (73-76); tick 77 one flight frame drawn at the right edge; ticks 78-84 nothing drawn though the engine still has the flip in flight; B absent from 85.
- Entry (ticks 107-114): B appears flying in from the unseen right edge at tick 107 and is drawn the whole arc to landing at col 5.

## Tests run
```
uv run pytest -q -p no:cacheprovider tests/test_web_bridge.py tests/test_pt2_jump_over_opponent.py tests/test_pt2_fix_window.py
99 passed in 1.26s
node --check web/main.js   (ok)
```
Targeted only, as instructed; the full suite was not run (no code changed).

## Findings
1. [minor, for Saad to judge, not a defect proof] Exit extrapolation is barely visible from the last in-sight columns. A rival that takes off from column 7 (or 8) of the observer's window shows one flight frame (column 7 take-off; zero frames from column 8, where the very first flight frame is already cut) and then vanishes, because the draw list drops the figure once its sprite passes the far edge of the last sight column (`render/draw_list.py` clip, `render/versus_view.py` `_exit_target`). Reproduced in the engine draw list (CPython, same schedule) as well as the browser, so it is not a browser artifact. It is not "hopping in place" (the PT-1 complaint), but a player will see the rival simply disappear mid-jump. The entry direction is fully visible. Whether this is the intended outcome of "#228 O1" is Saad's and QA's call; I changed nothing.
2. [note] Only one unseen column exists on screen because the window re-centres on the observer: figure sight is 4 columns each way of the observer's column (4), and the 10-wide window then has 4 columns to the left and 5 to the right, so only the far-right column is shaded. This is consistent with `render/draw_list.py` `unseen_columns`; it is what the shading does, not a defect.
3. [note] In this arena at seed 3 both rivals fall into the same room near the start (the room ids are opaque; "different rooms" in `pop/arena.py` comments is the unscrambled annotation). The scenario relies on that, so it will not transfer to other seeds.

## Known limitations
- Observed: one seed (3), one arena region, local two-player page, headless Chromium (Chrome for Testing 1255 on macOS arm64) with Playwright 1.49.1 (not its own matching browser build). Pyodide/Phaser from the CDN.
- Not observed: the AI and baseline modes of the page, the online page, any non-desktop-Chromium browser (Firefox, Safari, mobile), real-time input by a human, performance or frame pacing under load, sound (none), a rival leaving sight by a standing flip, a rival leaving by stairs or rooms.
- Pictures were taken from the page's own canvas (`toDataURL`) at the end of each tick, plus one full-page screenshot per run. No Playwright video was recorded (the cached ffmpeg is the video-only build); the GIFs are built from the per-tick canvas frames at 83 ms per frame (12 ticks/s), 2x scale.
- The 12 ticks/s catch-up path (`MAX_CATCH_UP`) was not exercised; the frame counter was contiguous, so no tick was skipped.

## Unresolved findings
Finding 1 above, awaiting QA/Saad judgement.

## Requested next action
Commit to review: `b3f84ac` plus this report on `task/RC2-SMOKE` (no code change)
What changed: nothing in the product; this is an evidence task.
How to check it: `uv run python tools/web/build.py`; serve `web/dist` on a free port; open `/?play=human&seed=3`; press R; replay the schedules in `scratchpad/drive.cjs` (`visibility`, `jumpover`, `control`), or `python3 -m http.server <port> --directory web/dist` and run `node drive.cjs <scenario> http://127.0.0.1:<port>/?play=human&seed=3 <outdir>` with `NODE_PATH` set to a Playwright install.
What I am unsure about: whether one-frame exit visibility meets Saad's "visibly leaves" intent (Finding 1); whether the Chrome for Testing build versus Playwright 1.49.1 pairing hides any page difference.
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

Media (outside git, SHA-256), all under `/private/tmp/claude-501/s/244113509349/scratchpad/out/`:
| File | SHA-256 | What |
| --- | --- | --- |
| `rc2-visibility.gif` | 9c98b43d06c742de715e8cc7b93a987f3b5f30eca754862940a7fb664219e3ce | both panels, ticks 1-128, 2x |
| `rc2-visibility-A-panel.gif` | c2a40bde07a9adefcfeaac84569afb8b42c1a9da7fafec01802465f732ff891e | observer panel only, ticks 70-120, 3x |
| `rc2-jumpover.gif` | ff2232f10bd252eaf74798021d2f37fa8717516986e0174d496c025fdc492283 | jump-over, ticks 56-90 |
| `rc2-control.gif` | 7231c20f554bf1ee20374b5e9aa72d6d02e569a8b8a074abe27ecf6b97cf2e2b | control: early lunge hits, ticks 56-89 |
| `sheet_exit.png` | 09a9281043fe63c42e7d1869ab0eb1f26595a01ffe2b9233683aa0539000edd6 | observer panel, ticks 75-90 |
| `sheet_entry.png` | 8ec521bb776aa048ab33949840cb9c527bf4b7cb0570efa461d9cfea0a168103 | observer panel, ticks 104-119 |
| `sheet_jumpover.png` | fca1476801312b85271b3c2933e255370b1f7539c469f00cade2f119086535cf | ticks 66-81 |
| `sheet_control.png` | 96e97aa62cce5efe23975c23f2d172bda254b801782be6c56977b44a0192fd07 | ticks 66-81 (hearts 3 to 2 at 73) |
| `visibility/page-end.png` | 3f2b9e77a412f4492511aade93caeda1e18e73624208ebfd16631ed71e77712e | full page, hearts and shading |
| `jumpover/page-end.png` | 3d830976a230c11df8dfb061a42295ae8af637dd60b19c86c6a1510f67595047 | full page |
| `control/page-end.png` | 1d992dbf442f0731d803c2e621941d31c54aaa70630732113b83b71f5daa34d4 | full page |

## Student decision required
none
