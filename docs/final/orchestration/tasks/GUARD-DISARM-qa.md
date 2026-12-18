# GUARD-DISARM Gate 1 QA

Verify fix/GUARD-DISARM at deeb1b3a (engine 899c1f7, built on SWEEP-FACE via merge
e514dce0). Read docs/final/orchestration/reports/GUARD-DISARM-bug-fix.md at deeb1b3a
and the brief GUARD-DISARM.md (decision #351) first.

Check:
1. The engine diff vs e514dce0 is only `isinstance(other, Rival)` in the windup
   disarm gate. Regression tests cover guard-landing (no disarm) and rival-vs-rival
   (unchanged). Probe gaps: guard stance landing on each windup frame, both facings,
   both seats; the lunge then resolves by normal block/hit; guard is still never
   disarmed by a rival.
2. Every test edit is within the #351 approved list. Judge the
   tests/test_eval_pt7_p1_eval.py hunk-text strip (listed file; text pin, not a
   checksum): within #351 or not.
3. TR-3 manifest diff vs the SWEEP-FACE tip changes only the pop/versus.py hash and
   the manifest sha; ENGINE_CHANGE_NOTE accurate.
4. Clean full suite in a fresh worktree with -rf (extras train/online/play).
5. GKTY-014 replay claim (outcome unchanged, hash differs) reproduced read-only.
Report: docs/final/orchestration/reports/GUARD-DISARM-qa.md on gate/GUARD-DISARM-qa.
