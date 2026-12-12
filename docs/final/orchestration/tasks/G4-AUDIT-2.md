# Task G4-AUDIT-2: fresh G4 compliance audit (requirements-auditor)

- Requested by Saad, 2026-12-12. Read-only audit; branch `audit/G4-AUDIT-2` from this commit on `main`.
- Supersedes the Dec 5 picture in `reports/G4-PKG-r1-auditor.md` (audit/G4-PKG-r1 @ 6976c71).

## Scope
Audit every G4 item in `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md` section 6 "G4" (and the
section 3–5 items it depends on) against the **current** branches: `main`, `origin/experiment/scroll`
(PR #81 merged, f3fe8e1), the P02 build e7a3145, and the G4-PKG / G4-PKG-r1 drafts. Deadline: G4 Mon
2026-12-14 23:59 (#215).

For each requirement give: status (met / partly / not met / unverifiable), the evidence (path@commit,
PR, report), what remains, and the owner (agent-doable vs Saad-only: voiced text, merges, official push,
playtests, recording, `--live` calls). Flag anything that is not verifiable from this workspace (the
official repo has no local clone; use `gh` read-only if available, never push).

Required checks include: gameplay present on `main` vs only on scroll; deployed AI + deterministic
fallback; CI evidence; replay instructions; archived runnable release; GDD/Configuration dated G4 changes;
executable extension + manifest; three production agents, origin note, three-role chain/two handoffs,
handoff-driven revision, Student decisions; fuller live suite; revised-encounter and post-Alpha release
playtests, two distinct external players, playtest log; session evidence through 2026-12-12.

## Output
Commit only `docs/final/orchestration/reports/G4-AUDIT-2-auditor.md` on your branch and push it. End with
a prioritised list (blocking for G4 first) of remaining work. Edit no other file. Never mark a requirement
met only because a file exists.
