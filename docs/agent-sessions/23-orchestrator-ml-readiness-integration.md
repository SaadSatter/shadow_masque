# Session 23 — Orchestrator: specialists, ML diagnostics, integration and the revised E1 protocol

| Field | Value |
| --- | --- |
| Tool | Claude Code (main session, `orchestrator` agent) |
| Session id | `cb3e2471-03af-4c1e-a5de-658b7376571d` |
| Dates (UTC) | 2026-12-03T03:52Z to 2026-12-03T18:32Z (one transcript, resumed once after a context compaction) |
| Model | `claude-opus-5-5` (transcript metadata, `tools/orchestration/verify_models.py`) |
| Workers | 38 named subagents, all `claude-sonnet-5-5` by transcript metadata and response model: 12 `qa`, 11 `evaluation-specialist`, 6 `ml-agent`, 5 `bug-fix`, 3 `tech-lead`, 1 `requirements-auditor` (verified, `verify_models.py --session cb3e2471-…`) |
| Branches | `main` (orchestration records); workers on `task/*`, `ml/*`, `fix/*`, `gate/*`, `eval/*`, `audit/*`; integration on `experiment/scroll` |
| Role and instructions | Production Orchestrator: `CLAUDE.md`, `docs/final/orchestration/agents/orchestrator.md` |
| Independent of the builder? | No. The orchestrator coordinates and closes Gate 3; Gate 1 and Gate 2 ran in separate worker subagents spawned by this session, which the course does not count as an independent review |
| Session URL | None. Local session; no shareable URL was created. |

## Saad's instructions (quoted, truncated)

- "Resume as the Shadow Masque Production Orchestrator. Recover state from … RESTART-CHECKPOINT-2026-12-03.md … First confirm ml-agent and bug-fix appear as dispat…"
- "Approve writing and dispatching M3 immediately … Do not access or consume H7 … Training is not authorized yet. Keep the initial training worker count at two." (#196–#198)
- AskUserQuestion answers: "Bug Fix c1 first (Recommended)" (#199), "Proposal only (Recommended)" (#200), "Bug Fix removes PNGs (Recommended)" (#201)
- "I authorize merging PRs #24, #32, #36 and #34 into their intended development integration branch … I approve E1-D1 through E1-D7 with the following qualifications … Training is still not authorized." (#202, full text in `DECISIONS-2026-11-28.md`)

## What happened

- Closed at Gate 3: M1, M4, M3, M2, T43 (disguise specialist, with corrective cycles c1, c2), T44 (weapon specialist, with c1, c2), M4-T (stalemate decision table), D1-cP (throw-rule proposal), INTEG-check. Each closure is a row in `docs/final/orchestration/REVIEW_LOG.md`.
- Merged PRs #24, #32, #36, #34 into `experiment/scroll` (852d1d7), in dependency order with `--match-head-commit` (verified, `gh pr view`).
- Opened H7-INC (exposure audit): verdict CONFINED, provisional; the containment count was refused by the permission classifier and was not worked around (worker's report, `audit/H7-INC` fb8675a).
- E1-I (revised E1 protocol, guard, reporting) passed Gate 1, Gate 2 and two corrective cycles; Gate 3 waits on Saad's ruling on two superseded existing tests.
- M3-F (diagnostic follow-ups) passed Gate 1 and Gate 2 and the Gate 3 suite; closure waits on Saad's ruling on three existing-test edits.
- Added `docs/final/orchestration/EVIDENCE_STORAGE.md` and `evidence-artifacts.tsv` (screenshots stored outside git with SHA-256).
- Not done: no training, no paid model calls, no H7 run, no deployment, no change to the course repository.

## Commits and PRs

- `main`: orchestration records b9734d5 to d7c2a3e (49 commits after the session start, 2026-12-03T03:52Z).
- `experiment/scroll` merge commits 6d0a2e3, 6790855, 06cb7fc, 852d1d7 (PRs #24, #32, #36, #34).
- Worker PRs opened: #31, #32, #34, #36, #37 (issue), #38, #39, #40, #41.

## Tests

- Verified (run by the orchestrator in this session, `uv run --all-extras pytest -q`):
  - integrated `experiment/scroll` 852d1d7: 2982 passed, 33 skipped, 6 xfailed, 21 warnings in 532.42s;
  - M3-F 37ea1fb: 3003 passed, 33 skipped, 6 xfailed, 21 warnings in 722.87s;
  - T44 3190d1d: 2902 passed, 33 skipped, 6 xfailed; T43 8077c4a: 2825 passed, 33 skipped, 6 xfailed.
- Two earlier runs at 852d1d7 in a fresh worktree failed for environment reasons only (missing `train` then `online` extras).
- Worker targeted test lines are the agents' reports, recorded in each `reports/*.md`.

## Skills

- `session-evidence` invoked by name to write this record.
