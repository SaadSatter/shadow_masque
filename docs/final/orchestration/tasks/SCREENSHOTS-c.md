# T43-c2 / T44-c2: remove tracked screenshots (Bug Fix; #201)

Consume first: `reports/GATE3-screenshots-defects.md` at the commit that adds it on `main`.
- **T43-c2:** branch `fix/T43-c2` from 3286e3e. Delete `evidence/T43/browser-baseline-disguise.png`, add `evidence/T43/browser-check.md`.
- **T44-c2:** branch `fix/T44-c2` from f04df58. Delete `evidence/T44/browser-baseline-weapon.png`, add `evidence/T44/browser-check.md`.
- Do not edit the test, QA reports or any production code. Run `tests/test_frontend.py` and the T43/T44 evidence tests on each branch (targeted; red before on the failing test, green after). No full suite (orchestrator, Gate 3).
- Report `reports/SCREENSHOTS-c-bug-fix.md` (v2 header) on each branch or once on fix/T44-c2 covering both; push both branches (no force); comment on #21 and #33.
