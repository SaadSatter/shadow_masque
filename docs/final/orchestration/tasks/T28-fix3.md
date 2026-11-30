# T28-fix3: flying swords, guard sight, review notes (decisions #160–#162)

Handoff id: HO-T28-fix3-orchestrator. Assigned: tech-lead; then qa (short Gate 1), evaluation-specialist (short Gate 2), Gate 3.
Base: `gate/T28-eval` at 19b3c6f (code d64336b + QA tests + eval evidence). Branch `task/T28-fix3`. Read: `reports/T28-qa.md`@5215a8a and `reports/T28-eval.md`@19b3c6f.

## Build

1. #160: a flying sword is visible only within 4 columns and 1 row of the seat's rival (the figure predicate); a landed sword stays on the window (#158). Failing test first, extending `evaluation/t28/throw.py`'s scenario: the thrower 5–8 columns away leaves no `flying` sword in the observation.
2. #161: guard sight 4 columns (was 5) on this line. Rule-map row (`design`, Saad #161), failing test first. Report the effect on the five baseline-competence tests; re-tune only if they break.
3. E-1: add the T28 baseline memory (`seen_cells`, `rival_seen`) to `docs/final/MACROS.md`.
4. Update the stale R-V23 row in `docs/RULE_SOURCE_MAP.md` and the `_settle_arrivals` docstring ("the room it arrived in" → the figure-sight rule).
5. E-2 and existing-test updates needed by #160/#161: list old→new in your report; QA applies them.

## Permitted writes

As T28-fix2, plus `docs/final/MACROS.md`. No existing-test edits, no training, no weights, no paid calls.

## Acceptance

New tests pass; full suite `uv run --frozen --all-extras pytest -q -rfs` on a clean committed tree, real line, failures grouped by cause.
