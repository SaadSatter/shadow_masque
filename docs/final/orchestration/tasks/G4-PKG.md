# G4-PKG: G4 compliance package under #216 (requirements-auditor → orchestrator; read-only)

handoff_id: HO-G4-PKG · Agent `requirements-auditor` · Branch `audit/G4-PKG` from main (this coordination commit). Writes only `docs/final/orchestration/reports/G4-PKG-auditor.md`.

Consume first: `reports/G4-readiness-audit.md` @ dab3def (audit/G4-readiness); `reports/AUD-ROLES-2-auditor.md` @ b91b261; `COURSE_ROLE_MAP.md`; `docs/final/orchestration/inputs/FINAL_REQUIREMENTS.md`; decisions #187–#216 (esp. #195, #215, #216). Official course repository state: read via `gh` only (main 939a445); never push or edit it.

Saad's ruling (#216): the professor says agents built outside the course tool count in any assistant or format; keep the real identities (`ml-agent`, `bug-fix`, `tech-lead`, `qa`, others); do not rename them to course ids; use the supported external-agent path mechanism (`<existing id>: agent <path>` in `other-roles.md`, per AUD-ROLES-2 §6) where appropriate; the coverage map must reflect actual responsibilities.

Produce, each evidence-backed (file@sha or URL; never invented):
1. Registration plan: exact `other-roles.md` lines and role-file/agent paths for each production agent under the external-agent mechanism, which course id each maps to and why, and what `validate.py` will check; the render/validate commands to run.
2. Origin-note drafts (one per new agent): the two dated pre-first-commit links per agent; the "friction" and decision fields left BLANK, marked "Saad writes".
3. Three-role chain: one genuine chain of three distinct roles with two committed handoffs (consumed links @ sha) and the points where Saad's decisions belong (quote existing recorded decisions; leave new ones blank).
4. Handoff-driven agent revision: list only genuine cases where a weakness exposed in a handoff led to a committed change to an agent definition or role file (before/after sha, the handoff that exposed it). If none qualifies, say so and state what an honest new one would need; never backdate.
5. Updated coverage map (proposed text) matching actual responsibilities.
6. G4 checklist and tracker: every FINAL_REQUIREMENTS / official G4 item, status, evidence, owner, target date against the Dec 11 internal and Dec 14 23:59 official deadlines.
7. Remaining documentation requirements (GDD, CONFIGURATION, agent-config, sessions S22+, risk register, playtest log), each with what is stale.
8. External playtesting protocol draft (≥2 distinct external players, consent, build id, telemetry, sheet before interpretation, triage, verified fix) using INT-P section 6 as input; thresholds marked as proposals for Saad.
Do not wait for INT-I. Gate: orchestrator (Gate 3) only.
