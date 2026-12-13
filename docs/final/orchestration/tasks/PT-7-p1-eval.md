# PT-7-p1-eval — Gate 2 on PT-7 part 1 incl. spk3 (Evaluation Specialist)
Candidate: gate/PT-7-p1-qa2 @ 1c9a5e1 (code dab7c21; base experiment/scroll be6afaf). Consume: reports/PT-7-p1-qa2.md @ 1c9a5e1 and reports/PT-7-p1-qa.md on gate/PT-7-p1-qa @ aa8cbbf. Decisions #264.7, #270–#277.
Provisional (pre-guard-combat; final re-measurement later). Development starts only; never open evaluation/heldout/**; no H7; no retraining; no --live.
Report, each number labelled with engine SHA and bot name+version, and separating engine-rule effects from scripted-bot changes:
1. TR-2 (sha 254690a8…6ebab) aggregate and per-start vs baseline-4-spk1, baseline-disguise-spk1, baseline-weapon-spk1/spk2/spk3, on be6afaf vs candidate: W/L/D, spike deaths, guard-related deaths, time-limit draws, seat asymmetry.
2. Disarm frequency: rolls and disarms per game; observed rate vs 25%.
3. Combat engagement: attempts, hits, knockdowns, repeated knockdown sequences; spk2 vs spk3; the guard-sweep loops (V7-7 B, V7-8 A).
4. Attribution: in-memory diagnostic reverts of each PT-7 part-1 hunk (protection, roll, counter-disarm gate) as in PT-6-eval; repeat the PT-6 table.
5. Hidden info and determinism; checkpoint loads; observation keys and legal actions unchanged.
Note: the pickup-breaks-disguise change (#277) is a separate follow-up and is not in this candidate.
Commit reports/PT-7-p1-eval.md on gate/PT-7-p1-eval with consumed line; push.
