# RC4-DK-r1: finish the dive kick under decision #290 (tech-lead)

Continue `task/RC4-DK` from 14e4f2a. Consume `reports/RC4-DK-tech-lead.md` @ 14e4f2a and #290 @ main.
1. Rule numbers as approved (#290.1); confirm code matches; hit only the cell beyond landing.
2. Re-pin both pop/versus.py version pins (test_t44_qa, test_t44c1_qa) once versus.py is final.
3. pt6 spikes test: update to the new landing, and keep an explicit test where the kick lands directly on spikes and is fatal.
4. test_t41_qa scrolling_game[0-B]: INVESTIGATE first. Show with evidence whether the failure is an expected consequence of the new movement or a camera regression. If a regression, fix the camera. Change the assertion/seed only if expected, with evidence in the report.
5. The 3 unrelated failures (test_eval_suite heldout claim; 2 test_qa_T08 ledger): investigate root cause separately (base-commit reproduction, isolation). Do not weaken tests. Fix only if the cause is in scope; otherwise report.
6. Art: the orchestrator adds the new 4-frame strip at the DIVE_KICK_STRIP slot later; do not generate art.
Goal: clean full suite (report the real line). Report `reports/RC4-DK-r1-tech-lead.md` on the branch.
