# PT-6-eval — Gate 2 on the PT-6 integrated candidate (Evaluation Specialist)
Candidate: int/PT-6-on-scroll @ 706c125. Consume: reports/PT-6-impl-qa.md on gate/PT-6-impl-qa (once committed, at its commit). Decisions #262, #264.7, #268, #270, #271, #272.
All results PROVISIONAL (pre-PT-7); final re-measurement happens after PT-7 on one integrated commit. Development starts only; never open evaluation/heldout/**; no H7 execution or modification; no retraining; no --live.
Cover (each labelled with engine SHA and bot name+version):
1. Historical engine (254aab7) × historical bots.
2. Revised engine (candidate) × historical bots.
3. Revised engine × spike-aware *-spk1 bots.
4. TR-2 (ppo-scroll-run-3, sha 254690a8…6ebab) aggregate and per-start vs each bot set: wins/losses/draws, spike deaths, guard-related deaths, seat asymmetry (#264.7).
5. A defensible methodology for the 26 pending spk1 competence bars: same statistic as the historical tests, how the bar is derived from the final re-measurement (sample size, CI, seeds disjoint from tuning), and why it is not a threshold reduction. Propose; do not set bars.
6. H7 comparability: how new bot versions and rule changes affect comparability with prior results, and whether the sealed protocol remains appropriate as written. Recommendation only.
7. Hidden info and determinism checks on the candidate.
Commit reports/PT-6-eval.md on gate/PT-6-eval with consumed line; push.
