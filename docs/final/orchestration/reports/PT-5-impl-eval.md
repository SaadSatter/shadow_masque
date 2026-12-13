---
handoff_id: HO-PT-5-impl-eval-evaluation-specialist
task_id: PT-5-impl-eval
date: 2026-12-07
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-5-impl-qa.md@35452ee (gate/PT-5-impl-qa; reviewed fix/PT-5-impl@ae9aa15); docs/final/orchestration/tasks/PT-5-impl-eval.md@3c1dadf
source_branch: gate/PT-5-impl-eval
reviewed_commit: 35452eecb5feda7c70f209f32d017763a4459143
verdict: ACCEPT WITH NOTES
---

# PT-5-impl-eval: Gate 2 on the R-V-PT5 gate cut

Everything below is a development-start diagnostic (training combos and the V7 validation starts, greedy, seed 10000), run with `evaluation/tr2_eval.py` (unchanged) at the reviewed commit and, for comparison, at the pre-fix base e9eb09c (extracted with `git archive`). No held-out or H7 path opened, no retraining, no `--live`. These numbers are not policy performance (#264.7); final baselines are recomputed on the integrated commit.

## Findings
- [note] F1, TR-2 checkpoint still loads. `agents/rl/weights/ppo-scroll-run-3.json` SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab, loaded through the hash-checked loader. The file is byte-identical at e9eb09c. `git diff 35452ee ae9aa15 -- agents tools evaluation` is empty (the fix touches `pop/versus.py` only).
- [note] F2, observation contract unchanged. The recursive key set of every `observe()` result, collected across 8 games (training p00f and V7-1, V7-2, V7-7, both seats), is identical between e9eb09c and the reviewed commit. No new key. The legal-action list code is not in the diff. Observation/encoder/leak tests: 120 passed (`test_rl_encoder`, `test_rl_policy`, `test_rl_run1_shipped`, `test_leakage`, `test_trace_replay`, `test_ML_SD1_6_replay_logging`, `test_t28_leaks`, `test_TR2I_eval`, `test_qa_pt5_impl_gate_cut`). This is a targeted run, not the full suite (PT-4 may be running one).
- [note] F3, QA N3 (shortened own `motion.to`). Confirmed no hidden fact exposed. `_motion_view` is unchanged; the opponent still gets `to` only through the #155 sight rule. The gate's state is already in the same window (`state/gates[]`), so the cut reveals nothing the observation did not carry. Effect on TR-2's inputs: the PPO encoder (`agents/rl/encoder.py` lines 152-160) reads only `motion.effect` (moving flag, leap flag), never `to`, so the network inputs derived from motion are the same for a cut move as for an uncut one at that frame. The macro layer does read `me.motion.to` (`agents/macros.py` 356-362, projected pose) to plan the next input, so after a cut the macro's projected cell shortens to the true landing cell. That is a more accurate view, not a different action set. The effect is real but small (F5).
- [minor] F4, V7-1/B exploit is closed (diagnostic). V7/V7-1/B vs baseline-4: old win at frame 485, new win at frame 2679 (cut at frame 6, rival at (2,1,3) held before the barred cell (2,1,4)). TR-2 does not cross the gate any more; it still wins, 2194 frames later. Any TR-2 evidence that relied on that early win does not hold under the new rule. V7-1/A is unchanged (same trace hash).
- [minor] F5, one further changed game and a new loss. V7/V7-7/B vs baseline-4: old win (1377 frames), new loss (221 frames). The cut fired at frame 197 on the policy seat, to the origin (the move was spent in place, no crossing), and the game diverged and was lost at 221. One game, one start, greedy; cause beyond the divergence not analysed. It is a real change of result on a development start, so the greedy baseline-4 count moves from 79W/1L to 78W/2L (the other loss, V7-4/A at 381 frames, is unchanged). The TR-2 criterion constant `LOSSES_V7 = 2` in `evaluation/tr2_eval.py` is a pre-registered threshold on the old rule; I did not compare against it because TR-2-V numbers were produced under the old engine, and I changed no criterion.
- [note] F6, scope is narrow. Across all 208 games played (80 greedy baseline-4, 128 greedy specialists: disguise and weapon baselines), a gate cut fired exactly twice, both on the TR-2 seat (B) in V7-1 and V7-7, and those are exactly the two changed traces. 206 games are trace-identical (state hashes equal), including all 64 disguise-baseline and all 64 weapon-baseline games, with no change of result. Baseline-4 and the weapon baseline are unaffected apart from F4 and F5. The scripted baseline never triggered a cut in this sample.
- [note] F7, fairness. The cut lives on `Rival` and applies to both seats and any controller. In this sample it hit only the policy, but that is a sample property, not a rule asymmetry; the baseline's macro layer uses the same `motion.to`.
- [note] F8, QA notes N1 and N2 stand and are not evaluation matters: a rival shoved into an open gate cell can walk out; hang climbs and hit pushes are not cut. N2 matters for the policy only on a new layout.

## Determinism and replay
Eight games (including both changed ones) were each played twice; every pair gave the same final snapshot hash (assertion in my script). Comparison runs at the two commits: all 206 unchanged games have identical `final_snapshot_sha256`. QA's two-run tests for both seats pass. Replay is not new evidence.

## Results table (development diagnostic, greedy, seed 10000, no fallbacks, no aborts, no policy errors)
| Block | Games | Old (e9eb09c) | New (35452ee) | Traces changed |
| --- | --- | --- | --- | --- |
| baseline-4 (80 conditions) | 80 | 79 W / 0 D / 1 L | 78 W / 0 D / 2 L | 2 (V7-1/B, V7-7/B) |
| disguise + weapon baselines (training combos) | 128 | 128 W | 128 W | 0 |

Wilson intervals are not reported: one greedy game per condition, 40 distinct starts, so intervals would imply independence that is not there.

## Gate 2 headings
Leak findings: none found. The diff is `pop/versus.py` Rival internals plus tests and docs; observation key sets identical across 8 games; leak tests pass. QA's two hidden-information tests stand.
Baseline fairness: unchanged. Same rule for both seats and both controllers; baseline unaffected in 206 of 208 games (the two changes are policy-seat games).
Reward and training method: unchanged, not re-run. No weights retrained or chosen by score.
Checkpoint reproducibility: SHA-256 254690a8...6ebab matches via `load_net`; file unchanged.
Train / held-out separation: not touched. `evaluation/heldout/**` not opened; H7 not run; `evaluation/**` and `agents/**` unchanged by the diff. V7 (validation_b) and training combos are development starts.
Evaluation validity and confounds: development starts only, one greedy seed, one training seed, 40 distinct starts; two games changed, so counts are descriptive. TR-2-V pre-registered numbers and all development evidence precede this rule and cannot be compared with post-cut numbers. A disclosure like the R-V22a one is needed for H7 (proposed below, not applied).
Local inference performance: not measured (no inference code changed); no number claimed.
Replay and fallback: no fallbacks, no aborts, no policy errors in 208 games per side; traces deterministic per commit.
Training-run readiness: not applicable to this task. TR-2 evidence at V7-1/B and V7-7/B does not hold on the new engine; whether to re-measure is Saad's call.

## Proposed disclosure (for the H7 package; not applied)
> Rule change after development evidence. R-V-PT5 (Saad, #249 PT-5(a), #264; `pop/versus.py`, 9f13b87) cuts a rival's move at the last open cell before a gate that bars on any frame of it. The TR-2 weights (SHA-256 254690a8...6ebab) and their development evidence were produced under the previous rule. In a read-only replay on 208 greedy development games, the cut fired in 2 games, both on the policy seat: V7-1/B (win at frame 485 became win at 2679) and V7-7/B (win became loss). This is a diagnostic and not an estimate of strength under the new rule.

## Student decision required
Saad: whether the TR-2 development evidence (notably V7-1/B and V7-7/B) is re-measured on the integrated engine, or kept labelled "old rule". Not a Student decision.

## Not checked
Full pytest suite (QA ran it); sampled arms and the lurk blocks (not asked); cause of the V7-7/B loss; browser build and latency; hang-climb or shove paths through a gate on any layout.
