---
handoff_id: HO-TR3-FT-qa
task_id: TR3-FT-qa
date: 2026-12-10 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR3-FT-IMPL-ml-agent.md@4db0153 (ml/TR3-FT); docs/final/orchestration/tasks/TR3-FT-qa.md@74a2833 (main); decision #298; reports/TR3-FT-PROPOSAL-ml-agent.md@e5facd9 (named by the brief, read for context)
source_branch: gate/TR3-FT-qa
source_commit: base 4db0153 plus the QA test commit (the receiver records this report's own sha)
reviewed_commit: 4db0153d381b8ee0845f8eac38145fe2f57f5047 (code c10be4a)
verdict: ACCEPT
---

# TR3-FT-qa: QA report (Gate 1)

Status: done. No training, H7, heldout, V7 or `--live`. Only synthetic batches and a stubbed rollout worker were used.

## Work completed
Read the wrapper (`tools/rl_ft/train_tr3_ft.py`) against `tools/rl/ppo.py` and `tools/rl/train.py`, ran the full suite once on the clean tree at 4db0153, and wrote 10 independent probes in `tests/test_TR3_FT_qa.py`. The trainer digests were recomputed on `git archive` exports of older commits instead of trusting the self-pinned values.

## Paths
`tests/test_TR3_FT_qa.py` (new, 10 tests); this report. No production code or existing test touched.

## Acceptance criteria → evidence (#298 QA list)
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Fixture weights (sha 7723bcee...7ab) are byte-identical to the run folder copy and reproduce TR-3 outputs | Met | `shasum -a 256` of fixture and `/Users/.../sm-tr3-run/tools/rl/logs/tr3-run-1/weights.json` both 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab; QA test compares bytes. `test_warm_started_actor_equals_an_independent_forward_pass_of_the_json`: wrapped `init_params` actor logits equal my own numpy tanh forward of the JSON (atol 1e-12) on 40 random inputs |
| 2 | Actor params and outputs unchanged across 10 warm-up updates; no shared layers | Met | `test_ten_warmup_updates_...`: after each of 10 wrapped `ppo.update` calls the actor arrays are `array_equal` to the JSON and logits bit-equal, critic moved, no actor Adam keys, `opt.t == 0`; update 11 moves the actor. `test_actor_and_critic_share_no_array_or_layer`: `np.shares_memory` False for every pair; in `ppo.py` the actor and critic are separate `_mlp`s, separate `_forward/_backward/_adam` calls (lines 36-43, 126-135) |
| 3 | -0.25 once per genuine draw:time_up; sign; no other draws, aborts, wins, losses; not in logged returns | Met | `test_minus_quarter_once_per_genuine_time_up_only_...`: `--time-up-draw 0.25` parses to +0.25; of 8 episodes (2 genuine time-ups; win, loss, both_died, time_up with `aborted:` status, ongoing abort, no outcome) only the two get a delta of exactly `[0,0,-0.25]` on the last step, inputs untouched. `test_wrapped_batch_applies_it_end_to_end...`: the wrapped `train._batch` return of the draw drops by 0.25, the win episode is identical. Reading `train.py:389-427`: `returns`, `mean_terminal`, diag and games log use the unmodified `eps`; the penalty only enters the `_batch` copy |
| 4 | Scoring and nine thresholds unchanged; manifest c4a0034e regenerates | Met | `git diff 7996dc5 4db0153 --stat -- evaluation tools/rl agents pop` is empty; `shasum` of `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json` = c4a0034ea0b7...a76; implementer's regeneration test passes in the suite |
| 5 | Snapshot integrity and stop rules active under the wrapper | Met | `test_the_integrity_gate_is_active_...`: with the wrapper, a stubbed run at update 5 calls the real `snapshot_gate.check_snapshot` (accepts the TR-3 snapshot); a forced rejection writes `snapshot_rejections.jsonl` and raises `TrainingError`. `test_a_policy_error_stops_the_run_...`: a rollout error raises `TrainingError`, no `weights.json`. Config has `snapshot_integrity` and `fail_on_policy_error` true |
| 6 | Wrappers restored after run and on error; existing trainer unchanged; TR-2/TR-3 rollout digests equal pinned TR3-FINAL/TR3-WIRE values | Met | `test_wrappers_restored_when_the_body_raises`, and the policy-error test checks identity of the three attributes after a failed run. The FINAL and WIRE reports pin no hex digests (WIRE compared against a `git archive`), so I generated them independently from `git archive` exports of acb9bd5 (pre-wiring), bf52259 (WIRE-fix), 73ce79a (TR3-FINAL) and 7996dc5 with the implementer's digest recipe: TR-2 `4447b759...2bd5` on all four, TR-3 `7be4893e...849c` on the last three (acb9bd5 predates the kicker). Both equal `_EP_DIGEST_TR2` and `_EP_DIGEST_TR3` in `tests/test_TR3_FT.py`, which pass in the suite and compare with and without the wrappers |
| 7 | Report command parses to lr 2e-4, seed 1, 1200 s, mix 30/14/10/14/10/22, refuses existing out dir | Met | `test_report_command_parses_to_the_approved_run` extracts the command from the report and checks seed, seconds, lr, workers 2, mix, warm-up 10, penalty 0.25, vocab tr3, snapshot every 5 / pool 6, broad eval 25, redistribution, gate; `main` with an existing out dir exits 2 |
| 8 | No files changed outside tools/rl_ft, the test, fixture, report | Met | `git diff --name-only 7996dc5 4db0153`: report, `tests/fixtures/tr3_ft/tr3-run-1-weights.json`, `tests/test_TR3_FT.py`, `tools/rl_ft/__init__.py`, `tools/rl_ft/train_tr3_ft.py` |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider      (once, clean tree at 4db0153, before my test file existed)
4664 passed, 71 skipped, 49 xfailed, 11 warnings in 883.01s (0:14:43)
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_TR3_FT_qa.py     (my probes, separate)
10 passed in 0.99s
```
No failures. The 71 skips and 49 xfails are the existing ones (for example PIL missing). The implementer's 33 tests are inside the 4664.

## Findings
No blocker, major or minor findings reproduced.
- [note, unverified concern, not blocking] Trainer behaviour is exercised end to end only with a stubbed rollout worker. Forked workers, the real gate on a trained snapshot and the final check on real games are not run here (no training allowed). The first real run should be watched.
- [note] The first two snapshots (updates 5 and 10) are exactly TR-3 and the first 10 log rows show `policy_loss`/`entropy`/`clip_frac` 0 by design; `ft_events.jsonl` marks them `critic_only`. Agree with the implementer.
- [note] Brief says "72 files" in the manifest; the implementer reported 83 code entries (72 without `tools_rl`). Not a defect.
- [note] The warm-up is counted per `ppo.update` call, so an update with an empty batch does not consume one. Irrelevant under `fail_on_policy_error`.

## Not checked
No real training game, forked pool run, final check, Evaluation Specialist wiring review, or live model. Original DOS assets not used. Browser build not in scope.

## Known limitations
My digest recomputation uses the implementer's digest recipe, so it shows the trainer is unchanged under that recipe only.

## Requested next action
Orchestrator: route to the Evaluation Specialist wiring review per #298, then Saad approves the exact command and commit.

## Student decision required
None.
