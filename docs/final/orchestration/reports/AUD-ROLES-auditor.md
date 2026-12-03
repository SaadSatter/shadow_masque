---
handoff_id: HO-AUD-ROLES-requirements-auditor
task_id: AUD-ROLES
date: 2026-12-02 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/AUD-ROLES.md@fb9a410; proposals/ARCH-2-agents-and-plan.md@b4f1d12 (section 8); COURSE_ROLE_MAP.md@fb9a410; inputs/FINAL_REQUIREMENTS.md@fb9a410; DECISIONS-2026-11-28.md@fb9a410 (#187-#192); agents/{ml-agent,bug-fix}.md@origin/orch/ARCH-2 (9d50736, read only)
source_branch: audit/AUD-ROLES
source_commit: fb9a410 (base; this report's own commit is the branch tip)
reviewed_commit: n/a
verdict: n/a
---

# AUD-ROLES: friction evidence for ML Agent and Bug Fix as formal course roles

Status: done. Read-only audit. No test suite run (not asked). No paid call, no training, nothing pushed to the official repository. The official repository was read with `gh api` (signed in; verified readable).

**What this report does not do.** It does not write any "Why this agent" text and does not say whether the evidence justifies a role. That is Saad's call. Sections 4 to 6 are **DRAFTS for Saad** and contain links only.

## 1. Result in one screen

- **Bug Fix:** specific, dated, linkable repair chains exist on `main`. The strongest are T41 (fix2 to fix5, 2026-12-01 to 12-02) and T20 (fix1, fix2, 2026-11-25). Each shows a defect found by QA or Gate 2 returned to the Tech Lead for another round, and T41's chain stood between the Gate 2 pass and the T42 seal. No direct evidence of "context lost across repair rounds" was found, so none is claimed.
- **ML Agent:** two strong instances exist: the T07 PPO stack, corrected at Gate 1 and Gate 2 before training (2026-11-23/24), and the T28 retraining proposal, corrected twice at Gate 2 (2026-11-30). Both were written by the Tech Lead. T09 is an outcome, not process friction, and is not counted.
- **ARCH-2 section 8 contains link errors** (section 3). Several named commits are orchestration briefs or an import commit, not the work they are cited for, and "80 `-fix` branches" overstates implementer repair rounds (31 are `task/` branches). Use the corrected links below, not the proposal's.
- **A structural problem the proposal does not mention (section 2):** the course tool only knows eight role ids. `ml` and `bugfix` are not among them, and `validate` rejects a role file with another id. Registration needs a decision by Saad before any origin note is filed.
- All evidence below predates the first commit of both native agents (`9d50736`, 2026-12-02 21:18 -0500, on `origin/orch/ARCH-2`, not on `main`). The latest instance used (T41-fix5, 58b6115) is 2026-12-02 19:49 -0500.

## 2. Course facts that constrain the roles (official repository, read-only, 2026-12-02)

| Fact | Source |
| --- | --- |
| Role ids are `producer, design, tech, art, narrative, qa, bi, release`. `python -m team add <role>` rejects anything else ("Unknown role ... Choose one of ..."). | `team/workspace.py` lines 11 and 65-66 |
| A file `agent-team/roles/<id>.md` whose id is not one of those eight is a validation **error** ("id '<x>' is not a role id"). | `team/validate.py` lines 137-138 |
| An agent built outside the tool counts only through `other-roles.md`, as `- <role id>: agent <path>`, where the id must be one of the eight. A line with any other id is a warning and is skipped, so it is not counted. | `team/validate.py` lines 165-195; `team/README.md` "Roles you handle another way" |
| An origin note counts only if its `to:` is an added role or an `agent <path>` line; otherwise "origin note for '<to>', which is not an added role". It needs two links in "Why this agent"; missing items are warnings until 2026-12-05 and errors after. | `team/validate.py` lines 215-235; `team/README.md` header |
| Origin-note sections: `## Why this agent`, `## Use`, `## Produce`, `## Accepted when`, `## Evidence`, `## Student decision`; front matter `from: student`, `to`, `kind: origin`, `column`, `date`. | `team/defaults/origin-template.md` |
| Existing agents can count with a retrospective note and predating evidence. | `inputs/FINAL_REQUIREMENTS.md` section 4 |
| The official `agent-team/other-roles.md` currently has `bi: student` and `release: student`. Only `roles/qa.md` and `roles/tech.md` exist. Handoffs on file: `2026-11-24-qa-to-tech.md`, `2026-11-24-qa-eval-to-tech-T18.md`. | `gh api .../contents/agent-team` |
| `COURSE_ROLE_MAP.md`@fb9a410 (written 2026-11-24) says the third role "comes only from real friction" and the orchestrator does not choose one; it lists Design, Art, Evaluation/live and Release/provenance friction as candidates, not ML or Bug Fix. | `COURSE_ROLE_MAP.md` |

**Registration options (Saad decides; not recommended here):**
1. Register a native agent under the nearest course id with `other-roles.md` `agent <path>` (for example `bi` for evaluation-adjacent work, or `release` for corrective patches, whose course lane already says "prepare any corrective patch"). Neither fit is exact: ML Agent writes training code and Bug Fix writes production code, while the course `bi` role says "You do not edit game code". The origin note's `to:` would then be that course id.
2. Ask course staff whether a custom role id is allowed; today it is a validation error, not just a warning.
3. Keep both as native-only agents, not counted toward the G4 three, and rely on `tech` + `qa` + one other. `COURSE_ROLE_MAP.md` already treats native-only agents this way.

I did not verify whether the course staff would accept option 2. Not verified.

## 3. Verification of ARCH-2 section 8 (every link checked against `git`)

| ARCH-2 section 8 claim | Check | Result |
| --- | --- | --- |
| "80 remote branches carry a `-fix` suffix" | `git branch -r \| grep -c -- -fix` = 80 | True as a count, but 31 are `origin/task/*-fix*`, 44 are `origin/gate/*-fix*` (QA and Eval gate branches), 5 are `eval/`, `int/`, `orch/wip-`. Implementer repair rounds are about 31. **Branch counts are not used as evidence below.** |
| T41-fix4 brief d86a298, 2026-12-02, Gate 2 F1 ledger key case, `reports/T41-fix3-eval.md`@b292680 | commits and file read | Correct. F1 is the ledger key taken as the raw `--sha256` string. |
| T41-fix5 brief a0d83c3, 2026-12-02, QA-F1/F2, `reports/T41-fix4-qa.md`@4f05678 | read | Correct. QA-F1 `git diff` rename hole; QA-F2 `--test-paths` turns the frozen check off. |
| T41-fix3 brief 2e594b3, 2026-12-01, QA-F1 refusal record blocks retry, `reports/T41-fix2-qa.md`@78db706 | read | Correct. |
| T08-fix2-fix1 (2026-11-25), T22-fix2, T20-fix2, T04-fix3, T10a-fix2 | tech-lead reports read | Each exists and was dated 2026-11-24 or 11-25. T10a-fix2 is a GDD relabelling, not a defect repair; do not use it. |
| "T07 PPO stack (391089f, 2026-11-24)" | `git log 391089f` | **Wrong.** 391089f is "docs: import orchestration records from orch/preview 87606b9, unchanged" (2026-11-24). The PPO stack is `1e34cf2` "feat: PPO rival encoder, stdlib inference, numpy trainer and docs (T07)", **2026-11-23**. |
| "T07-fix1 ... (e51dd12, 2026-11-24)" | read | e51dd12 is the orchestration commit holding the brief (decisions #42-#45). Work is `fa0c840`, report `2c9915f` (2026-11-24). |
| "T16 'PPO pre-training polish' (c401200)" | read | Title is right (`tasks/T16.md`), but c401200 is an orchestration commit (Gate 3 note plus the T16 brief). Work `9024ef8`, report `7519820`. |
| "T17 (63ff5ea)" | read | 63ff5ea is an orchestration commit (decisions #48-#51, T13-fix1 and T17 briefs). T17 work `54308c0`, report `bb773ea`. |
| "T28 retraining plan by the Tech Lead (`reports/T28-tech-lead.md`@038789a, 2026-11-29)" | read | **Misattributed.** `reports/T28-tech-lead.md`@038789a (2026-11-30) is the 30-column world window task: "partial", "215 existing tests fail". It is gameplay work, not the retraining plan. The retraining proposal is `proposals/T28-retrain.md`, amended in `reports/T28-fix4-prop-tech-lead.md`@0e63b4a. |
| "Gate 2 found three must-fixes (`reports/T28-fix4-eval.md`@31522d7, 2026-11-30), then five more (`reports/T28-fix4-prop-eval.md`@263ed10)" | read | Correct in substance: items 1 to 3 are "to fix before approval", 4 to 8 "to fold in"; the re-review lists five `[must-fix in step 0]` (items 1, 2, 4, 5, 7). Some of the five carry earlier items forward, so "five more" is not five new defects. |
| "T41 encoder change (`reports/T41-tech-lead.md`@1b3c44d, 2026-12-01)" | read | Commit date is 2026-11-30; the report header says 2026-12-01. Use "2026-11-30 (commit) / 2026-12-01 (header)". |
| "T09 held-out 13 W 2 D 1 L, bar not met (`evaluation/RESULTS-T09.md`)" | read | Path is `docs/final/evaluation/RESULTS-T09.md`. Result correct; pre-registered verdict "NOT SUPPORTED" (bar 14 of 16). It is an outcome, not production friction. |

## 4. Friction instances found

Rule applied: each row is a thing that happened on record, with link, date, the role it supports, and strength. "Strong" means a defect or methodology correction is stated in a committed report and the repair is a later committed task. "Weak" means indirect, a result, or one that needs Saad's reading. Nothing is inferred beyond the cited text.

### 4.1 Bug Fix (corrective maintenance separated from feature work)

| ID | What happened | Links | Date | Strength |
| --- | --- | --- | --- | --- |
| B1 | **T41 pre-seal chain.** T41 Gate 2 ACCEPT WITH NOTES, then four sequential repair tasks, each triggered by a QA or Gate 2 finding in the previous one and each returned to the Tech Lead: fix2 (pre-seal brief), fix3 (QA-F1: a refusal record dirties the tree so a legitimate retry is refused), fix4 (Gate 2 F1: ledger key case bypass), fix5 (QA-F1 rename hole, QA-F2 `--test-paths` skips the frozen check on the real paths). QA wrote for fix4: fixing these "after the freeze means a new frozen commit and a rerun of this gate". Gate 3 closed at 58b6115 / b6bffa1 and only then was the T42 seal brief issued. From Gate 2 (abc5769, 2026-12-01 00:23 -0500) to Gate 3 (b6bffa1, 2026-12-02 19:50 -0500) is about 43.5 hours by commit timestamps. | `reports/T41-fix2-qa.md`@78db706; `reports/T41-fix3-eval.md`@b292680 (F1); `reports/T41-fix4-qa.md`@4f05678 (QA-F1, QA-F2); briefs e36e5de, 2e594b3, d86a298, a0d83c3; fixes 77f6611 and b93fa70 (fix5), 625a1cb and 1b009a1 (fix4); close b6bffa1 | 2026-12-01 to 2026-12-02 | **Strong** |
| B2 | **T20 telemetry chain.** QA REJECT (F1 major) at 8139bae, Eval ACCEPT WITH NOTES (boundary), `T20-fix1` ("corrective attempt 1 of 2"), QA ACCEPT WITH NOTES, then Gate 2 **REJECT** at 5700c42 (E2 and E3 counting defects), `T20-fix2` ("attempt 2 of 2"). The fix2 report says its re-check "found one more bug of the same class: `block` read 0 in schema 2". Ended ACCEPT WITH NOTES. Two full QA and two Gate 2 passes for one telemetry recorder. | `REVIEW_LOG.md` rows for T20 (2026-11-25: implementation, Gate 1 REJECT, Gate 2, fix1 brief, fix1 impl, amendments #85/#86, Gate 1, Gate 2 REJECT, fix2 brief, impl, Gate 1 ACCEPT, Gate 2); `reports/T20-qa.md`@8139bae; `reports/T20-fix1-evaluation-specialist.md`@5700c42; `reports/T20-fix2-tech-lead.md`@ed64a01 | 2026-11-25 | **Strong** |
| B3 | **T08-fix2 to T08-fix2-fix1.** Gate 2 returned F1 ("must be fixed before Gate 3"): an unrecorded policy-error count printed as 0. A further repair task was needed. The orchestrator wrote that it "authorises two test edits inside this chain" (the Tech Lead's own assertion that encoded the defect, and removing QA's strict xfail) and flagged it to Saad: the rule that repairers do not edit tests had to be waived by hand. | `REVIEW_LOG.md` T08-fix2 and T08-fix2-fix1 rows (2026-11-25); `reports/T08-fix2-evaluation-specialist.md`@71a6ed0; `reports/T08-fix2-fix1-tech-lead.md`@adcbc33 | 2026-11-25 | **Strong** for the test-edit boundary; medium for the loop |
| B4 | **T13 QA REJECT.** Two major defects (a client that stops reading freezes the shared tick loop; a socket dying during hello leaves a seat connected) plus Gate 2 EVAL-2 and EVAL-3 majors, repaired as T13-fix1 (11 rows) while T07 gates and the T17 brief were in flight. | `reports/T13-qa.md`@52ce850; `reports/T13-evaluation-specialist.md`@9a3feac; `reports/T13-fix1-tech-lead.md`@b75695f | 2026-11-24 | Medium (a clean defect handoff, but one round) |
| B5 | **T16 tests built to dodge probes.** QA noted T16 helpers (`_swallowed`, `_final_errors`) "exist to dodge two source probes", so two Gate 2 probes passed but were false; Gate 2 had to invert them. Supports a Bug Fix rule against weakening or sidestepping tests. | `REVIEW_LOG.md` T16 implementation and Gate 1 rows; `reports/T16-qa.md`@37cf95c; `reports/T16-evaluation-specialist.md`@805df2b | 2026-11-24 | Medium/weak (T16 is polish, not a defect repair) |
| B6 | **Feature work waiting on a repair.** `T05` Gate 2 found a blocking gap; the log row says "T05-fix1; T07 full training paused". | `REVIEW_LOG.md` 2026-11-23 T05 Gate 2 row (line 20); `reports/T05-fix1-*.md` | 2026-11-23 | Medium (a stated wait, one task) |
| B7 | **Context lost across repair rounds.** No committed text states this. T20-fix1 shows the same agent resumed for amendments (#85, #86) and the T41 repairs each cite the prior reports in `consumed:`, which is the opposite of lost context. | n/a | n/a | **Not evidenced. Do not claim.** |
| B8 | Branch counts (`-fix`). Per the brief, not evidence. | section 3 | n/a | Not used |

### 4.2 ML Agent (ML engineering separated from gameplay implementation)

| ID | What happened | Links | Date | Strength |
| --- | --- | --- | --- | --- |
| M1 | **T07 PPO stack built by the Tech Lead, corrected before training.** Gate 1 **REJECT** of T07 (T07-QA-1 major: parity test fixture depended on a mirror deadlock, 145 of 200 observations). Gate 2 on the same commits: **T07-E4 major for training honesty** (policy exceptions never reach the fallback count, so an encoder bug during the 85-minute run would look like a policy that likes WAIT with `fallbacks: 0`); T07-E1 (`RIG_TRAP` masked, decision for Saad before the run); T07-E2 (no held-out set frozen, so "tuning starts only" could not be shown); T07-E3 (two tuning starts will be memorised). Corrected as T07-fix1 and T16 and T17 before the approved run. | impl `1e34cf2` (2026-11-23); `reports/GATE-wave3-qa.md`@e50a846; `reports/GATE-wave3-evaluation-specialist.md`@f02314b; `tasks/T07-fix1.md`@e51dd12; `reports/T07-fix1-tech-lead.md`@2c9915f; `reports/T16-tech-lead.md`@7519820; `reports/T17-tech-lead.md`@bb773ea; `REVIEW_LOG.md` 2026-11-24 T07/T07-fix1/T16/T17 rows | 2026-11-23 to 2026-11-24 | **Strong** |
| M2 | **T28 retraining proposal, corrected at Gate 2 twice.** Gate 2 reviewed the Tech Lead's proposal and listed items 1 to 3 "to fix before approval": the H7 selection rule "does not exist for the world" (defined on six rooms); validation "does double duty" (arm choice and criterion 2 on the same data, "selection then confirmation on one set"); criterion 3 "is weak" (reference about zero, 16 duels effectively fewer trials). Items 4 to 8 followed (name the opponent mix exactly; absolute position input). The re-review then listed five `[must-fix in step 0]`, including 46 of 236 guard-post spans that straddle two rooms and the encoder-read test. | `reports/T28-fix4-eval.md`@31522d7; `reports/T28-fix4-prop-tech-lead.md`@0e63b4a; `reports/T28-fix4-prop-eval.md`@263ed10; `proposals/T28-retrain.md` | 2026-11-30 | **Strong** |
| M3 | **T41 encoder change by the Tech Lead hits an existing test.** The Tech Lead's own report lists "an existing test that now fails and may not be edited" (F1); Saad's decision #184 approved a one-word edit to `tests/test_rl_encoder.py` (`SHOWN_TOP`), made by QA. The H7 frozen rule (#182, #185) and completion floor (#183, #186) were built in the same task. | `reports/T41-tech-lead.md`@1b3c44d (header 2026-12-01, commit 2026-11-30); `DECISIONS-2026-11-28.md` #184-#186 | 2026-11-30 to 2026-12-01 | Medium |
| M4 | **T41-fix2 to fix5 are mostly H7 harness code** (`tools/eval/run_h7.py`, `evaluation/suite.py`), not training code. They support B1 more than ML. Do not cite them twice. | section 4.1 B1 | 2026-12-01 | n/a for ML |
| M5 | T09 held-out result (13 W, 2 D, 1 L; bar 14 of 16, verdict NOT SUPPORTED). It shows the policy missed a pre-registered bar. It is a performance outcome, not an instance of a repeated command, correction or slow step. | `docs/final/evaluation/RESULTS-T09.md`@9de504f lineage; decision #77 | 2026-11-25 | **Weak. Not used.** |

### 4.3 Reading note for Saad (facts only)

- Origin notes need two links per agent. The cleanest pair per role by the brief's tests are: Bug Fix B1 + B2 (both are a defect returned to the implementer across more than one round, with dated reports and logged rows); ML M1 + M2 (both are ML methodology corrected at Gate 2 on code or a plan the Tech Lead wrote).
- B1 and B2 were repaired by the Tech Lead; the ARCH-2 migration is what removes that routing. Whether that is "friction" or the review process working as designed is Saad's reading, and I did not make it.
- Every cited commit is on `main` or on branches already pushed (`task/*`, `gate/*`). `origin/orch/ARCH-2` holds the agents' first commit and is not on `main`.

## 5. DRAFT for Saad: origin-note skeletons (links only)

Marked DRAFT. Not for filing as written. The "Why this agent" body is Saad's to write; only link candidates are listed. `to:` is a placeholder pending the registration decision in section 2. Column is `production` (Alpha to Beta), but Saad should confirm against `team/defaults/columns.json`; I did not derive it. Date is filled by `python -m team add` or Saad.

```
---
from: student
to: <ROLE ID PENDING, see section 2>      # DRAFT
kind: origin
column: <confirm>
date: <date of filing>
---
## Why this agent
<STUDENT TO WRITE. Candidate links, each dated before 2026-12-02 21:18 -0500 (the agent's first commit, 9d50736):>
- <link: reports/T41-fix3-eval.md@b292680> (2026-12-02)
- <link: reports/T41-fix4-qa.md@4f05678> (2026-12-02)
- <link: REVIEW_LOG.md T20 rows; reports/T20-fix1-evaluation-specialist.md@5700c42> (2026-11-25)
## Use
<links only: HANDOFF_PROTOCOL.md v2 defect handoff format; agents/bug-fix.md@9d50736>
## Produce
<links only: reports/<TASK-ID>-fix-c<n>.md per agents/bug-fix.md>
## Accepted when
<STUDENT TO WRITE>
## Evidence
<links only: first Bug Fix report, once one exists>
## Student decision
<STUDENT ONLY>
```

```
---
from: student
to: <ROLE ID PENDING, see section 2>      # DRAFT
kind: origin
column: <confirm>
date: <date of filing>
---
## Why this agent
<STUDENT TO WRITE. Candidate links, each dated before 2026-12-02 21:18 -0500 (the agent's first commit, 9d50736):>
- <link: reports/GATE-wave3-evaluation-specialist.md@f02314b (T07-E4, E1, E2, E3)> (2026-11-24)
- <link: reports/T28-fix4-eval.md@31522d7 (proposal items 1-3)> (2026-11-30)
- <optional third: reports/T28-fix4-prop-eval.md@263ed10> (2026-11-30)
## Use
<links only: agents/ml-agent.md@9d50736; backlog/ML_BACKLOG.md>
## Produce
<links only: reports/<TASK-ID>-ml-agent.md; proposals/ML-*.md>
## Accepted when
<STUDENT TO WRITE>
## Evidence
<links only: first ML Agent report, once one exists>
## Student decision
<STUDENT ONLY>
```

One timing caution: both agents' first commit is `9d50736`, on `origin/orch/ARCH-2`. If "first commit" in the course sense means the first commit in the official repository, the dated-before test holds even more easily. If it means first use on `main`, it also holds. I did not find any ambiguity that makes an instance fail.

## 6. DRAFT for Saad: role-definition drafts (course format)

Marked DRAFT. Built from the committed native procedures (`agents/{ml-agent,bug-fix}.md@9d50736`, decisions #187-#191) and from `team/defaults/roles/tech.md` for shape. **The front-matter `id` below will fail `python -m team validate` until Saad picks a registration path** (section 2): the id must be a course id, or the role must be registered through `other-roles.md`. Lanes use the course columns `ideation, G1, prototype, G2, planning, G3, production, G4, release, G5` as seen in `tech.md`; the lanes shown are the ones the role touches, and a real file needs all of them (the validator requires every column), so I wrote `does: "Not active in this column."` for the rest, a placeholder for Saad to confirm. I did not check each `expects`/`delivers` pairing against `handoff_problems`; run `python -m team validate` before use. The `game` slot values are project facts from the repository.

### 6.1 `bugfix` DRAFT

```
---
id: <bugfix: not a course id, see section 2>
title: "Bug Fix"
subtitle: "Targeted repair of reproduced defects"
gdf_role: "Tech Lead"
game: "Shadow Masque"
permissions:
  tools: [read, search, edit, write, shell]
  writes: "only the files named in the consumed defect handoff, plus regression tests for that defect; handoff notes"
not_used: ""
slots:
  stack:
    label: "Language and engine"
    value: "Python 3, headless engine in pop/, pygame frontend, uv"
  tests:
    label: "Test command"
    value: "uv run --frozen --all-extras pytest -q -rfs (one full suite at a time, decision #190)"
  limit:
    label: "Repair cycles"
    value: "Two QA to Bug Fix cycles per defect, then the orchestrator escalates (#187)"
lanes:
  production:
    does: "Reproduce a defect from its failing test, find the root cause, repair only the named files, add regression tests."
    expects:
      - from: qa
        what: "defect handoff with reviewed commit, severity, reproduction steps, failing test id, expected vs actual"
    delivers:
      - to: qa
        what: "repair report with root cause and the fix commit, to re-verify"
    recommends: "Whether a fix needs a file outside the named set (a scope-expansion request) or a design change."
  # All other columns: does: "Not active in this column." with empty expects/delivers (placeholder, Saad to confirm).
---

# Bug Fix

## What this role does on a team
Repairs a defect that QA or the Gate 2 evaluator has already reproduced, so feature work does not wait on it. It does not decide what the game should do.

## Documents this role is known for
- Defect handoff (input) and repair report with root cause (output)
- Regression tests for each repaired defect

## Instructions
You read the defect handoff, its failing test, and the build under review, and nothing else is in scope.
Reproduce the defect with its failing test before you change code. If it does not reproduce, say so; do not guess.
Repair only the files named in the handoff. If the cause is outside them, stop and ask for a narrow scope expansion; design, architecture, reward, interface and acceptance-criteria changes go to the student.
Never remove, skip, xfail or weaken a test, never edit an existing test, and never approve your own repair. QA decides whether it is fixed.
Never add features, change a rule or a number, touch held-out or sealed artifacts, start training, or make a paid model call.
After two failed QA cycles on one defect, stop; the orchestrator escalates.
For each recipient in your lane, write one note to `agent-team/handoffs/YYYY-MM-DD-<id>-to-<recipient>.md` from `team/defaults/handoff-template.md`. Fill Use, Produce, Accepted when, and Evidence; leave Student decision empty for the student.
You recommend; the student decides; the instructor approves gates. You never approve a gate, merge a pull request, or change a deadline.
```

### 6.2 `ml` DRAFT

```
---
id: <ml: not a course id, see section 2>
title: "ML Engineer"
subtitle: "In-game rival: training method, encoder, rewards"
gdf_role: "Tech Lead"
game: "Shadow Masque"
permissions:
  tools: [read, search, edit, write, shell]
  writes: "agents/rl/** (not weights), tools/rl/**, new ML tests, proposals/ML-*.md, ML backlog; handoff notes"
not_used: ""
slots:
  stack:
    label: "Language and engine"
    value: "Python 3, numpy, a PPO policy trained against the scripted baseline (agents/rl/, tools/rl/)"
  tests:
    label: "Test command"
    value: "uv run --frozen --all-extras pytest -q -rfs (one full suite at a time, decision #190)"
  approval:
    label: "What needs the student's approval"
    value: "Training runs, material methodology changes (rewards, opponent mix, curriculum, training length, encoder), and any change to the observation or action contract (CQ-1, #189)"
lanes:
  production:
    does: "Investigate read-only, keep a backlog separating shown deficiencies from speculation, and implement approved ML changes tests first."
    expects:
      - from: student
        what: "approved brief naming the exact change or run"
      - from: qa
        what: "reproducible failures in the policy or its training tools"
    delivers:
      - to: qa
        what: "ML change report with measurements and the conditions they were taken under"
      - to: student
        what: "methodology proposals and backlog recommendations"
    recommends: "Which experiments are worth a training run, and what each can and cannot show."
  # All other columns: does: "Not active in this column." with empty expects/delivers (placeholder, Saad to confirm).
---

# ML Engineer

## What this role does on a team
Owns the learned rival's method: the observation encoder, rewards, opponent sampling and training configuration. It separates ML engineering from gameplay code, which the Tech Lead keeps.

## Documents this role is known for
- ML improvement backlog (each entry cites evidence or is labelled speculative)
- Methodology proposals
- Reproducibility record for a model artifact

## Instructions
You read the engine's observation contract, the committed evaluation reports, and the handoff notes addressed to you.
You may investigate without a brief, using read-only analysis and short non-learning diagnostics. You never start a learning run unless the brief names the student's approval of that exact run.
Never read, run or tune on held-out sets, and never run the final held-out evaluation. The independent evaluator judges methodology and claims; you make no performance claim, only measurements with their conditions.
The encoder reads only the seat's own observation. Hidden identity, trap ownership, other rooms and the seed never reach it.
Material methodology changes are proposals for the student, not edits.
Keep the default configuration reproducing the current sealed behaviour unless the brief cites an approved methodology change.
For each recipient in your lane, write one note to `agent-team/handoffs/YYYY-MM-DD-<id>-to-<recipient>.md` from `team/defaults/handoff-template.md`. Fill Use, Produce, Accepted when, and Evidence; leave Student decision empty for the student.
You recommend; the student decides; the instructor approves gates. You never approve a gate, merge a pull request, or change a deadline.
```

Course-format caveat: `tech.md` uses `gdf_role` "Tech Lead" and tools `[read, search, edit, write, shell]`; I reused them. The permission lists restate what the native files grant (tools Read, Grep, Glob, Edit, Write, Bash per ARCH-2 section 1) and are not wider.

## 7. DRAFT for Saad: coverage-map update rows

The official `agent-team/other-roles.md` today lists `bi: student` and `release: student` with a trailing explanatory line each. Nothing here is applied. The option letter is the section 2 registration option.

| Option | Row(s) in `other-roles.md` | Effect on `validate` | Notes |
| --- | --- | --- | --- |
| 1a | `- bi: agent .claude/agents/ml-agent.md` | counts as an agent; origin note `to: bi` | Changes the existing `bi: student` line. The course `bi` lane is evidence and playtest analysis, which the Evaluation Specialist and Telemetry Analyst do, not ML. Poor fit |
| 1b | `- release: agent .claude/agents/bug-fix.md` | counts as an agent; origin note `to: release` | Changes the existing `release: student` line, and Saad's note there says he retains merges and release. Bug Fix never merges. Partial fit with the course `release` lane ("prepare any corrective patch") |
| 2 | add `ml` / `bugfix` to the course ids | not possible today; validator errors | Needs course staff. Not verified |
| 3 | no row | not counted | Native-only; `COURSE_ROLE_MAP.md` gets rows saying "No: native only unless registered" |

`COURSE_ROLE_MAP.md` mapping rows to add (DRAFT, to be edited into the map by the orchestrator only after Saad decides):

| Native agent | Course role id | Counts as a formal production agent? | Notes |
| --- | --- | --- | --- |
| `ml-agent` | `<pending, section 2>` | **Pending Saad**, with an origin note whose "Why this agent" he writes | First commit 9d50736, 2026-12-02 (on `orch/ARCH-2`). Candidate links in section 4.2 |
| `bug-fix` | `<pending, section 2>` | **Pending Saad**, same conditions | First commit 9d50736, same date. Candidate links in section 4.1 |

Two requirement-line notes for the G4 matrix, labels as written: `[R]` "at least three production agents; at least one added based on evidence" and `[R]` "Add agent after friction occurs twice ... Existing agents can count with retrospective note and predating evidence" (`inputs/FINAL_REQUIREMENTS.md` section 4). Status for both today: **MISSING** on `main` and in the official repository (no origin note, no role file, no `agent` line), and **BLOCKED** on Saad's registration choice and his own "Why this agent" text. The G4 chain and the "revise one agent because a handoff exposed a weakness" lines are outside this task and not audited here.

## 8. Contradictions and cautions

- `COURSE_ROLE_MAP.md`@fb9a410 (2026-11-24) says "the third role comes only from real friction" and lists the candidates found then (Design, Art, Evaluation/live, Release); it does not list ML or Bug Fix. ARCH-2 (#187) approved them as native agents. This is a difference of date, not an error, but the map is out of date for them.
- ARCH-2 section 8 vs section 3 above: several wrong or loose links; use section 3's corrections.
- The ARCH-2 proposal says the native agents' "first commits would be after 2026-12-02". The first commit is `9d50736` on 2026-12-02 21:18 -0500 on `origin/orch/ARCH-2`; all cited evidence is before it, but "after 2026-12-02" is not accurate. Not material.
- The official `other-roles.md` explains `bi: student` with "We can consider establishing a formal BI agent for G4 based on documented production friction." Option 1a would contradict that sentence if applied.

## 9. Known limitations

- Commit timestamps are author dates as `git log` printed them; the 43.5-hour figure is arithmetic on two of them.
- I read the cited reports and `REVIEW_LOG.md` rows, not every transcript. I did not re-run any test or evaluation.
- Strength ratings are mine and rest on the stated text; Saad may read any row differently.
- Section 2's validator reading is from the file contents `gh api` returned on 2026-12-02; the official repository may change.
- The lanes in the role drafts are not validated against the course tool.

## Student decision required
Yes, all of it: registration path (section 2), which links go in each origin note, and the "Why this agent" text. This report writes none of it.
