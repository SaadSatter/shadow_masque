# G4 review packet: drafts of the "Saad writes" sections

Prepared 2026-12-12 by the Tech Lead worker (task G4-DRAFTS, brief 4f55349, scope additions from decision #308, main @ 619b256). Branch `release/G4-gold`. Documentation only.

**Every section below is DRAFT — for Saad's approval; not a decision.** Nothing in this file is an approval, a Student decision, or a statement that Saad has read, agreed with or accepted anything. The first-person text is a proposal built from his recorded words and committed evidence. He edits it, signs it, or cuts it. Until he does, it is not his.

Conventions used throughout:

- **[INFERRED — confirm]** marks every statement I drew by inference rather than from a quoted record. Saad confirms or strikes each one.
- Quotes are verbatim from the decision rows named. Row numbers are `DECISIONS-2026-11-28.md` unless stated (rows #1 to #121 are in the earlier `DECISIONS-2026-11-2x.md` files).
- "No record found" means I searched the committed files named in section 1.2 and found none. It does not mean it did not happen.
- Files read at: main d6f8ee7 (this branch's base after fast-forward from 4f55349), `audit/G4-PKG` 0a90df2, `audit/G4-PKG-r1` 6976c71, `audit/G4-AUDIT-2` 9a3bbaf, `audit/AUD-ROLES` 1757027, `gate/TR3-EVAL` f511ea5, and the T43 branches named in section 3. Official repository read with `gh api` (latest official commit on `main` at the time of reading: 939a445, 2026-12-05T04:00:26Z).

Contents: 1 Inventory. 2 A. Bug Fix and ML Agent origin notes. 3 B. T43 chain and Student decisions. 4 C. QA revision (R-C). 5 Coverage map and companion. 6 D. Other voiced sections. 7 Approvals needed. 8 Not verified.

---

## 1. Inventory of "Saad writes" placeholders

### DRAFT — for Saad's approval; not a decision.

### 1.1 What I found (path@commit, searched across main, experiment/scroll, audit/G4-PKG, audit/G4-PKG-r1, audit/G4-readiness, audit/G4-AUDIT-2, gate/T43-qa, gate/T43-c1-qa, gate/TR3-EVAL, orch/preview, final/g1-shadow-masque)

| # | Placeholder | Location | State | Addressed in |
| --- | --- | --- | --- | --- |
| P1 | Bug Fix origin note: "Saad writes the account of the friction", Accepted when, Evidence, Student decision | `reports/G4-PKG-auditor.md` lines 98-122 @ 0a90df2; `reports/G4-PKG-r1-auditor.md` lines 119-146 @ 6976c71 (`external-agents/2026-12-0X-student-to-bug-fix.md`) | open | 2.1 |
| P2 | ML Agent origin note, same blanks | `reports/G4-PKG-auditor.md` lines 124-148 @ 0a90df2 | open | 2.2 |
| P3 | Student decision on handoff H1, H2, H3 of the T43 chain ("Saad writes" in the table) | `reports/G4-PKG-r1-auditor.md` lines 104-110 @ 6976c71 | open | 3 |
| P4 | Student decision text on the T43 report files | `reports/T43-tech-lead.md` da00e71 ("Student decision required: None."), `T43-qa.md` 91aaa92 (None), `T43-c1-bug-fix.md` a518c71 (`student_decision_required: no`) | not filled; the route is the course-format copy, not these files | 3 |
| P5 | R-C rationale and the applied revision of the QA instructions | `reports/G4-PKG-r1-auditor.md` section 5 @ 6976c71; `reports/G4-AUDIT-2-auditor.md` row "Handoff-driven revision" @ 9a3bbaf (MISSING; `docs/final/orchestration/agents/qa.md:44` on main still says "save screenshots as evidence") | open | 4 |
| P6 | Student decision on the G2/G3 T18 handoff | `handoff-drafts/2026-11-24-qa-eval-to-tech-T18.md` lines 13 and 41 @ d6f8ee7 ("Saad writes this section in his own words"); the same file is official `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md`, Student decision empty at 939a445 (`reports/G4-readiness-audit.md` item 5 @ dab3def) | open; not needed for G4 if the T43 chain is used (#218); Saad's choice whether to fill or leave | not drafted |
| P7 | Student decision on `handoff-drafts/2026-11-26-orchestrator-to-tech.md` line 29 | `handoff-drafts/2026-11-26-orchestrator-to-tech.md` @ d6f8ee7 | open; same remark | not drafted |
| P8 | Handoff `2026-11-24-qa-to-tech.md` decision | `handoff-drafts/...` on `orch/preview` b2203c3 line 126 | resolved: decision #120 says Saad wrote it; the official copy has it (G4-AUDIT-2 row "Student decisions") | none |
| P9 | Playtest LOG sections 2, 3, 4, 5, 7, 8 for P02 | `docs/final/playtest/LOG.md` @ d6f8ee7 (only 2026-11-27 XGJT filled) | open; Saad's P02 record now exists (`PLAYTEST-P02-2026-12-11.md`, #307) | 6.4 |
| P10 | LOG section 6 interpretation | same file | Saad-only; P02 section 4 of his record is his interpretation | 6.4 (not rewritten) |
| P11 | P03 (planned 12-12) playtest record | `drafts/P02-P03-PLAYTEST-DRAFTS.md` placeholders `[DATE/TIME]`, `[PLACE or LINK]`, `[BUILD URL / COMMIT]` | no record found of a P03 session | 6.4 |
| P12 | Scope trade-offs, accepted defects, TR-3 exception wording, Gold approval request, Hold conditions | `reports/G4-AUDIT-2-auditor.md` section 3 and blockers 2, 4 @ 9a3bbaf; `DECISIONS-2026-11-28.md` #300 | open | 6.1, 6.2, 6.3, 6.5, 6.6 |
| P13 | Team-tool placeholders: `bi` and `release` lines in official `other-roles.md` | official `agent-team/other-roles.md` @ 939a445 (`bi: student`, `release: student`) | open; drafted | 5 |
| P14 | G4 recording script, three Braintrust replies, retrospective (G5), risk ratings in `TRACKER.md` | `FINAL_REQUIREMENTS.md` section 6; `TRACKER.md` | outside this brief; not drafted | none |
| P15 | `student_decision_required: yes` on INT-I reports (existing-test edits, empty-legal hunk) | `reports/INT-I-qa.md`, `INT-I-tech-lead.md` @ experiment/scroll c604be6 | resolved by #219 and #224 | none |
| P16 | Art look check pending (#290.3, dive-kick art) | `reports/RC4-DK-qa.md` @ gate/TR3-EVAL f511ea5 ("art look check pending") | Saad's own session (#304) | 6.2, 6.6 |

### 1.2 Method and limits

Searches were `git grep -i` for "saad writes", "saad to write", "Student decision", "student approval", "Saad's to write", "Saad-voiced" and similar on the refs above. Generic "Student decision required: none" lines in dozens of worker reports are not listed. I did not search all 992 local branches. Remote branches I did not search could hold further placeholders.

---

## 2. A. Production-agent origin notes

### DRAFT — for Saad's approval; not a decision.

Placement (per `G4-PKG-r1` section 3.4): the Bug Fix note goes in `agent-team/external-agents/` (outside the two folders `validate` reads), not in `agent-team/handoffs/`, because the tool rejects `from: bug-fix` and the `release` label is ruled out by #218. The ML Agent note goes in `agent-team/handoffs/2026-12-1X-student-to-bi.md` (`to: bi`), because it is registered under `bi` (#218). Both use the course origin-template headings. The date in each file is the day Saad signs it, not today.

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
I added the Bug Fix Agent on 2 December 2026 (decisions #187 to #192). Its first
commit is 9d50736, 21:18:38 -0500, one minute after decision #187 was recorded.

The friction was this. When QA or the Evaluation Specialist found a defect in a task,
the repair went back to the agent that had built the task, as a new task for that
agent. That agent had to stop its next piece of work, repair its own defect, and wait
for another review. I wrote in decision #218 that the agent "was introduced to address
repeated interruptions to Tech Lead and ML Agent development caused by QA findings."

Two instances before the agent existed:

1. 24 November 2026, 23:27 ET. After the Gate 3 of T18 (the online server), the
   Evaluation Specialist's finding EVAL-T18-1 said one room's error in `on_finish`
   stopped every room on the server. I answered "its fine the way it is, let's add
   the server crash fix" (decisions #62 and #63, `DECISIONS-2026-11-24.md` lines
   125-130 @ d5f51d4). The repair became one more task for the Tech Lead,
   T18-fix1, and the Tech Lead's next work waited behind it. [INFERRED — confirm
   that T18-fix1 delayed other work; the record shows the task, not what it displaced.]
2. 25 November 2026, 22:52 ET. After a playtest I reported that a direction key
   released in the air still moved the player after landing (decision #93,
   `DECISIONS-2026-11-24.md` lines 250-256 @ 5f783d5). This one is a defect I found
   by playing, not a QA finding, and it also went back to the Tech Lead as a new
   task (T23). I list it because it is the same pattern, not because QA caused it.
   [INFERRED — confirm you want a non-QA instance as one of the two links. A cleaner
   QA-caused pair is below.]

The auditor's strongest QA-caused examples, both before 9d50736, are in
`audit/AUD-ROLES` @ 1757027 section 4.1:

- T41 (1 to 2 December): after Gate 2 accepted with notes, four repair tasks in a row
  (fix2 to fix5), each triggered by a QA or Gate 2 finding in the one before, each
  returned to the Tech Lead. About 43.5 hours by commit timestamps, from Gate 2 at
  abc5769 to Gate 3 at b6bffa1. The auditor also wrote that whether this was
  "friction or the review process working as designed" is my reading, not its.
- T20 (25 November): QA REJECT (F1 major, 8139bae), a repair, a Gate 2 REJECT
  (5700c42), a second repair; two full QA passes and two Gate 2 passes for one
  telemetry recorder.

[INFERRED — confirm: I read those two as repeated QA-found defects that kept the
implementer busy, which is what #218 says. Replace #93 with them if you prefer.]

Why not the agents I already had. The Tech Lead wrote the code and should not also
be the routine repairer of every defect found in it, because every repair interrupted
the next task (this is the friction above). QA writes tests and reports and never edits
production code, so a QA that also repaired would review its own repair. The ML Agent
was created in the same decision for PPO work and owns `agents/rl/**` and `tools/rl/**`;
a repair to its code also needed a separate, small-scope agent. [INFERRED — confirm
these three reasons; they follow from `.claude/agents/{tech-lead,qa,ml-agent}.md` and
the ARCH-2 table, not from a quote of mine.]

## Use
I use the Bug Fix Agent only when there is a committed QA or Gate 2 defect handoff that
names the reviewed commit, each defect, reproduction steps, a failing test and the
expected behaviour (`.claude/agents/bug-fix.md` @ 9d50736). If any of these is missing it
stops with status `blocked`. It is not a release manager and does not own release
decisions; that is why it is not filed under the course's `release` role.

## Produce
One targeted repair per defect on `fix/<task>-c<n>`, with regression coverage, and a report
to QA. It changes only the files the handoff names unless the orchestrator approves a
narrow expansion (decision #188). It never adds features, redesigns, changes acceptance
criteria, edits or weakens an existing test, approves its own repair, trains, makes paid
calls, merges, or writes a Student decision. It stops and escalates if the fix needs a
design, gameplay, reward, architecture or contract change. There are at most two
QA-Bug Fix cycles per defect, then the line stops and the evidence comes to me (#187).

## Accepted when
A repair is accepted when QA re-checks it independently and returns ACCEPT or ACCEPT WITH
NOTES, the failing test now passes without being weakened, the full suite is reported, and
the orchestrator's Gate 3 passes. I decide any merge. [INFERRED — confirm; this is the
procedure in `docs/final/orchestration/agents/bug-fix.md` and HANDOFF_PROTOCOL v2.]

## Evidence
- T43-c1: QA REJECT 91aaa92 -> Bug Fix a518c71 -> QA ec1267c ACCEPT WITH NOTES (section 3 of
  this packet). I recorded in decision #194 that this was "a genuine example of the friction
  that motivated the Bug Fix Agent."
- Other repair cycles after 2 December: T43-c2 and T44-c2 (cddd4db and 43fbab1 remove the
  tracked images, #201), CI-T-c1 (927c02a, Linux-portable golden digests, QA d1eb4a8), PT-1-c1
  (after Gate 3 failed at 909645e, QA fb32de5), PT-DK (five fix cycles; the two-cycle rule
  stopped the line once and it passed after fix5, REVIEW_LOG 2026-12-06), RC4-THROW c1
  (461ee94) and c2 (98274fd; c2 repaired a defect, QA-THROW-FIX-1, that c1's own change
  had introduced).
- What I do not claim: no measurement of time saved exists. The record shows the route
  changed, not that it was faster. A repair can also cause a defect (PT-DK fix3 caused
  DK-5 and DK-6; RC4-THROW c1 caused QA-THROW-FIX-1); the second QA pass caught both.

## Student decision
I decided to add this agent in decision #187 (2 December 2026): "I approve ARCH-2 at
b4f1d12, subject to the following adjustments." I confirmed it as a production agent in
#218 (5 December 2026): "Preserve the Bug Fix Agent as a distinct specialized production
agent, with its own origin note, responsibilities and handoff evidence." The tool cannot
count it (limitation statement, section 5.3); I am keeping it in my G4 evidence anyway.
```

Caveats I could not resolve (for Saad): (a) #195 says "Use my previously provided friction rationale for the ML Agent and Bug Fix Agent"; that rationale is not in any committed file I read (`G4-PKG-auditor.md` says "exact text not committed" for BF-3). If you have it, it replaces the "Why this agent" prose above. (b) Whether instance 2 (#93) or the T41/T20 pair is the better second link is your call. (c) ARCH-2 section 8's "80 remote branches carry a -fixN suffix" is the orchestrator's count and is not used here (#192 asked for examples, not branch counts).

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
The ML Agent is registered under the course's `bi` role only because the course tool has no
other slot. It is not a business-intelligence analyst. It does PPO implementation,
observation encoding, rewards, exploration, opponent sampling and training configuration.

Before 2 December the same Tech Lead agent did both the game and the learning code, and the
two kept getting in each other's way. Two instances before the agent's first commit
(9d50736, 2026-12-02 21:18:38 -0500):

1. 24 November 2026, 21:46 ET. I asked for a list of gameplay clean-ups (room codes for online
   play, two control schemes, a kneel for pick-ups, input debouncing, flip-by-default) and
   began the message "Another claude code session is working on the PPO and RL agent. I want
   this to clean up the game play." (`DECISIONS-2026-11-24.md` lines 87-93 @ 53e7ece.) The
   PPO work and the gameplay work were competing for one pair of hands, and I had to split
   them by hand into separate sessions.
2. 29 November 2026, 23:17 ET (decision #152, `DECISIONS-2026-11-28.md` line 69 @ a46dab4).
   I asked: "Can we work on making the game a side scroller on continuous maps? We will worry
   about the retraining later." A gameplay change large enough to change what the policy sees
   was queued ahead of retraining because the same agent owned both, and the retraining had to
   wait for it.
   [INFERRED — confirm: the record shows the ask and my "worry about the retraining later";
   it does not show that retraining was actually delayed by it.]

Further dated instances, if you want a stronger pair, are on `audit/AUD-ROLES` @ 1757027:
M1 (the T07 PPO stack was rejected at Gate 1 and Gate 2 before the first training run) and M2
(the T28 proposal was corrected twice at Gate 2). The auditor noted that no turn of mine asks
to "investigate weaknesses in learned behaviour," so I do not claim that.

## Use
I use the ML Agent for an approved ML task brief or a read-only PPO investigation and the ML
improvement backlog (`.claude/agents/ml-agent.md` @ 9d50736; decision #189).

## Produce
ML code and tests on `ml/<task>`, an ML backlog with evidence for each entry, and a report to
QA. It never starts a training run unless the brief names my approval of that exact run, never
reads held-out sets or H7, never claims performance, never changes the observation or action
contract, and does not expand the PPO action interface to place traps (decision #191).

## Accepted when
QA and, for anything that affects training or claims, the Evaluation Specialist pass it, and the
orchestrator's Gate 3 passes. I decide any training run, any methodology change and any merge.
[INFERRED — confirm.]

## Evidence
- The TR-3 chain: `ml/TR3-FT` and the TR-2/TR-3 runs, with QA and Evaluation Specialist
  reports (REVIEW_LOG 2026-12-05 to 2026-12-10). The TR-3 result fails two frozen criteria and
  is shipped by my documented exception (decision #300; section 6.3 of this packet), which is
  an honest example of the Evaluation Specialist's Gate 2 stopping a claim the ML work wanted.
- Decisions that bound the agent: #189 (read-only investigation, backlog, approval for
  methodology and training), #191 (no trap-placement action), #197 (training not authorised,
  worker count two), #296 and #299 (each training run approved by name).

## Student decision
I decided to add this agent in decision #187 and to register it as a production agent under
`bi` in decision #218: "Register the ML Agent under BI using the supported external-agent path."
```

Caveat: `G4-PKG-auditor.md` section 2.2 states the ML pair "shows PPO work and gameplay competing (ML-1, ML-2). It does not show the 'investigate weaknesses' ask." I kept that limit in the draft.

---

## 3. B. T43 chain: handoffs, evidence and Student decisions

### DRAFT — for Saad's approval; not a decision.

The chain (decision #218: "Use T43"). All four commits are authored by worker identities and all post-date 9d50736 (`git log` author lines; the report headers carry `configured_model: claude-sonnet-5-5`).

| Handoff | File and commit | From -> to (header) | Course-format representable? |
| --- | --- | --- | --- |
| H1 | `reports/T43-tech-lead.md` da00e71 (2026-12-02 21:38:47 -0500, `task/T43`) | tech-lead -> qa | yes, as `from: tech`, `to: qa` in `agent-team/handoffs/` |
| H2 | `reports/T43-qa-defects.md` + `T43-qa.md` 91aaa92 (22:43:53, `gate/T43-qa`) | qa -> bug-fix | no (the tool rejects `bug-fix`; `release` is ruled out); indexed in the companion (section 5.2) |
| H3 | `reports/T43-c1-bug-fix.md` a518c71 (23:37:59, `fix/T43-c1`) | bug-fix -> qa | no, same reason |
| H4 | `reports/T43-c1-qa.md` ec1267c (2026-12-03 00:03:06, `gate/T43-c1-qa`) | qa -> orchestrator | n/a |

Course-format note for H1 (`tech` -> `qa`) is placeable; H2 and H3 stay in the development repository and are indexed (the auditor's F8/F9 analysis, `G4-PKG-r1` section 3.3). The course floor counts a chain of three roles with two handoffs; this chain has three agents and, in the tool's terms, one representable handoff plus a table. That is a limitation to state, not hide (section 5.3).

### 3.1 What each handoff delivered, what Saad saw, what was accepted or rejected

**H1: Tech Lead -> QA (da00e71).** Delivered: the scripted opponent `baseline-disguise` (`agents/disguise_baseline.py`), registered by name in `agents/modes.py`, `server/`, `web/`; baseline-4 unchanged byte for byte (pinned by SHA-256 and four fixed-seed traces); failing tests first (9cac308) then the code (65f8fde); three recorded episodes; full suite 2810 passed, 33 skipped, 6 xfailed in 475.94 s. The report disclosed a gap: the hosted (Pyodide) build did not ship the new module, because `tools/web/build.py` was not in the brief's write set (finding, minor; Known limitation 1).
- What Saad saw: no record found that Saad read H1. The route and the task are Saad's: #187 approved ARCH-2 and its routing, and the T43 brief (`tasks/T43.md` @ fb9a410) cites "#187, #192". [INFERRED — confirm that the ARCH-2 backlog item T43 was something you approved by approving ARCH-2; #192 as recorded does not name T43.]
- Accepted/rejected and effect on the next role: QA accepted eight of nine criteria and rejected criterion 5 (selectable "wherever baseline-4 is") because of the gap H1 itself had flagged. The Tech Lead's honest disclosure is what made QA-F1 reproducible in one command.

**H2: QA -> Bug Fix (91aaa92).** Delivered: verdict REJECT, one major defect QA-F1 (the hosted archive lacks `agents/disguise_baseline.py`; repro `uv run --frozen python -c "from tools.web import build; print('agents/disguise_baseline.py' in {n for n,_ in build.python_files()})"` printing False), a strict-xfail failing test (`tests/test_t43_qa.py::test_hosted_archive_ships_the_module_the_page_can_select`), 13 further QA tests passing, suite 2823 passed, 33 skipped, 7 xfailed in 499.05 s, and three minor findings F2-F4 not sent as defects.
- What Saad saw: decision #194, recorded 4685bad at 22:45:55 -0500, two minutes after QA's commit: "Dispatch Bug Fix on T43-c1 using QA's committed defect report. The approved file-scope expansion stands." The same row also says: "Preserve the complete Tech Lead → QA → Bug Fix → QA handoff chain [...] This is a genuine example of the friction that motivated the Bug Fix Agent and may be useful G4 production evidence." Whether Saad read the full QA report or only the orchestrator's summary of it: no record found.
- Accepted/rejected: Saad's #194 accepts the REJECT (dispatches the repair) [INFERRED — confirm]. It rejects widening the repair: "Record the minor behavioral findings in the appropriate baseline or ML improvement backlog. Do not automatically expand T43's repair scope." Effect: Bug Fix received exactly one defect and one file. The expansion to `tools/web/build.py` was the orchestrator's ordinary approval under #188 (REVIEW_LOG 2026-12-02).

**H3: Bug Fix -> QA (a518c71).** Delivered: root cause (`tools/web/build.py:57` `AGENT_MODULES` omitted the module), a one-name fix, the strict-xfail marker removed from QA's test with the body unchanged (as the procedure directs), and a new regression test (`tests/test_web_build.py::test_the_archive_can_load_the_disguise_rival`, 4 files +70/-2). It reported honestly that its one full-suite run showed 4 failures outside the changed files (`4 failed, 2821 passed, 33 skipped, 6 xfailed in 2093.38s`) and that it had not proved them pre-existing; it did not run the new test against the unfixed file as a clean red.
- What Saad saw: no record found of Saad reading H3. His next recorded statement is #202 (2026-12-03): "I accept the reported closures of T43, T44, M2 and M3." That accepts the closure as reported by the orchestrator, not necessarily the file.
- Accepted/rejected: QA accepted the repair (next row); the four failures were neither accepted nor ignored: QA triaged them.

**H4: QA re-check (ec1267c).** Verdict ACCEPT WITH NOTES. QA diffed the test (only the marker removed), built the app with `python -m tools.web.build`, fetched the zip over HTTP and ran the page's exact call under `python -I` (label correct, 60 ticks), then temporarily restored the old `build.py` and showed both tests fail (`ModuleNotFoundError: No module named 'agents.disguise_baseline'`), so the new test is a real guard. QA triaged the four failures at both commits: three held-out/ledger tests pass at both, `test_rl_train` fails at both only on its 60 s wall-clock bound under load average 339 (a load flake, re-confirmed at load about 25 by the orchestrator's later run). What QA could not do: no Pyodide or Chromium run (CDN blocked); that was closed later by `T43-browser` (3286e3e, PASS), which is also the commit that committed the PNG that started T43-c2 (section 4).
- Effect on the next role: Gate 2 (Evaluation Specialist, 07a141e, ACCEPT WITH NOTES; judged on diversity, not dominance, per #194), then Gate 3 (REVIEW_LOG 2026-12-03, closed, full suite 2825 passed, 33 skipped, 6 xfailed, 21 warnings in 1452.48 s).

### 3.2 Student decisions (first person, drafted from evidence)

One per handoff, in the course's "Student decision" section. Each cites a decision I actually recorded and says what I accepted or rejected.

**On H1 (`tech` -> `qa`, 2026-12-02), for `agent-team/handoffs/2026-12-02-tech-to-qa-T43.md`:**

> I accept this handoff as the start of the T43 chain. The Tech Lead built the disguise-specialist rival I asked for under ARCH-2 and reported its own gap honestly: the hosted build did not ship the new module and the file that lists it was outside the task. I did not read the 122-line report myself at the time [INFERRED — confirm; no record found either way]. What I rely on is that QA reproduced that same gap in one command. [INFERRED — confirm: this stance is not recorded; #194 asks for diversity and does not reject the claim] I do not accept the claim that the specialist takes a uniform early: the Tech Lead's own report says it has no speed edge and QA found it slower on one start. I wanted strategic diversity for PPO training, not a stronger baseline, and I recorded that standard in decision #194.

**On H2 (QA -> Bug Fix, 2026-12-02), for the companion table (not the validator):**

> I accept QA's REJECT. One major defect, one reproduction, one failing test, one file: the hosted build omitted `agents/disguise_baseline.py`. That is what the Bug Fix Agent was made for, so I told the orchestrator to dispatch it on QA's committed report and kept the scope exactly there (decision #194: "Dispatch Bug Fix on T43-c1 using QA's committed defect report"). I rejected widening the repair to QA's three minor findings; those go to the backlog (#194: "Do not automatically expand T43's repair scope"). I also asked that the whole chain be preserved because it is a real example of the friction that led me to add the agent.

**On H3 (Bug Fix -> QA, 2026-12-02):**

> I accept the repair on QA's re-check, not on the Bug Fix report alone. The repair is a small change (one name added to the shipped-module list in build.py; the diff is +3/-1) plus a regression test [INFERRED — confirm the wording]; the report did not prove its four reported test failures were not its own, and I note that QA, not the Bug Fix Agent, showed they were not (three pass at both commits, one is a time bound that fails under machine load). I accepted the closure of T43 as reported in decision #202. I did not read the Bug Fix report [INFERRED — confirm; no record found].

**On the QA re-check (H4, 2026-12-03):**

> I accept QA's ACCEPT WITH NOTES. The remaining note was that nobody had run the page in a real browser; that was done later and passed (`T43-browser`, 3286e3e). I note that the same browser check then added two screenshots to git, which broke a repository rule and had to be repaired as T43-c2 (decision #201). That is the weakness I use for the QA revision (section 4).

These four paragraphs are drafts. The statements of what Saad did not read are [INFERRED — confirm]; strike any you read.

---

## 4. C. QA revision (R-C)

### DRAFT — for Saad's approval; not a decision.

### 4.1 Trigger, evidence and what was found

- Trigger: `reports/GATE3-screenshots-defects.md` (`HO-GATE3-screenshots-orchestrator`, orchestrator -> bug-fix) committed in 76b18b8 (2026-12-03 03:17:28 -0500, main), with decision #201 ("Bug Fix removes PNGs (Recommended)": delete both PNGs from git on the T43 and T44 lines, record SHA-256 and a text description, keep images outside git; test unchanged). Full suite at 89b43cb: 1 failed, 2901 passed; the failing test was `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`, because QA had committed `evidence/T43/browser-baseline-disguise.png` (3286e3e) and `evidence/T44/browser-baseline-weapon.png` (d984ab2).
- Repair of the artefacts: `fix/T43-c2` cddd4db and `fix/T44-c2` 43fbab1 (QA ACCEPT 7032d8f, REVIEW_LOG 2026-12-03). Not of the instructions.
- Decision #202 (same day): "I do not want a categorical ban on screenshot evidence." The orchestrator then wrote `EVIDENCE_STORAGE.md`: images are welcome as evidence but are kept outside git. The auditor's draft in `G4-PKG-r1` section 5 said "Never commit image files" and "Do not commit the screenshots", which is consistent, but its sentence "instead" could be read as a ban on screenshots. The text below keeps screenshots welcome and says only that they are not tracked. [INFERRED — confirm this is your reading of #201 plus #202.]
- Why this is a legitimate "handoff-driven revision": the handoff came from a different agent (the orchestrator at Gate 3, not the QA agent that made the mistake), after both agents existed, with one cause and one change. The auditor's limits on the alternatives stand: R-A (A1-QA REJECT 5a6abcc -> ed3b40e, be2f34a) was addressed to the orchestrator, written three minutes after the agents' first commit, and changed eight findings across several files; R-B (SMOKE-01, 3bb36f5 -> 2a76b0d) changed identity hygiene, not judgement, and predates the official role files. Per #218: "Do R-C, cite R-A/R-B."

### 4.2 Was the revision ever made?

No. At d6f8ee7 and on every ref I checked (`git log --all -- .claude/agents/qa.md docs/final/orchestration/agents/qa.md`), the last commits to those files are ed3b40e (2026-12-02, `.claude/agents/qa.md`) and ec19fac (2026-12-05, INSTR-1 policy references, unrelated). `docs/final/orchestration/agents/qa.md:43-44` still reads "run the Playwright smoke test where it is available, and save screenshots as evidence." The lesson was recorded in REVIEW_LOG ("QA evidence must not include image files (image rule); add to QA brief template") and applied to QA briefs (for example `tasks/PT-3-qa.md`: "screenshots outside git (SHA + description)"), not to the QA instructions themselves.

The official `agent-team/roles/qa.md` has not changed on this point. Its history (`gh api .../commits?path=agent-team/roles/qa.md`): f306dbc (2026-11-27T17:47:04Z, permissions, decisions #121 and #122), 76d2039, 032f996. Official `main` is still 939a445 as of reading. Line 135 still says "save screenshots as evidence."

A separate stale line, not part of R-C and offered only if you want it: `docs/final/orchestration/agents/qa.md:55-56` still says "Fixes go back through the orchestrator to the Tech Lead", which contradicts the v2 route (R-A finding F2 fixed only `.claude/agents/qa.md`). [INFERRED — confirm whether to fix it in the same commit; it is a different cause.]

### 4.3 Ready-to-apply revision (not applied)

Editing `.claude/agents/**` needs your approval (CLAUDE.md). This is the exact diff; `git apply --check` was run against base d6f8ee7 and it applies cleanly. The same patch is saved as `docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff`. Apply it only on the day you approve it and date the commit that day; never backdate to 76b18b8.

```diff
diff --git a/.claude/agents/qa.md b/.claude/agents/qa.md
--- a/.claude/agents/qa.md
+++ b/.claude/agents/qa.md
@@ -32,6 +32,16 @@ Never edit production code (`pop/`, `render/`, `agents/`, `server/`, `web/`,
 add is a finding; on REJECT you write a defect handoff to the Bug Fix Agent (`HANDOFF_PROTOCOL.md` v2).
 Never approve a gate, merge, push, run paid calls, or write a Student decision.
 
+Evidence images (decisions #201 and #202; `docs/final/orchestration/EVIDENCE_STORAGE.md`).
+Never commit an image file (`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.pal`, `.dat`) as evidence:
+`tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` fails on
+any tracked .png/.pal/.dat/.bmp/.gif outside the manifests (`EVIDENCE_STORAGE.md` also bars .jpg). Screenshots are still welcome as
+evidence. Keep each one outside git (`../shadow_masque_evidence_images/<TASK-ID>/`)
+and commit a text note with its file name, SHA-256, pixel size, what it shows and
+the commit it was taken at, plus one line in
+`docs/final/orchestration/evidence-artifacts.tsv`. Before you commit, check that
+`git diff --name-only --diff-filter=A <base>..HEAD` lists no image file.
+
 Done when every acceptance criterion has a met/not-met row with evidence and
 your tests and report are committed. Your final message gives the branch, the
 sha, the report path and the verdict line.
diff --git a/docs/final/orchestration/agents/qa.md b/docs/final/orchestration/agents/qa.md
--- a/docs/final/orchestration/agents/qa.md
+++ b/docs/final/orchestration/agents/qa.md
@@ -41,7 +41,10 @@ You are **not** the orchestrator. Do not dispatch work or spawn agents.
   brief's permitted paths.
 - Check CI: `.github/workflows/`, `ci/`.
 - For the browser build, run the Playwright smoke test where it is
-  available, and save screenshots as evidence.
+  available and take screenshots as evidence, but do not commit them (image
+  rule, decisions #201 and #202): keep each outside git, and commit a text note
+  with its file name, SHA-256, pixel size, what it shows and the commit, plus a
+  line in `evidence-artifacts.tsv` (`../EVIDENCE_STORAGE.md`).
 - A test that would still pass with the feature removed is a finding.
 
 ## 3. Write tests, not fixes
@@ -82,7 +85,8 @@ branch, the sha, the report path and the verdict line.
 ## Never
 
 Approve a gate, merge, push, make paid model calls, write a Student
-decision, or edit the rules reviewer's or a skill's findings.
+decision, edit the rules reviewer's or a skill's findings, or commit an image
+file (`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.pal`, `.dat`) as evidence.
 
 ## Audit mode (read-only briefs)
```

(A note on the check command: the auditor's draft used `git ls-files '*.png'`, which would list the 46 tracked art files under `assets/generated/`. I replaced it with the added-files diff, which lists only what this branch adds.) [INFERRED — confirm.]

Official `agent-team/roles/qa.md`, Instructions, line 135 (the boundary sentence on line 142 stays untouched; the tool requires it). Apply with Saad's one approved official push, then `python -m team render` and commit what it writes (README line 52; I have not run it):

```diff
--- a/agent-team/roles/qa.md
+++ b/agent-team/roles/qa.md
@@ -135 +135 @@
-For a browser game, write and run Playwright tests that play the core loop and save screenshots as evidence. For any other game, a scripted episode runs through the player interface the way a player would, and its transcript is the evidence.
+For a browser game, write and run Playwright tests that play the core loop and take screenshots as evidence, but do not commit the screenshots: our repository's image rule fails any tracked image outside the manifests (`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.pal`, `.dat`), so keep each screenshot outside git and commit a text note with its file name, SHA-256, pixel size, what it showed and the commit it was taken at. For any other game, a scripted episode runs through the player interface the way a player would, and its transcript is the evidence.
```

### 4.4 R-C rationale (first person, for the revision commit message and the course record)

> The QA instructions told QA to "save screenshots as evidence" and said nothing about where. Following them, QA committed two browser screenshots to git while checking the hosted build of T43 and T44. This repository fails its own test on any image outside the manifest, so Gate 3 failed on 3 December 2026 (full suite at 89b43cb: 1 failed, 2901 passed) and two repair cycles went to the Bug Fix Agent to remove the files. The orchestrator wrote the handoff; the weakness was in my QA instructions, which I had not changed since the agents were created. I decided in #201 to keep images out of git and in #202 that I did not want a ban on screenshot evidence. This revision changes the instruction to say both: take screenshots, keep them outside git, and commit a text note with their SHA-256. The same rule is in `EVIDENCE_STORAGE.md`. It follows two earlier revisions driven by handoffs, R-A (the QA agent's REJECT of the ARCH-2 migration, which corrected QA's routing to the Bug Fix Agent) and R-B (the SMOKE-01 smoke test, which added the "commit as yourself" rule).

Sentence-level [INFERRED — confirm]: "which I had not changed since the agents were created" (true by `git log`: the QA files were last edited 2026-12-02 and 2026-12-05 for other reasons); "the weakness was in my QA instructions" is my reading of the auditor's section 5, not a quote of yours.

### 4.5 How effectiveness can be shown

- Before the revision exists nothing can be verified about it. After you approve and apply it, the check is the next QA gate under the revised file: its report lists no image file and carries a text note with a SHA-256.
- What can already be said (not a verification of the revision): between the PNG defect (76b18b8, 2026-12-03 03:17:28) and 4f55349, I checked the 80 local `gate/*` branches whose tip is later than 76b18b8. Diffing each against its merge-base with main for added `.png`, `.gif`, `.bmp`, `.jpg`, `.pal` or `.dat` files found none. That is evidence the rule, applied through the orchestrator's QA briefs and `EVIDENCE_STORAGE.md`, has held since 3 December. It is not evidence that the QA instruction works, because the instruction was never changed. [INFERRED — confirm that the branch name pattern `gate/*` covers every QA gate; art branches and others are not covered.]
- The enforcement that exists today: `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` (lines 222-239; allows only manifest images). `evidence-artifacts.tsv` lists the externalised images.
- Optional, needs your approval for any existing-test edit (none proposed): a new QA-side test that fails if `docs/final/orchestration/evidence/` tracks an image.

---

## 5. Coverage map and companion

### DRAFT — for Saad's approval; not a decision.

The coverage map `agent-team/coverage-map.md` is generated by `python -m team render` from `roles/*.md` and `other-roles.md`; it cannot be hand-edited (CI diffs it). The editable source lines are in `other-roles.md`. The tool counts agents under eight fixed ids; it can represent the ML Agent (under `bi`) and cannot represent the Bug Fix Agent (`G4-PKG-r1` section 1). I have not run `validate` or `render`.

### 5.1 Source lines for official `agent-team/other-roles.md`

Replace the `bi` and `release` entries. Today they read `bi: student` ("We can consider establishing a formal BI agent for G4...") and `release: student`.

```
- bi: agent .claude/agents/ml-agent.md
  — The ML Agent ("ml-agent"), registered here by path because the course tool has no other slot. It is not a business-intelligence analyst. It implements PPO, observation encoding, rewards, exploration, opponent sampling and training configuration, keeps the ML improvement backlog, and writes tests and code only on ml/<task> branches. It never starts a training run I have not named, never reads held-out data or H7, and does not claim performance. I oversee playtest analysis myself, supported by the Evaluation Specialist and the Telemetry Analyst (native agents, not registered here).
- release: student
  — I retain authority over merges, deployment, release approval and course submissions, with technical assistance from the production agents. The Bug Fix Agent is a distinct production agent and is not a release manager; see agent-team/external-agents.md.
```

Expected effect on the generated map (by reading the tool source, not by a run): the `bi` row shows `agent .claude/agents/ml-agent.md` with `n/a` for purpose, tools, writes and outputs; "Agents: 3 of 3 by G4, Origin notes: 1 of 1 by G4"; the `release` row stays `student`. The generated map and board will not show the Bug Fix Agent, and cannot show the ML Agent's real responsibilities. Those are in the continuation lines and the companion file below.

### 5.2 Companion `agent-team/external-agents.md` (hand-written, not read by the tool)

```markdown
# Production agents outside the course tool's eight roles

**Limitation (read first).** `python -m team` records an agent only under one of eight fixed
role ids and renders a coverage-map row, a board entry and a count from them alone. It has no
field for a specialised agent that matches none of those roles, and it rejects handoff notes
that name one. Shadow Masque directs two such agents: the ML Agent, which we register under
`bi` by path (nominal; it is not a BI analyst), and the Bug Fix Agent, for which no id is
accurate and which we do not file under `release` because it does not own release. The Bug Fix
Agent is therefore absent from `coverage-map.md`, `team.json` and `board.html`, and the tool's
count is three agents (Tech Lead, QA, ML Agent), not four. We did not modify the validator or
any generated file. We did not exclude the Bug Fix Agent from our G4 evidence: its definition,
origin note, responsibilities and handoff evidence are below and in
`agent-team/external-agents/`, and the development repository's
`docs/final/orchestration/PRODUCTION_AGENTS.md` lists every agent we direct.

## Agents and responsibilities (what each really does)

| Agent | Course id | Counted by the tool | Does | Never | Definition | Origin note |
| --- | --- | --- | --- | --- | --- | --- |
| Tech Lead | `tech` | yes (role file) | Engine, gameplay mechanics, baselines, interfaces, server/web/render, infrastructure; commits its own report | `agents/rl/**`, training, QA-reported repairs, approving its own work | `roles/tech.md`; `.claude/agents/tech-lead.md` | starter role |
| QA | `qa` | yes (role file) | Independent verification; tests and reports; defect handoffs on REJECT | production code, existing tests, approving a gate, committing image files (after R-C) | `roles/qa.md`; `.claude/agents/qa.md` | starter role |
| ML Agent | `bi` (nominal) | yes (by path) | PPO, encoder, rewards, opponent sampling, training configuration, ML backlog | training without my approval of the exact run, held-out sets or H7, the observation or action contract, trap-placement actions (#191) | `.claude/agents/ml-agent.md` | `handoffs/2026-12-1X-student-to-bi.md` |
| Bug Fix Agent | none | **no** | One targeted repair per QA or Gate 2 defect, with regression coverage, returned to QA | features, redesign, acceptance changes, editing or weakening tests, self-approval, merging; more than two cycles per defect | `.claude/agents/bug-fix.md` | `external-agents/2026-12-1X-student-to-bug-fix.md` |
| Evaluation Specialist | none | no | Gate 2: methodology, claims, hidden information, baselines, held-out discipline | training, merging, deciding | `.claude/agents/evaluation-specialist.md` | none; I have not claimed it as a production agent |
| Telemetry Analyst | none | no | Counts facts from playtest logs, read-only | interpretation (mine) | `.claude/agents/telemetry-analyst.md` | none |
| Requirements Auditor | none | no | Temporary, read-only compliance audits | any change | `.claude/agents/requirements-auditor.md` | none; temporary |
| Production Orchestrator | none | no | Routes work, verifies, records; my execution layer, not a course role | implementing, closing my decisions, merging | `.claude/agents/orchestrator.md` | none |

I keep producer, design, art and release (and my oversight of evaluation and playtest analysis) as
my own lines. The in-game PPO rival (`agents/rl/`) is a game component, not a production agent.

## Chain and handoff evidence

| Handoff | File | Commit | Branch | My decision |
| --- | --- | --- | --- | --- |
| H1 tech -> qa | `reports/T43-tech-lead.md` (also in `handoffs/` as a `tech`->`qa` note) | da00e71 | task/T43 | section 3.2 of the packet, as I sign it |
| H2 qa -> bug-fix | `reports/T43-qa-defects.md`, `T43-qa.md` | 91aaa92 | gate/T43-qa | same |
| H3 bug-fix -> qa | `reports/T43-c1-bug-fix.md` | a518c71 | fix/T43-c1 | same |
| H4 qa -> orchestrator | `reports/T43-c1-qa.md` | ec1267c | gate/T43-c1-qa | same |
```

(The H2 and H3 front matter says `from: qa to: bug-fix` and `from: bug-fix to: qa` in the development repository. That is accurate and is what the tool would reject, so those notes are not copied into `handoffs/`.)

### 5.3 Where `PRODUCTION_AGENTS.md` comes from

The development-repository inventory is drafted in `G4-PKG-r1` section 4.1 (12 rows). The orchestrator commits it to main. I did not duplicate it here; the table above is its team-facing subset.

---

## 6. D. Other voiced sections

### DRAFT — for Saad's approval; not a decision.

### 6.1 Scope and release trade-offs (first person)

Each row names the decision, what we gave up, and where the document says so. "Gap" means the file named does not yet say it, per `G4-AUDIT-2` @ 9a3bbaf.

| # | Trade-off | Decision | What we gave up | Disclosed in | Gap |
| --- | --- | --- | --- | --- | --- |
| 1 | Online play replaces local split screen | 2026-11-16 (docs branch `final/agent-setup-online`; row not read by me) | local split-screen two-player | GDD | none known |
| 2 | Human seats see a wider, scrolling view than the AI's 4-column sight | #240, #241 ("Approve, humans only (Recommended)"), #242 (wall asymmetry: "O1: accept + document (Recommended)"), #246 (R-V48 wording: 916 of 5,196 = 17.6% of enumerated non-wall cell pairs, not observed gameplay frequency) | symmetric vision between a human and the AI | scroll GDD | G4 block missing |
| 3 | Humans see the opponent's hearts; the AI does not | #227 ("humans gain a small information edge over TR-2, accepted") | informational parity | RULE_SOURCE_MAP | check |
| 4 | Shipped AI is TR-3, chosen by exception, not TR-2 | #300, #302, #303, #306 | the two frozen criteria TR-3 failed (6.3) | none yet | **yes**: the two statements of "the AI rival" disagree across documents (`G4-AUDIT-2` section 5.1) |
| 5 | No held-out (H7) evidence for TR-2 or TR-3; selection on development evidence; one training seed | #300 ("no further ... H7 execution ... without explicit approval"), TR3-EVAL | an unseen-start claim | TR3-EVAL | the GDD must say it |
| 6 | No paid `--live` smoke on record; "fuller live suite" means the local deterministic plus PPO suite | #8 (under $1, smoke only), #146 | evidence of live-model behaviour | REVIEW_LOG only | whether this satisfies the course line is yours and staff's |
| 7 | PPO action interface not expanded to place traps | #191 | an AI that rigs traps through the policy | `ml-agent.md` | I did not verify what the shipped rival does with `RIG_TRAP`; GDD must say |
| 8 | Rule changes after the TR-2 training (lethal spikes, 2-heart guards, 25% disarm, thrown swords, gate stop) | #248 to #264, #267 to #283 | TR-2 was trained on older rules; re-evaluated | RULE_SOURCE_MAP | GDD block |
| 9 | Dive-kick art outstanding | #288, #289, #290-RC4.3; #304: "I'm working on the dive kick right now" | the final art for one move | none | decision pending (6.6) |
| 10 | Team tool cannot count the Bug Fix Agent | #218 | one counted agent | companion (5.2) | not yet placed in the official repository |
| 11 | Browser/Pyodide latency not measured; no real two-player online duel against the TR-3 server | `G4-AUDIT-2` known limits; QA c608b65 | latency and two-human evidence | none | state in README |
| 12 | Duel length 5 minutes (3,600 frames) | #5 | longer duels; time-up draws are a known weakness (6.2) | GDD | none |

Draft first-person framing for the GDD "Changes since the last gate" block (to be supplied to G4-DOCS): "Between G2/G3 and G4 I made the following scope trade-offs, each recorded with its decision number above. I chose a playable, reliable build over further ML optimisation (decision #216: 'Prioritize a playable, enjoyable and reliable final game over further ML optimization or unnecessary infrastructure')." The #216 quote is verbatim. The rest is drafted. [INFERRED — confirm.]

### 6.2 Accepted defects and limitations, and their consequences

Each is a defect or weakness I knew of at release time. "Consequence" is my draft for you to confirm.

| Item | Evidence | Decision | Consequence for a player or grader [INFERRED — confirm] |
| --- | --- | --- | --- |
| TR-3 rarely finds a lurker and times out against it | TR3-EVAL: C5 186 time-ups of 704 (cap 71); lurk cells 114; TR3-FT-RESULT-EVAL 180 | #300 (recorded summary, row #300: time-ups are a significant known weakness, esp. vs lurk) | some duels end in `draw:time_up` with no fight; the player is not told why |
| Avoidance-oriented rival behaviour | P02, `PLAYTEST-P02-2026-12-11.md` section 5 | #307: "Accept with monitoring"; his section 6: "excessive avoidance could negatively affect match pacing. This remains a balance risk to monitor alongside the existing evaluation results." | pacing risk; no change made |
| TR-2's spike weakness (policy walks into spikes) | #264 item 2 | "Accept and disclose the weakness. Do not add hardcoded movement restrictions, change the observation contract or retrain at this stage." | the AI can die on spikes; this is disclosed, not fixed |
| Humans see more than the AI | #241, #242, #245 | accepted and disclosed | human-versus-AI results are not symmetric |
| Weapon specialist loses its sword in some throws (D1-c) | REVIEW_LOG 2026-12-03 T44 Gate 3 ("Known limit D1-c") | #203: "Keep the currently accepted weapon specialist unchanged for the first training iteration." | a scripted opponent, not the shipped rival |
| Disguise specialist's diversity is narrow (distinct on 8 of 31 starts) | REVIEW_LOG T43 Gate 2/3 | #194 (diversity, not dominance) | none for the shipped rival |
| Engine seed does not vary some arena-duel traces | REVIEW_LOG T43 Gate 3 note; #200 | "Proposal only" | some sweep results are not independent |
| Dive-kick art not final | #290-RC4.3 | Saad's own session (#304) | the move is playable with the old art if not delivered |
| No H7, no paid live run | 6.1 rows 5 and 6 | #300, #8 | claims limited to development evidence |
| 6 Linux-only golden-digest test failures (M3) | fixed: CI-T-c1 927c02a, hosted CI green on PR #48 (REVIEW_LOG 2026-12-05) | n/a | resolved; listed for completeness |

### 6.3 TR-3 exception statement (draft wording; never "passed")

Facts, from `gate/TR3-EVAL` f511ea5 (`reports/TR3-EVAL.md`, `evaluation/results/TR3-EVAL/criteria_values.json`, `judge.json`), weights SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, code 73ce79a, frozen protocol, one training seed, development starts only:

| Criterion | Threshold (frozen) | TR-3 | Control (TR-2, RC4 rules) | Result |
| --- | --- | --- | --- | --- |
| C1 in-sample wins, greedy, 256 games | >= 148 | **146** (Wilson 0.509 to 0.629) | 116 | FAIL, two wins short |
| C5 time-up draws, greedy, 704 games | <= 71 | **186** | 36 | FAIL |
| C2, C3, C4, C6, C7, C8, C9 | as frozen | pass | | PASS |

Your decision, as recorded. Quoted from you in row #300: "Select Option 2: TR-3 as the intended shipping policy through an explicitly documented exception, subject to external playtest acceptance." Integrity conditions in the same row (recorded summary, row #300, not your quoted words except the first): "Preserve all nine original thresholds"; record TR-3 and TR-3-FT as failed evaluations (7 of 9 passed); no retroactive threshold change, never describe TR-3 as passed; document as an explicit student-directed exception. #302: "Play test works and I approve, we can finalize this as our AI trained rival". #303: playtests as a safeguard, TR-3 final unless P02/P03 show significant non-engagement or another substantive weakness under #235 (recorded summary, row #303). #306: TR-3 default, TR-2 stays fallback ("new manifest hash, QA and Gate 2"). #307: P02 did not trigger the safeguard.

Draft statement for the GDD, CONFIGURATION, README and recording (first person):

> The AI rival is TR-3, a PPO policy I trained. TR-3 did not meet the frozen acceptance criteria. It failed two of nine: C1 (146 wins of 256 against a threshold of 148) and C5 (186 time-up draws of 704 against a cap of 71), and I did not change any threshold. I chose to ship it anyway, by an explicit exception I recorded in decision #300, because it beat TR-2 on losses, sword combat, spike avoidance and guard interactions, and the fine-tune I tried (TR-3-FT) did not improve it. Its known weakness is that it rarely finds a lurking opponent, so some duels end in a time-up draw. TR-2 passed its criteria earlier and stays as the immutable fallback. All results are on development starts and one training seed; there is no held-out (H7) evidence for TR-3. One external player (P02) beat TR-3 after several attempts and found it challenging and fun (section 6.4).

Checks before this is used: (a) it must not appear in any document until TR3-DEFAULT passes its gates (#306); until then the build ships TR-2 by default and TR-3 only with `SM_RIVAL=tr3` (`G4-AUDIT-2` section 5.1, `reports/P02-TR3-BUILD.md`); (b) "beat TR-2 on losses ... guard interactions" is #300's rationale in your words; the TR3-EVAL numbers behind "losses" are 61 losses of 704 against 323, and I did not re-verify the others [INFERRED — confirm]; (c) "TR-2 passed its criteria earlier" is not verified by me; the control row above shows TR-2's numbers under the same frozen protocol on C1 (116) and C5 (36), where it also did not reach C1's threshold of 148. Strike that sentence unless you can cite TR-2's own acceptance record.

### 6.4 Release-playtest record (P02), from your own record only

Source: `docs/final/orchestration/PLAYTEST-P02-2026-12-11.md` (decision #307, verbatim; main 619b256). I have not edited or paraphrased his interpretation. This section only maps it to the LOG and lists what is missing.

What the record says, for LOG sections 3 and 4 (counted facts, quoted): Date December 11, 2026; Milestone "Post-Alpha release playtest"; Participant "P02 — external player, a friend of the developer"; Build "TR-3 playtest build"; Consent "Participant consented to the documentation of anonymized playtest observations." Observations, in his order: died to environmental spikes early; defeated a guard once familiar with combat; unable to defeat the TR-3 rival "during their first few attempts"; adapted by throwing swords and repositioning; "eventually defeated the TR-3 rival." Triage rows 1 to 4 and "No reproducible software defects were identified during this session."

For LOG section 2 (build) the record does not give the full commit, weights hash, launch command, seeds or time limit. Per #301 the build prepared for P02 was `e7a3145` with weights `7723bcee...7ab`, launched `SM_RIVAL=tr3 uv run --frozen --extra online python -m server --host 127.0.0.1 --port 8791 --rival ai --playtest --neutral`. Whether that is what ran on 11 December: no record found. Fill-in frame for you (do not guess):

| LOG field | Value |
| --- | --- |
| Session id and date | P02, 2026-12-11 (from his record) |
| Build commit (full sha) | [Saad: confirm e7a3145 or other] |
| Weights SHA-256 | [Saad: confirm 7723bcee...7ab] |
| Launch command, time limit, seeds, player start | [Saad] |
| Consent option read (a or b), who read it, time | his record says consent to anonymised observations; option a/b [Saad] |
| Telemetry file saved | [Saad] |
| Rounds played and outcomes | his record gives the arc, not round counts [Saad] |
| Questionnaire R1 to R5, E-part | not in his record [Saad, or "not collected"] |
| Observer notes under #300/#301 (encounter frequency, time to first encounter, pursuit, non-engagement, stalling) | his record has only the avoidance finding; [Saad, or "not recorded"] |

Distinct external players across G2 to G4: P01 (2026-11-27, XGJT) and P02 (2026-12-11), if you confirm P02 was external under the protocol (PROTOCOL section 1: not you, not on the project, not an agent). He is "a friend of the developer", which the protocol does not exclude by itself [INFERRED — confirm]. P03: no record found of a session.

What the course asks for that this file does not give: "triage findings and verify fixes" (FINAL_REQUIREMENTS line 62). His record says no fix was requested, so there is no verified fix from P02 to log in LOG section 8, and the revised-encounter external test with a finding linked to a fix (`G4-AUDIT-2` row 6, line 156) is not met by P02 alone; the RC4/RC5 playtests are yours, not external. Say so in LOG section 7 and 8 as "no change" and do not manufacture a link. LOG section 6 interpretation: his record's sections 4 and 6 are the text; copy them unchanged with the date.

### 6.5 Gold approval request

Gold (#140): "playable end to end with deterministic fallback, replay instructions and an archived runnable release; final GDD and Configuration update; Gold recording submitted." Official G4 recording deadline: Monday 14 December 2026, 11:59 p.m. (#215). `G4-AUDIT-2` @ 9a3bbaf is the evidence.

Draft request wording: "I ask Saad to approve Gold only if every row marked required below is met on one named commit, and to say which commit." This draft is not an approval and does not say Gold is approved. Status as of reading:

| Gold item | Status per evidence | Needs from Saad |
| --- | --- | --- |
| Graded build chosen and on the route (#306: merge scroll -> main, then one approved official push) | scroll f3fe8e1 is on neither `main` nor official 939a445 | merge approval; official push approval |
| TR-3 as default (#306) | task/TR3-DEFAULT in progress; needs new manifest hash, QA, Gate 2 | gate results, then your approval |
| Deterministic fallback demonstrated | fallback taxonomy is G4-DOCS | approve the one statement |
| Replay instructions | README lacks a replay command and a TR-3 line | G4-DOCS |
| Archived runnable release | none (no tag; `game.zip` only) | a tag decision |
| Final dated GDD and Configuration | stale (2026-11-26 on main) | G4-DOCS; your wording approval |
| Three production agents, origin notes, chain, revision, Student decisions | drafted here | sign each (section 7) |
| Revised-encounter and release playtests | P02 record exists; P03 none | confirm; decide if one external player suffices for you |
| Fuller live suite within budget | local deterministic + PPO suite; no paid call | your reading of #146 |
| Official CI green on the official push | nothing official is green for G4 content yet | one approved push, then record the run id |
| G4 recording 3 to 5 minutes; three Braintrust replies | yours | yours |

### 6.6 Hold conditions (proposed; you decide which are holds)

Hold Gold, and do not tag or submit, if any of these is true on the commit you would name:

1. The graded build is not one named commit that is on `main` (or whatever route you approve) with the full suite run clean on it in a clean worktree, real result line copied (not a clean main checkout: local git-ignored playtest traces made the main checkout fail 50 tests on 2026-12-12, STATUS).
2. The default rival is stated two ways anywhere in the docs, or TR3-DEFAULT has not passed QA and Gate 2.
3. Any document, the README or the recording says TR-3 "passed" its criteria, or hides the C1 and C5 failures.
4. The Gate 2 verdict on the graded build is REJECT, or any hidden-information, seat-isolation or determinism test fails.
5. The origin notes, the T43 Student decisions and the R-C rationale are unsigned by you, or R-C is applied with a backdated commit.
6. Official `python -m team validate` or `render` reports an error (errors start 2026-12-17; warnings are mandatory G4 items under #215).
7. A claim of paid live evidence, H7 evidence, or an unseen-start result appears with no run on record.
8. The dive-kick art question (#290-RC4.3) is unresolved and the build still advertises the move [your call].
9. No LOG record exists for the P02 session (build, consent, observations) before its interpretation.
10. Time: after 2026-12-14 23:59 ET there is nothing to hold; before it, a hold means a documented date for resubmission.

---

## 7. Approvals needed

### DRAFT — for Saad's approval; not a decision.

One table. "Recommendation" is mine, as the drafter; it is not binding and none of these is approved by appearing here.

| # | Item | Evidence | Recommendation |
| --- | --- | --- | --- |
| 1 | Bug Fix origin note text and which two links (#62/#63 + #93, or T41/T20) | 2.1; `DECISIONS-2026-11-24.md`; `audit/AUD-ROLES` section 4.1 | Edit and sign. Prefer T41 and T20 for the QA-caused claim; keep #62/#63 |
| 2 | ML Agent origin note text and two links | 2.2; ML-1, ML-2 (`G4-AUDIT-2` section 4) | Edit and sign. Keep the stated limit that ML-1/ML-2 show competition for one agent, not retraining delay |
| 3 | Student decisions on H1 to H4 of T43 | 3.2; #194, #202, #218 | Edit and sign; strike each [INFERRED] sentence you cannot confirm |
| 4 | Apply R-C to the two development QA files (and its date) | 4.1, 4.3; saved diff `drafts/G4-RC-qa-image-rule.diff`; #201, #202, #218 | Approve; apply on the day, dated that day, with R-A and R-B cited |
| 5 | Whether to also fix the stale `agents/qa.md:55-56` routing sentence | 4.2 | Separate commit if yes |
| 6 | R-C line 135 edit to the official `roles/qa.md` and the render | 4.3 | Include in the one official push |
| 7 | `bi` and `release` lines for official `other-roles.md` | 5.1; #218 | Approve wording |
| 8 | Companion `external-agents.md` with the limitation statement | 5.2; #218 ("document that limitation explicitly") | Approve and place with the origin notes |
| 9 | Run `python -m team validate` and `render` in a scratch clone before any official push | 5; `G4-PKG-r1` section 2 (source-read only) | Approve a dry run |
| 10 | Scope trade-offs (6.1) and accepted-defect consequences (6.2) as first-person text for the GDD | 6.1, 6.2; decisions named per row | Edit and approve; strike unconfirmed rows |
| 11 | TR-3 exception statement (6.3), with its two conditions (a) not before TR3-DEFAULT passes, (b) strike the "TR-2 passed earlier" sentence unless sourced | `gate/TR3-EVAL` f511ea5; #300, #302, #303, #306, #307 | Approve with those two edits |
| 12 | P02 mapping into LOG and the fill-in table (6.4); whether P02 counts as an external player; P03 status | `PLAYTEST-P02-2026-12-11.md`; PROTOCOL section 1 | Fill the blanks; copy his sections 4 and 6 unchanged |
| 13 | Gold approval request and Hold list (6.5, 6.6) | `G4-AUDIT-2` @ 9a3bbaf | Choose which holds are blocking; decide only on a named commit |
| 14 | Merge scroll -> main; the one official push; any tag | #306 route; #305 (explicitly not authorised until you approve) | Hold until items 10 to 13 are settled |
| 15 | Dive-kick art: hold or ship with old art (#290-RC4.3) | #288, #289, #304 | Your call; it is not a code defect |
| 16 | Production-agent inventory `PRODUCTION_AGENTS.md` on main, including whether Evaluation Specialist and Telemetry Analyst are claimed | `G4-PKG-r1` section 4.1 | Commit; leave the two unclaimed unless you say otherwise |

---

## 8. Not verified

- I ran no test, no `python -m team` command, no paid call and no training. I did not run the full suite (documentation only); see my report for the scope check.
- Official-tool behaviour (validate, render) is source-read by the auditor at 939a445, not run; the official repository could have moved after 939a445 (the latest official commit I saw).
- I did not read the transcripts or any session record of what you read at the time; every "no record found" is about committed files.
- The 80-branch image check used `gate/*` names and merge-bases with main; it does not cover other branch families.
- #62/#63 and #93 line numbers are from the auditor (checked at the shas given); I re-read the row text on main but not the line numbers.
- The ML-2 effect (retraining delayed) and T18-fix1's displaced work are not shown by the record.
- Decision rows #264 and #290 carry a date that sits oddly beside their numbers in the file (as recorded); I quoted the text, not the dates.
