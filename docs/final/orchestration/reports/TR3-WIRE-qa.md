---
handoff_id: HO-TR3-WIRE-qa
task_id: TR3-WIRE
date: 2026-12-09 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR3-WIRE-ml.md@1d38538; docs/final/orchestration/tasks/TR3-WIRE.md and TR3-WIRE-qa.md@2692649
source_branch: gate/TR3-WIRE-qa
source_commit: this branch head (tests + report; the receiver records the commit)
reviewed_commit: 1d38538 (code fc260b5)
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the TR-3 vocabulary and kicker wiring, KickMeter fields, control command, re-pins and the provisional freeze manifest
next_action: Evaluation Specialist Gate 2; Saad decides the two flagged test narrowings and the kicker-cell question
student_decision_required: yes
---

# TR3-WIRE: QA report (Gate 1)

Status: done. No training, no checkpoint written, no H7, no `--live`, no `git stash`; `../sm-play-rc4`, `../sm-play-rc5` and servers untouched; no production file or existing test edited.

## Work completed
Checked out `origin/ml/TR3-WIRE` @ 1d38538 as `gate/TR3-WIRE-qa`. Re-derived the TR-2 identity claim with my own probe, read the code diff against acb9bd5 (env, train, train_tr3, ppo, diagnostics, snapshot_gate, the KickMeter in `agents/rl/tr3.py`, criteria), reproduced the manifest SHA, checked every re-pin against the files, and added 22 tests (`tests/test_TR3_WIRE_qa.py`). Scope: the diff acb9bd5..1d38538 touches only the listed paths plus the merged REFREEZE files; `.github/` and `ci/` are untouched; `pop/` is untouched (its last commit is 888172a).

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | TR-2 rollouts identical to pre-wiring | Met | My own probe (`/tmp/qaw/probe.py`, not committed): 12 `play_episode` runs (baseline, lurk and disguise opponents, both seats, learner first and second, greedy and sampled, random 251-48-48-9 net, 345 learner decisions), every returned key hashed (features, masks, actions, logps, values, rewards, trace_sha256, snapshot_sha, diag). Run on a `git archive` of acb9bd5 and on this tree: both `4675fda5aa3452a9816295637def05ee1ae52cf1615531413ff066a4648b8007`. |
| 2 | Vocab switch by input width | Met | `env.vocab_for`: 263 gives VOCAB_TR3; 251, and a 3-layer net with 251 inputs, give VOCAB_TR2 (`test_vocab_is_chosen_by_input_width_only`). Any other width silently falls to TR-2 (N1). |
| 3 | 263/11 everywhere for TR-3 | Met | `test_tr3_episode_is_263_by_11_...` (5 scripted kinds x 2 seats: shapes, determinism of trace, actions and logps, RIG_TRAP never legal or chosen, every action legal under its stored mask); a TR-3 snapshot opponent plays 263-wide; the gate accepts a TR-3 actor and rejects a 251-wide one for TR-3 sizes. Code read: encoder, mask, slots, controller, `actor_dict`/`export_json` macros, `final_check`, `probe_set` (11 slots). |
| 4 | Kicker in make_opponent, validate_sampling, criteria, mix check; training-only; refused under vocab=tr2 | Met | `make_opponent` builds it via lazy `make_kick_bot`; `validate_sampling` raises for the kicker with `TrainConfig` and with `vocab="tr2"`, accepts it with tr3, accepts weight 0 under tr2, rejects unknown kinds and vocab names (`test_kicker_refused_...`). `OPPONENTS["kick"]` stratum `train-only`; the manifest says `in_measured_cells: false`, `never_h7: true`. |
| 5 | Mix 15/11/15/14/20/25, pre-snapshot redistribution untouched | Met | `TR3_MIX` values asserted; `_plan` over 1000 episodes per phase is within 4 SD for all six kinds with a pool, and with an empty pool snapshot is 0 and the kicker is near 26.67 percent (`test_the_approved_mix_...`). `_plan` diff: `cum_empty` is used only under `redistribute_no_snapshot`; the default path is unchanged. |
| 6 | Reward untouched, KickMeter separate | Met | `env.py`, `train.py`, `ppo.py`, `snapshot_gate.py` contain none of `KickMeter`, `kick_knockdowns`, `hearts_lost_`, `metered_episode`; terminal reward unchanged; no reward or shaper code in the diff (`test_reward_and_trainer_never_read_the_kick_meter`). |
| 7 | KickMeter 30/60f and armed flag | Met | Code read of `agents/rl/tr3.py`: 30f counts losses with `frames <= knockdown+30`, 60f is the old window, `damage_after_kick` equals `hearts_lost_60f`; `knockdowns_victim_armed` reads the previous tick's sword state. The docstring says "any cause". The maintainer's tests cover the behaviour; I did not build a separate duel fixture. |
| 8 | Output dir guard | Met as a convention only | `tools/rl/logs/tr3-run-1` is absent (test). No code refuses an existing directory (`train()` uses `mkdir(exist_ok=True)`): F2. |
| 9 | Control command refuses the stale file | Met for `control` | `C.main(["control","--out", ...])` returns 2 for three spellings (absolute, `..`, relative); the stale file stays byte-identical. `run --out <stale>` is not guarded: F1. |
| 10 | Merge conflict resolution exact-path | Met | `test_pt7_p2_guard_hearts.py` asserts `sorted(changed) == [agents/rl/tr3.py, tools/rl/{diagnostics,env,ppo,snapshot_gate,train,train_tr3}.py]`: no glob, and equality, so an extra or a missing file fails. |
| 11 | Re-pinned hashes and narrowed tests | Met, two flags for Saad | The three new pins equal `shasum -a 256` of the files (env 31a9bb3e, train bb640013, ppo f12c658b). No other pin changed in the diff. Flags below. |
| 12 | Manifest 49fc78f8... reproducible, provisional | Met | I regenerated it with `python -m evaluation.tr3_thresholds manifest tr2_control.jsonl /tmp/qaw/M.json "<note read from the committed manifest>"` on this tree: `49fc78f894902b766c40f198ba9bfaf4978cc5f4e31331e8626c381c80ed4dfa`, equal to the committed `.sha256`. `status` starts "CODE FREEZE ONLY", `control.status` "STALE: ...", `thresholds_frozen.provisional` is set, engine 888172a (the last `pop/` commit). |
| 13 | Full suite on the clean tree | Met | Below. |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (clean checkout of 1d38538, machine loaded)
4578 passed, 71 skipped, 49 xfailed, 11 warnings in 865.85s (0:14:25)
```
Equals the maintainer's count. My new test file was added to the tree after collection, so it is not in that number. Separately:
```
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_TR3_WIRE_qa.py
22 passed in 2.74s
```
The skips are the existing ones (`PIL` missing, pre-PT-6 historical tests).

## Findings
Reproduced or verified by reading:
- [minor] F1 `evaluation/tr3_criteria.py` `run()` (resume block) and `main()` (the `control` guard): the stale-file guard exists only for the exact path in the `control` subcommand. `run --out evaluation/results/TR3-CRITERIA/tr2_control.jsonl` is accepted, and `run` resumes by `gid` from any existing file without checking its `engine`, `weights_sha256` or `policy_label`. A rerun against the stale file, or a stale copy passed to `control`, would skip every game and return 0. Verified by reading the code; I did not run a game batch to show the silent skip. Expected: ignore or refuse rows whose `engine` is not `FINAL_ENGINE`. Evaluation should write to a fresh output file (the report's command does).
- [minor] F2 `tools/rl/train.py` (`out.mkdir(parents=True, exist_ok=True)` in `train()`): no code guard against an existing output directory for the D6 run. The brief asked for a guard; the delivery is a test that the directory is absent in the repo. Expected: refuse a non-empty `--out` before the 85-minute run. Verified by reading and by `test_the_d6_output_dir_...`.

Notes, not defects:
- N1 `env.vocab_for`: any width other than 263 is treated as TR-2. Acceptable because the trainer builds the sizes itself; a malformed net would fail later as counted policy errors.
- N2 `tr3_criteria.use_vocab` mutates `tr2_eval` module globals (the maintainer says so). Run the control and any TR-3 rows in separate processes.
- N3 The kicker is not one of the eleven measured cells (the maintainer's finding, Saad's decision).
- N4 KickMeter counts are not logged during training, so the kicker's effect cannot be seen in the run log.
- N5 No D6 wall-time estimate; not a wiring defect.

No blocker or major finding. Hidden information: the TR-3 feature names carry no seed, owner, rng or identity terms (name-level test only; the encoder inputs were reviewed in TR3-ACT and are not changed here beyond the wiring).

## Flags for Saad (not defects)
1. `tests/test_TR3_ACT_r1.py::test_no_reward_or_trainer_file_reads_the_kick_metrics`: the word `tr3` is no longer forbidden in env/train/ppo (they must import `agents.rl.tr3`) and `metered_episode_factory` is forbidden instead. This is an assertion change outside the two that #292.1 names. `KickMeter` and `kick_knockdowns` are still forbidden (my independent test also forbids `hearts_lost_`).
2. `tests/test_pt7_p2_guard_hearts.py`: #292.1 allows the one exact path `agents/rl/tr3.py`; the test now also allows six `tools/rl` paths (`diagnostics.py, env.py, ppo.py, snapshot_gate.py, train.py, train_tr3.py`). Each is content-pinned by hash elsewhere, so a further edit fails, but the allowance is wider than #292.1.
3. The third narrowing in `tests/test_tr3_kickbot.py` is untouched, as the brief required.

## Known limitations
No TR-2 control game was run (Evaluation's job). Kicker behaviour and TR-3 policy quality are not assessed. No browser test (out of scope). The suite ran on a loaded machine, so its time means nothing.

## Unresolved findings
F1 and F2 (minor); N1 to N5.

## Requested next action
Evaluation Specialist Gate 2 on `ml/TR3-WIRE` @ 1d38538: vocabulary, kicker in the pool, KickMeter fields, the RC4 control run (fresh output file, separate process). Orchestrator: record flags 1 and 2 for Saad; the manifest must be regenerated after the RC4 control.

## Student decision required
Saad: the two test narrowings (flags 1 and 2), whether the kicker is a twelfth measured cell, and approval of the D6 command against the final frozen SHA.
