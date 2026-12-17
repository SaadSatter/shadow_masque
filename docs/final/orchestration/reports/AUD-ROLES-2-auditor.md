---
handoff_id: HO-AUD-ROLES-2-requirements-auditor
task_id: AUD-ROLES-2
date: 2026-12-02 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/AUD-ROLES-2.md@202b7b6; reports/AUD-ROLES-auditor.md@1757027 (branch audit/AUD-ROLES)
source_branch: audit/AUD-ROLES-2
source_commit: 202b7b6 (base, `main`; this report's own commit is the branch tip)
reviewed_commit: n/a
verdict: n/a
scope: Saad's own requests as dated friction evidence for ML Agent and Bug Fix; course-tooling registration options with exact `validate` behaviour
next_action: Saad picks a registration path and the two links per agent; the orchestrator commits a redacted session-evidence excerpt for items marked "not yet committed"
student_decision_required: yes
---

# AUD-ROLES-2: Saad's own requests as friction evidence, and course-tooling registration options

Status: done. Read-only. I did not run the test suite, the official `python -m team` tool, any paid call or any training. The official repository was read with `gh api` (signed in, readable). Session logs were read read-only from `~/.claude/projects/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/*.jsonl`. Nothing was pushed.

**What this report does not do.** It writes no "Why this agent" text and no Student decision. Section 6 lists link candidates only and is marked DRAFT.

## 1. Result in one screen

- **Bug Fix: enough on record.** Two instances in Saad's own committed words (BF-1 "let's add the server crash fix", 2026-11-24 23:27 ET; BF-2 his T23 playtest bug report, 2026-11-25 22:52 ET), both quoted verbatim in `DECISIONS-2026-11-24.md` on `main`. Three more are usable (BF-3, BF-4, BF-5). Caveat: the evidence shows Saad reporting defects and repair tasks dispatched to the Tech Lead. It does not, by itself, show agents "pulled off new features". Only the T28-fix4 brief (BF-3) shows cleanup, a baseline change and a retraining proposal bundled into one Tech Lead task.
- **ML Agent: enough on record, with a gap.** ML-1 (2026-11-24 21:46 ET, "Another claude code session is working on the PPO and RL agent. I want this to clean up the game play") and ML-2 (2026-11-29 23:17 ET, "We will worry about the retraining later") show PPO work and gameplay work competing for his attention. Both are verbatim on `main`. ML-3 to ML-6 show him setting training strategy and baseline changes through the orchestrator to the Tech Lead. **I found no turn where Saad asks anyone to "investigate weaknesses in learned behaviour"** as a request. The closest are his playtest interpretation (2026-11-27, combat balance) and his PPP plan "investigate combat balance". Do not write that sentence in an origin note as if it were a quote.
- **Every Saad turn went to the orchestrator, not to the Tech Lead.** The Tech Lead received the work through a task brief ("Assigned: tech-lead"). The links below show both the turn and the brief.
- **All instances predate `9d50736` (2026-12-02 21:18:38 -0500).** The latest friction instance (ML-5) is 2026-11-30 23:13 ET. The ARCH-2 request (21:00 ET) and approval (21:16 ET) also predate it, but they state the rationale and are not friction instances.
- **Course tooling (section 5), source-read only:** there is no custom-id mechanism. Two `agent` lines for one id keep only the last. `roles/tech.md` plus a `tech: agent` line is not rejected, and by `validate.py` line 196 it counts the id twice; I flag this as a probable quirk, not a route. A role file with an id other than the eight is a validation **error** that also fails CI. The workable registrations are `<existing id>: agent <path>` for a role not yet added, with a matching origin note.
- **Dates:** the validator turns warnings into errors on **2026-12-05** (`columns.json` `dates.strict`). Today (2026-12-02) the official coverage map says "floor: 2 agents and 0 origin notes; G4 needs 3 and 1" as a warning.

## 2. Method and limits

- Candidates were found by searching the user turns (type `user`, not sub-agent turns) of all project transcripts for PPO, training, baseline, defect, fix and playtest words, then reading context. Turns that start "Another Claude session sent a message" are subagent hand-backs, not Saad, and were excluded.
- Timestamps in transcripts are UTC (`Z`). I converted to ET (UTC-5 in this period) and checked each against the commit time of the orchestration commit that recorded it. They agree to within minutes (column "Recorded").
- "Committed" means a verbatim quote exists on `main` at 202b7b6. Line numbers are at 202b7b6.
- No quote contains a key, an email or a personal detail. Pasted-block wrappers (`<pasted_content ...>`) are omitted from quotes.
- The brief says Saad's rationale was "recorded verbatim in substance". I did not treat that as a quote.

## 3. Bug Fix: Saad's own words

Session ids are full ids from the log file names. "L" is the line number in the `.jsonl`.

| ID | Saad's exact words | Session, line, time | Recorded (committed, verbatim?) | What followed | Maps to 1757027 | Strength |
| --- | --- | --- | --- | --- | --- | --- |
| BF-1 | "Its fine the way it is, let's add the server crash fix, also just to clarify we collect telemetry data of both players as they play right now or no?" | `a45fface-b27f-45ab-bc16-2c73d5c6f0a7` L712, 2026-11-25T04:27:04Z = 2026-11-24 23:27 ET | `docs/final/orchestration/DECISIONS-2026-11-24.md` lines 125 to 130 (#62, #63) @ d5f51d4 (23:27:41 ET): **verbatim, full sentence**. Also `docs/agent-sessions/20-orchestrator-gameplay-telemetry.md` line 19 @ fd07376 | Gate 2 finding EVAL-T18-1 (one room's `on_finish` error stops every room) returned to the Tech Lead as `T18-fix1` (`tasks/T18-fix1.md`: "Assigned: tech-lead"). The brief says "T19 is in progress on its own branch; do not touch its paths", so a repair task and a feature task ran side by side. `REVIEW_LOG.md` line 136 says T19 was "queued behind" T18 | New row (not in 1757027). Same pattern as B4 and B6 | **Strong** for "QA or Eval finding becomes a separate repair task". Not evidence of delay to T19 |
| BF-2 | "After running a playtest when I jump into a direction and try holding the left or right in air, it seems to register it and log it after I land (sequence, move left, jump and flip left, nothing is pressed but after landing player continues to move left a little)" | `a45fface-...` L2720, 2026-11-26T03:52:01Z = 2026-11-25 22:52 ET | `DECISIONS-2026-11-24.md` lines 250 to 256 (#93) @ 5f783d5 (22:52:43 ET): **verbatim, full** | Task T23, then `T23-fix1` and `T23-fix2` (`reports/T23-fix1-tech-lead.md`, `reports/T23-fix2-tech-lead.md` on `main`). `tasks/T23-fix1.md` says "Starts only after T22 closes" (#100) | New row. A defect chain | **Strong** (his own defect report, three tasks) |
| BF-2b | "I want to focus on T23 fix from a previous session, is that done?" (then a gameplay request: "every movement left or right, moves the player many units left and right, it shouldnt move them so much...") | `8e40f288-673a-4e35-9ce3-4719a7f7c80a` L7, 2026-11-26T06:02:51Z = 2026-11-26 01:02 ET | The second sentence only: `DECISIONS-2026-11-26.md` line 15 @ 2d59733. The first sentence is **not yet committed**; needs a session-evidence record | #105 "Dispatch now (Recommended)" for T23-fix1 once T22 closed. A repair and a feature idea in one message | Supports BF-2 | Medium (a repair waiting behind a feature chain, the opposite direction to "pulled off") |
| BF-3 | "Proceed with one targeted cleanup round on experiment/scroll, followed by browser validation." Item 1: "Fix the sword-landing discrepancy between guards and disguised rivals. Add a failing regression test first." Item 3: "Investigate the timing-sensitive test. Determine whether it measures a meaningful performance requirement or merely thread scheduling." (items 2 and the retraining paragraph are in section 4, ML-3) | `54bf85db-600b-4356-95f6-19154b045f5f` L1206, 2026-11-30T23:26:04Z = 2026-11-30 18:26 ET | First sentence only: `DECISIONS-2026-11-28.md` line 80 (#163) @ 55ddf94 (18:26:29 ET). Items: only a summary, `tasks/T28-fix4.md` line 6 calls it a "verbatim summary". **Exact item text not yet committed**; needs a session-evidence record | `tasks/T28-fix4.md`: "Assigned: tech-lead". One task holds the defect fix, a baseline change, a timing-test investigation, a retraining proposal and browser validation | New row | **Strong** for "one agent carries repairs and other work in one task" |
| BF-4 | "I playtested it but the side scrolling is not very smooth" | `54bf85db-...` L1832, 2026-12-01T00:54:14Z = 2026-11-30 19:54 ET | `DECISIONS-2026-11-28.md` line 90 (#173) @ d595273 (19:57:08 ET) quotes the fragment "the side scrolling is not very smooth". The full sentence is **not yet committed** | `tasks/T39.md`: "Base: `experiment/scroll` after T38 integrates". The repair waits behind a feature (T38 trap key) | New row | Medium. A playtest defect, queued |
| BF-5 | "yes commit the findings and review and then fix the issues" | `f4d83b8a-f77c-47a3-a322-d582a42191cc` L257, 2026-11-23T20:47:40Z = 2026-11-23 15:47 ET | `docs/agent-sessions/13-flip-audit-review-fixes.md` line 16 @ 6eaced5 (2026-11-27): **verbatim**. The record says "Fixes: not independent" | Reviewer's one blocking and five should-fix findings repaired by the same implementation session (R-V23). Before the orchestrated workflow | New row. Weak match: findings came from the rules-reviewer, not QA | Weak to medium |

Reading note: BF-1 + BF-2 are the cleanest pair for an origin note (both verbatim on `main`, both his own words, both a defect found after a gate or playtest and turned into a repair task, two different dates). BF-3 is the best single link for "bundled with other work" but needs the exact text committed first.

**Not evidenced (do not claim):** Saad did not issue any turn about the T41 chain (1757027 B1, fix2 to fix5, 2026-12-01 to 12-02). Between 2026-12-01 04:13Z and 2026-12-03 02:00Z session `54bf85db` has only `Continue the week has reset` (2026-12-02T21:41Z) as a user turn. B1 stays supported by agent reports and the orchestration record, not by his words.

## 4. ML Agent: Saad's own words

| ID | Saad's exact words | Session, line, time | Recorded | What followed | Maps to 1757027 | Strength |
| --- | --- | --- | --- | --- | --- | --- |
| ML-1 | "Another claude code session is working on the PPO and RL agent. I want this to clean up the game play." (then five gameplay items: room code, control schemes, kneel pickup, input lag, flip default) | `a45fface-...` L12, 2026-11-25T02:46:27Z = 2026-11-24 21:46 ET | `DECISIONS-2026-11-24.md` lines 87 to 93 @ 53e7ece (21:52:34 ET): **verbatim**. `docs/agent-sessions/20-orchestrator-gameplay-telemetry.md` line 18 (truncated) and line 14 @ fd07376: "A second orchestrator session (the PPO line: T07-run1, T08, T09) ran at the same time and wrote to the same branches", with decision-number collisions renumbered | Two parallel orchestrator sessions, one for PPO, one for gameplay. `DECISIONS-2026-11-24.md` line 105: "Order: decisions #32 and #39 allow one chain at a time ... The PPO run #51 is in its own worktree at f08c1a8 and is not affected. After T19 the PPO rival must be re-checked against the new jump rule" | New row. Context for M1 | **Strong** for "PPO and gameplay competed" |
| ML-2 | "Can we work on making the game a side scroller on continuous maps? We will worry about the retraining later." | `54bf85db-...` L7, 2026-11-30T04:17:03Z = 2026-11-29 23:17 ET | `DECISIONS-2026-11-28.md` line 69 (#152) @ a46dab4 (23:36:52 ET): **verbatim** | #152: "Lifts the #118/#149 hold for T28 only... No retraining (#111)". Retraining deferred behind a gameplay feature | New row. Context for M2 and M3 | **Strong** for "ML work waited on gameplay" |
| ML-3 | "Change the scripted baseline's sight assumption to 4 columns, consistent with the actual observation boundary. Preserve the existing 5-column evaluation results as historical evidence and document the new results separately." and "Prepare, but do not execute, a retraining proposal covering: ... Whether existing PPO weights can be reused. - Training from scratch versus fine-tuning. - Estimated runtime, compute requirements and cost. ... - Proposed acceptance criteria and rollback conditions." | `54bf85db-...` L1206, 2026-11-30T23:26:04Z = 18:26 ET (**the same turn as BF-3**) | #163 first sentence only @ 55ddf94; the item text **not yet committed** | `tasks/T28-fix4.md` "Assigned: tech-lead". Output: `proposals/T28-retrain.md` and the Gate 2 corrections cited in 1757027 M2 | M2 | **Strong** (build or modify a scripted baseline plus a training strategy). Do not cite this same turn as the second link for both agents |
| ML-4 | "Train from scratch. Do not spend additional compute fine-tuning the old weights unless new evidence justifies it." and "Approve 50% scripted baseline and 50% earlier versions of the trained policy." and "Include valid upper-ledge starts in training and tuning." and (same message) "Add a human-accessible trap-placement key binding" | `54bf85db-...` L1754, 2026-12-01T00:48:10Z = 2026-11-30 19:48 ET | `DECISIONS-2026-11-28.md` lines 81 to 89 (#164 to #172) @ 5ad7597 (19:48:37 ET): **verbatim**, one row per decision | A training-strategy decision (ML) and a gameplay change (trap key, T38) in one message, two task lines at once | M2 | **Strong** (adjust training strategy) |
| ML-5 | "CQ-1 — AI input change: Option A. Approve the proposed encoder changes, including view_left and view_top, world-column figure tracking and the corrected sight distance." and "I authorize steps 1–2, including the encoder implementation, required proposal corrections, independent QA, Gate 2 and sealing the evaluation starts." Same sitting (04:09Z): housekeeping and camera decisions for T39 and T40 | `54bf85db-...` L2709 (and L2641), 2026-12-01T04:13:27Z = 2026-11-30 23:13 ET | `DECISIONS-2026-11-28.md` lines 96 to 103 (#179 to #186) @ daa8e48 (23:13:53 ET): **verbatim**. Note: the file says "2026-12-01" (UTC date); the ET commit is 11-30 | T41 (Tech Lead), which 1757027 M3 shows hit an existing test and needed a QA edit | M3 | **Strong** for an encoder or training change. Latest friction instance (11-30 23:13 ET) |
| ML-6 | "Fix + re-tune baseline (Recommended)" (#156); "Guards see 4 too (Recommended)" (#161) | choices through the orchestrator, `54bf85db-...`, 2026-11-29 to 2026-11-30 | `DECISIONS-2026-11-28.md` lines 73 and 78 @ 1a9a381 (2026-11-30 00:40 ET) and 31a2fc2 (2026-11-30 17:47 ET) | The scripted baseline changed twice for the scrolling view (T28-fix1, T28-fix3) | New row | Medium (his option labels, not free text) |
| ML-7 | "Train without traps"; "Add tuning starts (Recommended)"; "Yes stop on first error"; "Withhold (Recommended)" | the PPO-line orchestrator `8edb65a6-c614-4020-8837-5af2ca7f6936` | `DECISIONS-2026-11-24.md` lines 55 to 81 (#42 to #51) @ e51dd12 (2026-11-24 19:23 ET), 55a7240 (19:32 ET) | His answers to training-method corrections raised at Gate 1 and Gate 2 (1757027 M1) | M1 | Medium (option labels) |
| ML-8 (context) | Playtest interpretation: "The trained PPO rival appears to be particularly effective in combat. However, its ability to repeatedly disarm and attack opponents may create an imbalance that makes combat frustrating for human players. Further playtesting should investigate whether players can develop effective counterstrategies or whether combat balancing is necessary." | `c612c020-92ca-49f9-afbc-7c77ec47cd96` L2319, 2026-11-27T19:09:11Z = 14:09 ET | `docs/final/playtest/LOG.md` line 98: verbatim | Open question only (`LOG.md` line 106: "No change yet"). No task was written | none | Weak. **Not a request to improve PPO.** Cite only as a shown behaviour observation |
| ML-9 (context) | "Do not categorically exclude PPO retraining, AI trap usage, movement adjustments or other gameplay improvements. Defer them for now, but allow reconsideration..." | `c612c020-...` L1564, 2026-11-27T17:51Z | `DECISIONS-2026-11-26.md` line 88: verbatim | PPO retraining and gameplay deferred together | none | Weak (a deferral, not friction) |

Reading note: ML-1 + ML-2 are the only two that literally show PPO and gameplay competing, and both are verbatim on `main`. For "adjusted training strategies" and "built or modified scripted baselines", ML-4 and ML-3 are the exact words but ML-3 shares its turn with BF-3.

**Where the stated rationale is not matched by a request on record** (facts, not a verdict):

| Saad's 2026-12-02 rationale | On record | Result |
| --- | --- | --- |
| "improve the PPO model" | retraining proposal request (ML-3), retrain decisions (ML-4), encoder change (ML-5) | Supported |
| "investigate weaknesses in learned behaviour" | only ML-8 (a playtest observation) and the PPP plan "investigate combat balance" (`docs/final/TRACKER.md` line 111, `DECISIONS-2026-11-28.md` line 47) | **Not found as a request.** Gate 2 found methodology weaknesses (1757027 M1, M2), which is Eval's work, not his ask |
| "adjust training strategies" | ML-3, ML-4, ML-5, ML-7 | Supported |
| "build or modify scripted baselines" | ML-3 (sight 4), ML-6 (#156, #161) | Supported |
| "this competed with gameplay work" | ML-1, ML-2 | Supported |
| "QA-reported defects repeatedly pulled development agents off new features" | BF-1, BF-2, BF-3 show repairs and cleanups assigned to the same agent as features. Nothing on record shows a feature task halted for a repair, except 1757027 B6 (`REVIEW_LOG.md` line 20, "T07 full training paused") | Partly supported: repeated defect chains yes; "pulled off" only B6 |

## 5. Predate check

First commit of both agents: `9d50736`, author date 2026-12-02 21:18:38 -0500 (`git log -1`), and it is now on `main` (`git branch -r --contains` lists `origin/main`, `origin/orch/ARCH-2`, `origin/gate/A1-qa`).

| Instance | Time (ET) | Before 21:18:38 on 12-02? |
| --- | --- | --- |
| BF-5 | 2026-11-23 15:47 | Yes |
| ML-1 | 2026-11-24 21:46 | Yes |
| ML-7 | 2026-11-24 19:23 and 19:32 (commits) | Yes |
| BF-1 | 2026-11-24 23:27 | Yes |
| BF-2 | 2026-11-25 22:52 | Yes |
| BF-2b | 2026-11-26 01:02 | Yes |
| ML-8, ML-9 | 2026-11-27 12:51 to 14:09 | Yes |
| ML-2 | 2026-11-29 23:17 | Yes |
| BF-3, ML-3 | 2026-11-30 18:26 | Yes |
| ML-4 | 2026-11-30 19:48 | Yes |
| BF-4 | 2026-11-30 19:54 | Yes |
| ML-5 | 2026-11-30 23:13 | Yes |
| ARCH-2 request (rationale, not an instance) | 2026-12-02 21:00:07 | Yes, by 18 min |
| ARCH-2 approval (#187 to #192) | 2026-12-02 21:16:41 (recorded 017eb00, 21:17:23) | Yes, by 2 min. The prior report said the proposal's "after 2026-12-02" wording is imprecise |

If "first commit" is read as the first commit of the registered file **in the official repository**, it is later still, so every instance passes under either reading.

## 6. Course tooling: registration options (official `final-saadsatter` `main` 1e24720, 2026-11-29T02:05:08Z; read with `gh api`; **source-read, not executed**)

Citations are `team/<file>:<line>` in the official repository.

### 6.1 Direct answers

| Question | Answer | Source |
| --- | --- | --- |
| Can `other-roles.md` carry two `agent` lines for one id (two `tech` agents)? | No effect. Each line is parsed, but `external[rid] = path` is a dict, so the **last line wins** and the earlier path is dropped silently. No error, no warning. It counts once | `validate.py:169-186` (esp. 173, 186); `render.py:72-80` (also a dict, last wins) |
| Can `roles/tech.md` coexist with `- tech: agent <path>`? | Yes, nothing rejects it. The "no line" check only tests ids that are in neither place. **`rep.agents = len(added_files - unused) + len(external)` adds the two, so `tech` counts twice** (qa + tech file + tech external = 3). `known` is a union, so one origin note `to: tech` is accepted | `validate.py:191-197`, **196**, 219 |
| Does a role count once or per agent? | Once per role-file id plus once per `agent` line id. There is no per-agent counting inside one id. The double count above is an accident of the sum, not a rule | `validate.py:196` |
| Is there a custom-id mechanism? | No. The ids are a constant, `ROLE_IDS = [producer, design, tech, art, narrative, qa, bi, release]` | `workspace.py:11`; also `serve.py:80`, `render.py:119,147,167,201` |
| What does `python -m team add ml` do? | Raises `WorkspaceError("Unknown role 'ml'. Choose one of: ...")` | `workspace.py:65-66` |
| What does a role file with a custom id do? | Validation **error**: `roles/<file>: id '<x>' is not a role id`. An id of `tech` in a file not named `tech.md` is the error "id 'tech' must match the file name". An error makes `validate` exit 1 and `render` refuse | `validate.py:137-142`; `__main__.py:51`; `render.py:108-110` |
| What does a custom id in `other-roles.md` do? | Warning only: `other-roles.md: 'ml' is not a role id; use one of producer, design, tech, art, narrative, qa, bi, release`. The line is **skipped, not counted** | `validate.py:174-176` |
| What does an origin note to a non-registered id do? | Warning always (never promoted to an error): `handoffs/<file>: origin note for 'ml', which is not an added role`. **Not counted** | `validate.py:218-221` (uses `rep.warnings`, not `later`) |
| Does CI fail on these? | `final.yml` runs `python -m team validate`; that step fails on any error. Then `render --today from-team-json`, which also refuses on errors. Warnings do not fail CI | `.github/workflows/final.yml:26-29`; `__main__.py:51` |
| What counts as a link in "Why this agent"? | A markdown link `](` or a bare `http(s)://` not preceded by `(` or a word character. A plain path such as `docs/final/...@d5f51d4` is **not** a link | `validate.py:15`, `231-234` |
| What if there are two origin notes for one id? | Only the latest by (`date`, file name) is read for link counting; the id counts once | `validate.py:222-224` |
| Where must the `agent <path>` file exist? | Relative to the official repository root. A missing file is a warning, not an error: `other-roles.md: <id> names <path>, which does not exist`. The official `.claude/agents/` has only `team-qa.md` and `team-tech.md`; `game/.claude/agents/` has seven native agents but **not** `ml-agent.md` or `bug-fix.md` (official `main` is 2026-11-29) | `validate.py:184-188`; `gh api` listing |
| When do warnings become errors? | From `2026-12-05` (`dates.strict` in `team/defaults/columns.json`): a role with no origin note, fewer than two links, an id with neither file nor line, and the floor | `validate.py:117,121,193,230,234,248-250` |
| What does the official tool show today? | `floor: 2 agents and 0 origin notes; G4 needs 3 and 1` (warning), "Agents: 2 of 3 by G4. Origin notes: 0 of 1 by G4." | `agent-team/coverage-map.md` on official `main` |
| Is an origin note required for `tech` and `qa`? | No. They are `STARTER_ROLES` | `workspace.py:12`; `validate.py:227` |

### 6.2 Registration options, with exactly what `validate` would say and what counts toward "at least three production agents"

Message text below is copied from the source strings. Not executed. Today is before 2026-12-05, so "later" messages are warnings; after it they are errors. The origin note must have front matter `from: student`, `to: <id>`, `kind: origin`, `column: production` (the id must be in the column list) and a date, or `validate` errors on the handoff (`validate.py:207-215`).

| # | Option | `validate` says | Counts toward three | Notes |
| --- | --- | --- | --- | --- |
| R1 | **Two `tech` lines**, e.g. `- tech: agent .../tech-lead.md` and `- tech: agent .../ml-agent.md`, no `roles/tech.md` | Nothing about the duplicate. If `roles/tech.md` is absent too: `tech` counts once through the last line | 1 (not 2) | Not viable. Also removes the starter `roles/tech.md` |
| R2 | **`roles/tech.md` kept, plus `- tech: agent <ml path>`** | No message about the overlap | **Validator prints 3** (qa, tech file, tech external), origin note `to: tech` accepted | **A probable quirk, not a route.** `README.md:62` says `other-roles.md` takes one line per role "you have **not** added". The coverage map would show one `tech` row while saying "Agents: 3 of 3". I do not recommend relying on it. Saad or course staff should say whether it is allowed. Not verified with staff |
| R3 | **`bi: agent <path>`** replacing `bi: student` (ML Agent, or Telemetry Analyst) | No error. `other-roles.md: bi names <path>, which does not exist` if the file is not in the official repo. Missing note: `other-roles.md: bi has no origin note in handoffs/`. One link: `handoffs/<file>: Why this agent needs at least two links` | +1 (agents 3) with one valid note; origin_notes 1 | The existing line carries Saad's words "We can consider establishing a formal BI agent for G4 based on documented production friction" (official `other-roles.md`). The course `bi` lane covers evidence and playtest analysis. ML engineering and `bi` is a poor fit; the Telemetry Analyst fits `bi` better. If `bi` takes the ML Agent, the Telemetry Analyst has no formal id |
| R4 | **`release: agent <path>`** replacing `release: student` (Bug Fix) | as R3 with `release` | +1 | The existing line says Saad retains merges and release. Bug Fix never merges. Whether "corrective patch" fits is Saad's call (1757027 section 2 already says partial fit) |
| R5 | **R3 and R4 together**, two origin notes | none, if both files exist in the official repo and each note has two links | +2 (agents 4, origin_notes 2) | Both ids are used; the Telemetry Analyst and Evaluation Specialist stay native-only |
| R6 | **`roles/ml.md` or `roles/bugfix.md`** | `roles/ml.md: id 'ml' is not a role id`; `render` refuses ("Nothing was generated"); CI step "Validate your agent team" fails | 0 | Not possible without course staff changing `ROLE_IDS`. Not verified whether staff would |
| R7 | **`- ml: agent <path>`** in `other-roles.md` | `other-roles.md: 'ml' is not a role id; use one of ...` (warning), then the id is `not an added role` for any note | 0 | Passes CI but is not counted. A false sense of registration |
| R8 | **No registration** (native-only, 1757027 option 3) | Today: the floor warning. From 2026-12-05: `floor: 2 agents and 0 origin notes; G4 needs 3 and 1` as an **error** | 2 | The floor then needs a different third agent, registered as in R3 to R5 with another id, or via a role file for `design`, `art`, `producer`, `narrative` or `release` (`python -m team add <id>`) |
| R9 | **Retrospective note.** Any of R3 to R5 with a note dated at filing, linking pre-9d50736 evidence | as the chosen row | as the chosen row | `FINAL_REQUIREMENTS.md` line 48: "Existing agents can count with retrospective note and predating evidence." The tool reads only the note's links and `to` id. It does not check dates inside the note. The links must be markdown links or URLs (6.1) |

What each option cannot do: none of R1 to R9 gives a custom id, and none lets one id carry two real agents except the R2 quirk.

Facts for Saad's choice (no recommendation): `bi` and `release` are the only ids whose current official line says "student" and invites an agent. `design`, `art`, `producer` also say "student". `narrative` says "not needed". Replacing a "student" line with an `agent` line changes the sentence Saad wrote there.

## 7. DRAFT: link candidates for the origin notes (links only; no "Why this agent" text)

Marked DRAFT. Saad writes the text and picks the two links. URLs assume `https://github.com/SaadSatter/shadow_masque/blob/<sha>/<path>` (remote `origin`; visibility not checked); the official repository copy lives under `game/`. A relative path without link syntax does not count (6.1).

```
DRAFT. Bug Fix origin note, links only, each before 2026-12-02 21:18 -0500
- BF-1 (2026-11-24 23:27 ET): docs/final/orchestration/DECISIONS-2026-11-24.md lines 125-130 @ d5f51d4 ; tasks/T18-fix1.md ; reports/T18-fix1-tech-lead.md
- BF-2 (2026-11-25 22:52 ET): docs/final/orchestration/DECISIONS-2026-11-24.md lines 250-256 @ 5f783d5 ; tasks/T23-fix1.md ; reports/T23-fix1-tech-lead.md ; reports/T23-fix2-tech-lead.md
- optional BF-3 (2026-11-30 18:26 ET): DECISIONS-2026-11-28.md line 80 @ 55ddf94 ; tasks/T28-fix4.md  (needs the exact text committed first)
```

```
DRAFT. ML Agent origin note, links only, each before 2026-12-02 21:18 -0500
- ML-1 (2026-11-24 21:46 ET): docs/final/orchestration/DECISIONS-2026-11-24.md lines 87-93 @ 53e7ece ; docs/agent-sessions/20-orchestrator-gameplay-telemetry.md line 14 @ fd07376
- ML-2 (2026-11-29 23:17 ET): docs/final/orchestration/DECISIONS-2026-11-28.md line 69 @ a46dab4
- optional ML-4 (2026-11-30 19:48 ET): DECISIONS-2026-11-28.md lines 81-89 @ 5ad7597
- optional ML-5 (2026-11-30 23:13 ET): DECISIONS-2026-11-28.md lines 96-103 @ daa8e48
```

Do not use BF-3 and ML-3 as links for both notes (same turn). Do not use `1757027` B1 (T41) as Saad's words.

**Items "not yet committed; needs a session-evidence record"** so the orchestrator can commit a redacted excerpt (the `session-evidence` skill, `docs/agent-sessions/README.md` for the next number):

| Item | Session and line | Text needed |
| --- | --- | --- |
| BF-3, ML-3 | `54bf85db-600b-4356-95f6-19154b045f5f` L1206 | the four cleanup items and the retraining-preparation list in full |
| BF-4 | same session L1832 | the full sentence "I playtested it but the side scrolling is not very smooth" |
| BF-2b | `8e40f288-673a-4e35-9ce3-4719a7f7c80a` L7 | the first sentence "I want to focus on T23 fix from a previous session, is that done?" |
| ML-4, ML-5 (optional) | same session L1754, L2641, L2709 | already verbatim in DECISIONS rows; a transcript excerpt would add the date and session id |

The transcripts themselves are local only (`docs/agent-sessions/13` and `20` both say "Transcript: Local only, not committed"). I have not copied any transcript content into the repository except the quotes in this report.

## 8. Mapping to the 1757027 rows

| 1757027 row | Corroborated by | Note |
| --- | --- | --- |
| B1 T41 chain | nothing from Saad | Agent reports only; do not attribute to him |
| B2 T20 chain | His request "Add this telemetry for playtests and then make an agent a telemetry analyst..." (`a45fface` L867, 2026-11-24 23:41 ET; `DECISIONS-2026-11-24.md` @ 8dfc1bb 23:54 ET) and his choices #81 to #86 during the chain | Origin of T20, not a defect report |
| B3 T08-fix2 test-edit boundary | none new | |
| B4 T13 QA REJECT | BF-1 is the same shape (Gate finding becomes a repair task) | |
| B5 T16 tests built to dodge probes | none | |
| B6 T05 repair, T07 training paused | partly BF-2 and BF-4 (repair sequencing), ML-2 (retraining deferred) | The only row where a feature or training task is recorded as paused |
| M1 T07 stack corrected at gates | ML-7 (his choices #42 to #51), ML-1 | |
| M2 T28 retraining proposal corrected twice | ML-3, ML-4 | |
| M3 T41 encoder change | ML-5 | |

## 9. Contradictions and cautions

- **G4 date:** decision #192 (`DECISIONS-2026-11-28.md` line 109) says "G4 = Fri 2026-12-11 confirmed". The official tool says G4 is "Mon Dec 7 (recording Sat Dec 5)" and the strict date is 2026-12-05 (`columns.json`; `README.md:7,9`). I did not check the live course schedule. If the strict date is the tool's, the three-agent floor and origin notes become errors in 3 days. Not resolved here.
- **Decision date labels:** `DECISIONS-2026-11-28.md` labels #179 to #183 "2026-12-01" but the commit and ET time are 2026-11-30 23:13 ET. The label is the UTC date. #152 says "2026-11-29" and is 23:17 ET on 11-29. No effect on predating.
- **T28-fix4 "verbatim summary":** the brief calls its text a verbatim summary, which is not a quote. Use the transcript text once committed.
- **1757027 section 1 says ARCH-2 "after 2026-12-02"** is not accurate; `9d50736` is the same day. Still stands, and it is now on `main`.
- **`COURSE_ROLE_MAP.md`@202b7b6** still says the third role "comes only from real friction" and lists no ML or Bug Fix row; it was written 2026-11-24. Not changed here.
- **`other-roles.md` text** for `bi` says a formal BI agent is a G4 candidate. Registering the ML Agent as `bi` (R3) changes that sentence's meaning.
- **R2 double count:** the validator would print `agents=3`, but the coverage-map rows would show two agents. That mismatch is visible to a reviewer.

## 10. Known limitations

- The tool analysis is from source text. I did not execute `python -m team validate` on any fixture, so each output string above is the source string, not a captured run.
- The official repository was read at `main` 1e24720 (2026-11-29). Course staff may change it; the tool could differ after that.
- I searched user turns by keyword. A relevant turn without those words could be missing, especially short ones. I read every `54bf85db` user turn from 2026-11-30 on (there are 11 in total, not counting usage-limit resets).
- Strength ratings are mine and rest on the stated text.
- Time zone conversion assumes UTC-5 for these dates. The commit times in ET matched the transcript times, which supports that.
- I did not verify whether course staff would accept R2 or a custom id. Not verified.

## Student decision required

Yes: the registration path (section 6), which two links go in each note (section 7), the "Why this agent" text, and whether to commit the session excerpts in section 7. This report writes none of it.
