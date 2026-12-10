# TR3-FINAL-qa: independent QA of the exact frozen TR-3 commit (qa; #293, #294)

Verify `freeze/TR3-final` @ 7996dc5 (code 73ce79a; report docs-only). Read `reports/TR3-FINAL-ml.md` @ 7996dc5, #293 and #294
verbatim. Branch `gate/TR3-FINAL-qa`. NO TRAINING, no H7, no --live, no git stash. Do not touch ../sm-play-*, servers.
#294 checks, each with evidence: (1) clean working tree; (2) every referenced commit, TR-2 weights 254690a8…, RC4 control
846b67a4… (7,744 rows: engine 888172a, label, weights, protocol, seeds), kicker reference c32ffb31…, manifest c4a0034e…
reproduced from the tree; (3) full suite on the clean tree at 7996dc5 (report present) with NO new skips vs 71 and no new
exemptions (diff of tests/ vs gate/TR3-WIRE-fix-qa = only tests/test_TR3_FINAL.py; the three #293.3 narrowings unchanged);
run when no other pytest runs, record load; (4) your verdict names the exact frozen commit; (5) tools/rl/logs/tr3-run-1 absent
and train_tr3 refuses it if present; (6) TR-2 checkpoints and historical eval results byte-identical to experiment/scroll.
Also: C1–C9 unchanged; C7 change wording-only; kicker 12th cell ungated; training command byte-identical to TR3-WIRE.
Report `reports/TR3-FINAL-qa.md`. Commit and push.
