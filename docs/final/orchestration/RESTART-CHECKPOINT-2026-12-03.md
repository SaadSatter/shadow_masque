# Restart checkpoint: 2026-12-03 (end of orchestrator session a87b9603)

Supersedes RESTART-CHECKPOINT-2026-12-02.md. Branches are the facts.

## 1. Why the restart
A2 (migration defect, #26, #193): orchestrator `Agent(...)` allowlist lacked `ml-agent`, `bug-fix`. Fixed and merged to `main` c52ad01 (Gate 1 qa 6fb9bad ACCEPT WITH NOTES; Gate 3 suite 2391 passed, 10 skipped, 5 xfailed). Agent definitions load at session start, so a new session is needed. **First action after restart: confirm both types appear in the available agent list, and treat the first real dispatch of each as the verification (#193).**

## 2. Lines
`main` c52ad01+; `experiment/scroll` aa2c0dd = sealed fallback, never rewrite; H7 SHA-256 63c61cd6…; official course repo 1e24720 untouched.

## 3. Tasks
| Task | State | Commit / branch | Issue/PR | Next |
| --- | --- | --- | --- | --- |
| A2 | closed, merged c52ad01 | gate/A2-qa 6fb9bad | #26 / #27 | close issue/PR after Saad sees it |
| T43 | Gate 1 **REJECT** (QA-F1 major) | task/T43 da00e71; gate/T43-qa 91aaa92 (`reports/T43-qa.md`, `reports/T43-qa-defects.md`, strict xfail `tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select`) | #21 / #24 | **bug-fix** on `fix/T43-c1` from 91aaa92 consuming `T43-qa-defects.md`@91aaa92; scope expansion `tools/web/build.py` approved (#188, #194). Then qa re-check (xfail → pass, built web app loads `?play=baseline-disguise`), then evaluation-specialist Gate 2 judging **diversity, not dominance** (#194). Keep full chain for G4 evidence |
| M1 | queued | brief fb9a410 | #22 | **ml-agent** concurrently with T43 repair (#194) |
| AUD-ROLES / -2 | done, awaiting Saad | 1757027; b91b261 | #23/#25; #28 | Saad: registration path, links, text; keep investigating multi-agent `tech`/custom ids (#195); target 12-05 |
| T44 | queued | — | — | brief after T43 repair accepted (shared `agents/`, `tools/web/build.py`) |
| M2, M3, E1, T45 (opt) | queued | — | — | as before; E1 needs BL-4 (`evaluation/controllers.py` entry) |
| Training | **not authorised** | — | — | Saad, each attempt |

Backlog: `backlog/BASELINE_BACKLOG.md` (BL-1..4 from T43 QA minors); `backlog/ML_BACKLOG.md` (ML Agent owns).

## 4. Dates (#195)
Saad: G4 = Fri 12-11 (revised). Course tool `team/defaults/columns.json` (official 1e24720) still says G4 Mon Dec 7, recording Sat Dec 5, `strict` 2026-12-05. **Discrepancy flagged; tooling not modified.** Target origin notes / registration compliance by 12-05.

## 5. Resource rules
≤3 writers; one full suite at a time; no full suite during training. Playtest servers 8000/8765 from `.claude/worktrees/play-scroll`: never stop. Saad's uncommitted Cloudflare files in the main checkout: never stage.

## 6. Verified models (session a87b9603, `verify_models.py`)
main claude-opus-5-5; tech-lead, qa ×2, requirements-auditor: claude-sonnet-5-5 (transcript).
