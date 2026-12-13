# TR3-EVAL — evaluate TR-3 final weights on the locked protocol (Evaluation Specialist)
Run: ../sm-tr3-run @ 7996dc5, tools/rl/logs/tr3-run-1/ (weights.json sha256 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab; summary: 1722 updates, 27,552 episodes, 2,486,210 steps, 5111.8 s, time_cap, 0 policy errors, 0 snapshots rejected). Stdout ../tr3-run-1.stdout.log. Do not modify or move the run folder.
Consume: reports/TR3-FINAL-ml.md @ 7996dc5 (§6 eval commands, §9 criteria), reports/TR3-FINAL-qa.md on gate/TR3-FINAL-qa @ ab79d21. Decisions #290, #293, #296.
Work on gate/TR3-EVAL from 7996dc5. Verify manifest c4a0034e… and weights SHA before evaluating.
1. Training record: update count, opponent distribution actually drawn (vs 15/11/15/14/20/25 and the pre-snapshot redistribution), redistribution vs invalid-fallback counters (confirm fallback = 0), snapshot health, throughput, learning curves; C7 from the log.
2. Evaluate TR-3 with the frozen protocol, identical conditions to the RC4 TR-2 control 846b67a4…; report C1–C9 individually with pass/fail, including failures; C8 checks (replay, key paths, legal digest, source scan). The 12th kicker cell reported, ungated, both policies (#293 metrics).
3. Separate clearly: performance on training starts vs opponents not in training (out-of-mix bots); no claim about unseen starts.
Never V7/H7 starts, heldout, designated test opponents, --live, or another training run. No promotion. Commit evaluation results and reports/TR3-EVAL.md with consumed line; push.
