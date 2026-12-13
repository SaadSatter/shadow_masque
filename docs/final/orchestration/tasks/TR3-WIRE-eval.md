# TR3-WIRE-eval: Gate 2 on TR-3 wiring + TR-2 control re-run on the RC4 engine (evaluation-specialist)

Evaluate `ml/TR3-WIRE` @ 1d38538. Read `reports/TR3-WIRE-ml.md`, TR3-CRITERIA and TR3-REFREEZE reports. Branch
`gate/TR3-WIRE-eval`. NO TRAINING, no H7, no --live, no git stash.
1. Run the TR-2 control on the RC4 engine with the provided command (`evaluation.tr3_criteria control --out
   evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl`), full size per the frozen protocol; report counts and
   compare with the stale 7,744-game control; propose thresholds for Saad (do not finalise).
2. Kicker as 12th measured cell or train-only: recommend with reasons (budget, protocol). Saad decides.
3. Evaluation protocol coherence for TR-3 (11 actions, kicker, KickMeter metrics 30/60f, armed flag), mix_check works on
   a synthetic log, no H7 or held-out file read.
4. Knowledge boundary for the TR-3 trainer path (no hidden information into features/masks).
Commit results and report `reports/TR3-WIRE-eval.md` (to Gate 3).
