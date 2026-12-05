---
handoff_id: HO-G4-PKG-r1-requirements-auditor
task_id: G4-PKG-r1
date: 2026-12-05 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/G4-PKG-r1.md@c114547; reports/G4-PKG-auditor.md@0a90df2 (audit/G4-PKG); DECISIONS-2026-11-28.md rows 201, 216, 218@c114547
source_branch: audit/G4-PKG-r1
source_commit: base c114547; this report's own commit is the branch tip
reviewed_commit: n/a
verdict: n/a
scope: how Bug Fix can be represented in the course tool without a release label or validator change; production-agent inventory; companion table; limitation statement; R-C revision diff (text only)
next_action: Saad accepts or edits the section 2 recommendation; orchestrator commits the inventory (section 4.1) to `main` and gives the official-repository files (sections 3, 4.2, 4.3) to Saad for the one approved push
student_decision_required: yes
---

# G4-PKG-r1: Bug Fix representation, inventory, limitation, R-C diff (read-only)

Status: done. Read-only. I ran no test, no `python -m team` command, no paid call, no training, and pushed nothing. The tool source was read with `gh api` at official `main` 939a445 (`team/validate.py`, `render.py`, `status.py`, `workspace.py`, `__main__.py`, `README.md`, `defaults/{origin-template,handoff-template}.md`, `agent-team/other-roles.md`, `agent-team/coverage-map.md`, `agent-team/roles/qa.md`, `.github/workflows/final.yml`). **Every statement of what validate or render "does" is read from source and not verified by a run.** I did not read the seven `tests/test_team_*.py` bodies, so I cannot say whether a test pins the contents of `agent-team/`; only `test_team_ci.py` was grepped (no `agent-team` or `glob` hit).

Ruling I follow (#218, 2026-12-05, `DECISIONS-2026-11-28.md` row 218@c114547): "Register the ML Agent under BI using the supported external-agent path. Preserve the Bug Fix Agent as a distinct specialized production agent, with its own origin note, responsibilities and handoff evidence. Investigate how to represent it accurately within the course tooling without falsely assigning release responsibilities or modifying the validator. Maintain a complete production-agent inventory that distinguishes the actual agents we direct from the eight development roles in the coverage map. If the tool cannot represent additional specialized agents, document that limitation explicitly rather than excluding a legitimate production agent from our G4 evidence." Coverage: "Add companion". Revision: "Do R-C, cite R-A/R-B". Chain: "Use T43".

## 1. Verdict

**The tool cannot represent Bug Fix as an agent.** Every counted agent needs one of the eight ids (`workspace.py:11`: producer, design, tech, art, narrative, qa, bi, release). `bi` is going to the ML Agent; `tech` and `qa` have role files; `producer`, `design`, `art`, `narrative` are Saad's own lines; `release` is excluded by #218. There is no ninth slot and no field for a name, so no agent line form, handoff form or note form carries "Bug Fix" into the tool's counts, coverage-map row or board. What the tool does allow is leaving Bug Fix **beside** the tool in files it never reads. That route loses nothing the floor needs (below) and mislabels nothing. It does not make the generated coverage map show Bug Fix, and the limitation must be said in writing (section 4.3).

**The G4 floor does not depend on Bug Fix.** Agents counted = role files (`tech`, `qa`) + external lines (`bi`) = 3 (`validate.py:196`). Origin notes counted = 1 (`to: bi`). So registering the ML Agent under `bi` alone clears the floor and the "one added with an origin note" line; the Bug Fix origin note and inventory entry are additional evidence for #218, not a floor requirement. (Source-read: `validate.py:196, 227-234, 248-250`.)

## 2. Every way Bug Fix can appear, and what validate and render do with it

All line numbers are `team/validate.py` or `team/render.py` at 939a445. "Warning" never fails CI: `__main__.py` returns 1 only for errors, and `final.yml` runs `validate` then `render --today from-team-json` then a diff check. Before 2026-12-17 UTC, `later` items are warnings; from then they are errors (`validate.py:117-121`). A warning from line 175 or 188 or 220 is **always** a warning, never promoted.

| # | Form | validate | render / board / CI | Honest? | Verdict |
| --- | --- | --- | --- | --- | --- |
| F1 | `- release: agent .claude/agents/bug-fix.md` | counts +1 agent (186, 196); needs an origin note `to: release` (227-230) | row `release \| agent .claude/agents/bug-fix.md \| n/a x 8` (198); board `covered_by` the same text (152) | No: labels Bug Fix as the release slot | Rejected by #218 |
| F2 | `- producer\|design\|art\|narrative: agent <bug-fix path>` | counts +1 | same as F1 under another label | No: those are Saad's own lines, `narrative` says "not needed" | Do not use |
| F3 | `- tech:` or `- qa:` with `agent <path>` while `roles/tech.md` or `roles/qa.md` exists | `added_files` and `external` are separate sets, so `rep.agents = len(added_files - unused) + len(external)` (196) counts the id twice | the role file's own row wins in render (the `elif rid in roles` branch precedes `else`) | No: inflates the agent count | Do not use (AUD-ROLES-2 R2 reached the same conclusion) |
| F4 | `- bug-fix: agent <path>` (a name that is not an id) | the regex is `[\w-]+` (170), so it matches; `rid not in ROLE_IDS` gives the warning `other-roles.md: 'bug-fix' is not a role id; use one of ...` (174-176) and `continue`, so it is **not counted** | render's regex is `\w+` (77), which cannot match a hyphen; `bug_fix` would match but is dropped by the `in ROLE_IDS` test (78). The warning is printed in `coverage-map.md` and in `board.html` | Accurate but leaves a permanent warning on the delivered map | Not recommended: #215 says treat team-tool warnings as mandatory checklist items |
| F5 | a second `- bi:` or `- release:` line | the `external` dict and `listed` set are keyed by id, so the last line wins and one agent is counted | render keeps the last (79) | No: replaces the ML Agent | Do not use |
| F6 | `- release: agent <path> plus words` | `path = val[6:]` is the whole string, so `is_file()` is false: warning "names ..., which does not exist" (187-188). Still counted | the map prints the whole value, so identity words would appear in the map | Words in the path cell are a trick; permanent warning | Do not use |
| F7 | A continuation line (`  — ...`) under an `other-roles.md` entry | not read (no `^- id:` prefix) | not read; not in the map | Yes, human-only | Use, as a pointer (section 3.1) |
| F8 | Handoff front matter `from: bug-fix` or `to: bug-fix` in `handoffs/*.md` | **error**: `from 'bug-fix' is not a role or person` (212-213) | `render` refuses to run on any error (109-110), and CI fails | n/a | Never put it there |
| F9 | Handoff `from: release` or `to: release` with the real identity in the body | passes (id in `ROLE_IDS`) | board lists it by id only; `status.py` reads only `roles/<id>.md`, so no effect | No: front matter labels it `release` | Rejected by #218 |
| F10 | Origin note in `handoffs/` with `kind: origin`, `to: release` (or `to: student`) while `release` stays `student` | `to not in known` gives the warning "origin note for 'release', which is not an added role" and `continue` (219-221). Not counted | the warning prints in the map | No, and a permanent warning | Not recommended |
| F11 | A note in `handoffs/` with a `kind` other than `origin` | only `from`, `to`, `column` are checked (207-215); then `kind != "origin"` skips it silently (216-217) | board lists it as a handoff note by id | Only if `from`/`to` are real ids | Usable for edges between real ids (section 3.3) |
| F12 | A note in a **subfolder** or sibling folder, for example `agent-team/external-agents/`, with any front matter | never opened: both loops use `(team / "handoffs").glob("*.md")` and `(team / "roles").glob("*.md")`, which are not recursive (124, 201; `render.py:127`) | not read | Yes | **Use** for the Bug Fix origin note |
| F13 | A companion file `agent-team/external-agents.md` | not read (validate reads `roles/*.md`, `other-roles.md`, `handoffs/*.md` only) | not read; `render` writes only `team.json`, `board.html`, `coverage-map.md`, `.claude/agents/team-<id>.md`, `.agents/skills/team-<id>/` (157-216) | Yes | **Use** |
| F14 | The native file `.claude/agents/bug-fix.md` copied into the official repository | not read | `render` deletes only `team-<id>.md` for ids that are gone or `not_used` (199-206); "your own agents ... stay" (README line 52) | Yes | Use, so the agent file is present in the official tree |
| F15 | The generated `coverage-map.md` | n/a | regenerated from sources on every render; CI diffs it, so it cannot be hand-edited | n/a | Cannot carry Bug Fix |
| F16 | A short note in the official README or in `LOG.md` | not read | not read | Yes | Optional pointer to the companion |

What the `bi` line produces under the recommendation: row `bi | agent .claude/agents/ml-agent.md | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a`, and Agents 3 of 3, Origin notes 1 of 1. The generated map cannot show the ML Agent's purpose, tools or boundary either (`render.py:198` fills `n/a` for non-role-file ids). The continuation line and the companion table carry that.

### Recommendation (one option)

**Use F7 + F12 + F13 + F14, with `release` left as the unchanged `student` line.**

1. `bi: agent .claude/agents/ml-agent.md` (counted agent 3; origin note `to: bi` in `handoffs/`).
2. `release: student` stays as it is today in the official file (Saad keeps merges, release approval and submissions; the map row stays truthful). Add one continuation line pointing at the companion. No agent is claimed under `release`.
3. Bug Fix: a companion table in `agent-team/external-agents.md`, its own origin note and responsibilities in `agent-team/external-agents/` (outside both globs), the native file copied to `.claude/agents/bug-fix.md`, and the inventory (section 4.1). The chain edges that touch Bug Fix are real handoffs in the development repository (their front matter already says `from: bug-fix`), indexed from the companion.
4. State the limitation (section 4.3) in the companion and in the first line of the inventory so a grader who opens only `coverage-map.md` is told where to look.

Why this one: it is the only combination in the table that mislabels nothing, adds no warning, cannot break `validate` or CI (by source), and leaves the validator untouched. Its cost: the generated map and the board show 3 agents and no Bug Fix, and the tool's "agents" count is 3, not 4. Said plainly in section 4.3.

Not verified by a run: that F12 and F13 files are ignored in practice, and that no `tests/test_team_*.py` pins the contents of `agent-team/`. Before the one approved push, run in a scratch clone (a run, which I did not do): `python -m team validate` (expect no new line), `python -m team render` then `git diff` on `coverage-map.md` (expect only the bi row). `python -m team render` also removes nothing for `.claude/agents/bug-fix.md` (source-read).

## 3. Exact text drafts for the official repository

All of Saad's own sentences are marked. Facts are from `.claude/agents/{bug-fix,ml-agent}.md` and `docs/final/orchestration/agents/{bug-fix,ml-agent}.md` at c114547 and from G4-PKG section 1.3.

### 3.1 `agent-team/other-roles.md`: replace the `bi` and `release` entries

```
- bi: agent .claude/agents/ml-agent.md
  — The ML Agent ("ml-agent"), not a business-intelligence analyst: PPO implementation, observation encoding, rewards, exploration, opponent sampling, training configuration, learning-curve analysis and the ML improvement backlog. It writes ML code and tests on ml/<task> branches, never starts a training run Saad has not named, and has no access to the sealed H7 set. I oversee playtest analysis myself, supported by the Evaluation Specialist and the Telemetry Analyst (native agents, not registered here).
- release: student
  — I retain authority over merges, deployment, release approval and course submissions, with technical assistance from the production agents. The Bug Fix Agent is a distinct production agent, not a release manager; see agent-team/external-agents.md.
```

(The `release` text is today's line plus its last sentence. Both continuation lines are drafts for Saad to edit; the ML claim "no access to the sealed H7 set" is #189 as cited in G4-PKG section 2.2, to be checked against `ml-agent.md` before it is used.)

### 3.2 `agent-team/external-agents.md` (companion; hand-written, not generated)

```markdown
# Production agents outside the course tool's eight roles

`python -m team` knows eight role ids and records an agent only under one of them. Shadow Masque is built with more specialised agents than that. This file is hand-written. It is not read by `validate` or `render`, so `coverage-map.md` (generated) cannot show it. The full inventory is `docs/final/orchestration/PRODUCTION_AGENTS.md` in the development repository (https://github.com/SaadSatter/shadow_masque).

## Limitation (read this first)

The course tool cannot represent a specialised agent that has no matching role id. The ML Agent is registered by path under `bi` (nominal; it is not a BI analyst). The Bug Fix Agent has no id that is accurate, and the `release` id is not used because the Bug Fix Agent does not own release. It therefore does not appear in `coverage-map.md`, `team.json` or `board.html`, and the tool counts three agents (tech, qa, bi), not four. The Bug Fix Agent is a real production agent that Saad directs; its origin note, responsibilities and handoff evidence are below and in `agent-team/external-agents/`.

## Table

| Agent | Course slot | Path | Purpose | Tools and writes | Outputs | Handoffs in / out | Evaluation | Approval boundary |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ML Agent (`ml-agent`) | `bi`, by path; nominal | `.claude/agents/ml-agent.md`, procedure `game/docs/final/orchestration/agents/ml-agent.md` | PPO implementation, encoding, rewards, exploration, opponent sampling, training configuration, learning-curve analysis, ML backlog | Read, Grep, Glob, Edit, Write, Bash; worktree; model claude-sonnet-5-5; no Agent tool. Writes `agents/rl/**` except weights, `tools/rl/**`, tests, its report | ML code and tests on `ml/<task>`; reports to QA; backlog | in: an approved ML brief; out: report to QA | QA gate, then Evaluation Specialist for AI changes | Never starts training without Saad's named run; no held-out evaluation; no performance claim; no Student decision |
| Bug Fix Agent (`bug-fix`) | none (not representable; not `release`) | `.claude/agents/bug-fix.md`, procedure `game/docs/final/orchestration/agents/bug-fix.md` | Corrective maintenance: reproduce a QA or Gate 2 defect, root cause, one targeted repair with regression tests | Read, Grep, Glob, Edit, Write, Bash; worktree; model claude-sonnet-5-5; no Agent tool. Writes only the files the defect handoff names, plus new regression tests | Commits on `fix/<task>-c<n>`; report `reports/<task>-fix-c<n>.md` | in: committed defect handoff (QA or Gate 2); out: report to QA | QA re-check of each defect (for T43: `T43-c1-qa` ACCEPT WITH NOTES) | No features, no redesign, no test weakening, no self-approval, no merge, no training; two QA-Bug Fix cycles then escalate; scope expansion needs approval |

## Chains and handoffs involving agents with no tool id

| Handoff | From -> to | Real file (development repository) | Commit | Student decision |
| --- | --- | --- | --- | --- |
| H1 | tech-lead -> qa | `reports/T43-tech-lead.md` | da00e71 | Saad writes |
| H2 | qa -> bug-fix | `reports/T43-qa-defects.md` | 91aaa92 | Saad writes |
| H3 | bug-fix -> qa | `reports/T43-c1-bug-fix.md` | a518c71 | Saad writes |

(Commits are from G4-PKG section 3.1; they are on pushed branches `task/T43`, `gate/T43-qa`, `fix/T43-c1`, not yet on development `main`. Fill the last column in Saad's words only.)
```

### 3.3 Where Bug Fix's chain edges go (the handoff body-identity question)

- Course-format notes in `agent-team/handoffs/` may name only the eight ids plus `student` and `instructor` (F8). H1 (`tech` -> `qa`) is representable and should go there as a normal note with `from: tech`, `to: qa`, with Saad's decision.
- H2 and H3 are not representable without a false id (F9 is the release label #218 rules out). Do not write them into `handoffs/`. Their real files already say `from: qa to: bug-fix` and `from: bug-fix to: qa` in the development repository. Index them from section 3.2's table. This is the chain's second handoff, so the chain evidence rests on a table plus the real reports, not on the tool; say that in the limitation.
- **Alternative if Saad wants the whole chain inside the tool**: a chain of three registered ids, for example `bi` (ML Agent) -> `qa` -> `tech`. I did not look for one and cannot say that a committed ML Agent -> QA -> Tech Lead chain with two handoffs exists; `STATUS.md` and the TR-2 and INT-I briefs in c114547 hint at it, but I did not verify. Mark it unverified until the orchestrator checks the reports.

### 3.4 Bug Fix origin note, `agent-team/external-agents/2026-12-0X-student-to-bug-fix.md`

Same section structure as `origin-template.md`; the front matter never reaches the validator (F12) but keeps the template's shape. The friction is Saad's to write; the two links below are those G4-PKG section 2.1 verified (both predate 9d50736).

```markdown
---
from: student
to: bug-fix
kind: origin
column: production
date: 2026-12-0X
---
## Why this agent
Saad writes the account of the friction. Two instances before the agent's first commit (9d50736, 2026-12-02 21:18:38 -0500):
- [Saad on T18, 2026-11-24 23:27 ET: "let's add the server crash fix" (decisions #62, #63)](https://github.com/SaadSatter/shadow_masque/blob/d5f51d4/docs/final/orchestration/DECISIONS-2026-11-24.md#L125-L130)
- [Saad's T23 playtest bug report, 2026-11-25 22:52 ET (decision #93)](https://github.com/SaadSatter/shadow_masque/blob/5f783d5/docs/final/orchestration/DECISIONS-2026-11-24.md#L250-L256)
Saad's own stated reason (#218, quoted, not edited): the agent "was introduced to address repeated interruptions to Tech Lead and ML Agent development caused by QA findings."
## Use
A committed QA or Gate 2 defect handoff naming the reviewed commit, steps, failing test and expected behaviour (`.claude/agents/bug-fix.md`).
## Produce
One targeted repair on `fix/<task>-c<n>` with regression coverage, and a report to QA. No features, no test weakening, no merge, no Student decision.
## Accepted when
Saad writes.
## Evidence
Saad writes. Chain: section 3.2 table (T43 H1-H3).
## Student decision
Saad writes.
```

The #218 sentence is quoted as recorded in row 218; whether to use it inside the note is Saad's call. Whether the two #62/#93 links show "repeated interruptions caused by QA findings" is a judgement for Saad: they are the links already verified for dates, and G4-PKG section 2.1 did not claim they show that cause. A better-matched pair may exist (T43 and T44 REJECT cycles are after 9d50736 and cannot be used). Not verified.

## 4. Inventory, companion limit, limitation statement

### 4.1 Production-agent inventory (draft; the orchestrator commits it to `main` as `docs/final/orchestration/PRODUCTION_AGENTS.md`; it replaces the stale "Mapping" table in `COURSE_ROLE_MAP.md`)

Counts below are what the tool counts, then what Saad claims. Rows marked "Saad decides" are not claims I make.

| Agent | Definition (at c114547) | Procedure | Directed by Saad? | Course id | Registration | Counted by the tool | Claimed as a production agent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tech Lead | `.claude/agents/tech-lead.md` | `docs/final/orchestration/agents/tech-lead.md` | yes | `tech` | role file `agent-team/roles/tech.md` | yes | yes (starter) |
| QA | `.claude/agents/qa.md` | `.../agents/qa.md` | yes | `qa` | role file `agent-team/roles/qa.md` | yes | yes (starter) |
| ML Agent | `.claude/agents/ml-agent.md` | `.../agents/ml-agent.md` | yes | `bi` (nominal) | `- bi: agent .claude/agents/ml-agent.md` + origin note | yes | yes (#218) |
| Bug Fix Agent | `.claude/agents/bug-fix.md` | `.../agents/bug-fix.md` | yes | none; not `release` | companion file + origin note outside the tool's folders | **no** (tool cannot represent it) | yes (#218) |
| Evaluation Specialist | `.claude/agents/evaluation-specialist.md` | `.../agents/evaluation-specialist.md` | yes (Gate 2) | none | none | no | Saad decides; no origin note on record (COURSE_ROLE_MAP, G4-PKG) |
| Telemetry Analyst | `.claude/agents/telemetry-analyst.md` | `.../agents/telemetry-analyst.md` | yes | none | none | no | Saad decides; not a formal production agent per decision #69 |
| Requirements Auditor | `.claude/agents/requirements-auditor.md` | `.../agents/requirements-auditor.md` | temporary worker | none | none | no | no (temporary) |
| Rules reviewer (Claude) | `.claude/agents/rules-reviewer.md` | itself | review task | none | none | no | no |
| Rules reviewer (Codex) | `.codex/agents/pop-rule-reviewer.toml` | itself | review task | none | none | no | no |
| Production Orchestrator | `.claude/agents/orchestrator.md` | `.../agents/orchestrator.md` | main session | none | none | no | no (execution architecture; Saad stays producer) |
| Skills | `.claude/skills/{evaluate-rival,game-rules-audit,session-evidence}` | each `SKILL.md` | n/a | none | none | no | no (skills, not agents) |
| In-game PPO rival | `agents/rl/` (on `orch/preview`/`experiment/scroll`, not `main`) | `docs/final/RL_POLICY.md` | n/a | none | none | no | no ("your in-game agent is separate") |

Course roles, for the same map: `producer`, `design`, `art`: `student` lines; `narrative`: `not needed`; `release`: `student` (unchanged). The tool's map and Saad's inventory differ by exactly one agent (Bug Fix), by design.

### 4.2 What stays unclaimed and why

The eight course roles are slots. `bi` and `release` were `student` lines until #218; only `bi` changes. I did not assert that `evaluation-specialist` or `telemetry-analyst` count. They have no origin note on record; that choice is Saad's.

### 4.3 Explicit limitation statement (draft; for the companion, the inventory and, if Saad wants, a line in the official README)

> **Limitation of the course tool.** `python -m team` records an agent only under one of eight fixed role ids and renders a coverage-map row, a board entry and a count from them alone. It has no field for a specialised agent that matches none of those roles, and it rejects handoff notes that name one. Shadow Masque directs two such agents beyond the eight-role frame: the ML Agent, which we register under `bi` by path (nominal; it is not a BI analyst), and the Bug Fix Agent, for which no id is accurate and which we do not file under `release` because it does not own release. The Bug Fix Agent is therefore absent from `coverage-map.md`, `team.json` and `board.html`, and the tool's count is three agents, not four. We did not modify the validator or generated files. Its definition, origin note, responsibilities and handoff evidence are in `agent-team/external-agents.md`, `agent-team/external-agents/` and the development repository's `docs/final/orchestration/PRODUCTION_AGENTS.md`. We did not exclude it from our G4 evidence.

## 5. R-C revision diff (text only; nothing applied)

Trigger: `reports/GATE3-screenshots-defects.md` (`HO-GATE3-screenshots-orchestrator`, `from: orchestrator (Gate 3)`, `to: bug-fix`) at **76b18b8** (2026-12-03 03:17:28 -0500, on `main`, adds decision #201 and the repair brief). Weakness: QA committed two browser screenshots, `docs/final/orchestration/evidence/T43/browser-baseline-disguise.png` (3286e3e) and `.../T44/browser-baseline-weapon.png` (d984ab2), which makes `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` fail (full suite at 89b43cb: "1 failed, 2901 passed ..."). The test fails on tracked `.png`, `.pal`, `.dat`, `.bmp`, `.gif` outside the manifests (`tests/test_frontend.py:231`, read at c114547). Saad #201: "Bug Fix removes PNGs ... record SHA-256 and a text description, keep images outside git; test unchanged". The `qa.md` files are, as of c114547, unchanged on this point: `git log` for `.claude/agents/qa.md` and `docs/final/orchestration/agents/qa.md` ends at be2f34a (2026-12-02) and neither contains the words png, image or screenshot except `agents/qa.md` line 43-44 ("run the Playwright smoke test ..., and save screenshots as evidence") which now contradicts the rule. The official `agent-team/roles/qa.md`@939a445 line 135 repeats it ("write and run Playwright tests ... and save screenshots as evidence").

Citations (Saad said cite R-A and R-B): R-A (A1-QA REJECT 5a6abcc, fixes ed3b40e and be2f34a, which already changed `.claude/agents/qa.md` to route REJECT to Bug Fix) and R-B (SMOKE-01, fix 2a76b0d, "commit as yourself"), G4-PKG section 4.1, with its limits: R-A's handoff is addressed to the orchestrator and written minutes after the agents' first commit; R-B's change predates the official role files. R-C is the clean case: handoff from a different agent, after both agents existed, one cause, one change.

Dating: apply the edit on the day it is really made and date the commit then; never backdate to 76b18b8. The tool's `revised` flag is already true for `qa` (G4-PKG finding 4), so the tool cannot show this particular change; the before/after below and the commit sha are the evidence.

### 5.1 `.claude/agents/qa.md` (insert after line 33, before "Done when")

```diff
 Never approve a gate, merge, push, run paid calls, or write a Student decision.
+
+**Image rule (decision #201; trigger `reports/GATE3-screenshots-defects.md`@76b18b8).**
+Never commit image files as evidence (`.png`, `.pal`, `.dat`, `.bmp`, `.gif`);
+`tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` fails
+on them. Keep each image outside git. Commit a text note instead with the file
+name, SHA-256, size, and what the image showed, and say "image kept outside git
+(image rule, decision #201)". Run `git ls-files '*.png' '*.gif' '*.bmp'` before
+you commit.
 
 Done when every acceptance criterion has a met/not-met row with evidence and
```

### 5.2 `docs/final/orchestration/agents/qa.md` (replace lines 43-44; add one line to "Never")

```diff
-- For the browser build, run the Playwright smoke test where it is
-  available, and save screenshots as evidence.
+- For the browser build, run the Playwright smoke test where it is
+  available. Do not commit the screenshots (image rule, decision #201): keep
+  them outside git and commit a text note with each file name, SHA-256,
+  size and what it showed.
@@ ## Never
-Approve a gate, merge, push, make paid model calls, write a Student
-decision, or edit the rules reviewer's or a skill's findings.
+Approve a gate, merge, push, make paid model calls, write a Student
+decision, edit the rules reviewer's or a skill's findings, or commit an image
+file (`.png`, `.pal`, `.dat`, `.bmp`, `.gif`) as evidence.
```

### 5.3 official `agent-team/roles/qa.md` (Instructions, replace line 135; the boundary sentence on line 142 stays untouched, `validate.py:154` requires it)

```diff
-For a browser game, write and run Playwright tests that play the core loop and save screenshots as evidence. For any other game, a scripted episode runs through the player interface the way a player would, and its transcript is the evidence.
+For a browser game, write and run Playwright tests that play the core loop. Do not commit the screenshots: the repository's image rule allows only manifest-listed image files (`.png`, `.pal`, `.dat`, `.bmp`, `.gif`), and a committed screenshot fails `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`. Keep each screenshot outside git and commit a text note with its file name, SHA-256, size and what it showed. For any other game, a scripted episode runs through the player interface the way a player would, and its transcript is the evidence.
```

Order of work, per `README.md` line 52: edit the role file, run `python -m team render` (it rewrites `.claude/agents/team-qa.md`, `.agents/skills/team-qa/SKILL.md`, the map and the board), commit everything it writes with the edit. Never hand-edit generated files. Source-read: the edit leaves `lanes` and `slots` untouched, so status stays `revised` and the board and map do not change.

Optional (needs Saad for existing-test edits, none proposed): a new QA-side test that fails if its own evidence directory tracks an image. The existing test already covers the repository.

The three drafts cover three copies of one agent. Which copy is the source of truth follows `COURSE_ROLE_MAP.md` (course role file formal; native file carries the procedure).

## Contradictions and not verified

- #218 asks for "its own origin note" for Bug Fix. The tool cannot count one (F10, F12). A note in `external-agents/` is evidence for people, not for `validate`. If course staff require the tool's count to include it, the only in-tool route is the rejected `release` label.
- F4's and F6's warnings are from source; I did not run them.
- Whether course staff accept a companion file as "documenting the limitation" is not on record.
- I did not check official `main` beyond 939a445; a later commit could change the tool.
- Commits H1-H3 and the two origin-note links are taken from G4-PKG (`0a90df2`); I did not re-verify them here.
- `ml-agent.md` body beyond its first lines was not re-read; the ML boundary text in 3.1 and 3.2 is the G4-PKG draft and must be checked against the file.
