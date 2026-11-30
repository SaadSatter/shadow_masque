# T28-fix2: one figure-sight rule for all figures (decision #157)

Handoff id: HO-T28-fix2-orchestrator. Assigned: tech-lead; then qa, evaluation-specialist, Gate 3.
Base: `task/T28-fix1` at 2bcbb05. Branch `task/T28-fix2`. Input: `reports/T28-fix1-tech-lead.md`@2bcbb05 (finding "disguised-rival tell").

## Build

1. #157: every figure (other rival, guard, disguised rival) and anything derived from seeing it (swords, guard meters, disguise tells, R-V23/R-V25, motion) is visible only within 4 columns either way and 1 row, through one predicate. Tiles and traps stay on the 10x3 window. Rule row (`design`, Saad #157).
2. Failing tests first: a guard and a disguised rival at 4 and 5 columns give identical bytes to the observing seat, local and server payload; `test_online_boundary::test_a_disguised_rival_and_a_real_guard_give_a_the_same_bytes` passes unedited.
3. Keep the five baseline-competence tests passing; re-tune only if guard sight change breaks them.
4. Look into why the skip count rose from 11 to 48 and report the cause.

## Permitted writes

As T28-fix1. Do not edit existing tests; add your old→new rows to `reports/T28-fix2-tech-lead.md`.

## Acceptance

New tests and the online-boundary test pass; baseline tests pass; full suite (`uv run --frozen --extra train --extra online pytest -q`, clean committed tree) real line, failures grouped by cause.
