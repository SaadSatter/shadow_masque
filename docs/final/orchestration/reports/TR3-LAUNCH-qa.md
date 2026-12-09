---
handoff_id: HO-TR3-LAUNCH-qa
task_id: TR3-LAUNCH
date: 2026-12-08 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/TR3-D6-ml-agent.md@b4ba9a0 (ml/TR3-D6); docs/final/orchestration/reports/TR3-D6-r2-ml-agent.md@70c991a (ml/TR3-D6); docs/final/orchestration/reports/LURK-FINAL-qa.md@99a3090 (gate/LURK-FINAL-qa); brief docs/final/orchestration/tasks/TR3-LAUNCH-qa.md (main, f462c00)
reviewed_commit: 70c991a (code b7edb92)
source_branch: gate/TR3-LAUNCH-qa
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the TR-3 training commit; no training, no H7, no heldout, no --live
---

# TR3-LAUNCH QA

## Verdict: ACCEPT WITH NOTES

All six brief criteria are met. 0 failures in the full suite. No blocker or major finding; three minor notes below. I ran nothing that trains: only unit tests with `ppo.update` stubbed, two pure-planner/rollout hash scripts, and `--help`.

## Counts (separated)

| What | Result |
| --- | --- |
| Full suite, once, clean tree at 70c991a, `uv run --frozen --all-extras pytest -q -rfs` | `4337 passed, 71 skipped, 49 xfailed, 11 warnings in 743.26s`; **0 failed** |
| My new file `tests/test_TR3_LAUNCH_qa.py`, run separately (added after the suite had collected, so it is not in the 4337) | `28 passed` |
| Probe runs in a scratch worktree (deliberately broken commits, not kept) | 3 expected failures, 1 expected pass (section 2) |
| Unexpected failures | 0 |

Skips are the known history-dependent ones (engine-era "valid only under the pre-PT-6/PT-7 rules", `PIL` missing for `test_web_build`); none are in the TR-3 files. The implementer's 3 self-introduced failures (M5 x2, t41) and the lurk and lock failures are all green in this run, so the unconfirmed "0 failed" of the r2 report is now confirmed on b7edb92/70c991a.

## Acceptance criteria

| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Full suite once, clean tree, `--all-extras`, 0 unexpected failures | met | counts above |
| 2 | Changed existing tests keep intent, not weaker | met | section 2 |
| 3 | Diffs vs 25f7f06 limited to the wiring | met, one extra file noted | section 3 |
| 4 | Hashes 263aff7a70bd05c0 and 30e5bb0966f9df96 on 25f7f06 and candidate | met | section 4 |
| 5 | Snapshot gate, stop rule, percentages | met | section 5 |
| 6 | D6 command parses, five names resolve, no aliasing | met | section 6 |

## 2. Changed existing tests (old to new)

`git diff e367e7f 70c991a` over tests (e367e7f is the merge that introduced the lurk tests; the lurk files do not exist at 25f7f06, so that is the real baseline). Existing files edited: `test_lurk_spk1_bot.py`, `test_lurk_spk1_qa.py`, `test_pt7_p2_guard_hearts.py`. The other two test files in the diff are new.

| Test | Old | New | Intent kept? |
| --- | --- | --- | --- |
| `test_lurk_spk1_bot::test_historical_files_are_byte_identical_to_the_base[env.py, train.py]` | sha equals base blob | removed from the byte-identical set (9 files remain); `test_trainer_files_equal_the_approved_tr3_wiring` pins the exact SHA-256 of env.py and train.py | yes, stricter on those two files than "differs from base" would be; any further edit fails |
| `test_nothing_historical_or_trained_imports_the_new_bot` | no file in locked set, `agents/rl`, `tools/rl` names `lurk_spike_aware` | locked set minus the two wiring files still clean; across `agents/rl` and `tools/rl` exactly `tools/rl/env.py` and exactly one line (the lazy import) | yes, narrowed to the single approved line |
| `test_pt7_p2_guard_hearts::test_tr2_locked_pipeline_is_byte_identical_to_the_base` | `git diff --name-only` over agents/rl, tools/rl, baselines, observation, interface, seats, runner is empty | the changed set is exactly the four approved files | yes |
| 3 lurk assertions (`test_lurk_spk1_qa.py`) | 4 hist spike-death starts; `(6, 2)`; `149 and 7` | V7-8 A dropped from the "hist does die" test only; `(11, 2)`; `144 and 12` | yes; numbers equal LURK-FINAL-qa@99a3090 (which I read), spk1 count stays 2, `new < hist` is still asserted, the survives test still covers V7-8 A |

Probes (scratch worktree at 70c991a, one broken commit each, not kept):
- append a line to `tools/rl/ppo.py` and `agents/rl/policy.py`: `test_tr2_locked_pipeline...` **fails** (`agents/rl/policy.py != tools/rl/env.py`). Pass criterion "still fails" is met.
- append a line to `tools/rl/train.py`: `test_trainer_files_equal_the_approved_tr3_wiring[tools/rl/train.py]` **fails**.
- append a line to `tools/rl/snapshot_gate.py`: both lock files **pass** (see minor note M1).

## 3. Diffs vs 25f7f06

`git diff 25f7f06 70c991a --stat` over `agents/rl`, `tools/rl/ppo.py`, `diagnostics.py`, `provenance.py`, `pop`, `agents/macros.py`, `spike_aware.py`, `hold_aware.py`, `lunge_aware.py`, `lurk_baseline.py`, `versus_baseline.py`, `baseline.py`: **empty**. Encoder, PPO, provenance and the five bot files are byte-identical.

Changed code outside `tests/` and `docs/`: `agents/lurk_spike_aware.py` (new, the lurk bot), `tools/rl/env.py`, `tools/rl/train.py`, `tools/rl/train_tr3.py` (new), `tools/rl/snapshot_gate.py` (new), and **`evaluation/controllers.py`** (+8 lines: `LURK_AWARE = ("baseline-lurk-spk1",)`, a factory branch, the error-text tuple). That last file is not in the brief's list; it is additive, comes from the LURK-SPK1 merge, and does not touch any existing name or return path. Not a defect (M2).

## 4. TR-2 compatibility

I wrote my own script (`hashes.py`, scratchpad; calls `train._plan` and `env.play_episode` with the TR-2 mix, seed 0, empty pool, 16 episodes, 120 frames, init params 251-16-16-9 seed 0) and ran it in a detached worktree of 25f7f06 and in the candidate:

| Tree | opponent-kind hash | first-update rollout hash | counts | substituted |
| --- | --- | --- | --- | --- |
| 25f7f06 | 263aff7a70bd05c0 | 30e5bb0966f9df96 | baseline 9, disguise 2, weapon 1, lurk 4, snapshot 0 | snapshot 5 |
| 70c991a | 263aff7a70bd05c0 | 30e5bb0966f9df96 | same | same |

Both values match the brief. The in-repo test `test_tr2_mix_first_update_draws_and_rollouts_match_the_pre_change_trainer` also passed in the full suite.

## 5. Snapshot gate (#286, #287)

Tests in `tests/test_TR3_LAUNCH_qa.py` (mine, tiny stubs, `ppo.update` stubbed, 20 frames):
- Rejects crafted bad snapshots: NaN in first-layer and last-layer weight, -inf bias, NaN in the RIG_TRAP output bias, transposed layer (shape), wrong sizes, extra layer, bool weight, None weight, missing `layers` key, wrong format string; all-finite weights whose logits overflow (reason class `policy`); six kinds of garbage object (no crash). Valid and zero-weight snapshots are admitted.
- After a rejected snapshot at update 5: updates 1 to 5 log `opponent_redistributed = 2, opponent_invalid_fallback = 0`; updates 6 to 9 log `opponent_redistributed = 0, opponent_invalid_fallback = 2`; never both, `opponent_substituted` empty throughout, cumulative fallback episodes 8, pool stays 0.
- Stop rule N = 2: always-invalid run raises `TrainingError("persistent snapshot validation failure...")` at update 10, `summary.json` has `stopped: snapshot_invalid_persistent`, `weights_sha256: null`, no `weights.json`, no `weights.failed.json`, two lines in `snapshot_rejections.jsonl`.
- Stop rule K = 15: with `snapshot_every=1000`, `TrainingError("no valid snapshot by update 15")`, `updates == 15`, no weights.
- One invalid then valid does not stop (run completes, update-10 snapshot admitted).
- Pre-snapshot shares over 40,000 planned draws (no training): 26.67 / 20.00 / 26.67 / 26.67 / 0 within 0.8 points, no historical bot drawn; with a non-empty pool 20 / 15 / 20 / 20 / 25 within 0.8 points.
- Read of the `train.py` hunk: the gate checks the same `cand` dict that is appended to the pool (no check-then-use gap); `fb = (not pool) and rejected > 0 and gate_on` is exclusive with the redistribution counter.

## 6. D6 command

`tools.rl.train_tr3 --help` exits 0 and lists `--redistribute-no-snapshot`. The exact D6 argv parses to `seed 0, total_seconds 5100, workers 2, broad_eval_every 25, broad_eval_seeds 1, redistribute_no_snapshot True, snapshot_integrity True` and a mix of exactly five entries in the stated order and weights 20/15/20/20/25; `validate_sampling` accepts it. The four scripted names each resolve through `env.specialist_opponent` + `env.make_opponent` to a fresh controller per call whose `.name` equals the requested kind (four distinct controllers; the lurk entry is not the historical `baseline-lurk`, not `baseline-4-spk1`); `snapshot` is the fifth entry and is not a scripted kind. The TR-2 entry point `tools.rl.train` still has `TrainConfig` and its parser unchanged (pinned tests green).

## Findings

| ID | Severity | Where | What | Repro / expected |
| --- | --- | --- | --- | --- |
| M1 | minor | `tests/test_lurk_spk1_bot.py`, `tests/test_pt7_p2_guard_hearts.py` | `snapshot_gate.py` and `train_tr3.py` are pinned by file name only, not by content (env.py and train.py are pinned by SHA). A later edit of the gate would pass the lock tests. | append a line to `tools/rl/snapshot_gate.py`, run both files: pass. Covered in behaviour by the r2 gate tests and mine; freeze by commit SHA (the orchestrator's FREEZE_SHA) is the real protection. |
| M2 | minor | `evaluation/controllers.py` | A fifth changed code file not named in the brief. Additive only. | `git diff 25f7f06 70c991a -- evaluation/controllers.py`. Orchestrator should accept it explicitly. |
| M3 | minor | carried from TR3-D6-ml-agent section 7 | In-run eval and final check still use historical baseline-4 (not evidence); no finite check beyond the new gate; lurk-spk1 residual spike deaths (2 of 156) remain (LURK-FINAL-qa). | none new; stated for the record. |

## Not checked
No real training run, no multi-process (`--workers 2`) stub run (all stubs use `workers=1`); the D6 command was parsed, not executed; no evaluation of C1 to C9 (Gate 2 owns methodology); nothing under `evaluation/heldout/**`; no `--live`; the shipped weights untouched.

## My tests
`tests/test_TR3_LAUNCH_qa.py`: 28 passed (about 1.5 s). Commit on `gate/TR3-LAUNCH-qa`.
