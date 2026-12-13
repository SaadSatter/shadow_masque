# TR3-WIRE-qa: Gate 1 on TR-3 trainer wiring and freeze code (qa)

Verify `ml/TR3-WIRE` @ 1d38538 (code fc260b5; acb9bd5 + merge aa745eb). Read `reports/TR3-WIRE-ml.md` @ 1d38538 and the
brief `tasks/TR3-WIRE.md`. Branch `gate/TR3-WIRE-qa`. NO TRAINING (no run writing a checkpoint), no H7, no --live, no git stash.
Check: TR-2 rollouts identical to pre-wiring (independent probe); vocab switch by input width; 263/11 everywhere for TR-3;
kicker in make_opponent/validate_sampling/criteria/mix_check, training-only, refused under vocab=tr2; mix 15/11/15/14/20/25;
pre-snapshot redistribution and reward untouched; KickMeter 30/60f + armed flag, separate from reward; output dir guard;
control command refuses stale file; merge conflict resolution exact-path; every re-pinned hash and each narrowed test
(flag test_TR3_ACT_r1 narrowing and the guard-hearts six tools/rl paths as outside #292.1 for Saad); manifest SHA
49fc78f8… reproducible from the tree and marked provisional. Full suite on the clean tree. Report `reports/TR3-WIRE-qa.md`.
