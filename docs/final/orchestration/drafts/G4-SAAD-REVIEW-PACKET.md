# G4 review packet r2: drafts of the "Saad writes" sections

**Signed by Saad Satter, 2026-12-13 (decision #324): T1, T2, T3, P02 observations and interpretation.** T4 signed 2026-12-13 (#325): the packet is now fully signed (#325); the signed T4 sentence is in 6.3 and 6.3a is superseded. Everything else in this packet was recorded as signed in #325. The Gold request and final release authorization remain separate decisions (#324).

r3 (G4-DRAFTS-r3, 2026-12-13, documentation only, from `gate/G4-DRAFTS-r2-qa` cd725e1) records the sign-off, proposes the T4 wording, replaces the placeholder filenames, labels the linked-records blocks, adds the #306 clarification and commits the P02 launch record (`docs/final/playtest/P02-LAUNCH-RECORD.md`).

Revised 2026-12-12 by the Tech Lead worker (task G4-DRAFTS-r2, brief on main 70a7171, decision #322). Branch `release/G4-drafts-r2`, from `fix/G4-DRAFTS-c1` 500e9d0 (r1). Documentation, agent-instruction files and one pre-commit image check only; gameplay scope is frozen (#321).

**Status 2026-12-13: #324 signs T1 to T3 and the P02 observations and interpretation; #325 signs T4 and records the packet as fully signed. The DRAFT labels below are the history of the drafting and are kept unchanged; no signed wording was edited.** **Every section below is DRAFT — for Saad's final sign-off, except the four texts Saad wrote himself (T1 to T4).** T1 to T4 are his words from `docs/final/orchestration/SAAD-TEXTS-2026-12-12.md` (committed by the orchestrator), placed here unchanged. Everything else is drafted by me from committed records. Nothing in this file is an approval, a Student decision, or a statement that Saad has read, agreed with or accepted anything (#322: "Do not interpret these instructions as approval of unsupported inferred statements"). Until he signs, a first-person section is not his.

## For Saad's final sign-off

Status after #324 (2026-12-13): his texts T1 (row 1), T2 (row 2), T3 (row 4) and his P02 observations and interpretation (row 8) are signed, but only those texts; the drafted remainder of those sections is not; row 7 (T4) was signed 2026-12-13 (#325) and the packet is now fully signed (#325); 6.3a is superseded. This paragraph records the state after #324. The table below is as written in r2.

Every first-person section that still needs his signature, with its location. T1 to T4 are his own wording; he still signs the document each sits in.

| # | Section | Location | What is his, what is drafted |
| --- | --- | --- | --- |
| 1 | Bug Fix Agent origin note | 2.1 (also `drafts/official/2026-12-1X-student-to-bug-fix.md`) | "Why this agent" = T1 (his). Linked records, Use, Produce, Accepted when, Evidence, Student decision: drafted |
| 2 | ML Agent origin note | 2.2 (also `drafts/official/2026-12-1X-student-to-bi.md`) | "Why this agent" = T2 (his). The rest: drafted |
| 3 | T43 Student decisions, H1 to H4 | 3.2 | Recorded decisions and quotations are his. Every "Retrospective (2026-12-12)" paragraph: drafted, for you to edit, sign or strike |
| 4 | R-C rationale | 4.4 | T3 (his). The applied revision (commits `83f0cad`, `184cca8`, `8a38361`) needs your acknowledgement |
| 5 | `bi` and `release` lines, companion, `PRODUCTION_AGENTS.md` | 5.1, 5.2, 5.3 | Drafted. Your first-person lines (`I oversee ...`, `I retain ...`) are in the `other-roles.md` text |
| 6 | Scope trade-offs framing and defect consequences | 6.1, 6.2 | Drafted |
| 7 | TR-3 exception statement | 6.3 | T4 (his), signed 2026-12-13 (#325). Where it is placed (GDD, CONFIGURATION, README, recording) is for G4-RC |
| 8 | P02 record mapping | 6.4 | His sections copied unchanged. The fill-in table lists what is not recorded |
| 9 | Gold approval request and release holds | 6.5, 6.6 | Drafted; the build SHA is deliberately blank until G4-RC verifies it |
| 10 | Release actions: merge, official push, tag, deploy | section 7, items 14 to 15 | Held (#322 item 14) |

Not covered by his four texts and still marked DRAFT: items 1 (all but "Why this agent"), 2 (same), 3, 5, 6, 8, 9.

Conventions:

- **[INFERRED — confirm]** marks a statement drawn by inference, not from a quoted record. r2 removed the inferred statements about what Saad read or did not read (#322 item 3); the few that remain are listed in section 8.
- "Recorded at the time (decision #n, date)" labels a quotation or summary of a decision row. "Retrospective (2026-12-12)" labels a present-day drafted statement. They are never mixed in one sentence.
- Quotes are verbatim from the decision rows named. Row numbers are in `DECISIONS-2026-11-28.md` unless stated.
- "No record found" means I searched the committed files named in section 1.2 and found none. It does not mean it did not happen.
- Files read at: r1's base 500e9d0; main 70a7171 (decision #322, the brief, `SAAD-TEXTS-2026-12-12.md`, `PLAYTEST-P02-2026-12-11.md`); `audit/G4-PKG` 0a90df2, `audit/G4-PKG-r1` 6976c71, `audit/G4-AUDIT-2` 9a3bbaf, `audit/AUD-ROLES` 1757027, `gate/TR3-EVAL` f511ea5; the T20, T41 and T43 branches named. Official repository `columbia-university-ai-games/final-saadsatter` read-only at 939a445 (cloned to a scratch directory; no push remote).

Contents: 1 Inventory. 2 A. Bug Fix and ML Agent origin notes. 3 B. T43 chain and Student decisions. 4 C. QA revision (R-C), applied. 5 Coverage map, companion, inventory. 6 D. Other voiced sections. 7 Approvals needed. 8 Not verified.

What r2 changed from r1 (500e9d0): origin notes now carry T1 and T2 verbatim, T41 and T20 as the primary Bug Fix examples and no time or delay claims; T43 H1 to H4 label recorded and retrospective statements and drop every inferred "read/did not read" sentence; R-C is applied; section 6.2 is restructured; the TR-3 statement is T4; "TR-2 passed its criteria earlier" is gone; P02 is mapped from his record; Gold and holds are reframed; the official-repo changes were run through `validate` and `render` in a scratch clone.

---

## 1. Inventory of "Saad writes" placeholders

### DRAFT — for Saad's final sign-off; not a decision.

### 1.1 What I found (path@commit, searched across main, experiment/scroll, audit/G4-PKG, audit/G4-PKG-r1, audit/G4-readiness, audit/G4-AUDIT-2, gate/T43-qa, gate/T43-c1-qa, gate/TR3-EVAL, orch/preview, final/g1-shadow-masque)

| # | Placeholder | Location | State | Addressed in |
| --- | --- | --- | --- | --- |
| P1 | Bug Fix origin note: "Saad writes the account of the friction", Accepted when, Evidence, Student decision | `reports/G4-PKG-auditor.md` lines 98-122 @ 0a90df2; `reports/G4-PKG-r1-auditor.md` lines 119-146 @ 6976c71 (`external-agents/2026-12-0X-student-to-bug-fix.md`) | T1 supplied (#322); note drafted | 2.1 |
| P2 | ML Agent origin note, same blanks | `reports/G4-PKG-auditor.md` lines 124-148 @ 0a90df2 | T2 supplied (#322); note drafted | 2.2 |
| P3 | Student decision on handoff H1, H2, H3 of the T43 chain ("Saad writes" in the table) | `reports/G4-PKG-r1-auditor.md` lines 104-110 @ 6976c71 | recorded decisions kept; retrospective drafted for sign-off | 3 |
| P4 | Student decision text on the T43 report files | `reports/T43-tech-lead.md` da00e71 ("Student decision required: None."), `T43-qa.md` 91aaa92 (None), `T43-c1-bug-fix.md` a518c71 (`student_decision_required: no`) | not filled; the route is the course-format copy, not these files | 3 |
| P5 | R-C rationale and the applied revision of the QA instructions | `reports/G4-PKG-r1-auditor.md` section 5 @ 6976c71; `reports/G4-AUDIT-2-auditor.md` row "Handoff-driven revision" @ 9a3bbaf (MISSING; `docs/final/orchestration/agents/qa.md:44` on main still says "save screenshots as evidence") | T3 supplied; revision applied 2026-12-12 | 4 |
| P6 | Student decision on the G2/G3 T18 handoff | `handoff-drafts/2026-11-24-qa-eval-to-tech-T18.md` lines 13 and 41 @ d6f8ee7 ("Saad writes this section in his own words"); the same file is official `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md`, Student decision empty at 939a445 (`reports/G4-readiness-audit.md` item 5 @ dab3def) | open; not needed for G4 if the T43 chain is used (#218); Saad's choice whether to fill or leave | not drafted |
| P7 | Student decision on `handoff-drafts/2026-11-26-orchestrator-to-tech.md` line 29 | `handoff-drafts/2026-11-26-orchestrator-to-tech.md` @ d6f8ee7 | open; same remark | not drafted |
| P8 | Handoff `2026-11-24-qa-to-tech.md` decision | `handoff-drafts/...` on `orch/preview` b2203c3 line 126 | resolved: decision #120 says Saad wrote it; the official copy has it (G4-AUDIT-2 row "Student decisions") | none |
| P9 | Playtest LOG sections 2, 3, 4, 5, 7, 8 for P02 | `docs/final/playtest/LOG.md` @ d6f8ee7 (only 2026-11-27 XGJT filled) | open; Saad's P02 record now exists (`PLAYTEST-P02-2026-12-11.md`, #307) | 6.4 |
| P10 | LOG section 6 interpretation | same file | Saad-only; P02 section 4 of his record is his interpretation | 6.4 (not rewritten) |
| P11 | P03 (planned 12-12) playtest record | `drafts/P02-P03-PLAYTEST-DRAFTS.md` placeholders `[DATE/TIME]`, `[PLACE or LINK]`, `[BUILD URL / COMMIT]` | P03 pending; no record of a session | 6.4 |
| P12 | Scope trade-offs, accepted defects, TR-3 exception wording, Gold approval request, Hold conditions | `reports/G4-AUDIT-2-auditor.md` section 3 and blockers 2, 4 @ 9a3bbaf; `DECISIONS-2026-11-28.md` #300 | T4 supplied for the TR-3 exception; rest drafted | 6.1, 6.2, 6.3, 6.5, 6.6 |
| P13 | Team-tool placeholders: `bi` and `release` lines in official `other-roles.md` | official `agent-team/other-roles.md` @ 939a445 (`bi: student`, `release: student`) | open; drafted | 5 |
| P14 | G4 recording script, three Braintrust replies, retrospective (G5), risk ratings in `TRACKER.md` | `FINAL_REQUIREMENTS.md` section 6; `TRACKER.md` | outside this brief; not drafted | none |
| P15 | `student_decision_required: yes` on INT-I reports (existing-test edits, empty-legal hunk) | `reports/INT-I-qa.md`, `INT-I-tech-lead.md` @ experiment/scroll c604be6 | resolved by #219 and #224 | none |
| P16 | Art look check pending (#290.3, dive-kick art) | `reports/RC4-DK-qa.md` @ gate/TR3-EVAL f511ea5 ("art look check pending") | resolved by #313 (PR #82 merged) | 6.2, 6.6 |

### 1.2 Method and limits

Searches were `git grep -i` for "saad writes", "saad to write", "Student decision", "student approval", "Saad's to write", "Saad-voiced" and similar on the refs above. Generic "Student decision required: none" lines in dozens of worker reports are not listed. I did not search all 992 local branches. Remote branches I did not search could hold further placeholders.


(r2: the inventory was not re-searched. P01 to P16 are as of r1; the "State" column records what #322 and the four texts changed.)

---

## 2. A. Production-agent origin notes

### DRAFT — for Saad's final sign-off; "Why this agent" is T1 and T2, his own words.

Placement (per `G4-PKG-r1` section 3.4): the Bug Fix note goes in `agent-team/external-agents/` (outside the two folders `validate` reads), not in `agent-team/handoffs/`, because the tool rejects `from: bug-fix` and the `release` label is ruled out (#218, #322 item 9). The ML Agent note goes in `agent-team/handoffs/2026-12-1X-student-to-bi.md` (`to: bi`), because it is registered under `bi` (#218). Both use the course origin-template headings. The date in each file is the day Saad signs it, not today.

How "Why this agent" is built (#322 items 1 and 2). The paragraphs are T1 and T2 exactly as Saad wrote them. The course tool counts at least two links in that section (`team/validate.py`, `LINK`; warning through 2026-12-16, error from 2026-12-17). His texts contain no links, so I added a clearly labelled "Linked records" block under each, drafted from committed records and dated before the agent's first commit (`9d50736`, 2026-12-02 21:18:38 -0500). That block is mine, not his. If he prefers his text alone, strike the block; `python -m team validate` then reports "Why this agent needs at least two links" for the ML note (verified in the scratch run, section 5.4).

Per #322: Bug Fix uses T41 and T20 as primary examples, with T18 supporting. The earlier "#93 direction key" example and every claim of delay, interruption measured or time saved are removed. The ML note uses ML-1 (24 November, #52 to #55) and ML-2 (29 November, #152); it claims no measured retraining delay and no "investigate weaknesses" request.

### 2.1 Bug Fix Agent origin note (first person)

```markdown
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
```

Notes for Saad on 2.1:

- T41 and T20 are the primary examples because both are repair chains returned to the same implementing agent before the Bug Fix Agent existed (reports and review-log rows named in the linked records). I did not carry over the earlier "about 43.5 hours" figure; #322 asks for no unsupported delay claims.
- The T18 item is supporting only. The record shows decisions #62 and #63 and the repair task, not what it displaced.
- Decision #195 refers to "my previously provided friction rationale"; T1 is that rationale as you gave it on 2026-12-12.

### 2.2 ML Agent origin note (first person; `to: bi`)

```markdown
---
from: student
to: bi
kind: origin
column: production
date: 2026-12-1X     # the day Saad signs
---
## Why this agent
I introduced the ML Agent because developing the game and improving the learned rival required substantially different expertise and development workflows.

As the game evolved, I wanted to continue improving gameplay mechanics without repeatedly interrupting work on PPO training, observation encoding, reward design, and policy evaluation. On November 24, I explicitly separated gameplay development from PPO work across Claude sessions. On November 29, I prioritized the transition to continuous scrolling maps while deferring retraining.

These experiences motivated me to establish a dedicated ML Agent with clearly defined ownership of the learning components. This allowed the Tech Lead to focus on gameplay and infrastructure while the ML Agent investigated and implemented improvements to the learned rival.

I retained control over training authorization, evaluation methodology, spending, and changes to the observation and action contracts.

Linked records. Agent-prepared supporting evidence (accepted #324); not a student statement. Drafted from committed records; the course tool counts links in this section. Both are dated before the agent's first commit, `9d50736` (2026-12-02 21:18:38 -0500).

- 2026-11-24, decisions #52 to #55 ([53e7ece](https://github.com/SaadSatter/shadow_masque/commit/53e7ece)): the gameplay clean-up request begins "Another claude code session is working on the PPO and RL agent. I want this to clean up the game play."
- 2026-11-29, decision #152 ([a46dab4](https://github.com/SaadSatter/shadow_masque/commit/a46dab4)): "Can we work on making the game a side scroller on continuous maps? We will worry about the retraining later."

## Use
The ML Agent is registered under the course's `bi` role only because the tool has no other slot; it is not a business-intelligence analyst. I use it for an approved ML task brief, or for read-only PPO investigation and the ML improvement backlog (`.claude/agents/ml-agent.md`, decision #189).

## Produce
ML code and tests on `ml/<task>`, an ML backlog with evidence for each entry (`docs/final/orchestration/backlog/ML_BACKLOG.md`), and a report to QA. It never starts a training run unless the brief names my approval of that exact run, never reads held-out sets or H7, never claims performance, never changes the observation or action contract, and does not expand the PPO action interface to place traps (decision #191).

## Accepted when
QA and, for anything that affects training or claims, the Evaluation Specialist pass it, and the orchestrator's Gate 3 passes. I decide any training run, any methodology change and any merge (T2: "I retained control over training authorization, evaluation methodology, spending, and changes to the observation and action contracts.").

## Evidence
- ML Agent task chain and review-log rows from 2026-12-02: M1 to M5, M3-F, M4-FA, TR-1, and the TR-3 and TR-3-FT work, each with a QA report and, where it affects training or claims, an Evaluation Specialist report (`docs/final/orchestration/REVIEW_LOG.md`).
- Decisions that bound the agent: #189 (read-only investigation, backlog, approval for methodology and training), #191 (no trap-placement action), #197 (training not authorised, worker count two), #296 and #299 (each training run approved by name).
- Not claimed: the records show PPO work and gameplay work competing for one agent. They do not measure a retraining delay.

## Student decision
I decided to add this agent in decision #187 and to register it as a production agent under `bi` in decision #218: "Register the ML Agent under BI using the supported external-agent path."
```

Notes for Saad on 2.2:

- ML-1 and ML-2 are the links the course tool counts. `G4-PKG-auditor.md` section 2.2 states that this pair "shows PPO work and gameplay competing (ML-1, ML-2). It does not show the 'investigate weaknesses' ask." The note makes neither claim beyond your own T2 text.
- T2 is consistent with decisions #52 to #55 and #152 as quoted; I checked the quotations against `DECISIONS-2026-11-24.md` and `DECISIONS-2026-11-28.md`.
- The registration under `bi` points at `game/.claude/agents/ml-agent.md`, because the official repository's `game/` folder holds the project and does not yet contain `ml-agent.md` (it arrives with the one approved push; section 5.4).

---

## 3. B. T43 chain: handoffs, evidence and Student decisions

### DRAFT — for Saad's final sign-off; not a decision.

The chain (decision #218: "Use T43"). All four commits are authored by worker identities and all post-date 9d50736 (`git log` author lines; the report headers carry `configured_model: claude-sonnet-5-5`).

| Handoff | File and commit | From -> to (header) | Course-format representable? |
| --- | --- | --- | --- |
| H1 | `reports/T43-tech-lead.md` da00e71 (2026-12-02 21:38:47 -0500, `task/T43`) | tech-lead -> qa | yes, as `from: tech`, `to: qa` in `agent-team/handoffs/` |
| H2 | `reports/T43-qa-defects.md` + `T43-qa.md` 91aaa92 (22:43:53, `gate/T43-qa`) | qa -> bug-fix | no (the tool rejects `bug-fix`; `release` is ruled out); indexed in the companion (section 5.2) |
| H3 | `reports/T43-c1-bug-fix.md` a518c71 (23:37:59, `fix/T43-c1`) | bug-fix -> qa | no, same reason |
| H4 | `reports/T43-c1-qa.md` ec1267c (2026-12-03 00:03:06, `gate/T43-c1-qa`) | qa -> orchestrator | n/a |

Course-format note for H1 (`tech` -> `qa`) is placeable; H2 and H3 stay in the development repository and are indexed (the auditor's F8/F9 analysis, `G4-PKG-r1` section 3.3). The course floor counts a chain of three roles with two handoffs; this chain has three agents and, in the tool's terms, one representable handoff plus a table. That is a limitation to state, not hide (section 5.3).

### 3.1 What each handoff delivered

Facts from the committed reports. No statement here says what Saad read; the decisions he recorded are in 3.2, labelled.

**H1: Tech Lead to QA (da00e71).** Delivered: the scripted opponent `baseline-disguise` (`agents/disguise_baseline.py`), registered by name in `agents/modes.py`, `server/`, `web/`; baseline-4 unchanged byte for byte (pinned by SHA-256 and four fixed-seed traces); failing tests first (9cac308) then the code (65f8fde); three recorded episodes; full suite 2810 passed, 33 skipped, 6 xfailed in 475.94 s. The report disclosed a gap: the hosted (Pyodide) build did not ship the new module, because `tools/web/build.py` was not in the brief's write set (finding, minor; Known limitation 1). QA accepted eight of nine criteria and rejected criterion 5 (selectable "wherever baseline-4 is") because of the gap H1 itself had flagged, so QA-F1 was reproducible in one command.

**H2: QA to Bug Fix (91aaa92).** Delivered: verdict REJECT, one major defect QA-F1 (the hosted archive lacks `agents/disguise_baseline.py`; repro `uv run --frozen python -c "from tools.web import build; print('agents/disguise_baseline.py' in {n for n,_ in build.python_files()})"` printing False), a strict-xfail failing test (`tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select`), 13 further QA tests passing, suite 2823 passed, 33 skipped, 7 xfailed in 499.05 s, and three minor findings F2 to F4 not sent as defects. The Bug Fix Agent received exactly one defect and one file; the file-scope expansion to `tools/web/build.py` was the orchestrator's ordinary approval under #188 (REVIEW_LOG 2026-12-02).

**H3: Bug Fix to QA (a518c71).** Delivered: root cause (`tools/web/build.py:57` `AGENT_MODULES` omitted the module), a one-name fix, the strict-xfail marker removed from QA's test with the body unchanged (as the procedure directs), and a new regression test (`tests/test_web_build.py::test_the_archive_can_load_the_disguise_rival`, 4 files +70/-2). It reported that its one full-suite run showed 4 failures outside the changed files (`4 failed, 2821 passed, 33 skipped, 6 xfailed in 2093.38s`) and that it had not proved them pre-existing; it did not run the new test against the unfixed file as a clean red.

**H4: QA re-check (ec1267c).** Verdict ACCEPT WITH NOTES. QA diffed the test (only the marker removed), built the app with `python -m tools.web.build`, fetched the zip over HTTP and ran the page's exact call under `python -I` (label correct, 60 ticks), then temporarily restored the old `build.py` and showed both tests fail (`ModuleNotFoundError: No module named 'agents.disguise_baseline'`), so the new test is a real guard. QA triaged the four failures at both commits: three held-out and ledger tests pass at both, `test_rl_train` fails at both only on its 60 s wall-clock bound under load average 339 (a load flake, re-confirmed at load about 25 by the orchestrator's later run). QA could not run Pyodide or Chromium (CDN blocked); that was closed later by `T43-browser` (3286e3e, PASS), the commit that also added the PNG that started T43-c2 (section 4). Effect on the next role: Gate 2 (Evaluation Specialist, 07a141e, ACCEPT WITH NOTES; judged on diversity, not dominance, per #194), then Gate 3 (REVIEW_LOG 2026-12-03, closed, full suite 2825 passed, 33 skipped, 6 xfailed, 21 warnings in 1452.48 s).

### 3.2 Student decisions (first person)

Each handoff has two labelled parts, never mixed in one sentence. "Recorded at the time" lists decisions Saad recorded, quoted from the decision rows. "Retrospective (2026-12-12)" is a drafted present-day statement for Saad to edit, sign or strike; it is not a record of what he thought or read in December, and it contains no statement about whether he read any report (#322 item 3). No approval is invented: where no decision about a handoff is recorded, the text says so.

**H1 (`tech` to `qa`, 2026-12-02), for `agent-team/handoffs/2026-12-02-tech-to-qa-T43.md`:**

Recorded at the time:

- Decision #187 (2026-12-02): "I approve ARCH-2 at b4f1d12, subject to the following adjustments." The routing it approves includes Tech Lead to QA, QA to Bug Fix to QA.
- Decision #194 (2026-12-02), after QA's REJECT, stated the standard for this deliverable: "Do not require the disguise specialist to outperform baseline-4 universally. Its primary purpose is to introduce meaningful strategic diversity into PPO training. Have the Evaluation Specialist assess whether the observed behavioral differences justify its inclusion."
- Decision #218 (2026-12-05): chain choice "Use T43 (Recommended)".
- No decision about the H1 report itself is recorded.

Retrospective (2026-12-12) — DRAFT, for Saad's sign-off:

> H1 is the first handoff of the chain I chose in decision #218. The Tech Lead delivered the disguise-specialist rival with failing tests first, and its own report disclosed that the hosted build did not ship the new module and that the file listing it was outside the task. QA reproduced that gap, which is why H1 became the start of a QA to Bug Fix repair rather than a clean pass. The deliverable was judged on strategic diversity, not dominance over baseline-4, which is the standard I recorded in decision #194.

**H2 (QA to Bug Fix, 2026-12-02), for the companion table (not the validator):**

Recorded at the time:

- Decision #194 (2026-12-02): "Dispatch Bug Fix on T43-c1 using QA's committed defect report. The approved file-scope expansion stands."
- Decision #194: "Record the minor behavioral findings in the appropriate baseline or ML improvement backlog. Do not automatically expand T43's repair scope."
- Decision #194: "Preserve the complete Tech Lead → QA → Bug Fix → QA handoff chain [...] This is a genuine example of the friction that motivated the Bug Fix Agent and may be useful G4 production evidence."

Retrospective (2026-12-12) — DRAFT, for Saad's sign-off:

> QA's REJECT named one major defect, one reproduction, one failing test and one file. I dispatched the Bug Fix Agent on that report in decision #194 and kept the repair scope to that one defect; QA's three minor findings went to the backlog. I also asked that the whole chain be preserved, recording it as "a genuine example of the friction that motivated the Bug Fix Agent".

**H3 (Bug Fix to QA, 2026-12-02):**

Recorded at the time:

- No decision about the H3 report itself is recorded. The instruction it carried out is decision #194 (above).

Retrospective (2026-12-12) — DRAFT, for Saad's sign-off:

> The repair was a one-name change to the shipped-module list in `build.py` (the diff is +3/-1 in the source file) plus a regression test. The Bug Fix report did not prove that its four reported test failures were not its own; QA, not the Bug Fix Agent, showed that three pass at both commits and that one is a wall-clock bound that fails under machine load. QA's re-check (H4) is the independent acceptance of this repair.

**H4 (QA re-check, 2026-12-03):**

Recorded at the time:

- Decision #202 (2026-12-03): "I accept the reported closures of T43, T44, M2 and M3."
- Decision #201 (2026-12-03, AskUserQuestion): "Bug Fix removes PNGs (Recommended)", after the browser check added screenshots to git.
- Decision #202: "I do not want a categorical ban on screenshot evidence."

Retrospective (2026-12-12) — DRAFT, for Saad's sign-off:

> QA's ACCEPT WITH NOTES left one open note, that nobody had run the page in a real browser. That check was done afterwards and passed (`T43-browser`, 3286e3e). The same check committed two screenshots to git, which broke the repository's image rule and had to be repaired as T43-c2 and T44-c2 (decision #201). That incident is the weakness behind the QA revision R-C (section 4).

These paragraphs are drafts written from the recorded rows and the committed reports. Strike or reword any sentence that is not yours.

---

## 4. C. QA revision (R-C), applied 2026-12-12

### DRAFT — for Saad's final sign-off; the rationale in 4.4 is T3, his own words.

### 4.1 Trigger, evidence and what was found

- Trigger: `reports/GATE3-screenshots-defects.md` (`HO-GATE3-screenshots-orchestrator`, orchestrator to bug-fix) committed in 76b18b8 (2026-12-03 03:17:28 -0500, main), with decision #201 ("Bug Fix removes PNGs (Recommended)": delete both PNGs from git on the T43 and T44 lines, record SHA-256 and a text description, keep images outside git; test unchanged). Full suite at 89b43cb: 1 failed, 2901 passed; the failing test was `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`, because QA had committed `evidence/T43/browser-baseline-disguise.png` (3286e3e) and `evidence/T44/browser-baseline-weapon.png` (d984ab2).
- Repair of the artefacts: `fix/T43-c2` cddd4db and `fix/T44-c2` 43fbab1 (QA ACCEPT 7032d8f, REVIEW_LOG 2026-12-03). That repaired the files, not the instructions.
- Decision #202 (same day): "I do not want a categorical ban on screenshot evidence." The orchestrator then wrote `EVIDENCE_STORAGE.md`: images are welcome as evidence but are kept outside git. The applied text keeps screenshots welcome and says only that they are not tracked.
- Why this is a handoff-driven revision: the handoff came from a different agent (the orchestrator at Gate 3, not the QA agent that made the mistake), after both agents existed, with one cause and one change. The earlier revisions are cited, not relied on: R-A (A1-QA REJECT 5a6abcc to ed3b40e, be2f34a) was addressed to the orchestrator, written three minutes after the agents' first commit, and changed eight findings across several files; R-B (SMOKE-01, 3bb36f5 to 2a76b0d) changed identity hygiene, not judgement. Per #218: "Do R-C, cite R-A/R-B."

### 4.2 Applied (decision #322 item 4: "Approved for both development QA instruction files. Date the revision when it is actually applied.")

Applied 2026-12-12 on `release/G4-drafts-r2`; not backdated to 76b18b8 or any earlier date.

| Commit | What it changed |
| --- | --- |
| `83f0cad` | `.claude/agents/qa.md` and `docs/final/orchestration/agents/qa.md`: screenshots are taken but never committed (`.png .jpg .jpeg .gif .bmp .pal .dat`); keep them in `../shadow_masque_evidence_images/<TASK-ID>/`; commit a text note with file name, SHA-256, pixel size, description, build commit, and a line in `evidence-artifacts.tsv`; cites 3286e3e, d984ab2, 76b18b8, cddd4db, 43fbab1, #201, #202; the commit message carries T3 verbatim and cites R-A and R-B. Replaces "save screenshots as evidence" (procedure line 43-44) and adds image files to "Never" |
| `184cca8` | Separate documentation commit (decision #322 item 5): the stale routing sentence in `docs/final/orchestration/agents/qa.md` (lines 55-56 at r1; 64-65 after R-C) said "Fixes go back through the orchestrator to the Tech Lead"; now repairs go to the Bug Fix Agent through a defect handoff (`HANDOFF_PROTOCOL.md` v2) |
| `c4e5e2b`, `8a38361` | The pre-commit and CI image check (below), with its failing test first |

The check (decision #322: "Ensure the pre-commit check covers staged image additions as well as previously committed additions"):

- What existed: no hook or pre-commit config; only `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`, which runs `git ls-files`. That does list staged additions (the index), but only inside the full suite, and it checks `.png .pal .dat .bmp .gif`, not `.jpg` or `.jpeg`, which `EVIDENCE_STORAGE.md` also bars.
- What I added: `tools/check_staged_images.py` (`--staged` checks staged additions, copies, renames and modifications; `--tracked` checks every tracked file; allows only images listed in `assets/generated/MANIFEST.tsv` and `assets/original/MANIFEST.tsv`), `tools/hooks/pre-commit` (enable with `git config core.hooksPath tools/hooks`), a development-CI step `python3 tools/check_staged_images.py --tracked`, and item 6 in `EVIDENCE_STORAGE.md`.
- Test first: `tests/test_staged_image_check.py` (13 tests, new file; no existing test edited) was committed failing (`ImportError: cannot import name 'check_staged_images'`, `c4e5e2b`), then passed after `8a38361`. A manual run with the hook enabled rejected a staged `a.jpg` with exit status 1 and a message naming the file.
- Not changed: the existing test, `pyproject.toml`, and the course workflow `ci/midterm-saadsatter.yml`. The hook is local to each clone and must be enabled; CI runs only the `--tracked` form.

Official `agent-team/roles/qa.md` (prepared, not pushed; applied and rendered in a scratch clone, section 5.4): line 135 now reads "... take screenshots as evidence, but do not commit the screenshots: our repository's image rule fails any tracked image outside the manifests (`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.pal`, `.dat`), so keep each screenshot outside git and commit a text note with its file name, SHA-256, pixel size, what it showed and the commit it was taken at." The boundary sentence the tool requires is untouched. The coverage map then shows the `qa` row as `revised`.

### 4.3 What was true before the revision (r1 record)

At d6f8ee7 and on every ref checked, the last commits to the two QA instruction files were ed3b40e (2026-12-02, `.claude/agents/qa.md`) and ec19fac (2026-12-05, INSTR-1 policy references, unrelated). `docs/final/orchestration/agents/qa.md:43-44` still read "save screenshots as evidence." The lesson had been applied to QA briefs (for example `tasks/PT-3-qa.md`: "screenshots outside git (SHA + description)"), not to the QA instructions. The official `roles/qa.md` line 135 said "save screenshots as evidence" at 939a445.

### 4.4 R-C rationale (T3, Saad's own words, unchanged)

> The original QA instructions encouraged agents to capture screenshots as evidence but did not adequately specify how those screenshots should be stored.
>
> During production, QA evidence images were committed into the repository, conflicting with the project's asset-tracking requirements and resulting in additional corrective work.
>
> I revised the QA instructions to distinguish collecting evidence from committing evidence. Screenshots remain useful for visual verification, but they must be stored outside Git. The agent instead records their filenames, hashes, dimensions, descriptions, and associated build commits.
>
> This revision addresses a weakness in the agent's instructions rather than treating the incident as an isolated implementation mistake. It establishes a repeatable evidence-handling procedure that future QA tasks can follow.

It is also the body of commit `83f0cad`. [INFERRED — confirm: whether you want T3 as the text of the course "revision" record as well as the commit message.]

### 4.5 How effectiveness can be shown

- The next QA gate under the revised files: its report lists no image file and carries a text note with a SHA-256. That has not happened yet, so nothing is claimed about the revision's effect.
- Already true, not a verification of the revision: between 76b18b8 and r1's base, 80 local `gate/*` branches whose tip is later than 76b18b8 added no `.png`, `.gif`, `.bmp`, `.jpg`, `.pal` or `.dat` file against their merge-base with main (r1 check; the branch-name pattern `gate/*` does not cover art or other branch families). That evidence is about the rule applied through QA briefs, not about the instruction.
- Enforcement that exists now: the new staged and tracked check, plus the older test. `evidence-artifacts.tsv` lists the externalised images.

---

## 5. Coverage map, companion and inventory

### DRAFT — for Saad's final sign-off; not a decision.

The coverage map `agent-team/coverage-map.md` is generated by `python -m team render` from `roles/*.md` and `other-roles.md`; it cannot be hand-edited (CI diffs it). The editable source lines are in `other-roles.md`. The tool counts agents under eight fixed ids; it can represent the ML Agent (under `bi`) and cannot represent the Bug Fix Agent. Decision #322 items 7 to 9 approved the `bi` and `release` entries, the companion and the explicit statement of this limit, and said: "Do not misclassify Bug Fix merely to satisfy the validator." I did not.

### 5.1 Source lines for official `agent-team/other-roles.md`

Replace the `bi` and `release` entries (today `bi: student` and `release: student`). Saved as `drafts/official/other-roles-bi-release-lines.md`:

```
- bi: agent game/.claude/agents/ml-agent.md
  — The ML Agent ("ml-agent"), registered here by path because the course tool has no other slot. It is not a business-intelligence analyst. It implements PPO, observation encoding, rewards, exploration, opponent sampling and training configuration, keeps the ML improvement backlog, and writes tests and code only on ml/<task> branches. It never starts a training run I have not named, never reads held-out data or H7, and does not claim performance. I oversee evaluation and playtest analysis myself, supported by the Evaluation Specialist and the Telemetry Analyst (native agents, not registered here).
- release: student
  — I retain authority over merges, deployment, release approval and course submissions, with technical assistance from the production agents. The Bug Fix Agent is a distinct production agent and is not a release manager; see agent-team/external-agents.md.
```

Change from r1: the `bi` path is `game/.claude/agents/ml-agent.md`, not `.claude/agents/ml-agent.md`. The official repository keeps the project under `game/`, so the root path would make `validate` warn that the file does not exist (the file also arrives only with the approved push of the scroll build).

### 5.2 Companion `agent-team/external-agents.md`

Saved in full as `drafts/official/external-agents.md`. It starts with the limitation statement and keeps the Bug Fix Agent in the table with course id "none" and counted "no". Supporting roles (Evaluation Specialist, Telemetry Analyst, Requirements Auditor, Production Orchestrator) are in a separate paragraph without an origin note or a credit claim (#322 item 16).

### 5.3 `PRODUCTION_AGENTS.md`

Drafted in `docs/final/orchestration/drafts/PRODUCTION_AGENTS.md` (the orchestrator commits it to `main` and replaces the stale mapping in `COURSE_ROLE_MAP.md`). It lists four production agents with what each actually does, writes and never does, and a separate supporting-role inventory (Evaluation Specialist, Telemetry Analyst, Requirements Auditor, rules reviewers, orchestrator, skills, the in-game rival) with no extra credit claim. The limitation statement is repeated in it.

### 5.4 Scratch-clone run of the official tool (read-only; nothing pushed)

Method: a fresh clone of `columbia-university-ai-games/final-saadsatter` at 939a445 in a scratch directory with its push URL disabled; branch `scratch-g4-drafts-r2`; applied the `qa.md` line, the two `other-roles.md` lines, the companion, the two origin notes (dated 2026-12-12 for the run), and `game/.claude/agents/ml-agent.md` (standing in for the files the approved push brings); ran the tool. Full output: `drafts/official/VALIDATE-RENDER-OUTPUT.txt`; the whole change as a patch against 939a445: `drafts/official/official-r2-from-939a445.patch`.

Before (unmodified 939a445): `python3 -m team validate` printed `floor: 2 agents and 0 origin notes; G4 needs 3 and 1` and `agents=2 origin_notes=0`.

After:

```
$ python3 -m team validate
agents=3 origin_notes=1            (exit 0, no warnings)
$ python3 -m team render
.agents/skills/team-qa/SKILL.md
.agents/skills/team-tech/SKILL.md
.claude/agents/team-qa.md
.claude/agents/team-tech.md
agent-team/board.html
agent-team/coverage-map.md
agent-team/team.json              (exit 0)
```

The coverage map shows `bi | agent game/.claude/agents/ml-agent.md`, `release | student`, `qa` as `revised`, and "Agents: 3 of 3 by G4. Origin notes: 1 of 1 by G4." The Bug Fix Agent does not appear in the map, `team.json` or the board, as stated in the limitation. With the "Linked records" block removed from the ML note, `validate` printed `handoffs/2026-12-12-student-to-bi.md: Why this agent needs at least two links` (warning through 2026-12-16, error from 2026-12-17). The Bug Fix note in `agent-team/external-agents/` is not read by the validator.

---

## 6. D. Other voiced sections

### DRAFT — for Saad's final sign-off; not a decision. (6.3 is T4, his own words; 6.4 copies his own record.)

### 6.1 Scope and release trade-offs (first person)

Decision #322 item 10: "Preserve scope decisions." Each row names the decision, what we gave up, and where the document says so. "Gap" is as of `G4-AUDIT-2` @ 9a3bbaf; G4-DOCS and G4-RC may have closed some, and I did not re-check them.

| # | Trade-off | Decision | What we gave up | Disclosed in | Gap |
| --- | --- | --- | --- | --- | --- |
| 1 | Online play replaces local split screen | 2026-11-16 (docs branch `final/agent-setup-online`; row not read by me) | local split-screen two-player | GDD | none known |
| 2 | Human seats see a wider, scrolling view than the AI's 4-column sight | #240, #241 ("Approve, humans only (Recommended)"), #242 (wall asymmetry: "O1: accept + document (Recommended)"), #246 (R-V48 wording: 916 of 5,196 = 17.6% of enumerated non-wall cell pairs, not observed gameplay frequency) | symmetric vision between a human and the AI | scroll GDD | G4 block missing |
| 3 | Humans see the opponent's hearts; the AI does not | #227 ("humans gain a small information edge over TR-2, accepted") | informational parity | RULE_SOURCE_MAP | check |
| 4 | Shipped AI is TR-3, chosen by exception, not TR-2 | #300, #302, #303, #306 | the two frozen criteria TR-3 failed (6.3) | none yet | open at 9a3bbaf: the two statements of "the AI rival" disagreed across documents (`G4-AUDIT-2` section 5.1). TR3-DEFAULT closed (#319); G4-RC re-checks the documents |
| 5 | No held-out (H7) evidence for TR-2 or TR-3; selection on development evidence; one training seed | #300 ("no further ... H7 execution ... without explicit approval"), TR3-EVAL | an unseen-start claim | TR3-EVAL | the GDD must say it |
| 6 | No paid `--live` smoke on record; "fuller live suite" means the local deterministic plus PPO suite | #8 (under $1, smoke only), #146 | evidence of live-model behaviour | REVIEW_LOG only | whether this satisfies the course line is yours and staff's |
| 7 | PPO action interface not expanded to place traps | #191 | an AI that rigs traps through the policy | `ml-agent.md` | I did not verify what the shipped rival does with `RIG_TRAP`; GDD must say |
| 8 | Rule changes after the TR-2 training (lethal spikes, 2-heart guards, 25% disarm, thrown swords, gate stop) | #248 to #264, #267 to #283 | TR-2 was trained on older rules; re-evaluated | RULE_SOURCE_MAP | GDD block |
| 9 | Dive-kick art | #288, #289, #290-RC4.3; resolved by #313 ("Its merged": PR #82, `fix/RC4-DK-ART-c1` 2735527 merged as 967f9d9; new art is the release art) | none | n/a | resolved; no waiver needed (subject to G4-RC verification) |
| 10 | Team tool cannot count the Bug Fix Agent | #218 | one counted agent | companion (5.2) | prepared in `drafts/official/` and validated in a scratch clone (5.4); not pushed |
| 11 | Browser/Pyodide latency not measured; no real two-player online duel against the TR-3 server | `G4-AUDIT-2` known limits; QA c608b65 | latency and two-human evidence | none | state in README |
| 12 | Duel length 5 minutes (3,600 frames) | #5 | longer duels; time-up draws are a known weakness (6.2) | GDD | none |

Draft first-person framing for the GDD "Changes since the last gate" block (to be supplied to G4-DOCS): "Between G2/G3 and G4 I made the following scope trade-offs, each recorded with its decision number above. I chose a playable, reliable build over further ML optimisation (decision #216: 'Prioritize a playable, enjoyable and reliable final game over further ML optimization or unnecessary infrastructure')." The #216 quote is verbatim. The rest is drafted. [INFERRED — confirm.]

### 6.2 Defects, design choices and limitations (restructured, #322 item 10)

r1 listed one table of "accepted defects". r2 separates five kinds, so an intended design choice is never presented as a defect and a resolved defect is never listed as open. "Consequence" is my draft for Saad to confirm.

**A. Accepted defects (known weaknesses released as they are)**

| Item | Evidence | Decision | Consequence for a player or grader |
| --- | --- | --- | --- |
| TR-3 rarely finds a lurking opponent and times out against it | TR3-EVAL: C5 186 time-ups of 704 (cap 71); lurk cells 114; TR3-FT-RESULT-EVAL 180 | #300 (row summary: time-ups are a significant known weakness, especially against lurk) | some duels end in `draw:time_up` with no fight; the player is not told why |
| Avoidance-oriented rival behaviour may prolong encounters | P02, `PLAYTEST-P02-2026-12-11.md` sections 3, 5, 6 | His triage: "Accept with monitoring"; section 6: "excessive avoidance could negatively affect match pacing. This remains a balance risk to monitor alongside the existing evaluation results." (#307) | pacing risk; no change made |
| Weapon specialist loses its sword in some throws (D1-c) | REVIEW_LOG 2026-12-03 T44 Gate 3 ("Known limit D1-c") | #203: "Keep the currently accepted weapon specialist unchanged for the first training iteration." | affects a scripted opponent, not the shipped rival |
| Disguise specialist's diversity is narrow (distinct on 8 of 31 starts) | REVIEW_LOG T43 Gate 2 and Gate 3 | #194 (diversity, not dominance) | none for the shipped rival |
| Guard-hit counter cannot count all guard hits (no private guard health in observations or traces) | #285 | accepted; knockdown counter kept, never described as measuring all guard hits | a guard statistic in traces is partial |

**B. Intentional design choices (not defects)**

| Item | Evidence | Decision |
| --- | --- | --- |
| Humans see a wider, scrolling view than the AI's 4-column sight; wall asymmetry accepted and documented | #240, #241 ("Approve, humans only (Recommended)"), #242, #245, #246 | accepted and disclosed; results of human against AI are not symmetric |
| Humans see the opponent's hearts; the AI does not | #227 | "humans gain a small information edge over TR-2, accepted" |
| The PPO action interface does not place traps | #191 | design; `RIG_TRAP` stays masked for the PPO policy |
| Duel limit 5 minutes (3,600 frames); a time-up is a draw | #5 | approved design number |
| Online play replaces local split screen | 2026-11-16 | scope decision |
| No hardcoded spike-avoidance rule added to the AI | #264 item 2 | "Do not add hardcoded movement restrictions, change the observation contract or retrain at this stage." |

**C. Alternative-policy (TR-2) limitations.** TR-2 is a selectable alternative rival (the row for #306 says "TR-2 stays fallback"; per #322 item 11 the wording in release text is "selectable alternative"); it is not the failure fallback, which is the labelled WAIT action (#322 item 11).

Note (#322, #324): TR-2 remains a selectable alternative policy; WAIT is the deterministic failed-decision fallback (#322, #324).

| Item | Evidence | Decision |
| --- | --- | --- |
| TR-2's policy walks into spikes | #264 item 2: "Accept and disclose the weakness." | the TR-2 rival can die on spikes; disclosed, not fixed |
| TR-2 was trained on rules before lethal spikes, 2-heart guards, 25% disarm, thrown swords and the gate stop (#248 to #264, #267 to #283); it was re-evaluated, not retrained | RULE_SOURCE_MAP, TR3-EVAL control | disclosed; TR-2 evaluation results are historical |
| Under the TR-3 frozen protocol the TR-2 control had C1 116 and C5 36 | `gate/TR3-EVAL` f511ea5 | stated as a measured control only; r2 makes no claim about TR-2's own acceptance record |

**D. Evaluation limitations**

| Item | Evidence | Decision |
| --- | --- | --- |
| No held-out (H7) evidence for TR-2 or TR-3; selection on development evidence; one training seed | #300, TR3-EVAL | no unseen-start claim |
| No paid live (`--live`) model run on record | #8 (under $1, smoke only), #146, #312 B (deferred) | claims limited to the deterministic local and PPO suites; whether that satisfies the course line is Saad's and the staff's |
| Evaluation A is regression and integrity testing, not independent evidence of TR-3's strength | #312 A, #321 | state it that way in release evidence |
| One external player (P02) | #307; P02 record section 7: "should not be generalized to the entire intended audience or treated as overriding the quantitative TR-3 evaluation results" | one qualitative data point; P03 pending |
| Engine seed does not vary some arena-duel traces | REVIEW_LOG T43 Gate 3 note; #200 ("Proposal only") | some sweep results are not independent |
| Browser (Pyodide) latency not measured; no real two-human online duel against the TR-3 server | `G4-AUDIT-2` known limits; QA c608b65 | state in README |

**E. Resolved defects (subject to integrated verification, G4-RC)**

| Item | Evidence | Decision | Status |
| --- | --- | --- | --- |
| Dive-kick art | #288, #289, #290-RC4.3 | #313 ("Its merged"): PR #82 merged as 967f9d9; new art is the release art | resolved; no waiver; subject to the G4-RC browser and visual check |
| Fallback double count (one failed TR-3 decision logged and counted twice) | #315, #316, #317 | FB-COUNT-c1 closed (#320, #321): `failed_decisions` is the authoritative count, `fallbacks` the raw diagnostic event list | resolved, subject to integrated verification (G4-RC); release evidence and the recording use `failed_decisions` |
| Linux-only golden-digest test failures (M3) | CI-T-c1 927c02a; hosted CI green on PR #48 (REVIEW_LOG 2026-12-05) | n/a | resolved |
| Hosted build omitted the disguise rival (QA-F1) | T43-c1 a518c71 | #194 | resolved (section 3) |
| Evidence screenshots tracked in git | T43-c2, T44-c2 | #201, R-C | resolved; guarded by the staged-image check |

### 6.3 TR-3 exception statement (T4 signed 2026-12-13 (#325); the first sentence of paragraph 3 is his signed replacement, the rest is T4 as he wrote it)

#322 item 11: "Preserve REJECT, C1/C5, frozen thresholds, #300; remove 'TR-2 previously passed'; TR-2 is a selectable alternative, not the failure fallback; WAIT is the labelled failure fallback." T4 already says all of that and nothing is added to it. For the GDD, CONFIGURATION, README and the recording, this is the statement:

> I selected TR-3 as the default AI rival through an explicitly documented exception to the frozen evaluation criteria.
>
> TR-3 passed seven of nine criteria but failed C1, achieving 146 wins against the required 148, and C5, producing 186 time-up draws against the permitted 71. I retained the original thresholds and recorded the evaluation verdict as REJECT.
>
> Despite these limitations, I chose TR-3 because, compared with TR-2 under the same frozen development evaluation, it achieved a higher win rate, more wins against weapon-specialist opponents, fewer spike deaths, and fewer guard-sweep loops. These improvements better supported the gameplay experience I wanted to deliver, despite the increase in time-up draws. The external P02 playtest also provided qualitative evidence that the rival was challenging but beatable, and that its defensive behavior encouraged strategic adaptation.
>
> Excessive avoidance remains a known balance limitation. TR-2 remains available as an alternative rival, while the deterministic WAIT fallback handles failed decisions.
>
> My decision prioritizes the overall player experience rather than claiming that TR-3 satisfied every quantitative acceptance criterion. The available evaluation evidence is limited to development scenarios, and I make no claims about held-out performance.

### 6.3a T4 proposed revision (superseded by the signed sentence (#325))

Historical record of the r3 proposal, kept for the audit trail. Saad signed a different replacement sentence on 2026-12-13 (#325, verbatim in `SAAD-TEXTS-2026-12-13.md`, placed in 6.3 above). Nothing below is current.

Decision #324: T4 is not signed. He asked to "retain my rationale for selecting TR-3, but align the statement about combat and environmental interactions with the documented reasons in decision #300 and the corresponding evaluation evidence. Do not introduce unsupported performance claims." Only that one sentence changes; every other T4 sentence is verbatim (table below). `SAAD-TEXTS-2026-12-12.md` is not edited. The quotation of T4 above stays as he wrote it.

| | Sentence |
| --- | --- |
| Old (T4 as written) | Despite these limitations, I chose TR-3 because its improvements in combat and environmental interactions better supported the gameplay experience I wanted to deliver. |
| PROPOSED — awaits Saad's signature | Despite these limitations, I chose TR-3 because, against TR-2 on the same frozen development evaluation, it improved win rate, sword combat, spike avoidance and guard interactions, which better supported the gameplay experience I wanted to deliver. |

The reasons are #300's recorded rationale: "TR-3 improves win rate, sword combat, spike avoidance and guard interactions vs TR-2". Evidence for each, from `gate/TR3-EVAL` f511ea5 (`reports/TR3-EVAL.md` section 2 and `evaluation/results/TR3-EVAL/criteria_values.json`; greedy arm, TR-3 against the RC4 TR-2 control under the identical frozen protocol, development starts only):

| Item in the sentence | Evidence in f511ea5 (TR-3 against TR-2 control) | Shows it? |
| --- | --- | --- |
| Win rate | All 704 greedy games: 457 wins against 343. C1 in-sample, 256 games: 146 (0.570) against 116 (0.453), though C1 still fails its threshold of 148. C2 out-of-mix, 448 games: 311 (0.694) against 227 (0.507). Losses: 61 against 323 of 704; C6 losses on tuning starts, 352 games: 38 against 148 | yes (and the two failures, C1 and C5, are stated in the sentence before it) |
| Sword combat | C4 weapon class, wins of 64: 54 against 27 versus weapon-spk4 and 42 against 25 versus weapon-spk2 (thresholds 20 and 18) | yes |
| Spike avoidance | C3 spike deaths in 704 greedy games: 0 against 128 (threshold 64 or fewer); sampled arm, 7,040 games: 178 against 1,530 | yes |
| Guard interactions | C9 learner-attributed guard-sweep loop games: greedy 4 against 12 of 704 and sampled 26 against 124 of 7,040 (thresholds 12 and 124). The evidence is fewer guard-sweep loops, not a measured gain in beating guards; the report also notes any-cause guard-knockdown loop counts of 12 greedy and 112 sampled, with 8 and 86 attributed to the opponent | partly: it supports "guard interactions" only in this narrow sense |
| Dropped from T4 | "environmental interactions" as a general phrase (spike avoidance is the only environmental measure in the evidence) and "combat" as a general phrase (sword combat is the measured part) | n/a |

If he prefers a sentence that claims only what is firmly shown, drop "and guard interactions"; that is his call. Nothing here claims a held-out result: the figures are development-start results from one training seed (`TR3-EVAL.md` section 5, "No claim about unseen starts").

Proposed T4 in full (only the third paragraph's first sentence differs):

> I selected TR-3 as the default AI rival through an explicitly documented exception to the frozen evaluation criteria.
>
> TR-3 passed seven of nine criteria but failed C1, achieving 146 wins against the required 148, and C5, producing 186 time-up draws against the permitted 71. I retained the original thresholds and recorded the evaluation verdict as REJECT.
>
> Despite these limitations, I chose TR-3 because, against TR-2 on the same frozen development evaluation, it improved win rate, sword combat, spike avoidance and guard interactions, which better supported the gameplay experience I wanted to deliver. The external P02 playtest also provided qualitative evidence that the rival was challenging but beatable, and that its defensive behavior encouraged strategic adaptation.
>
> Excessive avoidance remains a known balance limitation. TR-2 remains available as an alternative rival, while the deterministic WAIT fallback handles failed decisions.
>
> My decision prioritizes the overall player experience rather than claiming that TR-3 satisfied every quantitative acceptance criterion. The available evaluation evidence is limited to development scenarios, and I make no claims about held-out performance.

Facts behind it, from `gate/TR3-EVAL` f511ea5 (`reports/TR3-EVAL.md`, `evaluation/results/TR3-EVAL/criteria_values.json`, `judge.json`), weights SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, code 73ce79a, frozen protocol, one training seed, development starts only:

| Criterion | Threshold (frozen) | TR-3 | Control (TR-2, RC4 rules) | Result |
| --- | --- | --- | --- | --- |
| C1 in-sample wins, greedy, 256 games | >= 148 | **146** (Wilson 0.509 to 0.629) | 116 | FAIL, two wins short |
| C5 time-up draws, greedy, 704 games | <= 71 | **186** | 36 | FAIL |
| C2, C3, C4, C6, C7, C8, C9 | as frozen | pass | | PASS |

His decisions as recorded: row #300, quoted from you: "Select Option 2: TR-3 as the intended shipping policy through an explicitly documented exception, subject to external playtest acceptance." Integrity conditions in the same row (recorded summary, except the first): "Preserve all nine original thresholds"; record TR-3 and TR-3-FT as failed evaluations (7 of 9 passed); no retroactive threshold change, never describe TR-3 as passed; document as an explicit student-directed exception. #302: "Play test works and I approve, we can finalize this as our AI trained rival". #303: playtests as a safeguard, TR-3 final unless P02 or P03 show significant non-engagement or another substantive weakness under #235 (recorded summary). #306: TR-3 default, TR-2 selectable. #307: P02 did not trigger the safeguard.

Differences between r1 and this section: the r1 first-person draft is replaced by T4; the sentence "TR-2 passed its criteria earlier" is removed (not sourced; condition (b) of the orchestrator's addendum); condition (a), "not before TR3-DEFAULT passes", is met (#319), subject to G4-RC's check that every document names one default rival. T4's phrase "improvements in combat and environmental interactions" is Saad's wording; #300's recorded rationale lists "win rate, sword combat, spike avoidance and guard interactions", and the TR3-EVAL numbers behind losses are 61 of 704 against 323; I did not re-verify the other rationale items.

### 6.4 Release-playtest record (P02), from his own record

Source: `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` (decision #307, verbatim; main 70a7171). Sections 1 to 7 of his record are copied below unchanged, in his order. I have not edited, paraphrased or interpreted his text; his sections 4 (Design interpretation) and 6 (Student decision) are his interpretation and his Student decision, for LOG section 6.

~~~~markdown
## 1. Session information

- **Date:** December 11, 2026
- **Milestone:** Post-Alpha release playtest
- **Participant:** P02 — external player, a friend of the developer
- **Build:** TR-3 playtest build
- **Consent:** Participant consented to the documentation of anonymized playtest observations.
- **Objective:** Evaluate combat learnability, environmental hazards, and the gameplay experience against the TR-3 rival.

## 2. Player observations

- The player died to environmental spikes early in the playtest.
- As the player became more familiar with the combat mechanics, they successfully defeated a guard.
- The player was unable to defeat the TR-3 rival during their first few attempts.
- The player adapted their strategy by throwing swords and repositioning throughout the environment rather than relying exclusively on direct combat.
- The player eventually defeated the TR-3 rival.

## 3. Player feedback

The player found the game very fun but challenging. They described the AI rival as difficult to defeat because of its avoidance-oriented tactics combined with its ability to disarm opponents and fight effectively.

The player found that adopting a longer-term strategy involving sword throws and movement around the environment helped against the rival.

They also felt that the inclusion of traps and guards made the experience more interesting than a conventional one-on-one duel.

## 4. Design interpretation

The player's progression from dying to spikes and struggling against the rival to eventually defeating it suggests that the game rewards learning and strategic adaptation.

I found it particularly encouraging that the player adjusted their playstyle in response to the AI's behavior. Rather than repeatedly attempting direct combat, they incorporated ranged attacks and repositioning into their strategy.

Although TR-3 demonstrated avoidance-oriented behavior, I do not consider avoidance inherently undesirable. Both defensive and aggressive strategies are valid approaches within Shadow Masque. What matters is whether the rival presents a meaningful challenge while remaining beatable.

The positive feedback regarding traps and guards also supports my design decision to make the environment an active component of combat rather than simply a backdrop for a duel.

## 5. Release playtest triage

| Finding | Player consequence | Classification | Owner | Decision |
|---|---|---|---|---|
| Early deaths from spikes | Initial difficulty navigating hazards | Learnability observation | Design Lead | Retain and monitor |
| Difficulty defeating TR-3 | Multiple unsuccessful attempts before victory | Balance observation | Design Lead / Evaluation Specialist | Accept for release |
| Avoidance-oriented rival behavior | Encourages alternative combat strategies but may prolong encounters | AI behavior / balance observation | Evaluation Specialist | Accept with monitoring |
| Guards and traps | Adds variety and environmental strategy | Positive design validation | Design Lead | Retain |

No reproducible software defects were identified during this session. Consequently, no defect-specific reproduction procedure, corrective implementation, or post-fix verification was performed.

## 6. Student decision

I recommend retaining the current TR-3 behavior based on this playtest. The player's eventual victory and adaptation to the rival's tactics provide qualitative evidence that the AI creates a challenging but achievable experience.

I do not want to force the AI into an exclusively aggressive playstyle simply because avoidance makes it more difficult to fight. Defensive positioning and strategic retreat are legitimate combat strategies that players should also be able to exploit.

However, I recognize that excessive avoidance could negatively affect match pacing. This remains a balance risk to monitor alongside the existing evaluation results.

## 7. Verification and limitations

The player successfully defeated both a guard and the TR-3 rival during the session.

No new fixes were requested or implemented as a direct result of P02. Therefore, this session provides qualitative release-playtest evidence, but not verification of a corrective change.

The findings represent one external player's experience and should not be generalized to the entire intended audience or treated as overriding the quantitative TR-3 evaluation results.

**Release recommendation:** No new release-blocking defects identified during P02.
~~~~

Mapping to the playtest LOG (`docs/final/playtest/LOG.md`, not edited by this task):

| LOG field | Value | Source |
| --- | --- | --- |
| Session id and date | P02, 2026-12-11 | his record, section 1 |
| Participant | external player, a friend of the developer; consented to the documentation of anonymized playtest observations | his record, section 1 (#322 item 12) |
| Build | "TR-3 playtest build" | his record; no commit, hash or launch command in it |
| Build commit and weights | See `docs/final/playtest/P02-LAUNCH-RECORD.md` (verified from local launch records, #324). The build prepared for P02 under #301 was `e7a3145` with weights `7723bcee...7ab`. A local worktree at `sm-play-rc4-tr3` has HEAD `e7a3145a1ced376304ccfddbfc2f6643ce5a8ce5` (P02-TR3-BUILD report) and a server log whose banner reads `build d4d9b110`. Which build ran during the P02 session is not recorded in any committed record | #301; local launch records (not committed): `../sm-play-rc4-tr3.server.log`; the exact launch command is not in a file I found |
| Telemetry | See the launch record (file names and SHA-256). The same worktree holds two telemetry duels with file times 2026-12-11 00:17 and 00:25 local (`traces/playtest/2026-12-11-TLTB-001-A.jsonl`, `-002-A.jsonl`, build commit `e7a3145a1ced`, engine seed 0, human seat lost both). They do not contain a win, whereas his record says P02 eventually defeated TR-3, so I cannot attribute them to P02 and do not. P02 telemetry file: not recorded | local, uncommitted; Saad confirms or says not recorded |
| Seeds, player start, time limit | not recorded (the logs show engine seed 0 and 3,600 frames for the two duels above only) | n/a |
| Consent option read (a or b), who read it, time | his record says consent to the documentation of anonymized observations; option and reader not recorded | his record |
| Rounds played and outcomes | his record gives the arc (early spike deaths, a guard defeated, several unsuccessful TR-3 attempts, then a TR-3 win); no round counts recorded | his record, section 2 |
| Questionnaire R1 to R5, E-part | not recorded | n/a |
| Observer notes under #300 and #301 (encounter frequency, time to first encounter, pursuit, non-engagement, stalling) | his record has only the avoidance finding (sections 3 and 5); the rest not recorded | his record |
| Verification of a corrective change | none: "No new fixes were requested or implemented as a direct result of P02. Therefore, this session provides qualitative release-playtest evidence, but not verification of a corrective change." | his record, section 7 |
| P03 | pending; no record of a session | `drafts/P02-P03-PLAYTEST-DRAFTS.md` placeholders unfilled |

External players across G2 to G4: P01 (2026-11-27, XGJT) and P02 (2026-12-11). His record calls P02 an external player; whether that meets the playtest protocol's definition (PROTOCOL section 1: not Saad, not on the project, not an agent) is for him, not for me.

What the course asks for that this record does not give: "triage findings and verify fixes" (FINAL_REQUIREMENTS line 62). His record says no fix was requested, so there is no verified fix from P02 and the revised-encounter external test linked to a fix (`G4-AUDIT-2` row 6) is not met by P02 alone; the RC4 and RC5 playtests are Saad's own, not external. State that plainly in LOG sections 7 and 8 and do not manufacture a link.

### 6.5 Gold approval request (#322 item 13)

Gold (#140): "playable end to end with deterministic fallback, replay instructions and an archived runnable release; final GDD and Configuration update; Gold recording submitted." Official G4 recording deadline: Monday 14 December 2026, 11:59 p.m. (#215).

Draft request, first person, for Saad's sign-off:

> I, Saad Satter (student), request Gold approval from the instructor (Gate Approver) for one identified integrated build: commit `[G4-RC SHA — filled after integrated verification]`, with the weight hashes and the verification record named for that exact commit. I am not asking for approval of any other build.

This draft is not an approval and says nothing about the build's readiness. Decision #322, item 13: "The submission deadline is not a reason to declare an unverified build ready." The build SHA stays blank until G4-RC records the integrated commit and the verification (full deterministic suite, browser smoke for TR-3, TR-2 and the scripted baseline, the forced-failure fallback demonstration, archive reproducibility; #311, #319, #321).

Status split. Technical release blockers are properties of the build; assignment-evidence gaps are things the course asks us to show.

**A. Technical release blockers (all open until G4-RC verifies one commit)**

| Item | Status per evidence | Needs |
| --- | --- | --- |
| One integrated build, one commit | `[G4-RC SHA — filled after integrated verification]` | G4-RC |
| Full deterministic suite clean on that commit in a clean worktree, real result line | not yet run on the integrated commit | G4-RC |
| TR-3 default, TR-2 and the scripted baseline selectable; one default rival stated everywhere | TR3-DEFAULT closed with notes (#319); documents re-check in G4-RC | G4-RC and docs |
| Deterministic fallback demonstrated: forced TR-3 failure gives one labelled fallback (`"source": "fallback"`), consistent counts (`failed_decisions`), and play recovers | FB-COUNT-c1 closed (#320, #321); the integrated demonstration is pending | G4-RC |
| Dive-kick art | resolved by #313 | G4-RC visual check |
| Replay instructions; final dated GDD and Configuration | per `G4-AUDIT-2`: README lacked a replay command and a TR-3 line, GDD and Configuration were stale (2026-11-26 on main) | G4-DOCS and G4-RC |
| Archived runnable release | none yet; no tag; `game.zip` only | tag decision (held, #322 item 14) |
| Graded build on the approved route: merge scroll to main, then one approved official push | not done; merge, push and tag need Saad's approval (#305, #322 item 14) | Saad |
| Official CI green on the official push | nothing official is green for G4 content yet | the one approved push, then record the run id |

**B. Assignment-evidence gaps (disclose; each is Saad's to fill or accept)**

| Item | Status | Needs from Saad |
| --- | --- | --- |
| Production-agent evidence: origin notes, T43 Student decisions, R-C record | drafted here; recorded as signed 2026-12-13 (#325) | none (signed, #325) |
| Official team-tool floor (3 agents, 1 origin note) | passes in the scratch clone only (5.4); the official repository is unchanged | the one official push |
| Second external player and a fix verified by a playtest | P02 gave qualitative evidence only; no verified fix; P03 pending | decide whether one external player suffices; run P03 if wanted |
| Fuller live evaluation within budget | no paid call; local deterministic and PPO suites only (#312 B deferred) | your reading of #146 and #312 |
| Held-out (H7) result | none, held (#312 C) | none unless you approve |
| Missing playtest particulars for P02 (commit, telemetry, seeds, questionnaire, round counts) | not recorded (6.4) | fill or leave "not recorded" |
| G4 recording (3 to 5 minutes), three Braintrust replies, G5 retrospective | yours | yours |

Disclosure of what is missing is part of the request: the packet does not hide the TR-3 REJECT, C1 and C5, the absence of H7 and paid-live evidence, the single external player, or the notes that were unsigned when drafted (recorded as signed 2026-12-13, #325).

### 6.6 Hold conditions (proposed; you decide which are holds)

Hold Gold, and do not tag or submit, if any of these is true on the commit you would name.

**Technical release blockers**

1. The graded build is not one named commit that is on the approved route with the full suite run clean on it in a clean worktree, real result line copied (not a clean `main` checkout: local git-ignored playtest traces made the main checkout fail 50 tests on 2026-12-12, STATUS).
2. The default rival is stated two ways anywhere in the docs, or TR3-DEFAULT has not passed QA and Gate 2 (it has: #319).
3. Any document, the README or the recording says TR-3 "passed" its criteria, or hides the C1 and C5 failures.
4. The Gate 2 verdict on the graded build is REJECT, or any hidden-information, seat-isolation or determinism test fails.
5. The forced TR-3 failure does not produce exactly one labelled fallback with recovery, or interfaces disagree on `failed_decisions`.
6. A claim of paid live evidence, H7 evidence or an unseen-start result appears with no run on record.

**Assignment-evidence gaps**

7. The origin notes, the T43 Student decisions and the R-C rationale were unsigned when drafted; #325 records the packet as fully signed (2026-12-13).
8. Official `python -m team validate` or `render` reports an error (errors start 2026-12-17; warnings are mandatory G4 items under #215).
9. No LOG record exists for the P02 session (build, consent, observations) before its interpretation.

**Time.** After 2026-12-14 23:59 ET there is nothing to hold; before it, a hold means a documented date for resubmission. The deadline is not a reason to waive any item above (#322 item 13).

(Removed from r1: the dive-kick art hold, resolved by #313; "R-C is applied with a backdated commit" is moot, R-C is applied and dated 2026-12-12.)

---

## 7. Approvals needed

### DRAFT — for Saad's final sign-off; not a decision.

One table. "Status after #322" records what he already instructed; "Remaining" is what is still his. None of these is approved by appearing here.

| # | Item | Evidence | Status after #322 | Remaining |
| --- | --- | --- | --- | --- |
| 1 | Bug Fix origin note | 2.1; T1 | T1 supplied; T41 and T20 primary, T18 supporting (#322 item 1) | sign; strike or keep the linked-records block |
| 2 | ML Agent origin note | 2.2; T2 | T2 supplied; ML-1 and ML-2 (#322 item 2) | sign |
| 3 | Student decisions on H1 to H4 of T43 | 3.2; #194, #201, #202, #218 | recorded decisions kept; inferred statements removed (#322 item 3) | edit, sign or strike each "Retrospective" paragraph |
| 4 | R-C applied to both development QA files | 4.2; `83f0cad`, `8a38361` | approved and applied 2026-12-12 (#322 item 4) | acknowledge; T3 in 4.4 |
| 5 | QA routing sentence | 4.2; `184cca8` | approved, separate commit (#322 item 5) | none |
| 6 | Official `roles/qa.md` revision | 4.2, 5.4 | prepared (#322 item 6) | include in the one official push |
| 7 | `bi` and `release` lines | 5.1 | approved (#322 items 7 to 9); `bi` path now `game/.claude/agents/ml-agent.md` | approve wording |
| 8 | Companion `external-agents.md` with the limitation statement | 5.2 | approved (#322) | include in the push |
| 9 | `validate` and `render` in a scratch clone | 5.4 | done: 3 agents, 1 origin note, exit 0 | none |
| 10 | Scope trade-offs (6.1) and defect structure (6.2) as first-person text | 6.1, 6.2 | structure instructed (#322 item 10) | edit and approve; strike unconfirmed consequences |
| 11 | TR-3 exception statement | 6.3; T4 | T4 supplied (#322 item 11) | place in GDD, CONFIGURATION, README, recording after G4-RC |
| 12 | P02 mapping and blanks | 6.4 | his record copied; blanks marked "not recorded" (#322 item 12) | fill from his own records, or leave; P03 |
| 13 | Gold request and holds | 6.5, 6.6 | reframed (#322 item 13) | choose which holds block; name the commit after G4-RC |
| 14 | Merge scroll to main; the one official push; any tag; deploy | #306, #305, #322 item 14 | held | after G4-RC and your approval |
| 15 | Dive-kick art | #313 | resolved (#322 item 15) | none, subject to G4-RC |
| 16 | `PRODUCTION_AGENTS.md` | 5.3; `drafts/PRODUCTION_AGENTS.md` | approved for preparation; supporting roles listed without a credit claim (#322 item 16) | orchestrator commits to main; confirm the supporting-role wording |

---

## 8. Not verified

- I ran no paid call, no training, no H7. The full pytest suite ran once on this branch; the real result line is in my report (`docs/final/orchestration/reports/G4-DRAFTS-r2-tech-lead.md`).
- `python -m team validate` and `render` ran only in a scratch clone of the official repository at 939a445. The official repository could have moved after 939a445; nothing was pushed.
- The scratch run used `game/.claude/agents/ml-agent.md` copied in as a stand-in for the files the approved push will bring. The final official layout was not seen.
- The "Linked records" blocks (2.1, 2.2) are mine, not Saad's. Their commits and dates were checked against `git log`; the T20 and T41 narrative lines come from the review log and commit subjects, not from re-reading each report.
- I did not read the transcripts or any session record of what Saad read at the time. r2 makes no claim about it.
- The P02 launch records are local and uncommitted (`sm-play-rc4-tr3`, server log, telemetry files); I read them and could not attribute the two telemetry duels to P02.
- The 80-branch image check in 4.5 is r1's (`gate/*` names and merge-bases with main); it does not cover other branch families.
- Remaining `[INFERRED — confirm]` markers: 4.4 (whether T3 doubles as the course revision record) and 6.1 (the GDD framing sentence). The earlier inferred statements about what Saad read are removed.
- Decision rows #264 and #290 carry a date that sits oddly beside their numbers in the file (as recorded); I quoted the text, not the dates.
- Not rechecked in r2: section 1's "State" column beyond the changes named; 6.1's "Gap" column against G4-DOCS output; the Gold-status items that depend on G4-DOCS and G4-RC.
