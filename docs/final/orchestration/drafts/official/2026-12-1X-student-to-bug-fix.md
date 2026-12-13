---
from: student
to: bug-fix          # file lives in agent-team/external-agents/, not read by the validator
kind: origin
column: production
date: 2026-12-1X     # the day Saad signs
---
## Why this agent
I introduced the Bug Fix Agent because I noticed that the Tech Lead and ML Agent could not consistently move forward with their assigned development work when defects identified during QA were repeatedly routed back to them.

The T20 and T41 repair cycles demonstrated this problem. Multiple rounds of implementation, QA, and corrective work were handled by the same implementation agent, making defect resolution another responsibility competing with ongoing development.

Rather than having the Tech Lead or ML Agent switch between feature development and targeted repairs, I introduced a specialized Bug Fix Agent that could work directly from QA's defect reports. This allowed me to separate implementation, defect identification, and defect resolution while maintaining independent verification of every fix.

The objective was not to eliminate review cycles, but to distribute responsibilities more effectively and allow development and corrective work to proceed independently where possible.

Linked records. Agent-prepared supporting evidence (accepted #324); not a student statement. Drafted from committed records; the course tool counts links in this section. Every item is dated before the agent's first commit, `9d50736` (2026-12-02 21:18:38 -0500).

- T20 (2026-11-25): QA REJECT [8139bae](https://github.com/SaadSatter/shadow_masque/commit/8139bae); first repair, then Gate 2 REJECT [5700c42](https://github.com/SaadSatter/shadow_masque/commit/5700c42); second repair (T20-fix2), QA ACCEPT and Gate 2 ACCEPT WITH NOTES. The Tech Lead agent made the original change and both repairs (`reports/T20-tech-lead.md`, `T20-fix1-tech-lead.md`, `T20-fix2-tech-lead.md`).
- T41 (2026-12-01 to 2026-12-02): after Gate 2 ACCEPT WITH NOTES [abc5769](https://github.com/SaadSatter/shadow_masque/commit/abc5769), further repair tasks, each with a Tech Lead report and a QA gate: T41-fix3 [422c52f](https://github.com/SaadSatter/shadow_masque/commit/422c52f), T41-fix4 [1b009a1](https://github.com/SaadSatter/shadow_masque/commit/1b009a1), T41-fix5 [b93fa70](https://github.com/SaadSatter/shadow_masque/commit/b93fa70), QA ACCEPT [58b6115](https://github.com/SaadSatter/shadow_masque/commit/58b6115), Gate 3 closed [b6bffa1](https://github.com/SaadSatter/shadow_masque/commit/b6bffa1).
- T18-fix1 (2026-11-24, supporting only): the Evaluation Specialist's finding EVAL-T18-1 was answered by decisions #62 and #63, "Its fine the way it is, let's add the server crash fix" ([d5f51d4](https://github.com/SaadSatter/shadow_masque/commit/d5f51d4)), and the repair became a further task for the Tech Lead. The record shows the task; it does not show what it displaced.

## Use
The Bug Fix Agent is dispatched by the Production Orchestrator only with a committed QA or Gate 2 defect handoff that names the reviewed commit, each defect, reproduction steps, a failing test and the expected behaviour (`.claude/agents/bug-fix.md`). If any of these is missing it stops with status `blocked`. It is not a release manager and does not own release decisions.

## Produce
One targeted repair per defect on `fix/<task>-c<n>`, with regression coverage, and a report to QA. It changes only the files the handoff names unless the orchestrator approves a narrow expansion (decision #188). It never adds features, redesigns, changes acceptance criteria, edits or weakens an existing test, approves its own repair, trains, makes paid calls, merges, or writes a Student decision. It stops and escalates if the fix needs a design, gameplay, reward, architecture or contract change. At most two QA and Bug Fix cycles per defect, then the line stops and the evidence comes to me (decision #187).

## Accepted when
A repair is accepted when QA re-checks it independently and returns ACCEPT or ACCEPT WITH NOTES, the failing test now passes without being weakened, the full suite result is reported, and the orchestrator's Gate 3 passes (`docs/final/orchestration/agents/bug-fix.md`, `HANDOFF_PROTOCOL.md` v2). I decide any merge.

## Evidence
- T43-c1: QA REJECT `91aaa92` to Bug Fix `a518c71` to QA ACCEPT WITH NOTES `ec1267c`. Decision #194 (2026-12-02) records: "This is a genuine example of the friction that motivated the Bug Fix Agent and may be useful G4 production evidence."
- Other repair cycles after 2 December, from the review log: T43-c2 and T44-c2 (`cddd4db`, `43fbab1`, tracked screenshots, #201), CI-T-c1 (`927c02a`), PT-1-c1, PT-DK (five fix cycles; the two-cycle rule stopped the line once), RC4-THROW c1 and c2, and FB-COUNT-c1 (fallback double count, #317, closed #320 and #321).
- Not claimed: no measurement of time saved or of interruptions avoided exists. The record shows that the repair route changed, not that it was faster. A repair can cause a defect (PT-DK fix3 caused DK-5 and DK-6; RC4-THROW c1 caused QA-THROW-FIX-1); the second QA pass caught both.

## Student decision
I decided to add this agent in decision #187 (2 December 2026): "I approve ARCH-2 at b4f1d12, subject to the following adjustments." I confirmed it as a production agent in decision #218 (5 December 2026): "Preserve the Bug Fix Agent as a distinct specialized production agent, with its own origin note, responsibilities and handoff evidence." The course tool cannot count it (`agent-team/external-agents.md`); I am keeping it in my G4 evidence.
