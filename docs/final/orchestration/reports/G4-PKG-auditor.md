---
handoff_id: HO-G4-PKG-requirements-auditor
task_id: G4-PKG
date: 2026-12-05 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: tasks/G4-PKG.md@47fe817; reports/G4-readiness-audit.md@dab3def (audit/G4-readiness); reports/AUD-ROLES-2-auditor.md@b91b261 (audit/AUD-ROLES-2); COURSE_ROLE_MAP.md@47fe817; inputs/FINAL_REQUIREMENTS.md@47fe817; DECISIONS-2026-11-28.md rows 187-216@47fe817
source_branch: audit/G4-PKG
source_commit: base 47fe817; this report's own commit is the branch tip
reviewed_commit: n/a
verdict: n/a
scope: G4 compliance package under #216: registration plan, origin-note drafts, three-role chain, revision evidence, coverage map text, G4 checklist, documentation gaps, external playtest protocol
next_action: Saad picks the registration path (section 1) and writes the voiced fields (sections 2, 3, 4); orchestrator decides what to commit where
student_decision_required: yes
---

# G4-PKG: G4 compliance package (read-only)

Status: done. Read-only. I ran no test, no `python -m team` command, no paid call and no training, and pushed nothing. The official repository (`columbia-university-ai-games/final-saadsatter`, `main` 939a445, committed 2026-12-05T04:00:26Z) and `SaadSatter/shadow_masque` were read with `gh api` (signed in; the development repository reports `visibility: public`). The official tool source (`team/validate.py`, `render.py`, `status.py`, `workspace.py`, `README.md`, `defaults/columns.json`, `defaults/origin-template.md`, `defaults/roles/{bi,release}.md`) was **read, not executed**; every statement of "what validate will do" below is from the source and is not verified by a run.

Requirement sources: `inputs/FINAL_REQUIREMENTS.md` (Saad's checklist, 2026-11-23); official `team/README.md`@939a445 (controls where it is newer, as #215 says); `AGENTS.md`. Saad's ruling #216 (2026-12-05, `DECISIONS-2026-11-28.md` row 216, recorded in 47fe817): keep real identities, no renaming to course ids, use `<existing id>: agent <path>` where appropriate, the coverage map reflects actual responsibilities. The official README line 70 supports it: "An agent you built outside the tool counts, in any assistant or format: point to it with `agent <path>` ... and write its origin note in `handoffs/` too."

Where things are: nothing in this package is on the official repository, and none of the chain evidence in section 3 except A2 is on development `main`; the reports live on pushed task and gate branches (checked with `git ls-remote --heads origin`, which lists `task/T43`, `gate/T43-qa`, `fix/T43-c1`, `gate/T43-c1-qa`, `gate/A1-qa`). A branch is not `main`.

## 0. Findings that change the plan

1. **The generated coverage map cannot show an external agent's responsibilities.** `render.py` (lines about 173-174) writes, for a role not added as a file, the row `[id, <the whole text after the colon>, n/a x 8]`. For `- bi: agent .claude/agents/ml-agent.md` the row is `bi | agent .claude/agents/ml-agent.md | n/a | n/a ...`. Purpose, tools, writes, outputs, handoffs and approval boundary print as `n/a`. The continuation line under the `other-roles.md` entry is **not read by validate or render** (their regex matches only `^- id: value`). So #216's "coverage map accurately reflects actual responsibilities" is only achievable by (a) the continuation line (human-readable, not rendered), (b) the origin note, and (c) a hand-written companion table (section 5, proposal). `coverage-map.md` is regenerated and CI fails if it differs from `render` output (`final.yml` "Generated files are committed"), so it must not be hand-edited. Source-read, not executed.
2. **No course id fits either agent.** The tool allows only the eight ids (`workspace.py:11`). The two free ids that carry an invitation ("student") and are least wrong are `bi` and `release`, and both lane files are poor matches (section 1.2). `tech` and `qa` are taken by role files, and `render`'s `known` set means a second `tech` line double counts (AUD-ROLES-2 section 6, R2: probable quirk, not a route). Saad's ruling accepts this ("where appropriate"); the mismatch should be stated in the notes, not hidden.
3. **Handoff front matter is limited to role and person ids** (`validate.py` lines 207-215: `from`/`to` must be in `ROLE_IDS` plus `student`, `instructor`). A course-format handoff "from `bug-fix`" is a validation error. The chain must be written as `release` (Bug Fix) with the real identity stated in the body, or the real identity kept only in the dev-repository reports.
4. **The tool's `revised` flag is mechanical and already true for `qa`.** `status.py`: a role file is `revised` if it was edited after a handoff from it was first committed. Official `roles/qa.md` was edited by f306dbc (2026-11-27T17:47:04Z) after `handoffs/2026-11-24-qa-to-tech.md` was added (76d2039, 17:21Z). The tool therefore already shows `revised`. Whether the 11-27 edit is a handoff-exposed weakness is a human judgement and the record says it was not (section 4). `status.py` only reads `roles/<id>.md`, so a revision of a native-only or external agent never shows in the map.
5. **Dates.** From `columns.json`@939a445: `dates.strict` is 2026-12-17 (UTC; 7 p.m. ET Wed 12-16); `default_warning` 2026-11-30. AUD-ROLES-2 (read at 1e24720) said 12-05; that is superseded. Today the only team-tool warning is the floor line (`coverage-map.md`@939a445: "floor: 2 agents and 0 origin notes; G4 needs 3 and 1").

## 1. Registration plan under the external-agent mechanism

### 1.1 What counts, by source

| Fact | Source |
| --- | --- |
| `other-roles.md` takes `- <id>: student`, `not needed, <reason>` or `agent <path>`; id must be one of the eight | `validate.py` 165-186 |
| `agent <path>` is relative to the official repository root; a missing file is a **warning** ("names <path>, which does not exist"), but the id still counts as an agent | `validate.py` 184-188, 196 |
| Each non-starter id (`bi`, `release`, ...) needs an origin note: `handoffs/*.md` with front matter `from: student`, `to: <id>`, `kind: origin`, `column: production`, `date:`. Missing note: "<id> has no origin note in handoffs/" | `validate.py` 207-221; `origin-template.md` |
| "Why this agent" must hold at least two links: a markdown link `](` or a bare `https://` not preceded by `(` or a word character. A path like `docs/final/...@sha` is **not** a link | `validate.py` 15, 231-234 |
| Floor: agents (role files minus `not_used`, plus `agent` lines) at least 3 and origin notes at least 1 | `validate.py` 247-250 |
| Warnings through 2026-12-16 become errors from 2026-12-17 (no origin note, fewer than two links, id with no line, floor) | `validate.py` 117-121, 193, 230, 234, 250; README line 9 |
| It does **not** check: dates inside the note, that the links predate the agent's first commit, chains, Student decisions, revision rationale, that the `agent` file is what it claims | source read; people grade these |

### 1.2 Mapping, with fit stated plainly

| Real agent (native file at `main`) | Proposed course id | Why | What does not fit | Fit |
| --- | --- | --- | --- | --- |
| `ml-agent` (`.claude/agents/ml-agent.md`, created 9d50736 2026-12-02 21:18:38 -0500) | `bi` | `defaults/roles/bi.md`: measures, learning evidence, "report failed and inconclusive runs", "end every summary with the limits of the evidence". The ML Agent's backlog, diagnoses and training reports are evidence products | `bi` says "You do not edit game code". The ML Agent writes `agents/rl/**` (except weights) and `tools/rl/**`. The closer `bi` fit in this repository is the Evaluation Specialist (Gate 2) and the Telemetry Analyst, which have no origin evidence of their own on record | partial; the `other-roles` continuation line and note must say it edits ML code |
| `bug-fix` (`.claude/agents/bug-fix.md`, 9d50736) | `release` | Only id left that invites an agent and sits downstream of QA ("tagged candidate and checklist", verified packaging). The fix ends in a QA-verified, shippable build | `release` is packaging, instructions and archive. Bug Fix is corrective maintenance: root cause, targeted repair, regression test. The course lane that matches repairs is `tech` ("fixes to verify") or `qa` ("verified-fix record"), both taken | poor; the line must say "corrective maintenance, not release" |
| `tech-lead` | `tech` (role file, unchanged) | existing registration, official `roles/tech.md` | Native file carries the procedure; the official file is a tailored copy (COURSE_ROLE_MAP) | as registered |
| `qa` | `qa` (role file, unchanged) | existing | none new | as registered |
| `evaluation-specialist`, `telemetry-analyst`, `requirements-auditor`, `rules-reviewer`, orchestrator | none | native-only; no origin evidence on record for the first two; the last three are temporary or a review task | not registered; stated in the map | n/a |

Two choices are Saad's. **(a)** Which ids. The alternatives are no better: `design`, `producer`, `art` carry Saad's sentence that he owns them; `narrative` says "not needed". **(b)** One agent or two. The floor needs one new agent and one note. Registering both gives agents 4, notes 2; registering `bug-fix` only gives agents 3, notes 1. #195 says to use the friction rationale for both, and the evidence for Bug Fix (BF-1, BF-2) is the cleaner pair (AUD-ROLES-2 section 1). I do not choose.

Not verified: whether course staff accept one id per agent in this way. Saad's investigation result and any staff reply are not on record in the files I read (the readiness audit said the same). The professor's statement that outside agents "count in any assistant or format" is quoted in #216 and in README line 70; I did not see the message itself.

### 1.3 Exact lines (drafts for Saad to accept or change; the sentences are his)

`agent-team/other-roles.md`, replacing the current `bi` and `release` entries (current text read at 939a445: `bi` "I oversee evaluation and playtest analysis, supported by the Evaluation Specialist and telemetry tools. We can consider establishing a formal BI agent for G4 based on documented production friction."; `release` "I retain authority over merges, deployment, release approval and course submissions, with technical assistance from the production agents."):

```
- bi: agent .claude/agents/ml-agent.md
  — Covered by the ML Agent ("ml-agent"), not a business-intelligence analyst: PPO implementation, observation encoding, rewards, exploration, opponent sampling, training configuration, learning-curve analysis and the ML improvement backlog. It writes ML code and tests on ml/<task> branches and never starts a training run Saad has not named. I still oversee playtest analysis, supported by the Evaluation Specialist and the Telemetry Analyst (native agents, not registered).
- release: agent .claude/agents/bug-fix.md
  — Covered by the Bug Fix Agent ("bug-fix"), not a release manager: corrective maintenance of QA- or Evaluation-reported defects, one targeted repair plus regression test per cycle, returned to QA. I retain authority over merges, deployment, release approval and course submissions.
```

(Both continuation lines are my draft facts from `.claude/agents/{ml-agent,bug-fix}.md`@9d50736; Saad edits.) If only Bug Fix is registered, `bi` stays `student`.

Files to place in the official repository so the paths exist (validate warns otherwise): `.claude/agents/ml-agent.md`, `.claude/agents/bug-fix.md` (copies from `.claude/agents/` at the commit Saad chooses; `render` leaves non-`team-` agents alone, README line 52). Both reference a procedure file (`docs/final/orchestration/agents/{ml-agent,bug-fix}.md`); official `game/docs/final/orchestration/agents/` holds only the six older procedures (listing read 2026-12-05), so the two procedures need copying under `game/` too, or the native files need the official path. Official `.claude/agents/` today holds only `team-qa.md`, `team-tech.md`.

Origin notes (section 2): `agent-team/handoffs/<date>-student-to-bi.md` and `...-student-to-release.md`. `python -m team add` cannot create them (it accepts any of the eight ids but copies a role file and deletes the `other-roles` line, which would register a default role file instead). Create them by hand from `team/defaults/origin-template.md`.

### 1.4 Commands (not run; for a scratch clone, then one fast-forward push approved by Saad)

```
gh repo clone columbia-university-ai-games/final-saadsatter <scratch-dir>   # private; read, then branch
cd <scratch-dir> && git switch -c reg/g4 origin/main                        # must descend from 939a445 or later
# copy the two native agent files, the two procedures, edit other-roles.md, add the two origin notes
python -m team validate      # expect: no errors; warnings only for lane or missing-file issues
python -m team render        # writes agent-team/{team.json,board.html,coverage-map.md}; commit what it writes
python -m team validate      # the same command CI runs ("Validate your agent team")
python -m team render --today from-team-json && git add -N . && git diff --exit-code   # CI's "Generated files are committed"
```

What `validate` should then say (source-read): `Agents: 4 of 3`/origin notes 2 and no floor warning; no "has no origin note"; each note passes "at least two links" only if its Why-this-agent section holds two markdown links or `https://` URLs. `render` will show `bi` and `release` rows as `agent <path>` with `n/a` cells (finding 1). `qa` stays `revised`. CI also runs the game's fast test subset (`final.yml`); the official `main` was `success` on 939a445. Never force-push; #215 forbids hand-reproducing the professor's fix.

## 2. Origin-note drafts (one per new agent)

Links verified: each commit exists, is an ancestor of `origin/main`, and predates `9d50736` (first commit of both agents, 2026-12-02 21:18:38 -0500). Line references re-read at the shas below. URL base `https://github.com/SaadSatter/shadow_masque/blob/<sha>/<path>` (repository reported public by `gh api`). **Friction narrative, Use/Produce/Accepted when edits and the Student decision are left blank, "Saad writes".** Candidate extra links and caveats (BF-3 and ML-3 share one turn and must not serve both notes; no turn asks to "investigate weaknesses in learned behaviour"; BF-3/BF-4/BF-2b exact text not committed) are in AUD-ROLES-2 sections 3, 4, 7 and are not repeated.

### 2.1 Bug Fix: `agent-team/handoffs/2026-12-0X-student-to-release.md` (date = the day Saad writes it)

```markdown
---
from: student
to: release
kind: origin
column: production
date: 2026-12-0X
---
## Why this agent
Saad writes the account of the friction here. Two instances, both before the agent's first commit (9d50736, 2026-12-02 21:18:38 -0500):
- [Saad on T18, 2026-11-24 23:27 ET: "let's add the server crash fix" (decisions #62, #63)](https://github.com/SaadSatter/shadow_masque/blob/d5f51d4/docs/final/orchestration/DECISIONS-2026-11-24.md#L125-L130)
- [Saad's T23 playtest bug report, 2026-11-25 22:52 ET (decision #93)](https://github.com/SaadSatter/shadow_masque/blob/5f783d5/docs/final/orchestration/DECISIONS-2026-11-24.md#L250-L256)
## Use
Draft facts, Saad edits: a committed QA or Gate 2 defect handoff naming the reviewed commit, steps, failing test and expected behaviour (`.claude/agents/bug-fix.md`@9d50736). Real identity: the Bug Fix Agent, registered here under `release` by path (`other-roles.md`), not a release manager.
## Produce
Draft facts, Saad edits: one targeted repair on `fix/<task>-c<n>` with regression coverage, and a report to QA. No new features, no test weakening, no merge, no Student decision.
## Accepted when
Saad writes.
## Evidence
Saad writes. (Chain evidence: section 3 of this package.)
## Student decision
Saad writes.
```

### 2.2 ML Agent: `agent-team/handoffs/2026-12-0X-student-to-bi.md`

```markdown
---
from: student
to: bi
kind: origin
column: production
date: 2026-12-0X
---
## Why this agent
Saad writes the account of the friction here. Two instances, both before the agent's first commit (9d50736, 2026-12-02 21:18:38 -0500):
- [Saad, 2026-11-24 21:46 ET: "Another claude code session is working on the PPO and RL agent. I want this to clean up the game play." (decisions file)](https://github.com/SaadSatter/shadow_masque/blob/53e7ece/docs/final/orchestration/DECISIONS-2026-11-24.md#L87-L93)
- [Saad, 2026-11-29 23:17 ET: "Can we work on making the game a side scroller on continuous maps? We will worry about the retraining later." (decision #152)](https://github.com/SaadSatter/shadow_masque/blob/a46dab4/docs/final/orchestration/DECISIONS-2026-11-28.md#L69)
## Use
Draft facts, Saad edits: an approved ML task brief or a read-only PPO investigation (`.claude/agents/ml-agent.md`@9d50736). Real identity: the ML Agent, registered here under `bi` by path, not a business-intelligence analyst.
## Produce
Draft facts, Saad edits: ML code and tests on `ml/<task>`, an ML backlog, a report to QA. No training without Saad naming the run; no H7 access (#189).
## Accepted when
Saad writes.
## Evidence
Saad writes.
## Student decision
Saad writes.
```

Both notes are **drafts of structure, not of Saad's words**. The ML pair shows PPO work and gameplay competing (ML-1, ML-2). It does not show the "investigate weaknesses" ask (AUD-ROLES-2 section 4). If Saad prefers, ML-4 (`DECISIONS-2026-11-28.md` lines 81-89@5ad7597, 2026-11-30 19:48 ET, training strategy) or ML-5 (lines 96-103@daa8e48, 23:13 ET, encoder change) may replace either link; do not use #163 (55ddf94) for both notes.

## 3. Three-role chain with two committed handoffs

### 3.1 Recommended chain: T43, `tech` (Tech Lead) -> `qa` (QA) -> `release` (Bug Fix, registered by path)

This is the only chain on record with three distinct roles and a registered-agent role in the middle of a real repair. The chain continues one step further (Bug Fix back to QA); the course counts two handoffs, so I give the first two as the pair and the next two as supporting evidence.

| # | Handoff (dev-repository file) | From -> to | Commit | Consumed (as written in its header) | Pushed branch | On `main`? |
| --- | --- | --- | --- | --- | --- | --- |
| H1 | `reports/T43-tech-lead.md` (`HO-T43-tech-lead`, 2026-12-02) | tech-lead -> qa | da00e71 (2026-12-02 21:38:47 -0500) | `tasks/T43.md@fb9a410` | `task/T43` | no |
| H2 | `reports/T43-qa-defects.md` (`HO-T43-qa-defects`) with `reports/T43-qa.md` (verdict REJECT, QA-F1 major) | qa -> bug-fix | 91aaa92 (22:43:53 -0500) | `reports/T43-tech-lead.md@da00e71` | `gate/T43-qa` | no |
| H3 | `reports/T43-c1-bug-fix.md` (`HO-T43-c1-bug-fix`) | bug-fix -> qa | a518c71 (23:37:59 -0500) | `reports/T43-qa-defects.md@91aaa92`, `reports/T43-qa.md@91aaa92` | `fix/T43-c1` | no |
| H4 | `reports/T43-c1-qa.md` (ACCEPT WITH NOTES, QA-F1 fixed) | qa -> orchestrator | ec1267c (2026-12-03 00:03:06 -0500) | the H3 report | `gate/T43-c1-qa` | no |

Reading REVIEW_LOG (2026-12-03 "T43-c1 Gate 1"): "Chain: T43-tech-lead@da00e71 -> T43-qa REJECT@91aaa92 -> T43-c1-bug-fix@a518c71 -> T43-c1-qa@ec1267c. First ARCH-2 corrective cycle, passed in c1."

Course-format copies (`agent-team/handoffs/`, written by the producer from the dev reports, not the other way): `2026-12-02-tech-to-qa-T43.md` (`from: tech`, `to: qa`, `column: production`) and `2026-12-02-qa-to-release-T43-defects.md` (`from: qa`, `to: release`, body states "release = the Bug Fix Agent, registered by path"). Each copy needs Use, Produce, Accepted when, Evidence from the dev report with the commit link, and a Student decision written by Saad. The tool only checks that the file parses, that `from`/`to` are ids and that the column exists; it does not check the chain. `routed` in `team.json` is true when "Student decision" is non-empty (`render.py` `_section`).

The chain also gives a defect that a gate caught (QA-F1: the hosted archive omitted `agents/disguise_baseline.py`), a repair by a different agent, and a re-check by QA. Evidence of genuineness: the repair is a 3-line change in `tools/web/build.py` plus a regression test (a518c71 `--stat`: 4 files, +70/-2), and Gate 3 later rejected the line for a separate repository invariant (QA-committed PNGs; section 4.3), which was routed to Bug Fix again as T43-c2.

### 3.2 Where Saad's decisions belong (existing recorded decisions quoted; new ones blank)

| Point | Recorded decision (verbatim, `DECISIONS-2026-11-28.md`) | New Student decision |
| --- | --- | --- |
| Before H1 (the route and the task) | #187 (2026-12-02, recorded 017eb00 at 21:17:23 -0500): "I approve ARCH-2 at b4f1d12, subject to the following adjustments." Routing "Tech Lead -> QA; ML Agent -> QA; QA -> Bug Fix -> QA". Also #192: the T43 baseline is in the ARCH-2 backlog | Saad writes, on the handoff file H1 copy: accepted, or changed, and why |
| At H2 (QA REJECT, to Bug Fix) | #194 (recorded 4685bad, 2026-12-02 22:45:55 -0500, two minutes after QA's commit 91aaa92): "Dispatch Bug Fix on T43-c1 using QA's committed defect report. The approved file-scope expansion stands." And: "This is a genuine example of the friction that motivated the Bug Fix Agent and may be useful G4 production evidence." (The expansion of file scope to `tools/web/build.py` is the orchestrator's ordinary approval under #188.) | Saad writes his own decision field on the H2 copy; the quoted #194 is recorded history, not a substitute |
| After H3/H4 (acceptance) | #202 (2026-12-03): "I accept the reported closures of T43, T44, M2 and M3." | Saad writes, if he wants a third decision |
| T43 Gate 3 | the Gate 3 PNG defect and #201 (76b18b8, 2026-12-03 03:17:28 -0500): "Bug Fix removes PNGs (Recommended)" (relates to H4's follow-up, not the pair) | n/a |

**Caveat to state, not hide:** #194's sentence about "G4 production evidence" is dated after the agents' first commit; it is a statement of intent, not a friction instance, and must not appear as one of the two origin links. The two real Student decisions needed for the chain are for Saad; I leave them blank.

### 3.3 Alternatives

| Chain | Roles | Evidence | Why second choice |
| --- | --- | --- | --- |
| TR-2: ML Agent -> QA -> Evaluation Specialist | `bi`(ml) -> `qa` -> (none) | `ml/TR-2-R` 4b7b441; QA e2019b7 (2026-12-05 01:55:27 -0500); Gate 2 1bb3089 (01:57:18) | The third role has no course id; the Evaluation Specialist is native-only |
| CI-T: Tech Lead -> QA -> Bug Fix | `tech` -> `qa` -> `release` | QA Gate 1 658699f (REVIEW_LOG 2026-12-05 "CI-T"); Bug Fix handoff `CI-T-qa-defects.md` "ready" | Not complete: Gate 3 waits on Saad's existing-test ruling; do not use until the repair exists |
| Existing official `handoffs/` | `qa` -> `tech` twice | `2026-11-24-qa-to-tech.md` (decision written lines 120-126), `2026-11-24-qa-eval-to-tech-T18.md` (Student decision **empty**, line 41 read at 939a445) | Two roles only; this is the G2/G3 evidence |

## 4. Handoff-driven agent revision

Course test: a committed handoff exposed a weakness in an agent, and a later committed change to that agent's definition or role file fixed it, with before and after. I list only cases where the change is committed and the sha ordering holds. All shas below exist on pushed branches; those marked "main" are ancestors of `origin/main`.

### 4.1 Cases that qualify, with limits

| ID | Handoff that exposed it | Weakness | Change (before -> after) | Agents changed | Limits |
| --- | --- | --- | --- | --- | --- |
| R-A | `reports/A1-qa.md` (`HO-A1-qa`, `from: qa`, verdict REJECT) at **5a6abcc** (2026-12-02 21:21:55 -0500) on `gate/A1-qa`; re-check **e0f2d21** (21:23:18) ACCEPT WITH NOTES | F1 major: the ML Agent files did not carry #191's ban on expanding the PPO action interface for trap placement. F2 major: `.claude/agents/qa.md` said "fixes go back through the orchestrator to the Tech Lead", contradicting v2 routing to Bug Fix. Minor F3-F8 (eval role, write sets, weights writer, ML investigation wording, template header, one-suite rule) | **ed3b40e** (21:22:39, main; before = parent 9d50736): `.claude/agents/qa.md` now "on REJECT you write a defect handoff to the Bug Fix Agent"; `agents/ml-agent.md` gains the trap rule (#191), a weights rule (F5) and investigation limits (F6); `qa.md`, `tech-lead.md`, `evaluation-specialist.md`, `orchestrator.md` edited. **be2f34a** (21:23:33, main) for R1, R3, R5 | `qa` (registered as course `qa`), `ml-agent`, `tech-lead` | The handoff is addressed to the orchestrator, not to the changed agent. It was written 3 minutes after the agents' first commit, so for `ml-agent` and `bug-fix` it exposed a weakness in the definition before any use. The report's own branch (`gate/A1-qa`) is pushed, not on `main`. Strongest on the diff for `qa` (F2). The official `roles/qa.md` was **not** changed by this and does not mention Bug Fix routing (grep of the file at 939a445 found no "bug-fix", "reject" or "author") |
| R-B | `reports/SMOKE-01-qa.md` (QA gate report) at **3bb36f5** (2026-11-24 13:27:27 -0500), plus the chain's worker commits showing Saad as author | Worker commits `fc16525` and `3bb36f5` listed Saad as author, because the worktree inherits his git identity; `source_commit` could not name its own commit; QA minor finding about the CLAUDE.md AI-rival paths | **2a76b0d** (13:30:04, main): adds the "commit as yourself, `--author`, trailer" paragraph to `.claude/agents/{tech-lead,qa,evaluation-specialist,requirements-auditor}.md` (+3 lines each), a header-meaning fix in `reports/_TEMPLATE.md` and `HANDOFF_PROTOCOL.md`; commit message: "fixes exposed by the SMOKE-01 handoff chain" | `tech-lead`, `qa` (and two non-registered agents) | SMOKE-01 was a smoke test of the handoff mechanism, not a production task. The change is to identity hygiene, not to agent judgement. It predates the official `roles/tech.md` and `roles/qa.md` (tailored 2026-11-27), so the official files carry the result but show no revision for it |

Neither R-A nor R-B was done "for the course": both are in the repository's own history before G4 was planned. Whether either counts is **Saad's decision**. I would not present R-A as a single weakness in a single agent (it is eight findings across several files); R-B is closer to one clean cause and one clean change.

### 4.2 Not qualifying (do not claim)

| Candidate | Why not |
| --- | --- |
| Official `roles/qa.md` edit f306dbc (2026-11-27T17:47:04Z) | The commit message cites decisions #121/#122 (a permission rule). It is a decision, not a weakness a handoff exposed. The tool shows `revised` for it mechanically (finding 4); do not call it qualifying unless Saad says so |
| A2 allowlist 6bd1284 (2026-12-02 22:40:10 -0500) | Found by the restarted orchestrator when it could not dispatch (`REVIEW_LOG.md` 2026-12-02 A2 row), not through a handoff. The orchestrator is not a course role |
| T43 QA-F1 | Exposed that the T43 brief's write set omitted `tools/web/build.py`, but no commit after da00e71/91aaa92 changes `.claude/agents/tech-lead.md` or `agents/tech-lead.md` (`git log -- .claude/agents docs/final/orchestration/agents` ends at 6bd1284) |

### 4.3 An honest new revision, not yet done

`REVIEW_LOG.md` (2026-12-03, T44 Gate 3) records the lesson "QA evidence must not include image files (image rule); add to QA brief template." The exposing handoff is `reports/GATE3-screenshots-defects.md` (`HO-GATE3-screenshots-orchestrator`, orchestrator -> bug-fix, **76b18b8**, 2026-12-03 03:17:28 -0500, on `main`), which names QA's committed PNGs (3286e3e, d984ab2) as the cause of `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` failing. A grep of `.claude/agents/qa.md` and `docs/final/orchestration/agents/qa.md` at 47fe817 finds no "png", "image" or "screenshot" rule (`agents/qa.md` line 44 says only "save screenshots as evidence"). No later commit changed either file, so the lesson was **recorded but not applied**. To make it a genuine, dated revision (never backdated):

1. Saad (or the orchestrator under a brief) edits `agent-team/roles/qa.md` (and the native `.claude/agents/qa.md` and `agents/qa.md`) so QA stores a SHA-256 plus a text description and keeps images outside git (#201).
2. `python -m team render`; commit the role file with the rendered files. Because the handoff from `qa` predates the edit, `status.py` keeps `revised`.
3. A short before/after note names the trigger: `GATE3-screenshots-defects.md`@76b18b8 and decision #201 (76b18b8's parent chain; recorded 03:17:28 -0500). The commit date is the real date of the edit (2026-12-05 or later).
4. A regression test is optional but strengthens it: a QA-side check that its own committed evidence contains no image (existing-test edits need Saad).

This costs one small edit and is the honest route if neither R-A nor R-B satisfies Saad.

## 5. Updated coverage map (proposed text)

Replaces the "Mapping" and "G4" sections of `COURSE_ROLE_MAP.md` (47fe817 text is stale: it says `agent-team/` does not exist, G4 recording Sat 2026-12-05, "evaluation-specialist: No", and maps the course ids as if native agents were renamed). Proposed text, for Saad's approval of every line:

> **Principle (#216, 2026-12-05).** Real identities are kept. The course tool's eight ids are slots, not names. A native agent registered under an id by path (`<id>: agent <path>`) keeps its own name, file and responsibilities; the continuation line in `other-roles.md` says what it really does. The generated `coverage-map.md` prints only `agent <path>` and `n/a` for such rows, so this table is the readable map.

| Native agent | Real responsibility | Course id | Registration | Counts? | Note |
| --- | --- | --- | --- | --- | --- |
| Orchestrator (main session) | routing, gates, records | none | none | No | execution architecture; Saad stays producer |
| `tech-lead` | engine, gameplay, scripted baselines, web/server/render, infrastructure (`pop/ render/ web/ server/ play.py agents/*.py`, A1-QA F4) | `tech` | role file `agent-team/roles/tech.md` | Yes (starter) | `roles/tech.md` is the course source; native file carries the procedure |
| `qa` | independent verification, tests, defect handoffs; never production code | `qa` | role file | Yes (starter) | `revised` per tool; see section 4 |
| `ml-agent` | PPO, encoder, rewards, training config, ML backlog; writes `agents/rl/**` except weights, `tools/rl/**` | `bi` (nominal; partial fit) | `- bi: agent .claude/agents/ml-agent.md` + origin note | Yes, once the note has two links | does not edit game code outside `agents/rl`, `tools/rl`; not a BI analyst |
| `bug-fix` | corrective maintenance from a committed defect handoff, two cycles then escalate | `release` (nominal; poor fit) | `- release: agent .claude/agents/bug-fix.md` + origin note | Yes, once the note has two links | not a release manager; Saad keeps merges and release |
| `evaluation-specialist` | Gate 2: AI/baseline/hidden-information changes, evaluation suite | none | none | No | no origin note on record; Saad may add one with predating evidence |
| `telemetry-analyst` | reads playtest logs, reports counted facts | none | none | No | decision #69; never interprets |
| `requirements-auditor` | read-only compliance | none | none | No | temporary |
| `rules-reviewer` | rules review | within `qa`'s rule-change check | none | No | review task |
| In-game PPO rival | the opponent | none | none | No | "Your in-game agent is separate" |
| Course roles producer, design, art | Saad | `student` lines | `other-roles.md` | n/a | unchanged in the official file |
| Course role narrative | not needed | | `other-roles.md` | n/a | unchanged |

For the hand-written companion (suggested `agent-team/external-agents.md`; not read by validate or render by source, so it cannot fail CI; confirm by running `validate` in the scratch clone before relying on it), use the columns `FINAL_REQUIREMENTS.md` section 4 asks of each agent: path, purpose, context, tools/write permissions, outputs, handoffs, evaluation, approval boundary. Facts to fill from the native files (not from me): tools `Read, Grep, Glob, Edit, Write, Bash` (both), worktree isolation, model `claude-sonnet-5-5`, no Agent tool; boundary text from `.claude/agents/ml-agent.md` and `bug-fix.md`@9d50736 and fixes ed3b40e, be2f34a.

## 6. G4 checklist and tracker

Dates: internal target Fri 2026-12-11 (#216); official G4 recording Mon 2026-12-14 23:59 ET (#215); team-tool warnings through Wed 12-16, errors from 12-17 UTC (7 p.m. ET 12-16); G5 Fri 12-18 19:00 ET. Statuses are as of 2026-12-05 and from committed files only. Owner: S = Saad (voiced, approval, recording), O = orchestrator, A = agent. "Target" is a proposal unless marked.

| # | Section | Requirement (short) | Label | Status | Evidence | Owner | Target |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | Official repository, README links, graded version = last push to `main` | [R] | PARTIAL | Official `main` 939a445, `Final` run success (G4-readiness-audit r1). Official `game/` copy is the 11-27/28 build; the shipped candidate is not in it | S pushes; A prepares | last push before 12-14 23:59; plan 12-12 |
| 2 | 2 | Tracker: Tasks, Weekly PPP, Risk Register | [R] | PARTIAL | `docs/final/TRACKER.md`@50e5706 (2026-11-28); risk register in `PROJECT_PLAN.md` "Risk Register update, 2026-11-28" | O, S owns ratings | 12-11 |
| 3 | 2 | Deterministic CI on every PR | [R] | PARTIAL | Official: success on 939a445. Dev: PR CI times out; CI-T Gate 1 ACCEPT WITH NOTES (658699f) but 6 M3 golden-digest tests fail on Linux; Gate 3 waits on Saad's existing-test ruling (REVIEW_LOG 2026-12-05) | A, S ruling | 12-08 (proposal) |
| 4 | 3 | GDD and Configuration, dated "Changes since the last gate" for G4 | [R] | PARTIAL / stale | latest entry "as of 2026-11-26" in both; none for TR-1, TR-2, #152-#216 | A (tech-lead), S approves | draft after candidate freeze; final 12-11 |
| 5 | 3 | Executable agent extension and complete manifest | [R] | PARTIAL / stale | `agent-config.json` dated 2026-11-24 names run-1 weights and `orch/preview` locations; skills `evaluate-rival`, `session-evidence`, `game-rules-audit` exist | A | with candidate integration |
| 6 | 4 | At least three production agents, one added on evidence | [R] | MISSING (2 of 3) | `coverage-map.md`@939a445 | S decides path (section 1) | decision 12-07 (proposal); pushed 12-12 |
| 7 | 4 | Origin note(s), two dated links before first commit | [R] | MISSING (0 of 1) | no `student-to-*.md` at 939a445; link candidates verified in section 2 | S writes | draft 12-09; committed 12-12 |
| 8 | 4 | Coverage map, every role one line | [R] | PARTIAL | `other-roles.md` and map@939a445 cover all eight roles; new rows follow registration | S; A re-renders | with #6 |
| 9 | 4 | Chain of three roles, two handoffs, student decisions | [R] | PARTIAL | chain exists (section 3, T43, pushed branches); no course-format handoff for it; official: one decision written, one empty (T18) | S writes decisions; A formats | drafts 12-09 |
| 10 | 4 | One agent revised because a handoff exposed a weakness | [R] | PARTIAL | mechanical `qa` `revised`; qualifying cases R-A, R-B for Saad; honest new case 4.3 not yet done | S picks | edit by 12-11 |
| 11 | 5 | Fuller live/deterministic evaluation suite, results recorded | [R] | PARTIAL | TR-1, TR-XP, TR-XF, TR-2 (PASS 6/6, #212; REVIEW_LOG 2026-12-05); "fuller live suite" is the local PPO suite (#146); no paid call | S, A | H7 12-09/10 if authorised |
| 12 | 5 | H7 held-out run (frozen candidate, single use) | [+] | BLOCKED | needs re-freeze, test amendment and Saad's quoted authorisation (#203, INT-P section 7); not run | S | 12-09/10 |
| 13 | 5 | Human playtests assess experience; model-grading validated | [R] | PARTIAL | `playtest/LOG.md`: P01 only (2026-11-27 XGJT, run-1, six-room build; H3 not assessed) | S runs | sessions by 12-11 |
| 14 | 5 | G2/G3: external core-loop player | [R] | PASS (with a limit) | P01 session, `LOG.md` section 3; the log records H3 "not assessed" | n/a | n/a |
| 15 | 5 | Between G2/G3 and G4: external test of a revised encounter, finding linked to a change | [R] | MISSING | `LOG.md` sections 7, 8: "No change yet"; no Session R | S | needs a finding, change, success criterion first |
| 16 | 5 | G4: post-Alpha external release playtest, triage, verified fixes | [R] | MISSING | no second player; no release build | S | by 12-11 |
| 17 | 5 | At least two distinct external players across G2-G4 | [R] | PARTIAL (1 of 2) | `LOG.md` section 3 table: P01 only | S | 12-11 |
| 18 | 5 | Final playtest log (hypotheses, consent, observations before interpretation, build/config, changes, verification) | [R] | PARTIAL | kit frozen v0 (#126); sections 5, 7, 8 empty | S, A copies counts | final at G5 |
| 19 | 6 | End-to-end playable game, deployed in-game AI, fallback, replay instructions, archived runnable release | [R] | PARTIAL / BLOCKED | INT-P Gate 3 closed 2026-12-05; INT-I dispatch authorised as preparation only; PR #46 draft, unmerged; no tag; AI mode in the playable build still runs run-1 weights per INT-P (cea49cb section 9) | S approves | candidate frozen 12-08 (proposal) |
| 20 | 6 | Alpha/Beta/Gold checks (#140) | [R]/[G1 plan] | UNVERIFIABLE | no dated Alpha or Beta check record found; Saad decides whether superseded | S | record by 12-12; never backfill |
| 21 | 6 | G4 recording 3-5 min | [R] | MISSING | none on record | S | record 12-13/14 |
| 22 | 6 | Three Braintrust replies before class | [R] | NOT VERIFIED | deadline not confirmed against the course page | S | confirm |
| 23 | 6 | G5: AAR, retrospective, appendix, peer builds (release phase Dec 15-17), finals signup, final log | [R] | MISSING (not due) | `columns.json` G5/release columns; #215 gives G5 12-18 19:00; `FINAL_REQUIREMENTS.md` finals dates (signup 12-14, submit 12-23) not verified | S voiced; O collects evidence | 12-15 to 12-18 |
| 24 | 4 | Scope changes since G1 with dated Saad decision | [R]/[G1] | PASS (record) | `SCOPE_LOCK.md`; scroll line (#152), trap key, side scroll recorded in `DECISIONS-2026-11-28.md` | n/a | n/a |

Tracker and playtest evidence status: TRACKER and `LOG.md` are as stated above. Session records on `main` end at the numbered S21 (2026-11-28); no record for 2026-11-29 to 12-05 (see section 7).

### G2/G3 blockers

None open that I can verify: G2/G3 was submitted (STATUS 2026-11-28; official `main` 1e24720). Open residue: the T18 handoff's Student decision is empty (official `2026-11-24-qa-eval-to-tech-T18.md` line 41); P01's H3 is "not assessed".

### G4 blockers (ranked)

1. Registration and origin note(s): Saad's path choice, two links per note, voiced text (#6, #7). Floor becomes an error on 12-17 UTC.
2. Second external player on the candidate build (#13, #16, #17); depends on INT-I and the route to `main`.
3. Candidate integration, H7 and release: PR #46 merge, existing-test edits, route to `main`, H7 authorisation all unapproved (#215 authorises none).
4. Chain Student decisions and course-format copies (#9); T18 decision.
5. Qualifying revision (#10).
6. Stale GDD, Configuration, `agent-config.json`, session records, tracker (section 7).
7. CI: dev full-suite timeout and the 6 Linux digest failures (#3).
8. Recording and Braintrust (#21, #22).

## 7. Remaining documentation requirements

| Document | What is stale or missing | Evidence | Who |
| --- | --- | --- | --- |
| `docs/final/GDD.md` | Last "Changes since the last gate" entry "as of 2026-11-26" (task T10b). Missing: side scroll (#152), trap key, PPO policy TR-1/TR-2, specialist opponents (T43, T44), lurker, sampled inference closure (#211), disclosure of confounds | file header and line 9 | A (tech-lead), Saad approves; dated entry on top, history kept |
| `docs/final/CONFIGURATION.md` | Same dates. Missing: effective rival provenance and weights SHA-256 (TR-2 candidate `254690a8...ebab`, REVIEW_LOG 2026-12-05), timeout and fallback values after integration, encoder view fields (CQ-1, #179-#186) | file line 8 | A |
| `agent-config.json` | `updated` 2026-11-24; status note says PPO code is on `orch/preview` and run-1 weights shipped; no entry for `ml-agent`, `bug-fix`; test command and CI path need refresh | file lines 3-4, 26, 63 | A with candidate integration |
| Session records (`session-evidence`) | `docs/agent-sessions/` numbered records end at S21; no S22+ for 11-29 to 12-05 (TR-1/TR-2, ARCH-2, A2, T43/T44, TR-XP/XF, INT-P). Also "not yet committed" excerpts from AUD-ROLES-2 section 7 (BF-3, ML-3, BF-4, BF-2b) | `ls docs/agent-sessions` | O, with Saad's redaction OK |
| Risk register | Last update 2026-11-28; new risks since: H7 single use and containment (`INCIDENT-H7-2026-12-03.md`), dev CI timeout, storage, G4 date shifts. Ratings are Saad's (labelled "Proposed" if added) | `TRACKER.md` line 117 | O proposes, S rates |
| Playtest log | Sections 2, 3, 5, 7, 8 for new sessions; protocol amendments (section 8) are a new version | `LOG.md` | S, A copies counts |
| `REQUIREMENTS_CHECKLIST.md`, `EVIDENCE_INDEX.md`, `README.md`, `PROJECT_PLAN.md`, `COURSE_ROLE_MAP.md` | Still show G4 as Sat 12-05 or Mon 12-07 (INT-P section 9 confirms the checklist is stale) | `docs/final/REQUIREMENTS_CHECKLIST.md` header 2026-11-26 | O |
| Official `game/` copy | The 11-27/28 copy; `game/agent-config.json`, `game/docs/...` carry the same staleness | official tree listing | A prepares, S pushes |

## 8. External playtesting protocol draft (input: INT-P section 6, `cea49cb:docs/final/orchestration/proposals/INT-final-candidate.md`)

Uses the frozen kit (`docs/final/playtest/{PROTOCOL,CONSENT,QUESTIONNAIRE,OBSERVATION_TEMPLATE,TELEMETRY}.md`, approved 2026-11-27, decision #126). A change to the kit is a new protocol version approved by Saad. Agents never act as player or observer and never fill a sheet. **All thresholds below are proposals for Saad to accept, change or reject before the first session.**

| Step | Draft |
| --- | --- |
| Players | At least two new external players beyond P01 (P02, P03), a target of four to six if time allows. Not Saad, not on the project, not an agent. A returning P01 is a returning player, not a new one. Course floor: two distinct external players across G2-G4; today one |
| Consent | Read `CONSENT.md` aloud word for word, before play. Option (b) (telemetry) only on a build where the facilitator has seen the file saved, otherwise option (a). Anonymous player codes. The player may stop at any time; stopped rounds are recorded as stopped. Publication of notes only if the player agrees. Record consent time and who read it (`LOG.md` section 3) |
| Build id | Exact integration commit (full sha) and weights SHA-256 in `LOG.md` section 2 for every session, plus launch command, time limit, baseline version, seeds. A session on another commit or weights is recorded as such and not pooled |
| Session types | A (core loop, about 20 min, up to three rounds). B (X/Y blind, counterbalanced, baseline-4 against the candidate) only if Saad wants H1/H2 tested, after QA checks the two-seat ground-truth trace and sealed condition code (INT-P: status not verified). R only with a finding, a change and a written success criterion before the session; "the rival is now the TR-2 candidate" is not targeted at P01's combat finding, so label it A unless Saad writes a criterion |
| Telemetry | `python -m server --playtest`, schema 2: per round `hit`, `heart_lost`, `idle`, `duel_end`, `forfeit`, `rematch`, plus the host summary (engine reason, seed, fallbacks, policy errors). Files stay on the host; never hand a seat file to a player. The Telemetry Analyst reports counted facts only (decision #69), after the sheet is committed |
| Sheet before interpretation | Observation sheet filled live (timestamps of first sight, first exchange, stand-off over 30 s, "the rival never came", spoken frustration, rematch within 30 s, changed approach after a loss). Sheet committed or copied unchanged into `LOG.md` section 4 before any analysis. Questionnaire part R: tension R1, identification R2/R3, fairness R4, rematch R5. Only Saad writes section 6 (interpretation) and any decision |
| Triage | Each finding gets: source row, class (below), severity (blocker / major / minor / cosmetic, the QA procedure's scale), decision by Saad, task, commit, and a verification row in `LOG.md` sections 7 and 8. "No encounter" and stopped rounds stay in the counts. A finding with no change is recorded as "no change", with Saad's reason |
| Verified fix | A fix counts only when verified: a new failing-then-passing test, a trace or a re-play by an external player, recorded in section 8 with commit and result. A re-playtest is a Session R only if its success criterion was written first |
| Proposed thresholds (INT-P 6.3, engineering judgement, not statistics) | Technical failure: any policy error, rival fallback, crash, aborted duel or failed weights check, in any session, goes to Bug Fix and QA, not training. Stalemate or non-engagement: in at least two different players, at least one round that ends `draw:time_up` or with no exchange of blows for the last 60 s while the rival is in view or has been seen, plus an observation "rival did nothing" or "stood still"; report with traces, any training change is a new proposal. Experience: at least half the players and at least three give fairness R4 at 3 or below with a complaint about repeated disarm or attack sequences, or at least half stop early because of the rival; an experience finding for Saad, a balance question rather than a training question. Not triggers: the rival beating the human, a single player's frustration, an unconfirmed hypothesis (the rival need not win, `FINAL_REQUIREMENTS.md` section 1) |
| Schedule | Build id fixed by candidate freeze (12-08 proposed); sessions 12-09 to 12-11; triage and verified fixes by 12-12. A second training iteration after the sessions is very tight (INT-P section 6.3); #213 says none unless a significant weakness is shown and Saad judges it warrants one |
| Limits | Four to six players is no test of significance; report every round. Do not claim identification results from Session A. Telemetry has the human seat only; the AI seat has no log of its own |

## Contradictions (open)

- G4 date: `FINAL_REQUIREMENTS.md` (Sat 12-05), `PROJECT_PLAN.md` (Dec 7), `STATUS.md` ("G4 = Fri 2026-12-11"), `COURSE_ROLE_MAP.md` (recording Sat 2026-12-05), `REQUIREMENTS_CHECKLIST.md` (Sat 12-05 / Mon 12-07), INT-P section 9 (G4 Fri 12-11) all disagree with #215 (Mon 12-14 23:59) and the official README@939a445. #215 and the official README control; 12-11 survives only as Saad's internal target (#216).
- `COURSE_ROLE_MAP.md` (47fe817) says `agent-team/` does not exist and maps `tech-lead`/`qa` to renamed course roles; official `agent-team/` exists since 2026-11-27 (032f996) and #216 forbids renaming. Section 5 gives replacement text.
- AUD-ROLES-2 (read at 1e24720) says strict date 2026-12-05; `columns.json`@939a445 says 2026-12-17. The 12-03 restart checkpoint repeats the older date.
- `STATUS.md` "Waiting on Saad ... target 12-05" for registration; superseded by #215/#216 (target 12-11 internal).
- The official `qa` `revised` flag is true by the tool's mechanical rule while the commit's recorded reason is a permission rule (#121/#122), not a handoff-exposed weakness. Both are true; do not present the flag as the G4 revision evidence.
- INT-P (cea49cb section 9) says the playable AI mode "runs the encoder-invalid ppo-run-1"; agent-config says run-1 weights shipped. Until INT-I lands, "deployed in-game AI" for G4 is not evidenced with the TR-2 candidate.

## Friction on record (paths and dates only; nothing inferred)

Bug Fix (all before 9d50736, 2026-12-02 21:18:38 -0500): `docs/final/orchestration/DECISIONS-2026-11-24.md` lines 125-130@d5f51d4 (2026-11-24 23:27 ET, #62/#63); lines 250-256@5f783d5 (2026-11-25 22:52 ET, #93); `DECISIONS-2026-11-28.md` line 80@55ddf94 (2026-11-30 18:26 ET, #163, exact items not committed); `docs/agent-sessions/13-flip-audit-review-fixes.md` line 16@6eaced5 (committed 2026-11-27, 2026-11-23 15:47 ET, weak match). ML Agent: `DECISIONS-2026-11-24.md` lines 87-93@53e7ece (2026-11-24 21:46 ET); `DECISIONS-2026-11-28.md` line 69@a46dab4 (2026-11-29 23:17 ET, #152); lines 81-89@5ad7597 (2026-11-30 19:48 ET); lines 96-103@daa8e48 (2026-11-30 23:13 ET). Full table and caveats: `reports/AUD-ROLES-2-auditor.md`@b91b261 sections 3-5. After the first commit and so **not** usable as friction: #194 (2026-12-02 22:45:55 -0500) and #187-#192 rationale. Design, art, evaluation/live and release/provenance friction (S12, S13, S04, S05-S07, c3aa550, bb89412, 0e5df5f) is listed in `COURSE_ROLE_MAP.md` from `reports/AUDIT-D-requirements.md`; I did not re-verify it here and no decision to add those roles is on record.

## Not verified

Staff position on two agents under distinct ids and on a companion table; that `validate` and `render` pass on the proposed configuration (not run); the exact Braintrust deadline; finals signup details; hosted-page content; branch protection on either repository; the recording; whether Saad's earlier investigation of "multiple specialized agents under tech or custom roles" (#195) produced a result (none in the files I read).
