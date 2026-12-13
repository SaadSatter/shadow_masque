# PT-7-p2-qa2 — re-check guard combat with spk4 (QA, fix cycle 1 of QA-PT7p2-1)
Consume: reports/SPK4-tech-lead.md on task/SPK4 @ 5a278d5 (work 3412234, token fix acf9835); your prior reports/PT-7-p2-qa.md @ 09ba565. Decisions #278, #281, #282, #264.6.
Verify:
- QA-PT7p2-1 closed for spk4: rerun your 936-run harness with spk4 added; no new time-up guard loops; compare spk3/spk4 and the other bots; check the stance-change-before-lunge and the disguised-rival side effect (spk4 lunges a risen disguised rival it saw knocked down) — report as findings for Saad, not defects, unless they contradict #282.
- spk4 = spk3 + only the rising-guard rule (+ stance change); no engine change; spk1/2/3, locked files, agents/rl/**, tools/rl/** byte-identical.
- The spk5 token edit is the only existing-test change and is a #282 direct contradiction.
- Your strict xfails for spk2/spk3 remain; spk4 counterparts pass.
- Recheck the intermittent test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical (several isolated runs + one full suite with no other suite running).
- Full suite once with uv on a clean tree; expected known failure test_no_engine_files_changed_by_r2 only (fixed on experiment/scroll by INT-76).
Commit reports/PT-7-p2-qa2.md on gate/PT-7-p2-qa2 with consumed line; push.
