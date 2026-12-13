# PT-5-impl-eval — Gate 2 on the PT-5 gate cut (Evaluation Specialist)

Consume: reports/PT-5-impl-qa.md on gate/PT-5-impl-qa @ 35452ee (ACCEPT WITH NOTES), which consumed fix/PT-5-impl @ ae9aa15.
Decisions #249 PT-5(a), #262, #264.2, #264.7, #267.
Check (development starts only; never open evaluation/heldout/**; no H7; no retraining; no --live):
- TR-2 (agents/rl/weights/ppo-scroll-run-3.json, sha 254690a8…6ebab) still loads; observation contract and legal-action list unchanged; no new keys.
- QA N3: after a cut, the seat's own motion view ("to") shortens mid-move. Confirm no hidden fact is exposed to either seat and describe the effect on TR-2's inputs.
- Diagnostic only: V7-1/B gate exploit — does TR-2 still cross; baseline-4 and weapon baseline unaffected otherwise. Label as diagnostic, not policy performance (#264.7). Final baselines are recomputed on the integrated commit later.
- Determinism and trace replay on the new rule.
Commit reports/PT-5-impl-eval.md on gate/PT-5-impl-eval with a consumed line; push; return verdict.
