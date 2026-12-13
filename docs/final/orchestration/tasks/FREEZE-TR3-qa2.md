# FREEZE-TR3-qa2 — re-gate the F1 fix (QA)
Consume: reports/FREEZE-TR3-fix-bug-fix.md on fix/FREEZE-TR3 @ dd54d63 (code 48ecaa1); your reports/FREEZE-TR3-qa.md @ c621b0c.
Verify: only evaluation/pt6_eval.py, evaluation/tr3_criteria.py and tests changed vs c621b0c; both captures fill in both import orders (fresh processes); no double wrap on reload; game results unchanged (re-run your own sample in both orders, compare final-state hashes before/after); xfail removal justified. Full suite once on a clean tree; counts separated; 0 failed.
Commit reports/FREEZE-TR3-qa2.md on gate/FREEZE-TR3-qa2 with consumed line; push.
