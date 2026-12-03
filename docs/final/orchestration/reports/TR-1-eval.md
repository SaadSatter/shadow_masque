---
handoff_id: HO-TR-1-evaluation-specialist
task_id: TR-1
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-1-eval.md@origin/main; reports/TR-1-ml-agent.md@6f48269; proposals/TR-1-training-spec.md@6f48269 (spec content authored at 706aa22)
source_branch: gate/TR-1-eval
source_commit: 6f48269
reviewed_commit: 6f48269 (code evidence c1f7389; 6f48269 differs from c1f7389 only by the two TR-1 documents)
verdict: ACCEPT WITH NOTES
scope: Gate 2 document review of the TR-1 training specification (no training, no optimiser step, no H7, no --live)
next_action: orchestrator Gate 3; Saad decides the open items in the spec and the recommendations below
student_decision_required: no
---

# TR-1: evaluation-specialist report

Status: done (read-only document and code review; nothing executed as training)

## Work completed
Read the spec and report at 6f48269, decisions #183 and #196-#204, and the code at c1f7389 (`tools/rl/train.py`, `completion.py`, `env.py`, `diagnostics.py`, `runs/run-1/*`) with `git show`. `git diff --stat c1f7389 6f48269` shows only the two TR-1 documents, so the code evidence holds at the reviewed commit. Ran no tests, no training, no timing.

## Paths
`docs/final/orchestration/reports/TR-1-eval.md` (this file). No other file changed.

## Acceptance criteria -> evidence
| # | Check | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Command reproduces the approved configuration; all else sealed default | yes | "Command and defaults" |
| 2 | Throughput method and updates-within-cap arithmetic | yes, with notes | "Throughput" |
| 3 | Floor, development validation, selection/export consistent with E1; no H7 selection; new items labelled proposals | yes, with notes | "Floor and validation", "Selection and export" |
| 4 | #204 summary fields and how they are produced | yes | "#204 summary fields" |
| 5 | Provenance (clean tree, commit) and rollback | yes, with notes | "Provenance and rollback" |
| 6 | Recommendation on reporter script and optional optimiser-timing run | yes | "Recommendations" |

## Command and defaults
Checked against `build_parser`, `config_from_args`, `parse_mix` and `TrainConfig` at c1f7389, by reading (the parser was not executed).
- `--opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50` parses to four kinds, all in `OPPONENT_KINDS`; weights match #204. They are normalised by their sum (100), so no hidden renormalisation.
- Substitution matches #204 and #203: a drawn `snapshot` with an empty pool is played by baseline-4, counted in `unavailable`, other weights untouched (`_plan`). The pool gets its first entry after update 5 (`update % snapshot_every == 0`), so the first usable snapshot is update 6, as the spec says.
- `--broad-eval-every 25 --broad-eval-seeds 1`: #203 (enabled in the command, not by default). Seed 901000+s, distinct from the per-update eval seed 900000. Broad errors are added to `eval_errs`, so they stop the run under #47.
- `--workers 2` (#197), `--seed 0` and `--seconds 5100` (#183). Every other `TrainConfig` value listed in spec section 1 matches the code (lr 5e-4, clip 0.2, 4 epochs, minibatch 256, gamma 0.995, lam 0.95, vf 0.5, ent 0.01, hidden (64,64), 16 episodes per update, shaping on, `fail_on_policy_error` True, diagnostics True, eval 8, pool 6 every 5). The mix uses a second stream `default_rng(seed ^ 0x4D325F4D4958)`; the main stream is untouched. No flag changes reward, hyperparameters or evaluation sets (#197). `snapshot_prob` is indeed unused when a mix is given.

## Throughput
The method is acceptable: the harness called `_plan` and `_run` and never `ppo.update`. Conditions are disclosed (loaded machine, untrained learner, one snapshot). Arithmetic rechecked: 5100/3.06 = 1,667 (run 1 is 4,801 s over 1,568 updates, 3.062 s); 5100/7 = 729; broad overhead of 3 to 10 % gives about 1,500 to 1,617 and 656 to 707. All correct. Every case clears the 100-update floor by a wide margin.
- [minor] The 1.0 s case: rollout 0.78 + eval 0.22 + broad 0.11 amortised is 1.11 s, so "about 5,000" is generous (about 4,600 with broad). It is labelled a lower bound on cost, so an upper bound on updates; do not quote it as an expectation.
- [note] The cap is checked only between updates, so the broad pass and the 128-duel final check fall outside the 5,100 s test. Run 1 overshot by about 13 s (4,812.6 s against a 4,800 cap). The margin to the 5,400 s course cap is 300 s; a trained policy plays longer games, so the final check may take longer than the 9.5 s measured untrained. Record `wall_seconds` against the cap.

## Floor and validation
Floor numbers match `completion.py` (100 updates, 50,000 steps, 20-update window, `WALL_CAP_SECONDS` 5100) and #183 (a miss is a result, not a retry). The three new reports are labelled `[P]` and are non-gating, which is correct.
- [minor, methodological] The learning-signal criterion (mean `train_win_rate_vs_baseline`, last 20 updates greater than first 20) is approved (#183) but its meaning changes under the new mix. The field counts only episodes whose opponent is `baseline`. In updates 1 to 5 the pool is empty, so baseline-4 plays about 75 % of episodes (25 % drawn plus 50 % substituted, about 12 of 16). Later it plays about 25 % (about 4 of 16, so a 20-update window holds about 80 episodes, and a row can be `None`). The first window is a larger and probably easier sample than the last, and the late rate is noisier, so the floor can pass or fail for reasons other than learning. I do not propose changing the criterion. Recommend the report state this and show beside the floor result the constant-opponent greedy series (`win_rate_vs_baseline_tuning`, 8 episodes per update, and the broad passes) over matching windows, labelled diagnostic.
- [minor] `final_check` is not the same set as run 1's. Run 1 used `final_eval_seeds` 4 over 32 combos (128 duels, 120 wins); the current default is 2 seeds over 32 midterm combos plus the distinct ledge combos (also 128 duels). Counts are not comparable. Spec proposal 2 (compare under identical E1 conditions) is the right route; say explicitly that the final-check win count is not compared with 120/128. The ledge combos come from `TRAIN_STARTS` beyond `TUNING_STARTS` while the summary key says "tuning"; I did not verify that those starts are tuning-only. Held-out separation is unaffected: `tools/rl/train.py` has no H7 or held-out reference by grep.

## Selection and export
Consistent with E1-revised and #202: last weights exported (`checkpoint_chosen_by_score: false`, export after the loop), one candidate identified by SHA-256, a failed final check renames to `weights.failed.json` (#50), no H7 in training, validation or selection, one H7 claim (D6), greedy the only H7 mode (D5), baseline-4 the only H7 and per-update eval opponent (D3). Snapshots are in memory only. Everything new is labelled `[P]`. No issue.

## #204 summary fields
Per-update `opponent_mix` (played), `opponent_sampled` (drawn), `opponent_substituted` and `snapshot_pool_size` are in `log.jsonl` (additive keys, non-default mix only); `opponent_sampled` correctly adds substituted games back to `snapshot` and removes them from `baseline`. Requested distribution and the substitution rule are in `config.json`. Per-opponent performance is in `diag.stochastic_train.by_opponent` (`diagnostics.py:196`); the greedy eval is baseline-4 only. The spec's gap is real: `summary.json` lacks these fields. I did not re-run the Gate 1 test that the spec says pins the summary key set.
- [minor] Per-opponent numbers come from stochastic training rollouts, not greedy play, and a specialist has about 0 to 5 episodes per update. The reporter should print the sample size beside each specialist rate.

## Provenance and rollback
Sound. Run commit `C` replaces c1f7389 with an empty-or-reviewed diff of `tools/rl/**` and `agents/rl/**`, a clean tree, HEAD equals `C`, a full suite on `C`, and the command line, SHA-256, times and exit code recorded. Rollback is deleting one folder; `aa2c0dd`, the original H7 artifact and `ppo-run-1.json` are untouched.
- [minor] `tools/rl/logs/` is not git-ignored (confirmed in `.gitignore` at c1f7389); only the ml-agent rule keeps output out of git. Require a `git status` check after the run, or an ignore line (a tracked-config change, Saad or a brief decides).
- [minor] The trainer cannot detect a dirty tree. Record `git status --short` output in the readiness package.
- [minor] The spec labels seed 0 `[P]`, but #183 already approves "Seed 0", so it is `[A]`. Only the folder name is new.
- [note] Do not claim bit-for-bit reproducibility of the run in the readiness package without a check; I did not verify it.

## Tests run
None. No pytest, training, timing, H7 or live call. Evidence is `git show`, `git diff --stat` and `grep` on committed text.

## Findings
- [minor] Learning-signal window confounded by the opponent-mix change.
- [minor] Final-check set differs from run 1's; counts not comparable.
- [minor] Seed labelled `[P]` but approved in #183.
- [minor] `tools/rl/logs/` not ignored; no dirty-tree detection.
- [minor] "About 5,000 updates" is optimistic; read as an upper bound.
- [note] Overshoot past the cap includes the broad pass and final check; margin to 5,400 s is about 300 s.
No blocker or major finding. No Bug Fix handoff needed; all items are document corrections or reporting additions.

## Known limitations
Optimiser cost, trained-policy rollout cost and trained-policy final-check cost are unmeasured, as the spec admits. The command was checked by reading the parser, not by executing it; the suite was not run.

## Recommendations (Saad decides)
1. Reporter script: recommend yes. Read-only, under `tools/rl/`, with a test, writing `training-summary.md` beside the run. It produces the #204 fields from `log.jsonl` and `config.json`, plus the floor result (`tools.rl.completion`), the constant-opponent greedy series beside the learning-signal figure, per-specialist sample sizes, and the command line and dirty-tree record. It must not rank or select checkpoints and must not read `evaluation/heldout/`. Needs its own brief and a QA pass before the run; it changes no trainer code and no success criteria.
2. Optional optimiser-timing run: recommend skipping it unless Saad wants a runtime forecast. Every estimate clears the floor and the cap is a ceiling. If wanted, keep it to a few updates on a scratch folder, under 10 minutes, with his approval quoted in the brief, and never reuse its weights.
3. Correct the seed label to `[A]` and add the learning-signal and final-check notes to the spec before Gate 3.

## Unresolved findings
The minor items above, for the orchestrator and Saad.

## Requested next action
Orchestrator Gate 3 after the spec labels are corrected. Saad decides open items 1 to 4 in the spec and recommendations 1 and 2 above.

## Student decision required
none
