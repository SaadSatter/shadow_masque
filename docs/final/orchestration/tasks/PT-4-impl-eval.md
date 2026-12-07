# PT-4-impl-eval — Gate 2 on the PT-4 thrown-sword crossing (Evaluation Specialist)

Consume: reports/PT-4-impl-qa.md on gate/PT-4-impl-qa @ 6c69c6a (ACCEPT WITH NOTES), which reviewed task/PT-4-impl @ 862c95a.
Decisions #249 PT-4(b), #266 D3, #264.7, #267.
Check (development starts only; never open evaluation/heldout/**; no H7; no retraining; no --live):
- TR-2 checkpoint loads (sha 254690a8…6ebab); observation keys and legal actions unchanged.
- Hidden info for AI seats: a sword in an unseen room never reaches either seat's observation, nor the encoder; a seat that later sees a resting sword it never saw fly learns nothing beyond what is visible.
- Diagnostic only (#264.7), compared with e9eb09c: how many development games change for TR-2, baseline-4, weapon and disguise baselines; weapon baseline behaviour after cross-room throws (fallbacks, stalls, aborts).
- Determinism and replay.
Commit reports/PT-4-impl-eval.md on gate/PT-4-impl-eval with a consumed line; push; return verdict.
