# SWEEP-FACE Gate 2 Evaluation

Commit under review: task/SWEEP-FACE 6df17609 (engine 82af510). Read first: the
Tech Lead report at 6df17609 and the QA report
docs/final/orchestration/reports/SWEEP-FACE-qa.md at gate/SWEEP-FACE-qa 1519d7d1
(ACCEPT WITH NOTES; N4 is yours).

Measure, without training and without the held-out set:
1. Scripted baselines (hunter, disarmer, skirmisher, default) and the shipped
   TR-3 rival run on the new engine with 0 fallbacks / 0 aborted; replays match.
2. Behaviour shift from #347: on the tuning scenarios, count sweeps that hit a
   low-stance defender from behind, and compare win rates with origin/main on the
   same seeds (point estimates with intervals; no significance claims).
3. Hidden information unchanged (no observation/snapshot change).
Report: docs/final/orchestration/reports/SWEEP-FACE-eval.md on gate/SWEEP-FACE-eval,
verdict ACCEPT / ACCEPT WITH NOTES / REJECT.
