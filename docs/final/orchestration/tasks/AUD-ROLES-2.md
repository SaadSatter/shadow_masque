# AUD-ROLES-2: Saad's own requests as friction evidence; course-tooling registration options

Assigned: requirements-auditor. Read-only plus its own report. Follows `reports/AUD-ROLES-auditor.md`@1757027 (consume it; do not repeat its work).

Saad's rationale (2026-12-02, recorded here verbatim in substance for the auditor; the origin-note text stays his to write):
- ML Agent: he repeatedly asked the Tech Lead to improve the PPO model, investigate weaknesses in learned behaviour, adjust training strategies and build or modify scripted baselines, and this competed with gameplay work.
- Bug Fix: QA-reported defects repeatedly pulled development agents off new features; some needed several corrective rounds.

Professor's rule: origin note links the two times the friction was hit, dated before the agent's first commit (9d50736, 2026-12-02 21:18 -0500); transcript excerpts are the model example.

## Do
1. Find **Saad's own requests** (user turns) that show each friction, at least two distinct dated instances per agent, preferring: (a) transcript excerpts from Claude Code session logs for this project (`~/.claude/projects/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/*.jsonl`, read-only) and the redacted records in `docs/agent-sessions/`; (b) task interruptions (a feature task paused or reordered for a repair or an ML request) in `REVIEW_LOG.md`/`STATUS.md`/`DECISIONS-*.md`; (c) committed handoffs. Quote the exact user words with session id, timestamp and a linkable committed location (or say "not yet committed; needs a session-evidence record" so the orchestrator can commit a redacted excerpt). Never paraphrase as a quote; never include secrets or emails.
2. Map each to the 1757027 report rows (B1–B6, M1–M3) where they corroborate.
3. Verify every instance predates 9d50736.
4. Course tooling (official repo, read-only via `gh api`, and any local copy): can `other-roles.md` carry two `agent` lines for one id (e.g. two `tech` agents), can `roles/tech.md` coexist with an `other-roles.md` `tech: agent` line, does a role count once or per agent, and is there any custom-id mechanism. Cite file and line. List each registration option with exactly what `validate` would say and what counts toward "at least three production agents".
5. Do not write "Why this agent" text or any Student decision. Mark drafts DRAFT.

Report: `docs/final/orchestration/reports/AUD-ROLES-2-auditor.md` on branch `audit/AUD-ROLES-2` from main. No tests needed. Commit; do not push.
