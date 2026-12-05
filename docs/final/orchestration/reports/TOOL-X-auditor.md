---
handoff_id: HO-TOOL-X-requirements-auditor
task_id: TOOL-X-audit
date: 2026-12-05 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/TOOL-X-audit.md@f752906; reports/TOOL-X-c1-qa.md@8c534ac
source_branch: audit/TOOL-X
source_commit: 8c534ac (report-only task; the base sha)
reviewed_commit: 8c534ac
verdict: n/a
scope: academic-requirements review of the TOOL-X course-tool extension (#221, #222)
next_action: orchestrator Gate 3; Saad decides whether to send the staff message (after the corrections in the staff-message section)
student_decision_required: yes
---

# TOOL-X-audit: requirements-auditor report

Status: done

## Verdict in brief
The extension is an extension, not a bypass: it adds one folder of registrations, every original check stays (QA: original suite 113 OK on 939a445; extended 173 OK), and the new rules only add errors. It does not by itself make the project compliant: three academic items the tool cannot carry (matrix rows on revision, permissions fields, Student decisions), and the staff message overstates what exists today. QX-8 is low academic risk.

## Sources and what I could not verify
- Requirements: `inputs/FINAL_REQUIREMENTS.md` (2026-11-23, Saad's working checklist); official `team/README.md`, `team/validate.py`, `team/status.py` read with `gh api ...?ref=939a445`; `AGENT_IDENTITY_POLICY.md` (#220) read from branch `audit/INSTR-1`. It is not in the 8c534ac tree and I did not find it on `main`. Decisions #220 and #221 in `DECISIONS-2026-11-28.md` at 8c534ac.
- Not available to me: the professor's actual announcement text and any statement on record beyond what `FINAL_REQUIREMENTS.md` and the official README quote. "Not verified" wherever a row depends on them.
- Official repository `main` was still 939a445 (committed 2026-12-05T04:00:26Z) when I checked. Its `agent-team/handoffs/` holds only `2026-11-24-qa-eval-to-tech-T18.md` and `2026-11-24-qa-to-tech.md`.
- I did not run the extended suite (the scratch clones are QA's). Test results below are QA's (`reports/TOOL-X-c1-qa.md`@8c534ac), marked as such. Other claims come from reading `TOOL-X.patch` and the fixture, marked "code read".

## Compliance matrix
Sources: FR = `FINAL_REQUIREMENTS.md`; README = official `team/README.md`@939a445; POL = AGENT_IDENTITY_POLICY (#220).

| Section | Requirement (short) | Label | Status | Evidence | Gap |
| --- | --- | --- | --- | --- | --- |
| FR 4 | At least three production agents at G4 | [R] | PASS (tool preserved) | Floor `agents < 3 or origin_notes < 1` unchanged (patch, `validate.py` hunk). Fixture: extended `agents=4 origin_notes=2` rc 0 at 2026-12-05 and 2026-12-17 (QA c1); original tool rc 1, `agents=2`. | Registered agents count only if the instructor's tool accepts the extension (G4 blocker 1). The official repo has no registrations today. |
| FR 4 | Counted agents are real, not inflated | [R] | PARTIAL | Duplicate ids, duplicate definitions (case-fold, same file), `team-*` namespace, `agent-team/`, outside-repo and self-reference are errors (patch 4/4; QA: 9 of 12 adversarial tests pass, 3 are QX-8). Only direct `production-agents/*.md` count; `README.md` and `_*.md` ignored. | Code read: `definition` may name any existing in-repo file (for example `README.md`); the extension does not check it is an agent definition. The original `agent <path>` line is weaker (a missing file only warns, per the design note), so no regression, but the count does not prove an agent exists. Closed by human review of the definitions, not by more code. |
| FR 4 | Origin note: two real instances dated before the agent's first commit | [R] | PARTIAL (same as original) | Extension requires `kind: origin`, `to: <id>`, two links in "Why this agent"; warning, then error from 2026-12-17; retired agents exempt. Neither tool checks the links are real or predate the first commit. First commit of `bug-fix.md` and `ml-agent.md` is 9d50736, 2026-12-02 21:18 -0500 (`git log --diff-filter=A`, verified). | Dating and "friction twice" are Saad's judgment, not machine-checked. |
| FR 4 | Routed chain of three roles, two handoffs, each with a Student decision | [R] | PARTIAL | Handoff `from`/`to` may now name a registered id, so tech -> qa -> bug-fix -> qa (T43) validates in the fixture; the original rejects `bug-fix` four times. | Neither tool checks a chain or a decision. Fixture notes read "Saad writes" and still validate (rc 0), so a green validator says nothing about Student decisions. Saad must write them. |
| FR 4 | At least one agent revised because a handoff exposed a weakness; before/after record | [R] / [+] | PARTIAL, tool gap | `team/status.py` (original, unchanged) computes `revised` only for role files, from handoffs whose `from` equals the role id. Fixture coverage map shows production agents as `active`/`retired` only. | A revised production agent (for example Bug Fix) cannot show `revised`. The evidence must be a manual before/after record linked to the triggering handoff. Tell staff; do not claim tool-shown revision for these agents. |
| FR 4 / README | Coverage map: all eight roles one line (agent / student / not needed with reason) | [R] | PASS (tool preserved) | Eight-row table unchanged. A registered agent covering `bi` does not remove the missing-`bi` error (design note section 4, QA suite OK). Missing line: warning, error from 2026-12-17. | None for the tool. |
| FR 4 | Per agent: path, purpose, context, tools/write permissions, outputs, handoffs, evaluation, approval boundary | [R] | PARTIAL | Role files carry these. Fixture production-agent rows show path, purpose, handoffs, status, and `n/a` for tools, writes, outputs and approval boundary (fixture `coverage-map.md`). | The registry has no permissions/outputs/boundary fields; they exist only in `.claude/agents/<id>.md`, which the map does not read. Add fields (a further extension) or tell staff and point to the definitions. |
| README | Generated files not hand-edited; render-then-diff in CI | [R] | PASS (QA, local) | QA c1: render, commit, `render --today from-team-json`, `git add -N .; git diff --exit-code` rc 0. | GitHub Actions itself not run. |
| README | Strict dates: errors from 2026-12-17 (UTC) | [R] | PASS (QA) | Extended validate at 2026-12-17: `agents=4 origin_notes=2` rc 0; original at 12-17 rc 1, same errors as `validate-original.txt`. | None. |
| README | CI keeps read-only token, no `pull_request_target` | [R] | PASS (not touched) | Patch changes `team/*.py`, `team/board/template.html`, `team/README.md`, tests only; the workflow is not in the diff. | None. |
| POL 3, 6 | Never misclassify an agent to satisfy a counter | decision #220 | PARTIAL | The registry exists so Bug Fix and ML Agent are not filed under `release` or `bi`. But the fixture sets `covers: [bi]` for ML Agent and the map prints "bi: student; production agent: ml-agent", while the ML Agent's own text says it "is not a business-intelligence analyst". | Set `covers: []` unless Saad says ML Agent covers BI; the field is optional. |
| POL 4, 5 | Report discrepancies between the professor's text and the tool | decision #220 | PASS (this report) | Contradictions section. | None. |
| #221 | Backward compatible; nothing weakened or bypassed; no duplicate inflation; not every Markdown file counts | decision | PASS (QA, code read) | QA c1: removed lines in `validate.py`/`render.py` are only the agent count, the `known` set, the inventory placeholder and the `where` label, each replaced by a superset; no registry gives byte-identical output (`NoRegistryTests`); 113 originals pass. | None. |
| #221 | No merge to the official repository, its `main`, or its CI | decision | PASS (reports, official state) | Reports say nothing pushed, push URL disabled; official `main` still 939a445; `gh api` shows no registry folder. | I cannot see the scratch clones; rests on the reports and the official repo state. |
| #221 | Workflow TL -> QA -> Bug Fix -> QA -> Orchestrator -> Student | decision | PARTIAL | TL 0aed5df, QA 6b3b56b, Bug Fix 340549a, QA c1 8c534ac (ACCEPT WITH NOTES) on record. | Gate 3 and the Student decision are open. |

## Preservation checklist (the brief's questions)
| Question | Answer |
| --- | --- |
| At least three agents still enforced | Yes, floor unchanged. |
| Origin notes with evidence predating first commit | Count and links enforced as before; dating never machine-checked (original or extended). |
| Three-role chain | Not checked by either tool; the extension makes a chain naming a custom agent valid. |
| Student decisions | Not checked by either tool; placeholders pass. |
| Role revision tracking | Role files only; production agents get no `revised` state. |
| Eight-role coverage | Preserved; a registered agent never stands in for a role line. |
| Dates and enforcement | Preserved. |
| CI and generated-file checks | Preserved (QA reproduced locally; Actions not run). |
| Extension, not bypass | Yes. It registers more agents with their own id, definition and origin note and removes no check. Soft spot: the definition path is not proved to be an agent file. |

## QX-8 (alias evasion) academic-risk rating: LOW
QA reproduced three aliases (hard link, file symlink, directory symlink) to a generated `team-*` file counting as a separate agent. The original 939a445 tool accepts the same evasion through an `other-roles.md` `agent` line, so it is not a regression. It needs a deliberate act, and it is a narrower case of matrix row 2: `definition: README.md` (code read, not run) already passes with no alias. Academic effect: a count of 3 could be reached without three real agents. The mitigation is human review of the registered definitions and origin notes against the professor's text, not a tighter inode check. Recommendation: accept QX-8 as a documented limit and disclose it to staff. A fix is optional and does not need another cycle for academic reasons.

## Contradictions and discrepancies
1. Tool vs text on outside agents. README: "An agent you built outside the tool counts, in any assistant or format: point to it with `agent <path>`", written under one of the eight role lines. The same tool rejects any handoff `from`/`to` that is not a role or person. The text lets an outside agent count; the validator cannot let it take part in a handoff chain. This is the academic-vs-tooling discrepancy to report (POL 5), not to paper over by filing under `bi` or `release` (POL 6).
2. G4 date. `FINAL_REQUIREMENTS.md` (2026-11-23) says G4 is Saturday Dec 5. Official README@939a445 says the G4 recording is Monday Dec 14, 11:59 p.m., errors from 2026-12-17 (UTC). Per the brief the newer official text controls; I used it. The design note and staff message state neither date.
3. Test count. Staff message and tech-lead report say "29 new tests". After c1 the patch carries 35 (29 + 6), plus 25 and 12 QA tests in separate patches; 113 + 35 + 25 = 173. The message is stale.
4. Policy location. `AGENT_IDENTITY_POLICY.md` is on the INSTR-1 branches, not in the 8c534ac tree; the brief treats it as in force. Confirm it is merged before relying on it.

## Staff message (`tooling/TOOL-X-staff-message.md`@8c534ac): accuracy and tone
Tone is non-presumptive: two questions, no request to be graded under the extension, and it says the graded repository, `main` and CI are untouched. Corrections before sending:
1. "Each have their own definition, origin note and handoff evidence" is overstated today. The official repository has no origin note or chain handoff for Bug Fix or ML Agent. The only origin notes are the fixture's, which read "Saad writes" in the sections that must be his. Say "will have", or send after Saad has written them.
2. "29 new tests" is stale (35 in the patch; QA adds more).
3. It says nothing of what else changes with a registry: `team.json` gains `production_agents`, the board gains a block, the coverage map gains a section. "Byte-for-byte as before" holds only without a registry.
4. It omits the limits in this report: no `revised` state for production agents, no permissions/boundary fields, the definition is not proved to be an agent file, QX-8. Disclosing them lets staff rule on the real question (Q1).
5. It says the ML Agent is not a BI analyst; the fixture's `covers: [bi]` contradicts that.
6. Base 939a445 was today's `main` when I checked; if staff push again, rebase before sending.

## G2/G3 blockers
None from TOOL-X (the G2/G3 date, 2026-11-28, is past). Not otherwise assessed here.

## G4 blockers
1. Staff answer to Q1 and Q2. Until then the extended counts exist only in our patch. If the registry folder reaches the graded repository without the extended `team/`, the instructor's CI still reports `agents=2`, handoff errors for `bug-fix`/`ml-agent`, and the floor error from 2026-12-17. The original tool never reads the folder, so it changes nothing in their count.
2. Student decisions in the fixture origin notes and the T43 chain handoffs are placeholders ("Saad writes"). Required for the chain and the origin notes; agents must not fill them.
3. Origin-note quality is Saad's call: the Bug Fix links are decisions (#62/#63, #93); the ML Agent links are about PPO work competing with gameplay work. The tool counts links; whether they show friction twice is not machine-checked.
4. Revision of an agent because a handoff exposed a weakness has no tool support for production agents; it needs a manual before/after record or a staff ruling.
5. The official `agent-team/` has no registrations, origin notes or chain handoffs for these agents yet.
6. Open for this task: Gate 3, the Student decision, and QX-8 accept or send back.

## Friction on record
Path and date only; I infer none. The fixture origin notes cite `docs/final/orchestration/DECISIONS-2026-11-24.md` at d5f51d4 (2026-11-24, #62, #63), at 5f783d5 (2026-11-25, #93), at 53e7ece (2026-11-24 21:46 ET), and `DECISIONS-2026-11-28.md` at a46dab4 (2026-11-29 23:17 ET, #152), as quoted in `TOOL-X-fixture/agent-team/handoffs/2026-12-05-student-to-{bug-fix,ml-agent}.md`. I confirmed only that 9d50736 (2026-12-02 21:18 -0500) is the first commit of both agent definitions; I did not open the cited decision lines.

## Scope changes since G1 and tracker
Out of scope for this brief; not assessed. Decision #221 (Saad, 2026-12-05, pasted directive) is the dated decision for this extension. I checked no tracker and no playtest evidence.

## Tests run
```
No test suite run by me.
QA c1 (reports/TOOL-X-c1-qa.md@8c534ac, not reproduced by me):
  939a445 original:           Ran 113 tests ... OK
  + TOOL-X.patch + QA patch:  Ran 173 tests ... OK
  + c1 QA tests:              Ran 185 tests ... OK (expected failures=3, all QX-8)
```
Read-only commands used: git show/log/branch, `gh api` reads of the official repository.
