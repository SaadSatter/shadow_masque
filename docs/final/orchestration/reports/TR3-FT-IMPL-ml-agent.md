---
handoff_id: HO-TR3-FT-IMPL-ml-agent
task_id: TR3-FT-IMPL
date: 2026-12-10 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-FT-IMPL.md@3cf7a08 (main); decision #298 (DECISIONS-2026-11-28.md@3cf7a08); docs/final/orchestration/reports/TR3-FT-PROPOSAL-ml-agent.md@e5facd9 (ml/TR3-FT-PROPOSAL); weights tools/rl/logs/tr3-run-1/weights.json sha256 7723bcee...7ab (read only, byte copy in the test fixture)
source_branch: ml/TR3-FT
source_commit: c10be4a3e5ee474bd471ad7965d30e68229c57cd
reviewed_commit: n/a
verdict: n/a
scope: TR-3-FT wrapper tools/rl_ft/train_tr3_ft.py and tests; no training
next_action: QA verifies against #298's QA list, then Evaluation Specialist wiring review, then Saad approves the exact command
student_decision_required: no
---

# TR3-FT-IMPL: ml-agent report

Status: done. Implemented and tested exactly as approved in #298; nothing trained (no learning run, no optimiser step on any game; the only optimiser steps are on synthetic stub batches inside unit tests), no H7, no `evaluation/heldout/**`, no V7, no `--live`, no stash. `tools/rl/**`, `agents/rl/**`, `pop/**`, `evaluation/**` and `agents/rl/weights/**` are byte-identical to 7996dc5.

## Work completed
- Branch `ml/TR3-FT` from 7996dc5. Tests first (`tests/test_TR3_FT.py` failed at collection with no module), then `tools/rl_ft/__init__.py` and `tools/rl_ft/train_tr3_ft.py`.
- The wrapper replaces `ppo.init_params`, `ppo.update`, `train._batch` for one `train.train(cfg)` call and restores them in a `finally` (also on error; double install refused).
- Warm start: actor layers from `weights.json` by path and sha256 (the TR-3 loader's checks plus sizes (263, 64, 64, 11); any mismatch, empty sha, wrong format, sizes or macros raises before anything is replaced); critic from `init_params(seed)`; fresh Adam.
- Warm-up: the first 10 `ppo.update` calls fit the critic only with a private Adam state (own step counter, discarded). The actor is a separate MLP from the critic in `ppo.py` (no shared layer), so it is neither read for a gradient nor written.
- Penalty: `-0.25` on the last reward of each episode with `outcome == "draw:time_up"` and `status` not starting `aborted`, before GAE, applied to copies. The episode dicts are not modified, so `mean_return`, `mean_terminal`, `diag` and `games.jsonl` count a draw as a draw (this is cleaner than the proposal, which noted `mean_return` would include the penalty). The penalty count per update goes to a new file `ft_events.jsonl` in the run directory; `log.jsonl` keeps TR-3's keys.
- `TR3FTConfig(TR3Config)` adds `init_weights`, `init_sha256`, `critic_warmup_updates=10`, `time_up_draw=0.25`, and sets `seed=1`, `total_seconds=1200`, `lr=2e-4`; they reach `config.json` through `asdict`. All other PPO settings, snapshot gate (every 5, pool 6, integrity on), stop rules, `fail_on_policy_error=True`, evaluation and logging are the existing trainer's. Parser defaults are the approved run (mix, redistribution, `--vocab tr3`, broad eval every 25 with 1 seed, out dir), and the entry point refuses an existing out dir, a missing `--init-sha256`, and a wrong sha before creating the out dir.
- Sighting-rate and search-share metrics: not added. The evaluation rows already carry `sighted`; the training log carries `diag`. No scored code touched.

## Paths
- `tools/rl_ft/__init__.py`, `tools/rl_ft/train_tr3_ft.py` (new)
- `tests/test_TR3_FT.py` (new, 33 tests)
- `tests/fixtures/tr3_ft/tr3-run-1-weights.json` (new; byte copy of TR-3 `weights.json`, sha256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, 446,687 bytes, checked by a test; needed so QA can run the loader tests without the run folder)
- this report

## Acceptance criteria → evidence
| # | Criterion (brief / #298) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Loaded weights reproduce TR-3 outputs on a probe set | Yes | `test_loaded_actor_reexports_to_the_same_bytes` (re-export is byte-equal, sha 7723bcee), `test_loaded_weights_reproduce_the_tr3_outputs_on_a_probe_set` (training-side logits equal the shipped pure-Python `load_net_tr3` logits to 1e-9 and same argmax on `snapshot_gate.probe_set("tr3")`), seeded-critic and fresh-Adam test |
| 2 | Actor params and outputs unchanged in warm-up | Yes | `test_actor_parameters_and_outputs_are_unchanged_during_the_warmup` (bit-identical arrays and logits after each of 3 warm-up updates, critic moved, actor Adam state empty, update 4 moves the actor); stubbed end-to-end run of 10 updates exports the actor with sha 7723bcee exactly, 12 updates differs |
| 3 | Critic Adam correct | Yes | `test_critic_adam_in_the_warmup_has_the_right_bias_correction` (by-hand Adam, 2 steps, clip included, atol 1e-12) |
| 4 | Penalty exactly once per genuine time-up; not on other draws, wins, losses, aborts | Yes | `test_only_a_genuine_time_up_is_penalised[...]` (win, loss, both_died, abort with time_up label, abort with no outcome), `test_a_time_up_loses_exactly_d...` (exactly `-0.25` on the last reward, inputs not mutated), empty-episode and d=0 test, wrapped-batch-equals-original-on-hand-penalised test, real-episode test (`time_limit=60` gives `draw:time_up`, `max_frames=30` gives `aborted`) |
| 5 | Never in logs or terminal counts | Yes | stubbed run: `mean_terminal` and `mean_return` equal the no-penalty values, penalty only in `ft_events.jsonl` |
| 6 | Existing trainer behaviour unchanged | Yes | no residue after normal exit, exception, bad sha; TR-2 (2 episodes) and TR-3 (3 episodes) rollout digests pinned from 7996dc5, equal with and without the wrappers installed; a default `ppo.update` after a wrapped run moves the actor at once; no `tools/rl` file mentions the new fields |
| 7 | Manifest c4a0034e unchanged | Yes | `test_the_protocol_manifest_still_matches...`: regeneration equals the committed file, sha starts `c4a0034e`, no `rl_ft` entry |
| 8 | Mix, seed, lr, warm-up, time, out dir, refusals, snapshot checks and stop rules kept | Yes | `test_defaults_are_the_approved_configuration`, `test_refuses_an_existing_out_dir_a_wrong_sha_and_a_missing_sha`, config.json fields test; the trainer's gate and stop code is untouched |
| 9 | Kicker not held out | Yes | `test_the_kicker_is_train_only...` (manifest lists `baseline-kick-v1` as training-only; no C2 out-of-mix opponent in the mix) |
| 10 | No training, H7, heldout, V7, --live | Yes | source-scan test; only stubbed rollouts |

## The exact command (not run)
Run from a clean worktree at the frozen commit that contains this branch, with `tools/rl/logs/tr3-run-1/weights.json` present there (the run folder lives in the `sm-tr3-run` worktree; the path is read only). Needs Saad's approval of this exact command and commit.

```sh
uv run --frozen --extra play --extra train python -m tools.rl_ft.train_tr3_ft \
  --init-weights tools/rl/logs/tr3-run-1/weights.json \
  --init-sha256 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab \
  --out tools/rl/logs/tr3-ft-run-1 --seed 1 --seconds 1200 --workers 2 \
  --opponent-mix baseline-lurk-spk1=30,baseline-4-spk1=14,baseline-disguise-spk1=10,baseline-weapon-spk4=14,baseline-kick-v1=10,snapshot=22 \
  --redistribute-no-snapshot --vocab tr3 --broad-eval-every 25 --broad-eval-seeds 1 \
  --critic-warmup-updates 10 --time-up-draw 0.25
```

Configuration it produces (`config.json`): seed 1, 1,200 s, 16 episodes per update, 2 workers, lr 2e-4, clip 0.2, 4 epochs, minibatch 256, vf 0.5, ent 0.01, gamma 0.995, lambda 0.95, hidden 64-64, snapshot every 5 with pool 6, integrity gate on, redistribution on, vocab tr3, 8 greedy eval episodes per update, broad eval every 25, final check 2 seeds; `init_sha256` 7723bcee...7ab, `critic_warmup_updates` 10, `time_up_draw` 0.25. Extra output files: `ft_events.jsonl`. The lr is not a flag; it is fixed at 2e-4 in `config_from_args`. Evaluation after the run: `--vocab tr3 --label tr3-ft --sha <new weights sha>`, C7 with `mix_check(rows, mix=dict(FT_MIX))`.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_TR3_FT.py
32 passed, 1 skipped in 1.71s (first run); with the report committed: 33 passed in 1.80s
```
(the skip is `test_the_report_command_parses_to_the_default_configuration` before this report existed; it runs once the report is committed)

```
uv run --frozen --all-extras pytest -q -rfs      (once, on the clean committed tree at c10be4a, before this report was added)
4663 passed, 72 skipped, 49 xfailed, 11 warnings in 860.46s (0:14:20)
```
No failures. The skips and xfails are the existing ones (for example PIL missing for the web-build test).

## Findings
- [note] The brief says the manifest "(72 files)". The committed manifest has 83 code entries (agents 21, evaluation 30, pop 18, tools_rl 11, tests 2, start_distribution 1); 72 is the count without `tools_rl`. The test pins both; the sha `c4a0034e...` regenerates unchanged.
- [note] During the 10 warm-up updates `log.jsonl` rows show `policy_loss` 0, `clip_frac` 0 and `entropy` 0 (the actor is not evaluated); `value_loss` is the critic's. `ft_events.jsonl` marks them `critic_only: true`. The updates and the greedy eval per update still run, so the first rows show TR-3's play.
- [note] A warm-up update is counted per non-empty batch (the trainer skips `update` on an empty batch), so with `fail_on_policy_error` on, one update per iteration.
- [note] The critic's Adam moments are discarded after warm-up as the proposal specified, so the first normal update starts both networks with cold Adam state.
- [note] `mean_return` in this run's log is unpenalised, so it is comparable with TR-3's; the proposal had expected the opposite.
- [note] Snapshots at updates 5 and 10 are exactly TR-3 (actor frozen), as designed in the proposal.

## Known limitations
- No game was played by the new code except two short real episodes in the penalty test (`time_limit=60`, `max_frames=30`); the full run path (forked workers, gate, final check) is exercised only with a stubbed rollout function. The wrappers are installed before the worker pool forks; workers only call `env.play_episode`, which is unwrapped.
- No performance claim of any kind.

## Unresolved findings
None.

## Requested next action
QA: review `ml/TR3-FT` at c10be4a (this report is committed after it); verify against #298's QA list and run the suite once on a clean tree. Then the Evaluation Specialist reviews the wiring and the command without training.

## Student decision required
None here. Saad approves the exact command and commit before any run (#298).
