---
handoff_id: HO-INSTR-1-qa
task_id: INSTR-1
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/INSTR-1-tech-lead.md@42cfce7
source_branch: gate/INSTR-1-qa
source_commit: see branch head (report commit)
reviewed_commit: 42cfce7
verdict: ACCEPT WITH NOTES
scope: Gate 1 for INSTR-1 (docs only, #220)
next_action: requirements-auditor compliance review, then Gate 3; orchestrator decides on the notes
student_decision_required: no
---

# INSTR-1: QA report

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding reproduced.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Every #220 point is in AGENT_IDENTITY_POLICY.md, quoted exactly | Met | All 9 quoted strings are substrings of decision #220 (DECISIONS-2026-11-28.md:137), whitespace-normalised; test `test_policy_quotes_match_decision_220_exactly`. Point 7's second sentence ("Keep this correction separate from the course-tool extension") is unquoted and slightly shortened from "Keep this instruction correction separate from the proposed course-tool extension." (note N1) |
| 2 | Policy not duplicated elsewhere | Met, with note | No quoted #220 string appears in any other instruction file (`test_policy_text_not_duplicated_elsewhere`; `git grep` for "misclassify", "coverage categor"). `agents/orchestrator.md:264` and `agents/requirements-auditor.md:8-10` paraphrase point 6 as a prohibition (N2) |
| 3 | Before/after rows match `git diff 3cdbc52..42cfce7` | Met | All 15 rows checked against the diff; 13 files changed, all in the report's table, policy or report |
| 4 | No remaining passage tells an agent to rename or misclassify to satisfy a counter | Met for instructions; counter-framed residue listed | See "Residue" |
| 5 | Dated records' facts unchanged | Met, with note | See N3 |
| 6 | Links resolve | Met | Every `AGENT_IDENTITY_POLICY.md` reference resolves from its file's directory (`test_policy_links_resolve`) |
| 7 | Scope within brief + r1 | Met | Changed paths: CLAUDE.md, policy, COURSE_ROLE_MAP, README, `agents/{bug-fix,evaluation-specialist,ml-agent,orchestrator,qa,requirements-auditor,tech-lead,telemetry-analyst}.md`, the tech-lead report. Not touched: AGENTS.md, `.claude/agents/**`, code, tests, official/grading files, TOOL-X |
| 8 | Targeted tests pass | Met | `uv run pytest -q tests/test_instr1_identity_policy_qa.py tests/test_agent_registration.py tests/test_orchestration_config.py tests/test_eval_t08fix1_docs.py` -> `39 passed in 0.23s` (load average 3.91). Full suite not run (instruction: targeted only) |

## Findings (none reproduced as blocker or major)
- **N1 (cosmetic)** `AGENT_IDENTITY_POLICY.md` point 7: second sentence is a paraphrase outside quotation marks, not the exact #220 words. Harmless; flag if the policy must be verbatim.
- **N2 (minor)** `agents/orchestrator.md:264-265`, `agents/requirements-auditor.md:8-10`: restate point 6 in their own words rather than a bare reference. They state the prohibition (correct direction) but are a small second copy of policy text. Brief said "one-line reference".
- **N3 (minor)** `COURSE_ROLE_MAP.md:77-83`: the old list named the Evaluation Specialist as unregistered; the new "not registered" list omits it. The table row still says "No, unless Saad adds it", so the fact survives, but the list now differs from the table. The new text is also dated "As of this record" while the file header says "Written 2026-11-24". Also line 5 is an unwrapped long line (cosmetic).
- **N4 (minor, disclosed by the Tech Lead)** Residue of counter framing, not instructions to misclassify:
  - `COURSE_ROLE_MAP.md:18-25` cells: "**No**", "**Yes**, a G2/G3 starter", "Never counted automatically", "not a formal production agent (decision #69)", under the renamed column "Registration status". `ml-agent` and `bug-fix` have no row (#218 registered them).
  - `COURSE_ROLE_MAP.md:63` G4 row ("At least three production agents ... third role comes only from real friction") describes the tool's counter.
  - `.claude/agents/telemetry-analyst.md:13`: "You are not a formal production agent (decision #69)". Native definition, out of scope (awaits Saad); now inconsistent with `agents/telemetry-analyst.md:8`.
  - `.claude/agents/requirements-auditor.md:3`: "course production-agent rules"; acceptable on reading.
- No other file in AGENTS.md, CLAUDE.md, `.claude/`, `.codex/`, `agents/`, README, HANDOFF_PROTOCOL.md or `tasks/_*` matched my grep for count, rename, "formal role/agent" or "does not count" language.

## Tests added
`tests/test_instr1_identity_policy_qa.py` (5 tests, all pass): exact #220 quotes, every file references the policy, no duplicated quoted text, no counter phrases in instruction files, policy links resolve. They fail if the policy file or a reference is removed.

## Not checked
Full test suite (targeted only by instruction). Whether the table's Yes/No cells are acceptable (Saad's/orchestrator's call). `.claude/agents/**` edits (out of scope). Course-tool behaviour (TOOL-X).

## Requested next action
Reviewed 42cfce7. Forward to requirements-auditor, then Gate 3. Orchestrator to decide on N2-N4.
Touches the knowledge boundary or AI seat: no
