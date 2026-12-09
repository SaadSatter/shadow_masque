# TR3-WIRE-fix-qa: QA re-check of F1/F2 repairs (qa; corrective cycle 1)

Verify `fix/TR3-WIRE-c1` @ 045545c (code bf52259; from 94692fc). Read `reports/TR3-WIRE-fix.md` @ 045545c and F1/F2 in
`reports/TR3-WIRE-qa.md` @ 94692fc. Branch `gate/TR3-WIRE-fix-qa`. NO TRAINING (temp dirs only), no H7, no --live, no git stash.
Check: train_tr3 refuses an existing --out before any write (and the D6 command path goes through that guard, not
tools.rl.train directly); tr3_criteria run/control refuse the stale file in any spelling and refuse/never silently resume rows
with a different engine/weights/label or missing fields; fresh output still works and resumes legitimately; TR-2 paths
unchanged; manifest 4b923791… reproducible. Full suite on the clean tree. Report `reports/TR3-WIRE-fix-qa.md`.
