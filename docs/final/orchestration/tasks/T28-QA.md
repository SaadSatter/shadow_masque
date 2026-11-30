# T28-QA: Gate 1 for the scrolling line (decisions #152–#159)

Handoff id: HO-T28-QA-orchestrator. Assigned: qa. Then evaluation-specialist (Gate 2), Gate 3.
Verify: `task/T28-fix2` at 2ddaff9 (report d64336b). Inputs, read in order: `reports/T28-tech-lead.md`@038789a, `reports/T28-fix1-tech-lead.md`@2bcbb05, `reports/T28-fix2-tech-lead.md`@d64336b. Branch `gate/T28-qa` from d64336b.

## Do

1. Independently verify #152–#158 (window 10x3, `view` allowed #154, every figure within 4 columns and 1 row #157, loose swords on the window #158), determinism, and the leak boundary (disguise, trap ownership, other seat's observation, server payload), with your own probes.
2. Update existing tests per the Tech Lead's old→new tables (#159): window-relative coordinates, visibility, `view` in `ALLOWED_TOP`, the strict XPASS, T28/T28-fix1 tests on the old sight rules, `test_online_boundary` moved to 4 columns, `test_macros` cases. Each change keeps the test's intent; list every edit old→new in your report. Never weaken a hidden-information assertion.
3. Pinned T22 traces and shipped-PPO tests: these are invalid on this line by design (#111, #156). Mark them skipped on this line with a reason naming the decision, do not delete; list them.
4. Review the FLEE ending change (armed guard at 4–5 columns drops out of sight): report whether it is correct under #157.
5. Do not change production code. Report production defects as findings.
6. Full suite with `uv run --frozen --extra train --extra online --extra dev pytest -q` (or whatever extras restore pygame/PIL; report skips by cause), foreground, clean committed tree, real line.

## Output

`reports/T28-qa.md` on `gate/T28-qa`, verdict PASS / PASS WITH NOTES / FAIL, pushed; end with the report commit.
