---
handoff_id: HO-PT-2-eval-evaluation-specialist
task_id: PT-2-eval
date: 2026-12-05
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-2-ml.md@9b8e6c7 (and PT-2-fix-qa.md@4493311, read via PT-2-ml)
source_branch: ml/PT-2-ml
source_commit: 9b8e6c7
reviewed_commit: 9b8e6c7
verdict: ACCEPT WITH NOTES
---

# PT-2-eval: Gate 2 report (airborne-lunge rule R-V22a and its effect on TR-2)

Scope: targeted tests only; no training, no paid call, no `evaluation/heldout/**` access, no H7 file or package edited, no production file edited. The H7 package is not on the base (9b8e6c7); I read section 3 only via `git show f278035:` to fit the disclosure text.

## Checks done
| Check | Result | Evidence |
| --- | --- | --- |
| Boundary unchanged | Yes | `git diff --stat 0c705c0 9b8e6c7 -- pop agents tools evaluation` lists only `pop/versus.py` (+14) and the new `tools/rl/pt2ml_measure.py`. `pop/observation.py`, `pop/interface.py`, `pop/seats.py`, `pop/versus_runner.py`, `agents/**`, `tools/rl/env.py` and `evaluation/**` are unchanged. The change sits in `Duel._contacts`; it alters outcomes, not what a seat can observe or choose. The helper `_flier_clears_lunge` reads engine state and is not reachable from `observe`. |
| Targeted tests | 106 passed | `uv run --frozen --all-extras pytest -q tests/test_rl_encoder.py tests/test_pt2_fix_window.py tests/test_qa_pt2_fix_window.py tests/test_t41_encoder.py tests/test_rl_policy.py`: `106 passed in 4.58s` |
| TR-2 loads and plays | Yes | `shasum -a 256 agents/rl/weights/ppo-scroll-run-3.json` = 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab (matches the brief's 254690a8...). The measurement loads it with `T.load_checkpoint(path, sha)` (hash-checked) and played 160 games per side to completion at both commits. |
| Seat symmetry | Yes | The rule has no seat term (`isinstance(att, Rival) and isinstance(other, Rival)`, `self._move_frame[other.seat]`). In my re-run the changed games come in A/B pairs with identical frame counts (p06f A and B both 189 to 223; p06l A and B both 2703 to 2751). QA's window tests cover both seats (PT-2-fix-qa criterion 3). |
| Independent re-check of the ML measurement | Reproduced on a subset | Fresh `git archive` trees at 0c705c0 (before) and 9b8e6c7 (after), same script, blocks greedy-b4 and greedy-lurk, 160 games per side. Trace hashes differ in 6 games, all greedy-b4 (greedy-lurk 0): equal to the ML report's greedy-b4 6 and greedy-lurk 0. Lunge events at an airborne baseline from move frame 7: 6 both sides; hits on the flier 6 before, 0 after. Results identical: 147 W / 10 D / 3 L both sides. Changed games: p06f A and B (189 to 223), p06l A and B (2703 to 2751), V7-4 B (765 to 975, same as ML), V7-6 A (1797 to 1863); all wins that come later. Not re-run: greedy-spec and sampled-problem (248 of ML's 408 games per side); those figures are ML's alone. |

## Findings
- [minor] F1, comparability. Every TR-1 control value, TR-2-V threshold and the SD-1, TR-2-I and TR-2-V development numbers were produced under the old rule. The rule changed 19 of 408 ML games (4.7%) and 6 of 160 in my subset, delaying wins by 34 to 276 frames; no result changed. Draw rate and win length are the exposed quantities. Old-rule and new-rule numbers must not be compared. I agree with ML.
- [minor] F2, one-sided effect. In every changed game the shipped rival was the attacker and the baseline the flier. The old rule gave TR-2 an extra stab against baseline-4 and the new rule removes it, so the same weights face a slightly harder opponent. The rule does not favour the policy.
- [minor] F3, unmeasured. ML counted lunges at fliers, not flip-overs; whether TR-2 flips over the rival on purpose is unmeasured by ML and by me. Claim no more than "no game changed result in 408 (ML) / 160 (re-check)".
- [note] F4. Small samples: sampled-problem used 5 replicates, not the protocol's 20. The 19 of 408 comes from a few repeated starts (p04f, p06, V7-1, V7-4, V7-5, V7-6), not 19 independent games. Counts are descriptive, not estimates.
- [note] F5. The H7 package is a proposal on another branch (f278035); the disclosure text below is proposed only.
- [note] F6. QA note F1 stands: `FLIP_CLEAR_FROM` is one constant for both flip kinds. If Saad reads the running flip as flight frame 7 and per-kind constants follow, this measurement must be repeated.

No defect for the Bug Fix Agent. No leak found.

## Evaluation comparability assessment
- H7 denominator is unchanged: 16 policy games (8 starts x 2 seats) against baseline-4, scored against the same 16 reference rows; `evaluation/h7_decision.py` and `evaluation/**` are untouched by this change. Both arms run at the one frozen candidate commit C, so the rule is common to both within H7.
- Condition: C must contain R-V22a (descend from 5df943e) and the frozen-commit record must say so. A C frozen before the rule would describe an engine that no longer ships.
- All development evidence (SD-1, TR-1 control, TR-2-I, TR-2-V) is under the old rule. It supports the weights, not the new engine.
- The TR-2-V pre-registered numbers (control rates, 979-frame win length) are Saad's; I do not alter them. A re-measurement needs TR-1 and TR-2 on one engine commit, and the TR-1 checkpoint (a6fac3c8...) is not in `agents/rl/weights` (only ppo-run-1 and ppo-scroll-run-3), so its location must be named first.
- The D2 cluster-aware qualifier is preserved unchanged: criterion 2 passes on pooled Wilson bounds, but the start-clustered lower bound is about 37.0% (ML 36.3%, QA 36.5%), below the 38.5% threshold, and the TR-1 and TR-2 start-level intervals overlap. R-V22a does not change it, and it was measured under the old rule.

## Proposed disclosure text (for H7 package section 3, TR-2-V and eval reports; not applied)
Add as required disclosure 7 in the H7 package, and as a paragraph in the TR-2-V and eval reports:

> Rule change after development evidence. Rule R-V22a (Saad, decisions #228 and #229; `pop/versus.py`, commit f1b3c13) makes a rival's lunge miss the other rival while that rival's flip is in flight from move frame 7. The candidate weights (scroll-run-3, SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab, run commit 88e9978) were trained, and all development evidence (SD-1, the TR-1 control, TR-2-I and TR-2-V, including the D2 start-clustered lower bound of about 37.0% against the 38.5% threshold), was produced under the previous rule. H7 at candidate commit C runs under R-V22a. In a read-only replay of the same weights on development starts (PT-2-ml, 408 games per commit; part re-checked on 160 games by the Evaluation Specialist), 19 of 408 games changed trace, each where a baseline-4 flip that the old rule let the rival stab now passes unharmed; wins came 34 to 276 frames later and no game changed result (391 W / 10 D / 7 L both ways). Development numbers and H7 numbers are therefore not comparable, and no sentence may compare an H7 number with a development number produced before the rule. The measurement used development starts and the same net; it does not show what a policy trained under the new rule would do.

## Known limitations
Subset re-check only (160 of 408 games per side); development starts; one training seed; no browser or latency measurement (inference code unchanged; no number claimed).

## Gate 2 headings
Leak findings: none found. Probed: the full `0c705c0..9b8e6c7` diff of `pop agents tools evaluation` (only `pop/versus.py` and the measurement script), the new helper's inputs (engine state only), and `observe`, the legal-action list, encoder and macro layer (untouched; 106 targeted tests pass).
Baseline fairness: unchanged. The baseline has the same observation, macros and rule as the policy, and the rule applies to both seats. The old rule gave the policy extra stab chances against it; the new one removes them (F2).
Reward and training method: unchanged, not re-run. No weights were retrained or chosen by score under the new rule.
Checkpoint reproducibility: SHA-256 254690a8...6ebab matches; loaded through the hash-checked loader; weights unchanged.
Train / held-out separation: not touched. `evaluation/heldout/**` not opened; `evaluation/**` unchanged by the diff.
Evaluation validity and confounds: see the comparability section. Confounds: rule changed after the development evidence; one seed; development starts; few start clusters; sampled block of 5 replicates.
Local inference performance: not measured (no inference code changed); no number claimed.
Replay and fallback: the 160 games per side ran to a result with no abort reported by the script; traces are deterministic per commit (160 minus 6 identical hashes across commits). The fallback path is untouched by the diff; fallback counts were not examined in this subset.
Training-run readiness: not applicable to this task (no training proposed). H7 is not ready until C exists and contains R-V22a and Saad decides the re-measurement question.

## Student decision required
Saad: keep the TR-2-V pre-registered numbers labelled "measured under the old rule", or re-measure TR-1 and TR-2 on one engine commit (needs the TR-1 checkpoint location)? And does the disclosure above go into the H7 package?
