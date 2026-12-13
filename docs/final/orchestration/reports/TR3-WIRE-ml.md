---
handoff_id: HO-TR3-WIRE-ml-agent
task_id: TR3-WIRE
date: 2026-12-09 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-WIRE.md@32403cf (main); DECISIONS-2026-11-28.md rows 286, 287, 289-292 and DECISION-292-TR3-2026-12-09.md@32403cf; reports TR3-ACT-ml@b50bf5f, TR3-ACT-r1-ml@371df95, TR3-ACT-eval@e43afa6, TR3-ACT-fix-qa@acb9bd5, TR3-D6, TR3-D6-r2, TR3-RUNSPEC, TR3-CRITERIA, TR3-REFREEZE (all read from the merged tree)
source_branch: ml/TR3-WIRE
source_commit: fc260b5 (merge, code, tests, manifest; the report commit is after it)
reviewed_commit: n/a
verdict: n/a
---

# TR3-WIRE: ml-agent report

Status: done, with the open items in section 8. No training, no optimiser step (the one trainer call in the tests is `max_iters=0` into a temporary directory, F6), no H6/H7, `evaluation/heldout/**` not opened, no `--live`, `agents/rl/weights/**` untouched, `../sm-play-rc4`, `../sm-play-rc5` and servers untouched, no `git stash`.

## 1. Work completed
Branch `ml/TR3-WIRE` = `origin/gate/TR3-ACT-fix-qa` (acb9bd5) + merge of `origin/gate/TR3-REFREEZE` (aa745eb). One conflict, `tests/test_pt7_p2_guard_hearts.py::test_tr2_locked_pipeline_is_byte_identical_to_the_base`: resolved to the union of both approved path sets (exact paths, no globs).

1. **Vocabulary switch.** `TrainPolicy` and `play_episode` take the vocabulary from the net's input width (`env.vocab_for`: 263 gives `VOCAB_TR3`, anything else the TR-2 descriptor), so no task dict, replay record or pool entry changes shape. TR-3 uses `EncoderTR3`, `macro_mask_tr3`, `MACRO_SLOTS_TR3` and `Tr3MacroController` (THROW and KICK executed by `Tr3Executor`), arrays are 263 wide and 11 slots, including the empty-episode arrays. `train.train` builds sizes from the vocabulary (`TR3Config.vocab`, a field of the TR-3 config only, absent from `TrainConfig`; default `tr2`; the `train_tr3` CLI flag `--vocab` defaults to `tr3`). `ppo.actor_dict`/`export_json` take an optional `macros` (default: the TR-2 list; the TR-2 call is textually the old one). `final_check` loads a TR-3 file through `make_tr3_rival`. `diagnostics` names slots through `MACRO_SLOTS_TR3` (a prefix-compatible superset, TR-2 names unchanged; without it a THROW or KICK choice raised an IndexError in the logging). Snapshot opponents: `make_opponent` builds `PolicyMacroTR3` + `Tr3MacroController` for a net with a 263-wide input. `snapshot_gate.probe_set("tr3")` probes 263 features and 11 slots (the four TR-2 masks extended, plus one with only THROW and one with only KICK as the extra legal slot, RIG_TRAP never legal); a TR-3 snapshot must also carry the 11 TR-3 `macros` names.
2. **Kicker.** `env.KICK_KINDS = ("baseline-kick-v1",)` (`specialist_opponent`, `make_opponent` with a lazy `agents.kick_bot.make_kick_bot`), `train.validate_sampling` (and the CLI help), the mix counters (`opponent_mix`, `opponent_sampled`), `tr3_criteria.OPPONENTS["kick"]` and the realised-mix check. A kicker in a `vocab=tr2` config is refused. Mix `TR3_MIX` 15/11/15/14/20/25 is the one the command uses; pre-snapshot redistribution is the unchanged #284 rule (kicker 26.67 percent, the other four 20/14.67/20/18.67). Reward untouched: a test asserts none of `env.py`, `train.py`, `ppo.py`, `snapshot_gate.py` mentions `KickMeter`, `kick_knockdowns`, `metered_episode_factory` or `hearts_lost_` and that the knockdown reward is 0.
3. **KickMeter in evaluation output.** New fields `hearts_lost_30f`, `hearts_lost_60f` (hearts the victim lost from any cause within 30 or 60 frames of a kick knockdown; the docstring says it is not damage caused by the kicker) and `knockdowns_victim_armed` (victim held a drawn sword on the tick before the knockdown). `damage_after_kick` is kept as an alias of the 60-frame count. `tr3_criteria` rows now carry `kick_learner`, `kick_opp` (the meter's counts per seat, one meter per game, wrapped around the episode factory in the capture runner; a test shows the state hash and result are the same with and without it) and `vocab`. Separate from the reward.
4. **TR-2 control re-run plan.** New `python -m evaluation.tr3_criteria control --out FILE [--opps ...] [--budget-s S] [--max-games N]`: fixed TR-2 weights and sha, label `tr2-control-rc4`, vocabulary tr2, resumable, and it refuses to write to the stale `tr2_control.jsonl`. `run` also gained `--vocab tr2|tr3` and `--max-games`. TR-3 checkpoints are played through `use_vocab("tr3")`, which swaps `tr2_eval._Probe` and `MacroController` for the TR-3 ones from inside `tr3_criteria` (`tr2_eval.py` is not edited). `FINAL_ENGINE` is now `888172a`, the last commit that changed `pop/` (RC4 rules); it was `25f7f06`. I ran only a 2-game smoke into a temporary file (inside a test). Evaluation runs the 7,744 games (about 0.1 to 0.4 s each on the old engine, so the plan is one background run): `uv run --frozen --all-extras python -m evaluation.tr3_criteria control --out evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl --budget-s 540` (rerun until it returns 0, it resumes).
5. **D6 command** (section 5).
6. **Re-pins and manifest** (section 6).

## 2. Paths
Changed: `tools/rl/env.py`, `train.py`, `ppo.py`, `diagnostics.py`, `snapshot_gate.py`, `train_tr3.py`; `agents/rl/tr3.py` (KickMeter fields only); `evaluation/tr3_criteria.py`, `evaluation/tr3_thresholds.py`; `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json` and `.sha256`; tests `tests/test_TR3_WIRE.py` (new, 32 tests), `tests/test_lurk_spk1_bot.py`, `tests/test_TR3_ACT_vocab.py`, `tests/test_TR3_ACT_r1.py`, `tests/test_pt7_p2_guard_hearts.py`; this report.

## 3. Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Vocabulary through env/train/ppo, TR-2 byte-identical and default, snapshots and gate 263/11 | Yes | `test_a_tr3_net_plays_with_263_...`, `test_tr2_params_keep_the_251_...`, `test_tr2_rollouts_are_identical_to_the_pre_wiring_trainer` (the same TR-2 episodes, actions, log-probs, rewards, features, traces, diagnostics, hashed on a `git archive` of acb9bd5 and on this tree: equal), `test_a_tr3_snapshot_opponent_...`, `test_gate_*`, `test_a_zero_update_tr3_call_exports_...`, the existing D6 goldens (TR-2 draws) pass unchanged |
| 2 | Kicker in make_opponent, validate_sampling, counters, criteria OPPONENTS, realised-mix check; mix; redistribution unchanged; reward unchanged | Yes | `test_validate_sampling_knows_the_kicker_...`, `test_plan_counts_the_kicker_...`, `test_the_kicker_is_a_labelled_training_only_stratum_...`, `test_mix_check_*`, `test_the_meter_never_reaches_the_reward_or_a_seat` |
| 3 | KickMeter 30 and 60 frames, victim armed flag, outside the reward | Yes | `test_hearts_lost_within_30_and_60_frames_...`, `test_an_unarmed_victim_...`, `test_the_criteria_run_plays_a_tr3_checkpoint_and_records_the_kick_counters`, `test_the_meter_does_not_change_the_game_in_the_criteria_run` |
| 4 | TR-2 control re-run command on RC4, small smoke only | Yes | `test_the_control_command_refuses_the_stale_file_and_plays_a_smoke`, `test_the_engine_in_the_protocol_is_...` |
| 5 | D6 command: new mix, 263-64-64-11, new output dir | Yes | section 5; `test_the_d6_command_in_the_report_parses_...` parses this report's command |
| 6 | Re-pin hashes (each listed), regenerate manifest | Yes | section 6 |
| 7 | Full suite on the clean committed tree | Yes | section 9: 4578 passed, 0 failed |

## 4. Tests run
`tests/test_TR3_WIRE.py`: 32 tests (31 plus the D6-command test that parses section 5 of this report); all pass in the full run. Full suite: section 9.

## 5. D6 command (nothing run; for Saad's approval)
Differences from the sealed TR3-D6 command: `--vocab tr3` (263 features, 11 macros), the six-kind mix of #292.2, output directory `tools/rl/logs/tr3-run-1` (does not exist, never used, not `scroll-run-3`/`4`; the test checks it is absent). Everything else (seed 0, 5100 s, 2 workers, the redistribution flag, broad eval every 25 updates with 1 seed) is the TR3-D6 command's. Hyperparameters, reward shaping, architecture (hidden 64-64, so sizes 263-64-64-11), snapshot schedule (every 5, pool 6) and the integrity gate are the existing defaults.

```sh
uv run --frozen --extra play --extra train python -m tools.rl.train_tr3 \
  --out tools/rl/logs/tr3-run-1 --seed 0 --seconds 5100 --workers 2 \
  --opponent-mix baseline-4-spk1=15,baseline-disguise-spk1=11,baseline-weapon-spk4=15,baseline-lurk-spk1=14,baseline-kick-v1=20,snapshot=25 \
  --redistribute-no-snapshot --vocab tr3 --broad-eval-every 25 --broad-eval-seeds 1
```

Expected artifact: `tools/rl/logs/tr3-run-1/weights.json`, format `sm-ppo-mlp-1`, `sizes [263, 64, 64, 11]`, `macros` the 11 TR-3 names, loadable only by `load_net_tr3` (the TR-2 loader refuses it, tested). Preflight (before the clock): `git status` clean and `git rev-parse HEAD` equals the frozen SHA Saad approves; `uv run --frozen --all-extras pytest -q tests/test_TR3_WIRE.py tests/test_TR3_D6_wiring.py tests/test_TR3_D6_r2_gate.py tests/test_TR3_ACT_vocab.py`; `python -m tools.rl.train_tr3 --help` lists `--vocab` and `--redistribute-no-snapshot`. Wall time and update count are NOT re-estimated: I took no throughput measurement I can trust (untrained nets end duels early), and a real estimate needs a training-length run that I may not start. Needs a fresh approval of this exact command and the frozen commit (#289 withdrew the old one; #292 requires it). Not a TR-2 warm start: the first and last layers change width, so the run is from scratch.

## 6. Re-pinned hashes and manifest
Approved-hash pins changed (#264.6), each with a comment in the test:
| File | Test | Old sha256 prefix | New sha256 prefix |
| --- | --- | --- | --- |
| `tools/rl/env.py` | `test_lurk_spk1_bot.py::APPROVED_WIRING` | `b2114e22` | `31a9bb3e14c90e9f5792a44bfd69e1356bfb17c1dae2f9f741acff327b051f30` |
| `tools/rl/train.py` | `test_lurk_spk1_bot.py::APPROVED_WIRING` | `14a26c15` | `bb640013141c8daf67872e3bd9cfc3d51dc22196599c969bfbe58c3863b1331a` |
| `tools/rl/env.py`, `train.py`, `ppo.py` | `test_TR3_ACT_vocab.py::PINNED` | `5c463c43`, `dd962674`, `b014d4f5` (the d312a56 files, already failing against the REFREEZE env.py after the merge) | same env.py and train.py values as above; ppo.py `f12c658b1865524ff0a8b3a4484ba96d06bc5004d5b35472735f77b44340010c` |

Allowed-path test `test_pt7_p2_guard_hearts.py`: now exactly `agents/rl/tr3.py`, `tools/rl/{diagnostics,env,ppo,snapshot_gate,train,train_tr3}.py` (exact paths, no globs; any other file under the locked set still fails). Narrowed existing test: `test_TR3_ACT_r1.py::test_no_reward_or_trainer_file_reads_the_kick_metrics` no longer forbids the word "tr3" (the trainer must import `agents.rl.tr3`), but forbids `KickMeter`, `kick_knockdowns` and `metered_episode_factory`, and my test adds `hearts_lost_`. This is a fourth assertion change outside the two #292.1 named; flagged below. The third narrowing in `tests/test_tr3_kickbot.py` (open item) is untouched.

Manifest: `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json`, new file sha256 `49fc78f894902b766c40f198ba9bfaf4978cc5f4e31331e8626c381c80ed4dfa` (old `c79332a35d4154ea379e9955366f842596886797a500a7b174b17b0dccf412ec`; inside it `protocol_sha256` starts `bafaf7c24bb9`, engine `888172a`). It is a CODE FREEZE ONLY: `status`, `control.status` and `thresholds_frozen.provisional` say that the control file is the stale 25f7f06 control, so the thresholds in it are provisional and must be re-derived from the RC4 control (`python -m evaluation.tr3_thresholds manifest NEWCONTROL OUT.json` with no note). I did not present stale thresholds as final. Regenerate once more after any further change under `agents/`, `evaluation/`, `pop/`, `tools/rl` or the two criteria tests.

## 7. Findings
- [major, decision for Evaluation or Saad] The kicker is not one of the eleven measured cells and no C1..C6 threshold counts it (`OPPONENTS["kick"]`, stratum `train-only`, not in `MEASURED_NOW`/`IN_KEYS`/`OUT_KEYS`). Adding a twelfth cell (704 games, 8,448 per policy) changes the manifest counts and thresholds. I kept the protocol at eleven cells and made the kicker playable with `--opps kick`.
- [note] The realised-mix check did not exist as code, only as text in `derive()["c7"]`. `tr3_thresholds.mix_check` and `python -m evaluation.tr3_thresholds mix RUN/log.jsonl` now implement it (per phase by `snapshot_pool_size`, 4 binomial SD, `opponent_substituted` empty, `opponent_redistributed` equal to the episodes while the pool is empty).
- [note] A training row logs the kicker in `opponent_mix` and `opponent_sampled`; `KickMeter` counts are NOT logged during training (the meter reads the Duel and is an evaluation tool; adding it to rollouts would put it in the training harness, which I did not do).
- [note] Gate 2 N1 (middle-flip presses never occur because of the 6-frame cadence) is unchanged and not addressed here.

## 8. Known limitations and open items
- Not a training or performance claim; nothing trained. The tests use random-init nets.
- The TR-2 control on the RC4 engine is not run (Evaluation does it); the manifest thresholds are provisional until then.
- Third test narrowing in `tests/test_tr3_kickbot.py` awaits Saad; not widened.
- Expected wall time and update count for the D6 run are unknown (section 5).
- `tr3_criteria.use_vocab` swaps module attributes of `tr2_eval`; it is process-global (the TR-3 run restores `tr2` only if called, tests do).

## 9. Full suite
One run on the clean committed tree fc260b5 (code and tests; `git status` empty before and after), no shards:
```
uv run --frozen --all-extras pytest -q -rfs
4578 passed, 71 skipped, 49 xfailed, 11 warnings in 685.24s (0:11:25)
```
An earlier full run on c8bcc19 had 1 failure, `tests/test_gate_w3_eval_T07_probes.py::test_trainer_exports_the_last_weights_once_and_never_selects_by_score` (it requires exactly one `export_json(` in `train.py`; my TR-2/TR-3 conditional had two). Fixed in fc260b5 by one call with `None` for TR-2, then the whole suite was re-run as above. The 71 skips are existing ones (e.g. `PIL` missing).

## 10. Requested next action
QA Gate 1 on `ml/TR3-WIRE` (read `tools/rl/env.py`, `train.py`, `snapshot_gate.py`, `tests/test_TR3_WIRE.py`; check the TR-2 golden and the hidden-information claim for the new encoder inputs); Evaluation Specialist Gate 2 (vocabulary, kicker in the pool, KickMeter fields, the control run); then Saad's approval of the exact command in section 5 against the final frozen SHA.

## Commits
Merge and wiring 729a646; export fix, re-pins and manifest c8bcc19 and fc260b5; report after fc260b5. Frozen code SHA to approve against: the final head of `ml/TR3-WIRE` (the report commit changes only docs).

## 11. Student decision required
Saad: whether the kicker should be a twelfth measured cell (finding 1), and approval of the section 5 command and frozen commit (not answered here).
