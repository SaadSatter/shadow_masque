# G4-FINAL-AUDIT — Requirements Auditor: final G4 documentation consistency and submission readiness (read-only)

Saad, 2026-12-13 (decision #339, recorded locally). **Nothing is pushed anywhere.** This brief, your report and every later commit stay in LOCAL commits only; never `git push`.

## Subjects (read-only)
- Dev: tag `gold` (eb997e601fb676e5cc77caccb87e4e5129586c1c), plus dev main (local `origin/main`, which has orchestration records only after gold).
- Official: `columbia-university-ai-games/final-saadsatter` at tag `gold` (f5c2cc0), read with `gh api` or a scratch clone whose push URL is DISABLED.
- Drafts: `docs/G4-FINAL-DRAFTS` @ badef58 (discussion post, Gold request).
- Acceptance criteria: the complete G4 requirements and rubric. Read `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md`, the course GDF reader (`gh api repos/columbia-university-ai-games/game-dev-f26/contents/docs/gdf.md`) and the course's **G4 assignment announcement**. Search the course repository and its issues and discussions read-only. Quote the exact list of categories in the announcement, with its source. If you cannot find the announcement, say so: do not infer it.

## Audit, file by file, with path:line for every issue
- Final GDD and CONFIGURATION.
- The agent extension manifest and `agent-config.json`.
- The coverage map, role configurations, origin notes, handoffs and R-C revision evidence.
- The evaluation harness and records, CI references, latency, cost, and failed or unavailable runs.
- The playtest LOG (P01, P02, triage, launch record, verification) and the tracker.
- The Risk Register (`PROJECT_PLAN.md`), accepted defects and `RELEASE_ALIGNMENT.md`.
- The README (dev, official root and official `game/`), the browser deployment, local release instructions and release archives.
- The signed review packet.
- The discussion post, the recording script and the Gold request draft.

## Specific checks (Saad's items 1 to 10)
1. The dive-kick art is still marked pending anywhere current (it was resolved by PR #82).
2. P02 is missing from the consolidated LOG. What is available verbatim from Saad's approved P02 record (`PLAYTEST-P02-2026-12-11.md`, decisions #324 and #325, `P02-LAUNCH-RECORD.md`)? P01 must be preserved. Internal QA verification and external playtest verification must be kept distinct.
3. The tracker and Risk Register do not yet reflect the release, deployment, official sync, CI and gold tag.
4. Every current description of the configuration must say: TR-3 is the default, TR-2 is selectable, and WAIT is the deterministic failed-decision fallback. List every contradiction.
5. A signed section is still described as awaiting approval.
6. The Gold request holds (signed 6.6) against the TR-3 exception (#300). Hold 3 and hold 4 may conflict with the disclosed REJECT. Propose wording only, because 6.6 is Saad's signed text. New or undisclosed blockers must stay as holds.
7. Every commit, CI, release, deployment and repository placeholder, and the verified value for each.
8. The discussion post's eight categories compared with the announcement, exactly.
9. Whether the official README links directly to every required deliverable, including P02 and the agent revision commit.
10. Anything else that is outdated, contradictory, incomplete or misleading.

## Output
- On local branch `audit/G4-FINAL-AUDIT`, created from local `orch/G4-FINAL-AUDIT`, commit (do NOT push) `docs/final/orchestration/reports/G4-FINAL-AUDIT-requirements-auditor.md`. It must contain:
  - a requirement-by-requirement compliance matrix: requirement, source, status (MET / PARTIAL / MISSING / UNVERIFIED), evidence link;
  - an issue list (path:line, current text, problem, evidence);
  - proposed wording for each issue;
  - the draft labels and placeholders that should legitimately remain, with the reason for each;
  - genuinely missing assignment evidence.
- Change no other file. Do not invent observations, sessions, approvals or evidence. Mark historical records as historical, not as defects.
