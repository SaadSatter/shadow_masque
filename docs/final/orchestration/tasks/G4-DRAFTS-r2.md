# G4-DRAFTS-r2 — revise the student-decision packet and prepare approved documents (#322)

Worker: tech-lead (documentation and agent-instruction files only). Branch `release/G4-drafts-r2` from `fix/G4-DRAFTS-c1` 500e9d0, in your own worktree. Gameplay scope frozen (#321): no code changes except the pre-commit image check in item 4.

Inputs (read first): `docs/final/orchestration/SAAD-TEXTS-2026-12-12.md` (Saad's verbatim texts; place them unchanged, never reword), decision #322 (full instructions), `drafts/G4-SAAD-REVIEW-PACKET.md` and `G4-SAAD-REVIEW-PACKET-STATUS.md` on main, the G4-DRAFTS-c1 QA report.

## Produce
1. Revised packet `drafts/G4-SAAD-REVIEW-PACKET.md` (r2) applying #322 items 1–3 and 10–13, 16:
   - origin notes: "Why this agent" = T1 / T2 verbatim; remaining fields (Use, Produce, Accepted when, Evidence, Student decision) drafted from records, T41+T20 primary (T18 supporting only if a committed record supports it), ML-1/ML-2; remove unsupported claims.
   - T43 H1–H4: keep his recorded decisions and quotations; delete every inferred "did/did not read" statement; label each sentence either "Recorded at the time (decision #n, date)" or "Retrospective (2026-12-12)"; no invented approvals.
   - Section 6.2 restructured into: accepted defects; intentional design choices; alternative-policy (TR-2) limitations; evaluation limitations; resolved defects (dive-kick art #313; fallback double count FB-COUNT-c1 #320/#321 — "subject to integrated verification (G4-RC)").
   - 6.3 TR-3 exception = T4 verbatim; drop "TR-2 passed its criteria earlier"; anywhere else: TR-2 = selectable alternative, WAIT = labelled failure fallback.
   - 6.4 P02: map his record `PLAYTEST-P02-2026-12-11.md` (sections copied unchanged); external player, consented to anonymized documentation; commit/telemetry/seeds/questionnaire/round counts only if recovered from actual launch records (cite path), else "not recorded"; state P02 did not verify a corrective change; P03 pending.
   - 6.5/6.6: Saad (student) requests Gold approval from the instructor (Gate Approver) for one identified integrated build (leave the SHA as `[G4-RC SHA — filled after integrated verification]`); split technical release blockers from assignment-evidence gaps; disclose missing evidence.
   - 16: `PRODUCTION_AGENTS.md` draft: real agents and actual responsibilities; Evaluation Specialist and Telemetry Analyst in a supporting-role inventory, no extra credit claim.
   - Every remaining first-person section not covered by T1–T4 is marked "DRAFT — for Saad's final sign-off".
2. R-C applied (#322 item 4) to both development QA instruction files (`.claude/agents/qa.md`, `docs/final/orchestration/agents/qa.md`), dated the day you apply it, citing the original incidents (T43-c2 / #201 and the others the packet names), rationale T3. Ensure the pre-commit/CI image check rejects staged image additions as well as images already committed; if no such check exists or it misses staged additions, extend it with a failing test first and report exactly what changed.
3. Separate commit: the QA routing correction at `agents/qa.md:55-56` (#322 item 5).
4. Official-push preparation (not pushed): the official `roles/qa.md` revision, `other-roles.md` `bi`/`release` lines, `agent-team/external-agents.md` companion stating the tool cannot represent Bug Fix. Run `python -m team validate` and `render` in a scratch clone of the official repo (read-only clone, nothing pushed); report real output. Never classify Bug Fix as another role to satisfy the validator.
5. A short "for Saad's final sign-off" list at the top of the packet: every first-person section still needing his signature, with location.

No paid calls, training, H7, merge, deploy, official push or tag. Commit and push the branch and `docs/final/orchestration/reports/G4-DRAFTS-r2-tech-lead.md`.
