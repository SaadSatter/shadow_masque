---
handoff_id: HO-PT-2-ml-ml-agent
task_id: PT-2-ml
date: 2026-12-05
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-2-fix-qa.md@4493311
source_branch: ml/PT-2-ml
source_commit: 4493311 (analysis base; the work is the commit that adds this report and tools/rl/pt2ml_measure.py)
reviewed_commit: n/a
verdict: n/a
scope: TR-2 (ppo-scroll-run-3) impact of the airborne-lunge rule R-V22a, 0c705c0 vs 5df943e; read-only measurement, no training
next_action: QA to re-run the measurement; orchestrator to decide on the disclosure and on re-measuring the TR-1 control
student_decision_required: yes (see end)
---

# PT-2-ml: ML Agent impact report

Status: done. No training, no optimiser step, no weight change, no `evaluation/heldout/**` access, no paid call.

## Work completed
Played the shipped rival (TR-2, `agents/rl/weights/ppo-scroll-run-3.json`, sha 254690a8...6ebab, greedy as shipped, or `SeededSampler` T=1 in the sampled block) on the existing `tr2_eval` development conditions, once at 0c705c0 (before) and once at 5df943e (after, same code but the 14-line `pop/versus.py` change), with a counter wrapped around `Duel._contacts`. Same seeds both sides. Games: greedy-b4 80, greedy-spec 128, greedy-lurk 80, sampled-problem 5 replicates (p04f, p11l, V7-1, V7-5; 3 opponents) 120 = 408 per side. Script: `tools/rl/pt2ml_measure.py` (read-only measurement, `python tools/rl/pt2ml_measure.py OUT.json greedy-b4,greedy-spec,greedy-lurk,sampled-problem:5`, cwd = the checkout under test; needs `uv run --frozen --all-extras`). Raw JSON stayed in the scratchpad, not committed.

## Paths
`tools/rl/pt2ml_measure.py` (new), this report.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Observation, action, encoder unchanged (verify) | Yes | `git diff --stat 0c705c0 4493311 -- pop agents tools evaluation` = only `pop/versus.py` (+14, in `_contacts` area plus one helper). `pop/observation.py`, `pop/interface.py`, `agents/**`, `tools/**` untouched. Targeted tests: `tests/test_rl_encoder.py tests/test_pt2_fix_window.py tests/test_qa_pt2_fix_window.py` 78 passed; `tests/test_t41_encoder.py tests/test_t28prep_encoder_view.py` 24 passed. The change alters outcomes the seat sees, not what it can observe or choose. |
| 2 | How often TR-2 lunges at / flips over a rival, before vs after | Yes, see table | below |
| 3 | Did TR-2 rely on the old rule | Weakly, see below | below |
| 4 | Effect on the six TR-2-V criteria and comparability | Qualitative only | below |
| 5 | H7 package disclosure | Recommended | below |

## Measurements (408 games per side; conditions in "Work completed")
Event = an unresolved active lunge by one rival whose target cell holds the other rival while that rival is in an airborne jump.

| Quantity | 0c705c0 | 5df943e |
| --- | --- | --- |
| Games with a lunge at an airborne rival | 19 of 408 (4.7%) | 19 of 408 |
| of which TR-2 is the attacker (baseline flips) | 19 | 19 |
| of which TR-2 is the flier and baseline lunges | 0 | 0 |
| Such events at move frame < 7 | 0 | 0 |
| Such events at move frame >= 7 | 19, every one a hit (19/19) | 19, every one a miss |
| Airborne jumps started: TR-2 / baseline | 3,778 / 2,817 | 3,794 / 2,839 (paths diverge after the first changed game) |
| Games whose trace hash differs | 19 of 408 (greedy-b4 6, greedy-spec 4, sampled-problem 9; greedy-lurk 0) | |
| Win/draw/loss | 391 / 10 / 7 | 391 / 10 / 7 (no game changed outcome) |

By block (before, after identical W/D/L): greedy-b4 79/0/1 both; greedy-spec 128/0/0 both; greedy-lurk 68/10/2 both; sampled-problem 116/0/4 both.

The 19 changed games lie on a few starts (many are the same game against three opponents): p06f, p06l, V7-4 (B), V7-6 (A), p04f (B, seeds 60000 and 60003), V7-1 (B, wpn, 60000), V7-5 (A, wpn, 60002 and 60003). In 18 of them the win comes later (frames +34 to +276, e.g. p04f B seed 60000: 345 to 621; V7-4 B: 765 to 975); in one (V7-1 B wpn 60000, a loss both ways) 1,341 to 1,347 frames.

## Did TR-2 rely on the old rule
Measured: TR-2 benefited from it in 19 of 408 development games, each time by stabbing a baseline opponent that was mid-flip at move frame 7 or later. It never needed it to survive: baseline never lunged at TR-2 while TR-2 was flipping, in either version. No game changed result, and the 19 hit-then-miss events delayed wins rather than turning them. This is a dependence of the form "an extra stab opportunity", not a tactic the policy is built on. I did not measure intent (whether TR-2 flips toward the rival to cross it): the counter sees lunges at airborne bodies, not flip-overs, so TR-2 using the flip to pass the rival is unmeasured. I also did not measure policy behaviour change at the 5df943e rule (it was not retrained; this is the same net on a different engine, so only the 19 diverged games reflect the rule, all else is identical traces).

## Expected effect on the six TR-2-V criteria (proposals/TR-2-intervention.md section 6; not measured, no TR-2 candidate was evaluated here)
- The six criteria are measured on development starts with weights from the training run (a TR-2 candidate vs TR-1). The rule affects only starts where baseline-4 flips into the learner's lunge; the changed games above include problem starts p04f B, V7-1 B and V7-5 A, so the draw-rate criterion (draws_problem_starts, whose cut points were set from the TR-1 control: p04f 0.925, p11l 0.625, V7-1 0.225, V7-5 0.075) is the one most exposed. Slower wins at a 3,600-frame limit raise the draw count, so the control numbers could rise a little; not quantified.
- hearts_and_length: mean win length (TR-1 reference 979 frames; fail above 1.25x) is affected upward on paired wins (+34 to +276 frames on the changed games); hearts lost per win did not change in my sample.
- greedy_losses, previously_successful_starts: no result changed in 408 games here; not shown to be affected.
- Discovery criteria D1, D2: baseline lunges at a flier only after a sight, so not directly affected; the lurker and WAIT-only seats showed zero events (greedy-lurk 0 changed games).
- Comparability: every threshold and the TR-1 control values were measured at the old rule. A TR-1 control measured at 0c705c0 and a TR-2 candidate at 5df943e are not comparable on draw rates and win length. Valid comparisons need both arms on the same engine commit. The TR-1 checkpoint (a6fac3c8...) is not in this checkout (`agents/rl/weights` holds only ppo-run-1 and scroll-run-3), so I could not re-measure it; the orchestrator needs to know where it is stored.

## H7 package text and denominator
- Denominator: unchanged. H7 scores 16 policy games (8 starts x 2 seats) against baseline-4 and compares to the same 16 reference rows; both arms run on the frozen candidate commit, so the engine rule is the same for both and the within-H7 comparison stays valid. The count of 16 does not change.
- Disclosure recommended in the package (proposals/H7-authorisation-package.md section 3, "configuration, rule and disclosures"): (a) the candidate (scroll-run-3, run commit 88e9978) was trained and its development evidence (SD-1, TR-1 control, TR-2-I measurements, TR-2-V numbers) was produced under the previous lunge rule; (b) H7 at candidate commit C runs under R-V22a; (c) pre-rule and post-rule results are not comparable, so no sentence may compare an H7 number to a development number produced under the old rule. This is a recommendation for the orchestrator/Evaluation Specialist; I did not edit the package.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_rl_encoder.py tests/test_pt2_fix_window.py tests/test_qa_pt2_fix_window.py
78 passed in 0.43s
uv run --frozen --all-extras pytest -q tests/test_t41_encoder.py tests/test_t28prep_encoder_view.py
24 passed in 0.26s
```
Full suite not run (brief: targeted only).

## Findings
- [minor] The measurement counts lunges at fliers, not flip-overs; whether TR-2 flips over the rival on purpose is unmeasured.
- [minor] Sampled-problem used 5 replicates (brief did not set a number; 120 games), not the 20 of the protocol; counts are small. Rates and the draw criterion are not estimated.
- [note] Pre and post differ only in these 19 traces; results (W/D/L) identical; this is an association in this sample, not a claim about performance.
- [note] The TR-1 checkpoint is not in the repository, so no TR-1 control under the new rule exists.

## Known limitations
Greedy one block each; seeds 10,000 and 60,000-60,004; one training seed; same net, not retrained under the new rule; load-dependent timing not used. Event counter replicates the `_contacts` target lookup, so a future change to that lookup would need the script updated.

## Unresolved findings
None blocking.

## Requested next action
QA: re-run `tools/rl/pt2ml_measure.py` at 0c705c0 and 5df943e and compare the 19 hash differences. Orchestrator: decide (with Saad) whether the TR-1 control and the TR-2-V criteria are re-measured on one engine commit, and whether the H7 package gets the disclosure above.

## Student decision required
Saad: should the TR-2-V pre-registered numbers (control rates, 979-frame win length) be re-measured under R-V22a before TR-2-V is run, or kept and labelled as measured under the old rule? Not answered here.
