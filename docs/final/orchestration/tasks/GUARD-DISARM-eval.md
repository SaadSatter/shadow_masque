# GUARD-DISARM Gate 2 Evaluation

Commit under review: fix/GUARD-DISARM deeb1b3a (engine 899c1f7). Read first: the Bug
Fix report at deeb1b3a, the QA report docs/final/orchestration/reports/GUARD-DISARM-qa.md
at gate/GUARD-DISARM-qa 5e9f8698 (ACCEPT WITH NOTES), and the SWEEP-FACE Gate 2 harness
evaluation/results/SWEEP-FACE-eval/ on gate/SWEEP-FACE-eval 5d03e3c3 (reuse it).

Measure, without training and without the held-out set, old = SWEEP-FACE 6df17609,
new = 899c1f7, same seeds and design as SWEEP-FACE Gate 2:
1. Baselines and the shipped TR-3 rival: 0 fallbacks / aborts; replays match.
2. Count guard-caused disarms (old engine) and confirm 0 on the new engine; count
   rival-vs-rival disarms on both (should match where play is unchanged).
3. Win/draw/loss per pair, old vs new, with Wilson intervals; name pairs that shift.
4. One scenario through the real R-V15 reaction timer (not a hand-set guard stance):
   a rival changes stance then lunges at a guard ~5 frames later; old disarms, new not.
5. Seat-visible diff empty.
Report: docs/final/orchestration/reports/GUARD-DISARM-eval.md on gate/GUARD-DISARM-eval.
