# T28-fix3-QA: short Gate 1 (decisions #160–#162)

Handoff id: HO-T28-fix3-QA-orchestrator. Assigned: qa. Then short Gate 2, Gate 3.
Verify `task/T28-fix3` at c142c75 (report 4013125). Read `reports/T28-fix3-tech-lead.md`@4013125. Branch `gate/T28-fix3-qa` from 4013125.

## Do

1. Verify #160 (flying swords on the figure rule, landed swords on the window) and #161 (guard sight 4) with your own probes, including a disguised rival vs guard byte-equality with a thrown sword in flight.
2. Apply the Tech Lead's old→new edits for the 5 failing tests (guard sight constant; suspicion premise via `suspicious_rise`), keeping intent; never weaken a hidden-information assertion.
3. E-2: un-skip the two parity tests in `tests/conftest.py` and apply the proposed minimum change, if the numerics still hold.
4. No production code changes. Full suite `uv run --frozen --all-extras pytest -q -rfs` on a clean committed tree, real line.

## Output

`reports/T28-fix3-qa.md` on `gate/T28-fix3-qa`, verdict, pushed; end with the report commit.
