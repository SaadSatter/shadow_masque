---
handoff_id: HO-RV-TL-requirements-auditor
task_id: RV-TL
date: 2026-12-05 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/RV-TL.md@d2a9fc7; reports/TOOL-X-qa.md and reports/TOOL-X-qa-defects.md@6b3b56b (gate/TOOL-X-qa); reports/TOOL-X-tech-lead.md@0aed5df; tasks/TOOL-X.md@3cdbc52; tasks/TOOL-X-qa.md@d2a9fc7
source_branch: audit/RV-TL
source_commit: d2a9fc75edd7456b47b89bc2e530aeed113e8577
reviewed_commit: n/a
verdict: n/a
scope: decision #222 investigation, did TOOL-X QA expose a genuine Tech Lead instruction weakness (QX-1..QX-7)
next_action: orchestrator records "no role revision proposed" and reports it to Saad; routes the brief-level lesson to the orchestrator's own brief practice
student_decision_required: no
---

# RV-TL: requirements-auditor report

Status: done. Conclusion: **a Tech Lead instruction revision is not supported by this handoff. No diff is proposed** (#222: "Do not manufacture a revision solely to satisfy G4").

This is not a compliance matrix task. The brief asks one question, so the matrix is replaced by the QX table below.

## Work completed
Read the QA report and defect handoff (6b3b56b), the Tech Lead report (0aed5df), the TOOL-X brief (3cdbc52), the QA brief (d2a9fc7), the TL design note (as carried in 6b3b56b), both Tech Lead instruction files at d2a9fc7, decision rows #221 and #222, and the earlier REJECT history in `REVIEW_LOG.md`. I did not run the tool or its tests; I rely on QA's reproductions as recorded and say so.

## Evidence on the instructions
`.claude/agents/tech-lead.md` and `agents/tech-lead.md` (last changed ed3b40e, 9d50736 for ARCH-2) are written for game work: engine rules, seat isolation, leak tests, write paths, "failing tests first" (rule 3, engine rules only), full suite, scope check. They say nothing specific about course tooling, nothing about generated-file namespaces, and nothing about negative or adversarial tests beyond leak tests. So a gap in the text exists. The question is whether the handoff shows that gap caused a defect.

## QX classification
| QX | Defect | Class | Evidence |
| --- | --- | --- | --- |
| QX-1 | board does not draw registered agents | (b) orchestrator brief | `tasks/TOOL-X.md` lists the board only as an enforcement point to inventory; the display requirement (#221 s4, Saad's s5 list, confirmed by #222 "already part of my original requirements") was not in the brief. TL report: "Section 5 of the pasted directive was not available to me"; design note line 79 and TL "Known limitations" disclosed that the board ignores `production_agents`. The brief also told the TL to write tests for "every #221 §5 case" without supplying §5. QA brief says the same: "the TL's brief summarised Saad's §5 test list". The TL behaved correctly: disclosed, did not guess. |
| QX-7 | inventory shares the coverage table; "Agents: 4 of 3" wording | (b) | Same cause. The brief did not state "separate inventory" (#222 says it was Saad's requirement). The TL asked about the wording in "What I am unsure about". |
| QX-2 | registration may point at a generated `team-<role>.md`, inflating the count | (c) ordinary implementation error | Brief and #221 both say duplicate paths must not inflate counts, and the TL tested duplicates between registrations and `other-roles` (QA table). The miss is one more source of paths (render-owned files). Not an unclear instruction. |
| QX-3 | render deletes a registered definition named `team-<unused role>.md` | (c), with a weak (a) element | Design inventory row 14 records that render deletes `team-<id>` for the eight ids, and the design says "the definition file is never deleted". The TL tested that with a non-colliding name only. The TL knew both facts and did not combine them. A generic "consider adversarial cases" rule might have helped, but the TL already wrote 29 tests and stated the limit in the report. |
| QX-4 | case variants count twice on case-insensitive filesystems | (c) | A platform edge case. No instruction concerns it. |
| QX-5 | registry file may be its own definition | (c) | Edge case, same family as QX-2. |
| QX-6 | symlink definition outside the repository | (c) | Edge case (lexical `..` check only). |

Result: QX-1 and QX-7 are (b), QX-2 to QX-6 are (c). QX-2, QX-3 and QX-5 share a root (the definition path is not checked against paths other writers own), which is one oversight rather than five.

## Does the "adversarial validation" theme recur?
Earlier REJECTs on tech-lead work in `REVIEW_LOG.md`, from the log lines and QA reports at d2a9fc7:
- T07 (2026-11-24): a parity test fixture depended on a mirror deadlock (test design).
- T13 (2026-11-24): a stalled client froze the tick loop; a dead socket left a seat connected (concurrency robustness, found by QA's real-socket tests).
- T20 (2026-11-25): mechanic counts per held tick; a brief item (R-V35 grace marker) not met. The TL said it was unsure whether the marker was a requirement.
- T43 (2026-12-02): hosted build omitted a module (Bug Fix, not Tech Lead, see ARCH-2).
These are four different causes in four different domains. QA's adversarial pass finding edge cases in new code is the designed purpose of Gate 1 (`agents/qa.md`: "Try to break each acceptance criterion"), and every earlier cycle was closed by QA/Bug Fix/TL repair. None is about file ownership or a generated-file collision, and none reproduces the TOOL-X pattern. Where an item was ambiguous (T20 F2, TOOL-X s5) the TL flagged the doubt; the weakness was in the brief or its inputs, not in the TL's care. I found no committed record of a second case of the file-ownership collision. Whether a pattern exists beyond what is committed, I cannot verify.

I also checked the integrity side: the TL did not claim to have met something it had not. It said criterion 3 was "partly", disclosed the board gap, the stricter missing-file check, and the unverified CI step. No honesty or integrity problem is on record in this handoff.

## Why no revision
1. One handoff, one occurrence, no recurrence in the committed history. A role revision justified by a single case would be what #222 forbids.
2. The only systemic cause found is a brief that cited a section the worker was never given (QX-1, QX-7) and the TL said so. That lesson belongs to the orchestrator's briefing practice (paste the full requirement list, or do not cite a section), not to the TL's instructions.
3. A generic "write adversarial tests" or "list every writer of a path" rule would duplicate the QA gate, which exists precisely so the author does not grade their own work, and would lengthen game-focused procedures with tooling-specific rules.

## Alternative, offered only as an option and not as a proposal
If Saad wants a safeguard anyway, the supported lever is a brief-level checklist line owned by the orchestrator (for example in the task-brief template: "if you cite a section the worker cannot read, paste it"). I did not draft a diff for the TL files because the test of (a) is not met.

## Limits of this review
- QA's reproductions are taken from its reports; I did not rerun `TOOL-X.patch` or the QA tests.
- The TL's own design note was read as quoted inside the 6b3b56b tree; I did not open `0aed5df` separately.
- Runtime model of any worker is not verified here.
- Earlier-history comparison uses report headings and `REVIEW_LOG.md` lines, not full re-reads of every report.

## Findings
No defects in the Tech Lead instruction files attributable to this handoff. Contradiction noted: the TOOL-X brief required tests for "every #221 §5 case" while giving no §5 text (orchestrator brief).

## Unresolved findings
None for the Tech Lead role. QX-1 to QX-7 stay with the TOOL-X repair cycle (Bug Fix, QA re-check).

## Requested next action
Orchestrator: record "role revision not supported (RV-TL, #222)" and tell Saad. Do not edit `.claude/agents/tech-lead.md` or `agents/tech-lead.md`.

## Student decision required
None. The exact-instruction-change request in #222 is answered with: none proposed for the Tech Lead. The proposed telemetry-analyst line was out of scope for this brief.
