---
handoff_id: HO-INSTR-1-requirements-auditor
task_id: INSTR-1
date: 2026-12-05 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/INSTR-1-qa.md@7b1cf6f
source_branch: audit/INSTR-1
source_commit: 7b1cf6f
reviewed_commit: 7b1cf6f
verdict: n/a
scope: compliance review of INSTR-1 (#220): identity policy separation, rulings on QA notes N1-N4
next_action: orchestrator Gate 3; apply the fixes in "Rulings", log N4 residue under workstream C
student_decision_required: no
---

# INSTR-1: requirements-auditor report

Status: done. Read-only. Sources: decision #220 and #218 (`DECISIONS-2026-11-28.md`), `inputs/FINAL_REQUIREMENTS.md` section 4 (2026-11-23), the policy, QA and Tech Lead reports. Official repository not consulted (not needed; no official file was touched, QA diff list confirms). I reran `uv run pytest -q tests/test_instr1_identity_policy_qa.py`: `5 passed in 0.06s`. Full suite not run.

## Verdict on the question asked
The policy and edits separate the five concerns correctly, with the residue below. Recommend Gate 3 acceptance after N1 and N3 are fixed.

| Concern | Status | Evidence (at 7b1cf6f) | Gap |
| --- | --- | --- | --- |
| Course roles are coverage categories, not identities | PASS | Policy "Terms" and point 2; `COURSE_ROLE_MAP.md:1-8` retitled; column renamed "Course role id (coverage category)" | `COURSE_ROLE_MAP.md:3-5` still says the course's "production roles" are coverage categories for "G2/G3 and G4", which blurs the professor's G4 "three production agents" line with the tool's eight categories (minor) |
| Real identities kept | PASS | Policy point 3 and "How this applies" first bullet; `agents/orchestrator.md:14-16`; `agents/{ml-agent,bug-fix}.md:3` now reference policy instead of "none unless registered" | Policy "Terms" names `evaluation-specialist` as an example production agent while `COURSE_ROLE_MAP.md` table says "No, unless Saad adds it". The policy asserts classification the map denies (see N3) |
| Professor's text vs validator separated | PASS | Policy point 4, 5 and the "Where the professor's text and the tool's validator disagree" bullet; `agents/requirements-auditor.md:8-11` tells the auditor to report discrepancies | The auditor procedure section 1 still orders "where they conflict, the newer announcement controls"; compatible, no change needed |
| No misclassification to satisfy a counter | PARTIAL | Counter language removed from `agents/orchestrator.md:14-16,264`, `agents/requirements-auditor.md:8`, `COURSE_ROLE_MAP.md` "What never counts" section (now "What is not registered") | Residue in N4: table Yes/No cells, G4 row, `.claude/agents/telemetry-analyst.md:13`. None instructs misclassification. They are stale records, not rules |
| No change to grading infrastructure | PASS | QA criterion 7: no change to AGENTS.md, `.claude/agents/**`, code, tests (new QA test file only), official files, TOOL-X. `git diff --stat 3cdbc52..7b1cf6f`: 15 files, all docs plus the QA test | Edits to CLAUDE.md and agent files are inside the #220 approval list; `agents/{qa,tech-lead,ml-agent,bug-fix,evaluation-specialist,telemetry-analyst}.md` and README are outside the named list but in the r1 scope extension (3d15cdf) from the orchestrator. I did not verify a Saad-worded approval for r1. Note it, orchestrator to confirm it is covered by "Requirements Auditor instructions, CLAUDE.md ... if necessary" or ask Saad |
| One authoritative policy, referenced elsewhere | PASS | `AGENT_IDENTITY_POLICY.md`; QA test `test_policy_text_not_duplicated_elsewhere` passes | N2 (small paraphrase copies) |
| Exact quotation of #220 | PASS with N1 | 9 quoted strings are substrings of #220 per QA test, which I reran | N1 |

## Rulings on QA notes
| Note | Ruling | Reason |
| --- | --- | --- |
| N1 policy point 7 second sentence paraphrased, unquoted | **Fix before closure** (one line) | The section is headed "(from #220, Saad's words)". Either quote "Keep this instruction correction separate from the proposed course-tool extension." exactly or mark the sentence as the editor's gloss. Cheap, removes any dispute about exactness |
| N2 two restatements of point 6 in orchestrator.md and requirements-auditor.md | **May stay** | Both state the prohibition in the correct direction and link the policy. They are agent-specific application, not a competing policy. Optional: shorten to a bare link. Record that the policy wins on any difference |
| N3 "not registered" list drops Evaluation Specialist; "As of this record" vs "Written 2026-11-24" | **Fix before closure** | This is where policy and map disagree about a real agent's status. Either restore the Evaluation Specialist (table: not registered, Saad decides) or state the status once in the map and make the policy example list neutral. Give the section its own date (2026-12-05, #220/#218) so the dated header is not misleading. Do not decide registration here; that is Saad's (#218) |
| N4 counter-framed residue | **May stay as dated records for INSTR-1 closure; must be handled under workstream C before G4** | (a) Table Yes/No cells: stale against #218 (ml-agent and bug-fix registered, no row). That is the coverage-map companion (#218 "Add companion"), not INSTR-1. (b) G4 row "added with `python -m team add`": describes the tool's mechanism; the professor's text (FINAL_REQUIREMENTS section 4) requires three production agents with evidence and does not name the command as the only path. Reword to cite both, in workstream C. (c) `.claude/agents/telemetry-analyst.md:13` "not a formal production agent (decision #69)": native definition, outside the #220 edit list; leave for Saad, but log it as a known inconsistency with `agents/telemetry-analyst.md:8`. (d) `.claude/agents/requirements-auditor.md:3` "course production-agent rules": acceptable |

## Scope changes and decisions
- Scope extension r1 (3d15cdf, README and six agent files): decision #220 approval text lists named files "if necessary". I found no separate dated Saad statement for r1; orchestrator to confirm.
- Policy edits trace to #220 (2026-12-05); registration to #218 (2026-12-05).

## G2/G3 blockers
None from INSTR-1.

## G4 blockers (related to this task)
- `COURSE_ROLE_MAP.md` table does not list `ml-agent` or `bug-fix` and still shows "No" for `evaluation-specialist` and `telemetry-analyst`. Needed: companion table (#218), origin notes, handoff chain (T43), revision evidence. Tracked under workstream C; none verified by me here.
- Official-tool representation of `ml-agent` (BI path) and `bug-fix` is TOOL-X (#221), not reviewed here.

## Contradictions
1. Policy "Terms" lists `evaluation-specialist` as a production agent; `COURSE_ROLE_MAP.md` says not registered.
2. `.claude/agents/telemetry-analyst.md:13` ("not a formal production agent") vs `agents/telemetry-analyst.md:8` (policy reference).
3. `COURSE_ROLE_MAP.md` header "Written 2026-11-24" vs content now dated 2026-12-05.
4. `COURSE_ROLE_MAP.md:3-5` calls the course's production roles coverage categories; FINAL_REQUIREMENTS section 4 separates the eight development roles (coverage map) from "three production agents" (count).

## Friction on record
None added or inferred by this review. Existing record paths remain those in `COURSE_ROLE_MAP.md` G4 section (from `reports/AUDIT-D-requirements.md`).

## Not verified
Full test suite; official repository; whether r1 has a Saad-worded approval; runtime model id.

## Requested next action
Orchestrator: have the Tech Lead (or Bug Fix) apply N1 and N3 as a docs-only fix, QA re-check the policy tests, then Gate 3. Carry N4 into workstream C.

## Student decision required
None.
