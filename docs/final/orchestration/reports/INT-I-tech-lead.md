---
handoff_id: HO-INT-I-tech-lead
task_id: INT-I
date: 2026-12-05 14:55 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-I.md@47fe817 ; proposals/INT-final-candidate.md and reports/INT-P-tech-lead.md@cea49cb ; reports/INT-P-eval.md@f1826a7 (E1 to E8)
source_branch: task/INT-I
source_commit: b98077323bfd73f5770cc1e87a7e7f4a08c4c989
reviewed_commit: n/a
verdict: n/a
scope: TR-2 weights pinned as the playable rival (RIVAL_*), three front ends load it, new tests, mode validation, rollback plan
next_action: qa Gate 1, then evaluation-specialist Gate 2 (AI seat), then orchestrator Gate 3
student_decision_required: yes (approve or reject the existing-test edit commit; keep or drop the empty-legal hunk)
---

# INT-I: tech-lead report

Status: done

## How Saad plays against TR-2 now

On this branch (`task/INT-I`) the "AI Model (trained)" mode is the TR-2 policy (scroll-run-3, SHA-256 `254690a8...6ebab`, greedy, `RIG_TRAP` masked, so the rival never sets traps). Desktop: from the project folder run `uv run --extra play python play.py --mode ai` (a bare `play.py` opens the menu; "AI Model (trained)" is the first entry); you are seat A (WASD or arrows). Local browser: `uv run python tools/web/build.py` then `python3 -m http.server 8431 --directory web/dist` and open `http://127.0.0.1:8431/?play=ai` (the page needs internet for the pinned Pyodide and Phaser CDN files; use a port other than 8000 if something already holds it). Online: `uv run --extra online python -m server --rival ai --port 8432`. I launched each of these (the web build into a scratch folder instead of `web/dist`; see "Mode validation"). Nobody has played this build by hand; "launched and ran" is all I verified.

## Work completed

1. Copied the run's `weights.json` byte for byte to `agents/rl/weights/ppo-scroll-run-3.json` (428,208 bytes). SHA-256 checked on the source before the copy, on the copy after, and by `tests/test_int_i_pin.py`: all `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`. The ppo-run-1 file and the `SHIPPED_*` pair are untouched (a test asserts it).
2. `agents/rl/policy.py`: new pair `RIVAL_WEIGHTS`, `RIVAL_SHA256`. `agents/modes.py`: `verify_rival()`; `verify_shipped()` now calls it (the server and the web build call that name, so neither needed an edit); `make_controller("ai")` defaults to the RIVAL pair. `tools/web/build.py`: `RL_FILES` bundles the TR-2 file and no longer bundles ppo-run-1; the manifest carries the TR-2 hash. `server/__main__.py` is **not edited** (no merge-conflict risk with Saad's uncommitted Cloudflare edits).
3. One behaviour hunk beyond the pin, found by the E3 parity test (flag it): in `agents/modes.py` `ModeRival._answer`, a seat whose legal list is empty is not asked (returns "no input" without calling the controller). Reason: `VersusRunner` asks only seats that have a legal input (`pop/versus_runner.py` `asking`), but the game seat called the controller with an empty list (mid-attack, knocked down). The controller then thought it had acted and its macro state drifted from the evaluated runner's: on the first tuning start, seed 0, the traces first differ at frame 276 (runner has `SWEEP` at 288, game has `LUNGE` at 276). With the hunk the game path and the runner path give identical inputs and the identical final snapshot. This is the same cause that `tests/conftest.py` `PINNED_T22` names for the skipped T22 parity tests. It changes in-game AI behaviour only in those no-legal-input frames, no `pop/` file, rule, observation or key map. To drop it: delete the `if not legal:` block in `_answer`, the test `test_the_game_seat_does_not_call_the_controller_when_it_has_no_legal_input`, and expect `test_game_path_matches_runner_path_for_the_tr2_rival` to fail at frame 276; also revert the one-line `test_wait_is_exactly_the_engine_constant` edit.
4. New tests `tests/test_int_i_pin.py` (14 plus 1 = 15 tests; committed red first in 77fc8e9, 10 failed and 4 passed before the code): pin and hashes; TR-2 loads with warnings as errors and `encoder_valid` true; encoder and macros hash prefixes `635138f621e826e9` and `70a664a12bcfe4d7`; default controller is `ppo-254690a8`, greedy (no sampler), `RIG_TRAP` masked; wrong hash and tampered file refused by the mode layer; pygame returns 2 with "hash" on stderr and writes no screenshot; the server exits 2 before serving; the web build refuses a wrong hash, bundles only TR-2, and writes the TR-2 hash to the manifest and zip; E3 game-versus-runner parity; E4 leak test.
5. `docs/final/RL_POLICY.md` status block, `agent-config.json` (three strings), `proposals/INT-I-rollback.md` (E7 order, commands).

E3 detail: the parity start is the first tuning start (`tools.rl.env.TUNING_STARTS[0]` = `arena.STARTS`), seed 0, 720 frames, scripted baseline in seat A, TR-2 in seat B. The rule was fixed in the test before running; it is not an H6 or H7 start. I did not add the proposal's 8-row expected-hash fixture (E3 b); only the parity test is CI-visible. That is a gap, listed below.

E4 detail: the test drives a `Match` for 300 ticks (normal and `neutral`) and asserts every message to the human seat carries only the label (`AI Model (trained)` or `Rival`) and none of `ppo-`, the hash or its prefix, `scroll-run`, `weights`, `sm-ppo`, `policy`, `.json`, `agents/rl`, `RIVAL_`. The web page is different by construction: the hosted build ships `game.zip` with the weights to the browser (the page runs the rival in Pyodide), and `manifest.json` carries `weights_sha256`. That is the hosted build's design, not the online server's; the E4 boundary holds for the server.

## Paths

Changed (`git diff --name-only d046f33..HEAD`): `agent-config.json`, `agents/modes.py`, `agents/rl/policy.py`, `agents/rl/weights/ppo-scroll-run-3.json`, `docs/final/RL_POLICY.md`, `docs/final/orchestration/proposals/INT-I-rollback.md`, `tools/web/build.py`, new `tests/test_int_i_pin.py`, and the seven existing tests in the separate commit below, plus this report. All are in the brief's list except the seven existing tests, which the brief provides for in one labelled commit.

Commits: 77fc8e9 (red tests), 203cddb (pin and code), 272b539 (docs, rollback), b980773 "INT-I: proposed existing-test edits (awaiting Saad)", then the report.

Existing tests needing Saad's approval (b980773; each a one-line change; `SHIPPED_*` to `RIVAL_*` unless stated):
- `tests/test_t22_modes.py` lines 44, 45, 51, 174, 207, 208, 228 and the bundle name on 206 and 207 (`ppo-run-1.json` to `ppo-scroll-run-3.json`): the mode default, the hash refusal and the bundle contents.
- `tests/test_t22_pygame.py` 130 and `tests/test_t22_server.py` 141: they patch the hash the front end must refuse.
- `tests/test_qa_T22_probes.py` 58, 112 (patched path), 242, 247, 249 (manifest and bundle).
- `tests/test_qa_T22fix1_probes.py` 269, 279, 281 (copy of the default weights and the explicit hash) and 90 (`r({}, [])` to `r({}, ["RIGHT"])`, because of the empty-legal hunk).
- `tests/test_qa_T22fix2_probes.py` 120, 122 (copy of the default weights).
- `tests/test_eval_T22fix2_boundary.py` 125: not needed to pass; it keeps a telemetry leak check looking for the hash that is now in play instead of ppo-run-1's.
Without these edits, six of the existing tests fail and one (`test_qa_T22_probes.py::test_server_start_and_web_build_refuse_a_tampered_file`) never ends, because it tampers with `SHIPPED_*` and the server now checks `RIVAL_*`, so it starts serving. My first full-suite attempt hung on exactly that test and was killed (no result).

## Acceptance criteria and evidence

| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Weights pinned with SHA checks, `SHIPPED_*` untouched, greedy, `RIG_TRAP` masked | yes | shasum before and after the copy; `test_the_tr2_file_is_a_byte_copy_with_the_recorded_hash`, `test_the_rival_pair_is_tr2_and_the_shipped_pair_is_untouched`, `test_the_ai_mode_defaults_to_tr2_greedy_with_rig_trap_masked` |
| 2 | Three front ends use the pin through `agents/modes.py`, each refuses a wrong hash | yes | the three refusal tests; server and build code unchanged beyond `RL_FILES` |
| 3 | New tests (E3 parity, E4 leak, encoder and macros hashes), failing first | yes | 77fc8e9 red run: 10 failed, 4 passed; final: 15 passed |
| 4 | Mode validation, labelled | yes, with gaps | next section |
| 5 | Rollback plan with exact commands (E7 order) | yes | `proposals/INT-I-rollback.md`. Commands not executed except the read-only Step 0 form; the `git revert` line and the `gh` lines were written but not run |
| 6 | Play instructions at the top, verified by launching | yes, launching only | section at the top |
| 7 | Full suite once, real line; scope within paths | yes | below |

## Mode validation (machine: Apple M4, 10 CPUs, macOS 26.5.2, CPython 3.13.5 via `uv run`; load average 2 to 7 on a laptop with other processes, and the full suite running concurrently during these checks; Chrome 158.0.8127.108)

- **pygame, dummy driver:** `SDL_VIDEODRIVER=dummy play.py --mode ai --scale 2 --keys A:RIGHT,A:RIGHT,A:RIGHT --screenshot ...` exited 0; I looked at the PNG: the arena, the human prince, the HUD line "you (A) vs AI Model (trained)   hearts 3".
- **pygame, real cocoa:** `play.py --mode ai --scale 2` without the dummy driver stayed running for 12 s with no error, then I sent SIGINT (the traceback in my log is that interrupt). `pygame.display.get_driver()` returned `cocoa`; `render.draw.Renderer(art="generated")` held 24 surfaces, all with `SRCALPHA`, on a 32-bit display (the convert_alpha check from the project's note). **Not done:** I did not look at the real window, press keys in it, or play a duel by hand.
- **Browser build:** built to a scratch folder (`tools/web/build.py --out`, manifest `weights_sha256` 254690a8...), served locally on port 8431 (`python3 -m http.server`), loaded in the system Chrome through Playwright 1.49.1 (`channel: chrome`; the CI smoke uses Chromium, which I did not run). My copy of `tools/web/smoke.cjs` with the mode set to `ai`: the chooser listed three modes, the page reached `ready`, held D for 2 s, frames 5 to 32, the human seat moved, canvas pixels changed, no console error. Not checked: the on-screen label by eye (the script does not read it), Firefox, Safari, a phone.
- **Pyodide per-decision latency (E5):** a scratch harness page loads Pyodide 0.27.7 from the CDN, unpacks the built `game.zip`, plays `make_game("human_vs_ai", "A", seed, "ai")` for 6 seeds (3 to 8) of 2,400 ticks each, and times `controller.decide`. 768 decisions: median 0.4 ms, p95 2.8 ms, p99 3.0 ms, max 3.5 ms. Per `g.tick()` (14,400 ticks, engine, both seats and the bridge): median 1.8 ms, p95 2.0 ms, p99 3.2 ms, max 7.1 ms. 0 policy errors, 0 fallbacks. Load time of the controller in Pyodide: 23 ms. The browser clock resolution is 0.1 ms, so the medians are rough. Desktop Chrome on this laptop only; a phone and the hosting machine are not measured. An earlier single-seed run (128 decisions, one duel ended early) gave the same shape (max 3.8 ms).
- **Online server:** `python -m server --rival ai --host 127.0.0.1 --port 8432` (never 8000 or 8765), a WebSocket client joined, sent a key and read for 20 s: 107 messages (types `hello`, `state`, `status`), 104 state messages, the only rival label `AI Model (trained)`, none of `ppo-`, `254690a8`, `scroll-run`, `weights`, `sm-ppo`, `.json`, `agents/rl` anywhere, state keys `draw, hud, outcome, rival, seat, seat_view, type`. Gap between state messages: median 91.7 ms, p99 96.7 ms, max 98.2 ms (the loop is 12 Hz = 83 ms; it was 92 ms here under the concurrent suite, which I did not investigate). One client, one room, one human. Not measured: several rooms, the 0.04 s budget under load, a remote client. Server and the http.server were stopped; I checked that ports 8431 and 8432 had no listener.

## Tests run

```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider      (tree at 1c21717, before the last test edits)
7 failed, 3449 passed, 34 skipped, 7 xfailed, 11 warnings in 846.64s (0:14:06)
```
The seven failures were `tests/test_qa_T22fix1_probes.py` (six: `test_wait_is_exactly_the_engine_constant`, five weights-cache tests) and `tests/test_qa_T22fix2_probes.py::test_weights_cache_recovers_when_the_file_is_restored`. Cause: they use the default weights (now TR-2) with a ppo-run-1 file or the empty-legal call. I edited them (now in b980773) and re-ran only those two files plus the new file:
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_qa_T22fix1_probes.py tests/test_qa_T22fix2_probes.py tests/test_int_i_pin.py
88 passed, 3 skipped in 7.57s
```
I did not run the full suite a second time (the brief says once). The final tree b980773 is therefore not covered by one clean full-suite line; the delta from 1c21717 is only those two test files. QA should run the full suite at b980773.

Scope check: `git diff --name-only d046f33..HEAD` before this report lists only the paths named under "Paths".

## Findings

- [major, found and handled] The game seat and the runner differed when a seat had no legal input (item 3 above). Evidence: first tuning start, seed 0, frame 276. Handled by the empty-legal hunk; Saad can drop it.
- [minor] `docs/final/GAME_MODES.md` (table row for `ai`: "agents/rl/weights/ppo-run-1.json") and `docs/final/WEB_BUILD.md` are now stale; they are not in the brief's write list. `CONFIGURATION.md` and `GDD.md` ("Changes since the last gate") are not updated either; the brief did not list them.
- [minor] `evaluation/controllers.py` `POLICY_VERSION` ("ppo-run-1") left unchanged on purpose: `make_shipped_policy` still builds the ppo-run-1 `SHIPPED_*` policy, so the label is correct for what it builds. The comparison and H7 runners take weights by hash. If H7 is meant to label TR-2 results through this path, that is a separate change.
- [minor] The existing-test list above is mine from a full run of this tree; a different test selection could show more.

## Known limitations

- The E3 8-row expected-hash fixture and the 80-row TR2-cmp determinism check from the proposal (section 3.2 item 5) are not built: only the one parity scenario. The brief's item list did not ask for them.
- Parity is one start, one seed, 720 frames, the TR-2 rival in seat B only. It is not strength evidence.
- Latency: desktop Chrome and desktop CPython on a loaded laptop only; the online budget (0.04 s) was not stressed.
- Real cocoa: launched, not played.
- No human has played TR-2; no H7; no training; no paid calls; PR #46 not merged; no push.
- Rollback commands for Steps 2 and 3 were not executed.

## Unresolved findings

None open for the Tech Lead beyond the stale docs and the dropped-hunk option above.

## Requested next action

Commit to review: b98077323bfd73f5770cc1e87a7e7f4a08c4c989 on task/INT-I (the report commit follows it and holds only this file).
What changed: the playable AI mode now loads the TR-2 weights by SHA-256 in pygame, the hosted build and the server; ppo-run-1 stays as the legacy `SHIPPED_*` pair and is no longer bundled in the page; the game seat no longer asks its controller when it has no legal input, so game and runner agree; new tests; a rollback plan.
How to check it: `git diff d046f33..b980773 --stat`; `uv run --extra train --extra online --extra play pytest -q tests/test_int_i_pin.py`; the full suite at b980773; `shasum -a 256 agents/rl/weights/ppo-scroll-run-3.json`; `uv run --extra play python play.py --mode ai`; for the leak test also `tests/test_t22_server.py` and `tests/test_server_ws.py`. Try the E3 parity without the empty-legal hunk to see the frame-276 divergence.
What I am unsure about: whether Saad accepts the empty-legal hunk as in scope (it is AI-seat plumbing, not a rule); whether the first-tuning-start parity is wide enough for Gate 2; the 92 ms server message gap under load; the seven stale-doc and test lines I could not edit.
Touches the knowledge boundary or AI seat: yes (the AI seat's weights and one change in how the seat is asked), so Gate 2 applies. The observation, legal list, encoder and macro executor are unchanged (hash prefixes asserted).

## Student decision required

Saad decides: (1) approve or reject commit b980773 (existing-test edits); (2) keep or drop the empty-legal hunk in `agents/modes.py`; (3) whether the stale `GAME_MODES.md`, `WEB_BUILD.md`, `CONFIGURATION.md` and `GDD.md` text is fixed by another task. Not answered here.
