# TR3-WIRE: wire the TR-3 vocabulary and kicker into the trainer and criteria; rebuild the freeze (ml-agent; #286, #287, #291, #292)

Branch `ml/TR3-WIRE`. Start from `gate/TR3-ACT-fix-qa` acb9bd5 (RC4 rules + TR3-ACT + kicker + D1 fix) and merge
`gate/TR3-REFREEZE` aa745eb (D6 trainer wiring: train_tr3, snapshot_gate, tr3_criteria, locked manifest). Merge commits,
never force-push. Read: reports TR3-ACT-ml @ b50bf5f §5 (rebuild list), TR3-ACT-r1 @ 371df95, TR3-ACT-eval @ e43afa6,
TR3-ACT-fix-qa @ acb9bd5, the TR3-D6/RUNSPEC/CRITERIA/REFREEZE reports, decisions #286, #287, #289–#292.
NO TRAINING (not even a smoke run that writes a checkpoint to the real output dir), no H7, no --live.
1. Vocabulary switch through env/train/ppo (VOCAB_TR3: 263 features, 11 actions); TR-2 path byte-identical and still
   default for TR-2 tools. Snapshot opponents and snapshot_gate probes 263-wide/11-slot.
2. Kicker in make_opponent, validate_sampling, log counters, criteria OPPONENTS (training-only; never H7) and the
   realised-mix check. Mix 15/11/15/14/20/25; pre-snapshot redistribution unchanged. Reward unchanged (#292.3).
3. KickMeter in evaluation output: report damage within 30 and 60 frames as "hearts the victim lost", plus victim armed
   flag (Gate 2 recommendation); separate from reward.
4. TR-2 control re-run plan on the RC4 engine (the 7,744-game control is stale); implement the command, do not run it
   at scale beyond a small smoke; Evaluation re-runs it.
5. D6 command: new mix, sizes 263-64-64-11, new output dir never existing; exact command text in the report.
6. Re-pin approved env/train hashes as needed (list each, #264.6); regenerate the freeze manifest (new SHA).
7. Full suite on the clean committed tree. Report `reports/TR3-WIRE-ml.md` (to QA; Gate 2 applies).
Open item not yours: the third test narrowing in tests/test_tr3_kickbot.py awaits Saad; do not widen it.
