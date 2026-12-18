# SWEEP-FACE Gate 1 QA

Verify task/SWEEP-FACE at 6df17609 (engine 82af510). Read
docs/final/orchestration/reports/SWEEP-FACE-tech-lead.md at that commit first, and
the brief SWEEP-FACE.md with addenda r1/r2, decisions #347, #349, #350.

Check:
1. The engine diff is only the facing clause in the sweep branch of Duel._contacts;
   tests/test_sweep_face.py covers facing block, back swept (+ disarm roll), airborne
   from behind, guard defender both ways. Add probes if you see gaps (e.g. a guard
   sweeping a rival from behind, knocked-down protection).
2. Every test edit is a pin-only edit within #349/#350. Pay attention to the
   tests/test_ai3_difficulty.py ALLOWED_EDITS widening (beyond the literal brief
   list): does it hide any edit that was not approved?
3. TR-3 manifest diff changes only the pop/versus.py hash and the manifest sha; no
   result row changed; ENGINE_CHANGE_NOTE.md is accurate and claims no re-run.
4. A clean full suite in a fresh worktree with -rf. Settle whether
   test_eval_suite heldout ledger and test_qa_T08_probes failures also occur on
   origin/main (run those files on both).
5. test_TR3_WIRE now depends on commit 82af510 keeping its sha (no squash merge):
   confirm and state it in your report.
Report: docs/final/orchestration/reports/SWEEP-FACE-qa.md on gate/SWEEP-FACE-qa.
