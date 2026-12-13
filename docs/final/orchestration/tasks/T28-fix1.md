# T28-fix1: mutual rival sight and baseline re-tune (decisions #154–#156)

Handoff id: HO-T28-fix1-orchestrator. Assigned: tech-lead; then qa (Gate 1), evaluation-specialist (Gate 2), Gate 3.
Base: `task/T28` at 038789a. Branch `task/T28-fix1`. Input: `reports/T28-tech-lead.md`@038789a. Integrates into `experiment/scroll` only (#153).

## Build

1. #154: keep `view` in the observation; document it in the schema and the rule map (`design`, Saad #154).
2. #155: rival sight is mutual. The window stays 10x3 for tiles and drawing, but the other rival (figure, sword, disguise tells, and anything derived from seeing that rival, including R-V23/R-V25 decisions) is visible only if within 4 columns either way and inside the window rows. One predicate, used everywhere `Duel.sees` is used for the rival. Failing tests first: rivals 4 and 5 columns apart, both seats, local and server payload.
3. #156: re-tune the scripted baseline (`agents/macros.py`, `agents/baseline*`) for the window so the five failing baseline-competence tests (test_versus_baseline, test_gate_t05_*) pass without editing them. If one cannot pass without a rule-level change, stop and report why.
4. PPO: mark the shipped policy not valid on this line in `docs/final/RL_POLICY.md` (or the report if absent); no training, no weights.

## Permitted writes

As T28, plus `docs/final/RL_POLICY.md`. Do not edit existing tests; update your old→new table in `reports/T28-fix1-tech-lead.md`.

## Acceptance

New tests pass; the five baseline tests pass; full suite with `uv run --frozen --extra train --extra online pytest -q` on a clean committed tree, real line quoted, remaining failures grouped by cause (expected: only the room-rule tests listed for QA).
