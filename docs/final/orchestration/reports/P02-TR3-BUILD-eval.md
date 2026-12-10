---
handoff_id: HO-P02-TR3-BUILD-eval
task_id: P02-TR3-BUILD
date: 2026-12-10 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/P02-TR3-BUILD.md@e7a3145; docs/final/orchestration/reports/P02-TR3-BUILD-qa.md@c608b65; tasks/P02-TR3-BUILD-eval.md@6abd4e5
source_branch: gate/P02-TR3-BUILD-eval
reviewed_commit: e7a3145a1ced376304ccfddbfc2f6643ce5a8ce5
verdict: ACCEPT WITH NOTES
---

# P02-TR3-BUILD: evaluation report (Gate 2)

Verdict: **ACCEPT WITH NOTES**. The shipped TR-3 rival makes the same decisions as the evaluated TR-3. No leak, no boundary change.

## Main check: shipped TR-3 = evaluated TR-3
Script `evaluation/results/P02-TR3-BUILD-eval/shipped_vs_evaluated.py` (output `shipped_vs_evaluated.out`). With `SM_RIVAL=tr3`, `sm_playtest.install()`, `modes.verify_shipped()` passing, the controller comes from `agents.modes.make_controller("ai")` (type `Tr3MacroController`, name `ppo-tr3-7723bcee`, greedy, no sampler). It plays every greedy-arm (G) game of the TR3-EVAL protocol on the 64 development conditions (seats swapped, `evaluation.tr2_eval.play_game`, same runner and opponents), 64 games for each of 11 measured opponents plus the kick stratum. Each game is compared with the stored TR3-EVAL row (gate/TR3-EVAL f511ea5) and with a fresh evaluated-path replay in the same process.

Measured result:
```
games 768 (64 x 12 opponents)   macro picks compared 45,176
mismatch vs stored TR3-EVAL row (state hash, result, reason, frames): 0
mismatch vs fresh evaluated-path replay (picks, state hash): 0
policy_errors 0   fallbacks 0   aborted 0   max frames 3600
```
Earlier 22-game smoke: 1,356 picks, 0 mismatches. Not covered: the sampled (S1) arm, because the shipped rival is greedy only; and no held-out scenario (never opened).

## Other checks
- Diff 7996dc5..e7a3145: report, play.py, rival_weights/tr3-run-1.json, server/__main__.py, sm_playtest.py, tests/test_p02_tr3_build.py, tools/web/build.py, web/__init__.py. Nothing under agents/, pop/, evaluation/, tools/rl/.
- Weights sha256 = 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab (shasum, matches).
- `tests/test_p02_tr3_build.py`, `test_TR3_FINAL.py` (frozen manifest, held-out ledger hash), `test_int_i_pin.py`, `test_pt7_p2_guard_hearts.py`: 70 passed. QA's full suite 4644 passed.
- QA verified wrong sha, tampered file and `SM_RIVAL=tr9` fail loudly, and the TR-2 default is unchanged; I did not repeat these.

Leak findings: none found. Probed: the encoder, mask, executor and controller are the same `agents/rl/tr3.py` objects the evaluation used (byte-identical decisions on 45,176 picks implies identical observation input); no file in agents/, pop/ or the runner changed; labels and menus carry no rival-type text (QA, Chromium).
Baseline fairness: unchanged; no baseline file touched.
Reward and training method: not applicable; no training; last weights of tr3-run-1, as exported.
Checkpoint reproducibility: file sha matches the recorded hash and is checked on every `_tr3_rival` call; the same-seed behaviour above is reproduced through the shipped path.
Train / held-out separation: `evaluation/heldout/**` not opened; only development starts played; frozen manifest and ledger tests pass.
Evaluation validity and confounds: this is an equivalence check, not a strength claim. Greedy arm only, development starts only; strength claims stay with TR3-EVAL (which rejected C1 and C5; selection was by documented exception, #300). The TR3-EVAL rows were taken from f511ea5 and replayed on engine code of this tree; the state hashes matched, so the engine did not drift.
Local inference performance: measured, Apple M4, one 3,600-frame game vs lurk, 600 controller calls: p99 0.37 ms, max 0.55 ms per call (most calls are in-macro near zero). Cadence is 6 frames. Browser/Pyodide latency not measured by me (QA ran the page: 99-101 state payloads in 4 s, no errors).
Replay and fallback: replay of 768 stored games matched; fallbacks 0 and policy errors 0 in all; fallback code (`PolicyMacroTR3.choose` returns labelled `WAIT`, counted per seat) unchanged and not triggered here.
Training-run readiness: not applicable.

## Notes
1. `sm_playtest.py` rebinds `policy.RIVAL_*` and `modes._rl_rival` at runtime, because the frozen manifest forbids editing agents/. Acceptable for the playtest; a permanent design should move the selector once the freeze lifts.
2. `web/__init__.py` imports a root module; a bad `SM_RIVAL` breaks `import web` (QA finding 1).
3. A stray `rival.json` at the repo root would silently switch an unset-env local run to TR-3 (QA finding 2).
4. Process-wide choice; TR-2 and TR-3 cannot coexist in one process.
5. Shipped rival is greedy; the sampled arm is not what players meet.

## Student decision required
None.
