---
handoff_id: HO-T28-prep-evaluation-specialist-stepC
task_id: T28-prep (Step C)
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-prep.md@aa01903 (Step C and the Step C dispatch note); reports/T28-prep-tech-lead.md@f4359c5; proposals/T28-prep-final.md@f4359c5; reports/T28-prep-dist-eval.md and proposals/T28-start-distribution.md@2029fff
source_branch: gate/T28-prep-eval
source_commit: 583250b (my test commit on f4359c5; this report's own commit is the branch tip)
reviewed_commit: f4359c5 (task/T28-prep; code b6063ac)
verdict: READY FOR SAAD (with notes; three small text and label fixes are recommended before the seal, none changes what Saad is asked to decide)
---

# T28-prep Step C: evaluation-specialist report (review of Step B)

Status: done. No training (not even a smoke), no H7 or validation start generated or sealed, no H6 run, no paid call, no production code touched. The trial merge lived in a scratch worktree and was not pushed.

## Work completed
1. Read the brief, the Tech Lead report, `T28-prep-final.md`, my Step A report, and the full diff 2029fff..f4359c5.
2. Re-derived the load-bearing claims independently (six tests in `tests/test_eval_t28prep_review.py`, all pass).
3. Went through each point of the Step C dispatch note (below).
4. Trial-merged `task/T28-prep` (f4359c5) with `experiment/scroll` (b9f96a0) in a scratch worktree and ran the full suite there.

## Paths
New: `tests/test_eval_t28prep_review.py`, this report. Nothing else changed.

## Acceptance criteria -> evidence
| # | Point in the Step C dispatch note | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Encoder diff not applied; `view` guard test | Understood; a precondition, honestly stated. The test is a guard, not failing-first | Section "Findings" F1 |
| 2 | D1 split (`DisguiseMonitor` room default vs `make_monitor` sight) | Acceptable, with one stale label | F2 |
| 3 | `COMBOS` vs `TRAIN_COMBOS`; two smoke tests monkeypatch `COMBOS` | Correct; the smoke tests lose their shortening | F3 |
| 4 | `final_eval_seeds` 4 -> 2 | Equal cost, equal coverage; disclose | F4 |
| 5 | Ledge-scenario deviations | Acceptable, disclosed | F5 |
| 6 | H7 pool 62 cells / 19 pairs | Reproduced | F6 |
| 7 | #170 consistency: scratch merge with b9f96a0 | Clean merge, no conflict; suite result below | F7 |
| 8 | Verdict on `proposals/T28-prep-final.md` | READY FOR SAAD with notes | top of report |

## Tests run
```
git worktree (scratch, detached): f4359c5 + merge b9f96a0 (no conflicts; committed locally as 68a35ad, never pushed)
uv run --frozen --all-extras pytest -q -rfs -p no:cacheprovider
1 failed, 2579 passed, 33 skipped, 6 xfailed, 2 warnings in 447.10s (0:07:27)
FAILED tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing

(same test alone on experiment/scroll b9f96a0, scratch worktree, no T28-prep code)
FAILED tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing  (1 failed in 0.07s)

uv run --frozen --all-extras pytest -q tests/test_eval_t28prep_review.py
6 passed in 0.53s

uv run --frozen --all-extras pytest -q tests/test_rl_t16_followups.py tests/test_rl_t17_withhold.py
10 passed in 29.01s

python3 tools/eval/h7_rule.py          (counts only)
pool 62 {'upper': 34, 'mid': 25, 'ground': 3}; 19 disjoint 9-column pairs, 16 needed
python3 evaluation/t28prepdist/check_separation.py   -> all asserts held (exit 0)
shasum -a 256 evaluation/heldout/H6.json -> d013152a84aed5d6ddf189a306e1dfa66f8b178a68dde2f6d5039684e82a5266 (unchanged); ledger.jsonl 1 row
```
The Tech Lead's own full run on the unmerged branch was `2557 passed, 33 skipped, 6 xfailed` (not re-run by me on that tree; I ran the merged tree, whose only failure is T38's, see F7).

## Findings

**F1 (note, a precondition, not a defect). Encoder diff not applied.** `obs["view"]` exists (`pop/versus.py:1217`), so the diff is feasible. The encoder still has `SIGHT = 5` (`agents/rl/encoder.py:29`). Training on it would teach stale inputs. `tests/test_t28prep_encoder_view.py` passes today only because no `view` read exists; it is a guard, and it says so. Plain statement for Saad: this package is ready for his decision on the encoder diff (CQ-1) and the run, not for a run. The seal must come after the diff because the protocol freezes the encoder between seal and run; the final proposal's precondition order (encoder, review, seal, train) is right.

**F2 (minor). D1 split.** Reproduced the reading split: bare `DisguiseMonitor()` scores by room (#59); `spec.make_monitor` passes `on_screen="sight"` for every D1 start; only `evaluation/suite.py` calls `make_monitor` outside tests, so every real D1 run uses sight, and the result carries `copresence_scope: "figure_sight"`. I re-ran the parity test over every cell of every room (6 rooms x 30 cells, 32,400 ordered pairs): `figure_visible` equals `Duel.sees_figure` on all of them (Step B sampled four rooms). Stale label, **not pinned by any test**: `evaluation/suite.py:39` `DECISIONS_IN_FORCE["D1_on_screen"]` still says "the other rival is in the agent's room at no frame (decision #59)", and `tools/eval/run_versus_suite.py:197` writes it into every run manifest. A manifest would then name the wrong reading beside rows scored by the right one. Fix before the first screening run: change the string to the #168 wording (Tech Lead; `evaluation/suite.py` is not in my paths). Also `tuning.json` D1 text cites #59 (disclosed by Step B).

**F3 (minor). `COMBOS` / `TRAIN_COMBOS`.** Verified: `TRAIN_COMBOS` has 96 entries, 64 distinct (16 pairs x 2 seats x 2 orders); `COMBOS` is unchanged (32). `final_check` plays the 32 old combos plus the 32 distinct combos of pairs 8 to 15 = all 64 (test `test_every_distinct_train_combo_is_covered_by_the_final_check_plan`). The t16 and t17 `monkeypatch(env, "COMBOS", COMBOS[:2])` now shorten only the old half, so each of those smoke final checks plays 34 episodes, not 2; the ten tests pass in 29 s (about 5 s each). They still test what they meant to (policy-error counting, withholding); they are slower. Not a defect. Related, unchanged and worth knowing: the in-loop greedy evaluation uses `_combo(k)` for k < 8, which is pairs 0 and 1 (ground) only, so the per-update `eval` log says nothing about ledge starts. It is logging, never used to choose weights.

**F4 (note). `final_eval_seeds` 4 -> 2.** 64 distinct combos x 2 = 128 episodes, the cost of the old 32 x 4. Per-combo seed count halves. Disclosed in the report and the code comment; a config value, not a tuned number. Accept.

**F5 (note). Ledge scenarios.** Eight starts (D1L, B2L, I3L, F5L, two each), seat A is the subject, no seat-B mirrors (`tuning.json` has them), so seat-B behaviour on ledges is not screened. The I3 decoys cost two pool cells. They were checked to load and run 90 frames, not for difficulty or for a sensible baseline result. I checked every rival cell and every guard-span cell of these scenarios against every H6 cell and span: no overlap (`test_ledge_scenarios_share_no_cell_or_guard_cell_with_h6`). Tuning-versus-training overlap is by design (the 12 new cells are the subject/rival cells), as in the midterm tuning set. Accept as screening material, which is how the proposal labels it.

**F6 (note). Pool.** Reproduced: 136 floor cells, 54 used, pool 62 (upper 34, mid 25, ground 3), 19 guaranteed disjoint pairs against 16 needed. The margin is 3 pairs. The rule fails rather than relaxes if it runs short, which is the right failure. Step A said 21; two decoy cells and the ledge-scenario cells explain 21 -> 19. Ground-floor H7 remains impossible (3 cells), so the by-stratum report and the no-ground-claim wording stand.

**F7. #170 consistency, scratch merge.** `git merge b9f96a0` into f4359c5: automatic, **no conflicts**. T38 touches `docs/`, `play.py`, `web/{bridge.py,keys.js,online.js}`, `tests/browser_t38/`, `tests/test_eval_t38_gate2.py`, `tests/test_t38_rig_key.py` and reports; **nothing under `pop/`, `agents/`, `tools/` or `evaluation/`**. So the trap key cannot change the training, tuning or held-out paths in code, which backs the proposal's argument (it was argued, not checked, in Step B; now checked by diff and by the suite). Suite on the merged tree: **1 failed, 2579 passed**. The one failure, `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`, is caused by five tracked PNGs that T38 added (`docs/final/orchestration/reports/T38-qa-evidence/*.png`; the test allows only manifest images and generated art). It fails identically on `experiment/scroll` b9f96a0 alone, so it belongs to T38/experiment/scroll, not to T28-prep. It needs a decision before `experiment/scroll` merges anywhere (move the evidence out of tracked PNGs, or Saad/Tech Lead amends the test); I did not touch it. The merged tree has 23 more tests than Step B's 2557-pass run (T38's), and does not include my six. Not pushed.

**F8 (minor, a wording error in a statistical statement). Criterion 3 threshold.** `T28-retrain.md` section 7 item 3 and `T28-prep-final.md` say "not wholly below 50 %" "fails only at about 2 wins or fewer in 16". I computed the Wilson 95 % interval at n = 16: the upper bound is 0.463 at 3.5 win-equivalents and 0.495 at 4, 0.526 at 4.5. So the bar fails at **4 win-equivalents or fewer** and passes at 4.5 or more (a win is 1, a draw 0.5). The bar is stricter than the text says, and it is still a "not collapsing" bar: 5 wins of 16 passes (0.14 to 0.56). Saad should read it that way. Fix the sentence before the seal (Tech Lead). The criterion also states two readings (wins minus losses not below the baseline's own; interval not wholly below 50 %) without saying which decides; the baseline mirror is reported, not used in the pass rule. Pick one before the seal and write it down.

**F9 (minor, a control that was side-stepped, not broken). Held-out source scan.** `tests/test_gate_w3_eval_T07_probes.py:31` forbids the text `evaluation/` in `tools/rl` source. `env.py` now reads `evaluation/t28prepdist/train_distribution.json`, and avoids the scan by building the path from parts (`/ "evaluation" / "t28prepdist"`); the code comment says so. No held-out file is reachable: the target is a generated training file, the path is checked by a Step B test, and I added `test_distribution_file_is_the_only_evaluation_path_the_trainer_reads` (path resolves only under `evaluation/t28prepdist`, no `heldout`, `h6`, `h7` or `validation` in it). Still, a scan that must be evaded is a smell. Cleaner: move the generated JSON under `tools/rl/` (a Tech Lead move; the Step A scripts regenerate it). Not a blocker, because the hash-checked held-out loader, not a path scan, is what guards H6.

**F10 (note). Consistency with the training-method rules in my procedure.** Terminal reward dominates, opponent mix 50/50 baseline-4 and snapshot (#167), seat and order cycle, last weights exported once after the loop with no score-picked checkpoint (existing test, still green), hyperparameters and seed recorded in `summary.json`. Training uses default guard posts only; H7's guard layouts stay untrained, as the claim says.

**Reproduced failures:** none. **Unverified concerns:** wall time (5,100 s cap is a cap, not a forecast; ledge episodes may be longer; no step rate measured); I3 decoy placement difficulty; trap and guard-sight interactions on ledge routes (only 120-frame engine loads of every pair, both seats, both orders, were run).

## Known limitations
No run, by instruction: nothing on checkpoint reproducibility, inference latency, replay or fallback was measured, and nothing in this change touches them. "Strong" is the baseline's room model extended to the world, not the engine. D1 re-scoring of old rows is not done (history). I did not read `PROTOCOL.md` 3.1 against 3.2 beyond the five corrections.

## Unresolved findings
- [Tech Lead, before the first screening run] F2 `DECISIONS_IN_FORCE` string; F8 sentence and the deciding reading; optional F9 file move.
- [Saad] encoder diff approval (CQ-1); acceptance of margin 19 vs 16 pairs and of no seat-B ledge mirrors; the explicit training go (#172) and the 85-minute cap (more than 10 minutes).

## Requested next action
Orchestrator: Gate 3, then present `proposals/T28-prep-final.md` to Saad with F1, F2, F8 and the choices above. Nothing may be generated, sealed or trained until Saad approves the encoder diff and the run.

## Student decision required
none

## Gate 2 headings
Leak findings: none found. Probed: no observation, action, encoder or runner change on this branch (diff 2029fff..f4359c5 touches the monitor, evaluator spec, trainer start list and docs); the evaluator monitor reads true state only in the evaluator (parity-tested against the seat-side `sees_figure`); the encoder names no hidden source and the only allowed future read is `obs["view"]` (guard test, passes); trainer source names no held-out path (F9).
Baseline fairness: unchanged ("baseline-4, path margin 1"); the training opponent mix and the evaluation baseline are as in #167.
Reward and training method: unchanged. Last weights exported once after the loop, no score-picked checkpoint. Start list is now 16 pairs, 96-entry cycle, 50 % ledge slots (tested). Final check covers all 64 distinct combos at 2 seeds.
Checkpoint reproducibility: not applicable (no weights); the start list is a committed generated file, reproduced by the Step A scripts.
Train / held-out separation: training cells vs H6 cells disjoint by two independent reads; ledge scenarios vs H6 cells and spans disjoint; H6 hash and ledger unchanged; H7 and validation not generated.
Evaluation validity and confounds: H7 about 95 % ledge, reported by stratum, no ground claim; map is fixed so the claim is configurations not maps; pool margin 3 pairs; n = 16 with an effective n below that; the pass bar is "not collapsing" and stricter than its text (F8); two-reading ambiguity to resolve.
Local inference performance: not measured; nothing trained.
Replay and fallback: not touched.
Training-run readiness: READY FOR SAAD to decide, NOT ready to run: needs the encoder diff (F1), F2 and F8 fixes, the seal before the run, and his explicit go. Wall time estimated, not measured: cap 5,100 s, 2 workers, $0 API.
