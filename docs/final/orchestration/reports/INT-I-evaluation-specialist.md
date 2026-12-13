---
handoff_id: HO-INT-I-evaluation-specialist
task_id: INT-I
date: 2026-12-05 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/INT-I-qa.md@87a3b11 (gate/INT-I-qa); docs/final/orchestration/reports/INT-I-tech-lead.md@84842a8; docs/final/orchestration/tasks/INT-I-eval.md@7c0d021; INT-P Gate 2 E1-E8@f1826a7 (read from the QA/TL citations and the brief)
source_branch: gate/INT-I-eval
source_commit: 87a3b11 (plus tests/test_eval_int_i_parity.py and this report)
reviewed_commit: 87a3b11
verdict: ACCEPT WITH NOTES
---

# INT-I: evaluation-specialist report (Gate 2)

Status: done

## Work completed
Checked the pin, the front-end path, the empty-legal hunk, hidden information, fallback labelling and the skipped T22 parity tests, with targeted tests only (no suite, no training, no held-out data, no `run_h7`, no paid call). Extended game-versus-runner parity from one start to four starts x both seats. No Gate 2 defect is routed to the Bug Fix Agent.

## Paths
New: `tests/test_eval_int_i_parity.py` (12 tests), this report. Nothing else changed. The `PINNED_T22` skips and every existing test are untouched.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Weights pin equals the TR-2 evaluated artefact | yes | `shasum -a 256 agents/rl/weights/ppo-scroll-run-3.json` = `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`, equal to the INT-P/TR-2 value; `tests/test_int_i_pin.py` (15) passes, incl. byte count 428,208, `encoder_valid`, encoder/macros hash prefixes `635138f621e826e9` / `70a664a12bcfe4d7` |
| 2 | Greedy, RIG_TRAP masked | yes | pin test (sampler None, mask); my parity matrix asserts `sampler is None` and no input containing "TRAP" in 8 duels |
| 3 | Empty-legal hunk: game path == evaluated runner path, >=4 starts x both seats, <=10 min | yes | rule fixed before running: first four `TUNING_STARTS` pairs, seed = pair index, TR-2 in seat A then seat B vs the scripted baseline, 3600 frames (also ran at 720). Inputs (WAIT filtered from both, as the existing tests do) and whole final snapshot equal in all 8; 0 policy errors, 0 fallbacks. Wall time about 2 s |
| 4 | E4 hidden information | yes for server, by design not for hosted | below |
| 5 | Fallback labelled | yes | below |
| 6 | PINNED_T22 skipped tests now pass? | no | below |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider -s tests/test_eval_int_i_parity.py tests/test_int_i_pin.py
27 passed in 2.65s   (parity file at 720 frames, before I raised it to 3600)
uv run ... pytest -q -p no:cacheprovider -s tests/test_eval_int_i_parity.py
12 passed in 1.67s   (3600 frames, the committed form)
PYTHONPATH=<scratch plugin removing only the "T28 line" skip markers> uv run ... pytest -q -p unskip_plug tests/test_eval_T22_parity.py tests/test_eval_T22fix2_boundary.py::test_game_hook_equals_runner_after_the_merge tests/test_qa_T22fix1_probes.py::test_game_path_matches_runner_path_on_other_seeds tests/test_t22fix1_modes.py::test_game_path_equals_runner_path_for_the_shipped_rival_wait_included
15 failed in 1.25s
```
No full suite run by me; I rely on QA's 3456 passed / 34 skipped / 7 xfailed at 84842a8 plus its probes.

## Findings

**Non-vacuity of the hunk (note, N1).** Empty-legal decision ticks at 3600 frames: start 0 seats A and B 136 each, start 2 two each, starts 1 and 3 zero (at 720 frames only start 2 had any). The hunk is exercised, but by two of four starts; parity on the other two shows no regression, not that the hunk mattered there.

**PINNED_T22 skipped tests (note, N2, answers the brief).** Un-skipped by a scratch plugin (not committed, tests not edited): all 15 parametrised cases still fail. They are written for the legacy `SHIPPED_*` rival (ppo-run-1): `_runner` loads `SHIPPED_WEIGHTS` while `modes.make_seat_rival("ai")` now defaults to TR-2, so the two sides are different policies (e.g. frames 369 vs 315 at seed 0, and a differing input at frame 78). The `test_cause_is_wait_mapped_to_no_input` pair, which uses ppo-run-1 on both sides, also fails. So the hunk does not make them pass, and the skips remain justified. The TR-2 replacement is `tests/test_int_i_pin.py::test_game_path_matches_runner_path_for_the_tr2_rival` plus my 8-case matrix. Recommendation for Saad/Tech Lead, not done by me: retire or re-scope the five skipped T22 tests to the TR-2 pair, and update the skip reason in `tests/conftest.py` (it still says the cause is the missing-input divergence).

**Fallback.** `ModeRival` logs every fallback as `{"source": "fallback", "reason": ..., "call", "seat"}` and counts it; my test forces a raising controller: one fallback, labelled. The empty-legal early return is correctly not a fallback (QA reproduced the same, and a non-legal answer is still logged). A raising controller gives "no input" (not WAIT); the runner's `aborted` limit is not part of the game path (game seats do not abort); this is as before INT-I.

**E4 hidden information.** Server-side `Match` messages (normal and blind `neutral`): no key among `controller, weights, sha256, trap_owner, owner, seed, seed_key, legal, observation, other_seat, rival_obs, guard_scripts, path` anywhere in nested state messages; `seat` is only "A"; the label is the only rival identifier ("AI Model (trained)" or "Rival"); QA's substring scan found no hash, path or `ppo-`. Keys the client receives are printed by my test: they are the seat's own draw list, HUD and `seat_view` (`me`, `figures`, `my_traps`, `suspicion`, ...). `seat_view` containing `my_traps` is the seat's own. The test is a key whitelist-by-exclusion, so it does not prove absence of a leak under a new key name; it complements QA's value scan. I did not drive a live websocket (QA did not either; Tech Lead did for 20 s).

**Hosted build ships the weights by design.** `game.zip` carries `weights/ppo-scroll-run-3.json` and `manifest.json` carries `weights_sha256` to every browser, because Pyodide runs the rival client-side. A player can read the policy and its hash. This is not a hidden-information leak (the rival's own observation is computed in the page for its own seat), but the online server's boundary (controller never leaves the server) does not hold for the hosted build and the README/GDD should not claim it does. In a hosted two-human match no controller exists.

**Other.** Stale `ppo-run-1` text in GAME_MODES, WEB_BUILD, CONFIGURATION, GDD (QA minor, confirmed not re-checked). QA's red-first run and rollback commands are not re-run by me.

Leak findings: none found. Probed: weights/path/SHA/controller name in server messages (normal and blind), other seat's observation and trap ownership keys, seed keys, the hosted bundle contents, the empty-legal path (the controller is not given a call it would not have in the runner, so no extra information), RIG_TRAP never submitted.

Baseline fairness: unchanged by INT-I; the baseline runs through the same `ModeRival`/runner with the same cadence (6) in my matrix. Not re-audited beyond that.

Reward and training method: not touched by INT-I. TR-2 provenance per INT-P: last weights, `checkpoint_chosen_by_score` false; not re-audited here.

Checkpoint reproducibility: file SHA equals the TR-2 hash; loaded with `load_net` and the recorded hash by the mode layer, wrong hash or tampered file refused (QA, pin tests). I did not retrain or check same-seed reproduction.

Train / held-out separation: INT-I touches no `tools/rl/` or `evaluation/heldout/` file; I read none. My matrix uses `TUNING_STARTS[0:4]`, not an H6/H7 start. H7 not run.

Evaluation validity and confounds: this is an integration-equivalence check, not strength evidence. Confounds: one opponent (baseline), four starts, two seats, one seed per start (deterministic engine, so more seeds add nothing for equivalence); empty-legal frames cover two of four starts. Human play has not been done by anyone (QA and TL launched only).

Local inference performance: measured by Tech Lead (Pyodide, desktop Chrome, M4, 768 decisions: median 0.4 ms, p99 3.0 ms, max 3.5 ms, 0 errors) and CPython (INT-P: 0.16-0.30 ms median); I did not re-measure. Phones, hosting machine and multi-room server load are not measured (INT-P E5 stays open). Estimated, not measured by me.

Replay and fallback: replay equals live by deterministic snapshot comparison (parity matrix compares full snapshots). A replay is not new evidence. Fallback: labelled and counted, see above.

Training-run readiness: not applicable to this task; no training requested or run.

## Known limitations
Not run: the live server websocket, the real browser, phones, red-first and rollback commands, a full suite. The scratch un-skip plugin lives in the scratchpad, not the repo.

## Unresolved findings
N1 (hunk exercised on two of four starts), N2 (five PINNED_T22 tests still skipped and still not passable as written), stale docs naming ppo-run-1. None blocks.

## Requested next action
Orchestrator Gate 3 at the head of `gate/INT-I-eval`. Saad decides (a) the existing-test commit b980773, (b) keep or drop the empty-legal hunk (my evidence supports keeping it: it is what makes game equal runner on 8 of 8 combinations, and it is in the runner's own `asking` rule), (c) retire or re-scope the five PINNED_T22 tests.

## Student decision required
Yes, as in QA's report: the existing-test edits and the hunk. Not decided here.
