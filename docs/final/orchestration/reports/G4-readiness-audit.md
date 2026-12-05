---
handoff_id: HO-G4-AUDIT-r1-requirements-auditor
task_id: G4-AUDIT (r1)
date: 2026-12-05
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: tasks/G4-AUDIT.md@0c950bd; decision #215 and PLAN-2026-12-05-G4.md@4d8e57f (origin/main)
source_branch: audit/G4-readiness
source_commit: r0 779cc27 (base 0c950bd); this r1 commit is the branch tip, on top of r0
verdict: n/a
student_decision_required: yes
---

# G4 readiness audit, r1 (after decision #215)

Read-only. Sources: committed `origin/main` 4d8e57f; official repository `columbia-university-ai-games/final-saadsatter` `main` 939a445 (re-checked 2026-12-05, unchanged), read with `gh api`; official `team/validate.py`, `team/README.md`, `team/defaults/columns.json` read, **not executed**. No tests, paid calls or training run by me.

## Schedule used (decision #215; supersedes r0's date discussion)

| Date | Event | Source |
| --- | --- | --- |
| Mon 2026-12-14 23:59 ET | G4 recording | #215; official README 939a445 |
| through Wed 12-16 | team-tool requirements are warnings | #215; `columns.json` dates: default_warning 2026-11-30, strict 2026-12-17 |
| 2026-12-17 UTC (7 p.m. ET Wed 12-16) | same checks become **errors** (`validate.py` lines 117-121, 193, 230, 234, 250) | official README |
| Fri 12-18 19:00 ET | G5 | #215 |
| Plan targets | G4 compliance by Sat 12-12, buffer Sun 12-13, recording 12-13/14 | `PLAN-2026-12-05-G4.md` row 8 |

"Latest safe date" below is the plan's date unless marked (audit proposal; Saad may change it). The hard stop for any row is Dec 14 23:59 ET.

## Team-tool warnings that exist (all mandatory, #215)

From `agent-team/coverage-map.md`@939a445 there is **one warning today, the floor ("2 agents and 0 origin notes; G4 needs 3 and 1")**. From `validate.py`, adding agents wrongly would add: "<id> has no origin note in handoffs/"; "Why this agent needs at least two links" (links must be markdown links or URLs, not bare paths); "other-roles.md: <id> names <path>, which does not exist" (the `agent` file must exist in the official repo); "origin note for '<id>', which is not an added role"; lane-mismatch warnings for a new role file. The tool does not check chains, Student decisions or revision rationale. Those are graded by people, so they stay mandatory without a warning.

## Matrix

Owner: S = Saad (voiced items only he writes), O = orchestrator, A = agent.

| # | Requirement | Status | Evidence (file@sha) | Remaining task | Owner | Latest safe date |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Three production agents | **missing** (2 of 3) | Official `agent-team/roles/`: `qa.md`, `tech.md` only; coverage map@939a445 "2 agents". The nine native agents in dev `.claude/agents/` are invisible to the tool | Saad chooses registration path (item 2); add third; `render`, `validate`, commit what render writes | S decides; A prepares | Path decision Mon 12-07 (proposal); pushed by Sat 12-12 |
| 2 | Formal registration of `ml-agent` and `bug-fix` (#195) | **missing** | `reports/AUD-ROLES-2-auditor.md`@b91b261 (branch `audit/AUD-ROLES-2`, PR #28 draft, **not on main**) section 6: no custom id (`workspace.py:11`); a role file with another id is a validation error; only `<existing id>: agent <path>` in `other-roles.md` (e.g. `bi`, `release`) counts, with a matching origin note; two `agent` lines for one id keep the last. Official `.claude/agents/` has no `ml-agent.md` or `bug-fix.md`. No result of Saad's investigation or staff reply on record | Ask staff whether two agents under one id are allowed; otherwise pick R3/R4/R5 (`bi`, `release`). Copy the agent file(s) into the official repo so the path exists. Fit is Saad's call (ML Agent fits `bi` poorly, Bug Fix fits `release` poorly) | S; A copies files | Staff question Dec 7; choice Dec 8 (proposal) |
| 3 | Origin note(s): two dated links before first commit | **missing** (0 of 1) | No `student-to-*.md` in official `agent-team/handoffs/` (two QA to Tech files). Candidate links, all before first commit 9d50736 (2026-12-02 21:18 -0500): Bug Fix BF-1 `DECISIONS-2026-11-24.md` #62/#63 (11-24 23:27 ET) and BF-2 #93 (11-25 22:52 ET); ML ML-1 same file lines 87-93 (11-24 21:46 ET) and ML-2 `DECISIONS-2026-11-28.md` #152 (11-29 23:17 ET); AUD-ROLES-2 sections 3-5, 7. Caveats there: no Saad turn asks to "investigate weaknesses in learned behaviour"; ML-3 and BF-3 share one turn | Saad writes Why this agent, Use, Produce, Accepted when, Evidence and Student decision in his words and picks two links per note (markdown links at a sha; visibility of SaadSatter/shadow_masque not verified). `python -m team add <id>` creates the file; then `validate` | S writes; A formats | Draft Dec 9 (proposal); committed Sat 12-12 |
| 4 | Coverage map: every role one line | **partial** | `other-roles.md` and `coverage-map.md`@939a445 cover all eight roles; `bi` line says a formal BI agent may be considered for G4; `qa` = `revised` | Re-render after items 1-3; change `bi`/`release` lines only in Saad's wording. Push as fast-forward onto 939a445; no force-push; do not hand-reproduce the professor's fix (#215) | S; A | Sat 12-12 |
| 5 | Chain of three roles, two handoffs | **partial** | Official handoffs@939a445: `2026-11-24-qa-to-tech.md` (decision written, lines 120-126) and `2026-11-24-qa-eval-to-tech-T18.md` (**Student decision empty**, line 41); both QA to Tech = two roles. Dev `handoff-drafts/2026-11-26-orchestrator-to-tech.md` decision empty. Real chains with consumed links exist: T43 tech-lead@da00e71, qa@91aaa92, bug-fix@a518c71, qa@ec1267c (REVIEW_LOG 12-03); TR-2 ml, qa e2019b7, eval 1bb3089 | Choose the chain (best: one including the newly registered agent); write two course-format handoffs (front matter from/to/column/date; Use, Produce, Accepted when, Evidence, Student decision) in `agent-team/handoffs/`. The orchestrator is not a course role, so a chain through it alone does not count | S; A drafts | Drafts Dec 9 (proposal) |
| 6 | Student decision on each handoff | **partial** | 1 of 2 official handoffs has one | Saad writes both for the chosen chain; decide fill or leave T18 | S | Sat 12-12 |
| 7 | One agent revised because a handoff exposed a weakness | **partial** | Official map shows `qa` `revised` from f306dbc (2026-11-27 17:47Z), whose message cites decisions #121/#122 (a permission rule), not a handoff-exposed weakness; no before/after note. Unused candidates: image files in QA evidence (REVIEW_LOG 2026-12-03 T44 Gate 3 lesson); T43 QA reject chain | Pick one real weakness a committed handoff exposed; edit `agent-team/roles/<id>.md`; `render`; short before/after note naming the triggering handoff file. Do not call the 11-27 edit qualifying unless Saad says so | S picks; A edits | Edit after the handoff it cites, by Sat 12-12 |
| 8 | Playtesting: >=2 distinct external players across G2-G4; revised-encounter test; post-Alpha release playtest; triage; verified fixes | **missing** (1 of 2 players) | `playtest/LOG.md`@4d8e57f: one external player P01 (2026-11-27 XGJT, six-room build, H3 "not assessed"); sections 5, 7, 8 empty or "No change yet" | Saad runs sessions on the INT-I build; consent; sheet before interpretation; telemetry-analyst reports facts only; link each finding to a change and verify it | S; A (facts) | Sessions by Fri 12-11; fixes verified Sat 12-12 |
| 9 | Alpha/Beta milestone evidence (#140 checks) | **partial / unverifiable** | TRACKER Alpha A1-A3, Beta B1-B2, Gold rows (2026-11-28) "not started" or partial; no dated Alpha or Beta check record found on main | Record the checks actually run with commit and date, or record that milestones were superseded (Saad decides; never backfill) | S; O | Sat 12-12 |
| 10 | Gold candidate identified; triaged fixes and accepted defects; release and replay instructions | **missing** | INT-P/INT-I in progress (plan row 3); `experiment/scroll` not merged to main; no tag or release; H7 unrun; PR #46 draft | Plan rows 2-5; pending Saad approvals (#215 authorises no merge, training, H7 or candidate replacement) | S approves; A | Candidate frozen Mon 12-08 |
| 11 | Final GDD and Configuration (dated G3 to G4 entry); extension manifest | **missing / partial** | `GDD.md`, `CONFIGURATION.md`@4d8e57f: last entry "as of 2026-11-26"; `agent-config.json` dated 2026-11-24 names the old build and weights; skills `evaluate-rival`, `session-evidence`, `game-rules-audit` exist | Dated entries covering #152-#215; refresh manifest to the Gold candidate (test command, CI path, weights SHA) | A (tech-lead), Saad approves | Draft after freeze 12-08; final Sat 12-12 |
| 12 | Evaluation harness and results; fuller live suite | **partial** | TR-1/TR-XP/TR-XF/TR-2 records and Gate 2 reports; TR-2 PASS (#212) "does not authorise deployment"; H7 reserved | Freeze candidate; H7 once under the single-use guard with Saad's quoted authorisation | S; A | 12-09/10 |
| 13 | Risk Register, Playtest Log, tracker, session records | **partial** | TRACKER 2026-11-28; session records on main end at S21 (2026-11-28); none for 11-29 to 12-05 | `session-evidence` records; tracker and risk refresh | O; A | Sat 12-12 |
| 14 | CI evidence | **partial** | Official `Final` success on 939a445 (2026-12-05 04:00Z). Dev `Deterministic checks (dev)` success on fc03490; 0c950bd unfinished when read. #215: dev full-suite timeout is separate from the professor's tool failure; red checks since 12-05 will not count | CI-T (plan row 2); full suite on the Gold candidate; one fast-forward push | A; S pushes | CI-T 12-06; last push before 12-14 23:59 |
| 15 | G4 recording (3-5 min); graded version = last push to main before deadline; Braintrust replies | **missing** (nothing on record) | None on main | Saad records on the frozen candidate; confirm Braintrust deadline on the course page (not verified) | S | Record 12-13/14; submit before 23:59 12-14 |
| 16 | G5: final game and AAR, final Playtest Log, project archive, showcase evidence, three classmates' builds (release phase Dec 15-17), six-question retrospective with six-line index and claim-to-evidence links, appendix (`git shortlog`, `gh pr list --author`, tracker export) | **missing** (not yet due; no draft on main) | `columns.json`@939a445 G5 and release columns; `FINAL_REQUIREMENTS.md` section 6. Its finals dates (signup Dec 14, submit Dec 23) are **not verified** against the schedule; #215 gives G5 Fri 12-18 19:00. Reflections are Saad's voice; no agent writes them | Collect evidence now (decisions, handoffs, REVIEW_LOG rows, sessions); Saad writes Dec 15-18 | S; O supports the evidence list | Peer builds Dec 15-17; AAR Dec 18 19:00 |

## Ranked risk list (r1)

1. **Registration and origin notes (items 1-3).** Largest [R] gap. Only Saad can unblock it, and the tool allows only its eight role ids. On Dec 17 UTC the floor and "no origin note" become errors. Decide by Mon 12-07 so a staff reply fits.
2. **External playtesting (item 8).** Needs a second player on the release build; depends on INT-I landing by Dec 8-9. No agent can supply it.
3. **Gold candidate, H7, release instructions (items 10, 12).** Four pending approvals (PR #46, scroll-to-main route, existing-test edits, H7 authorisation); H7 runs once.
4. **Three-role chain and Student decisions (items 5-6).** The work exists; the course-format files and Saad's two decisions do not. The T18 decision is empty.
5. **Handoff-driven revision (item 7).** No honest record yet; it cannot be backdated.
6. **Docs and evidence refresh (items 9, 11, 13).** GDD/Config last entry 2026-11-26; manifest stale; milestone evidence unclear; session records stop at 11-28.
7. **CI and push hygiene (item 14).** Dev full-suite timeout; the official push must fast-forward onto 939a445.
8. **Recording and G5 (items 15-16).** They depend on all of the above; Dec 13 is the only slack.

## Contradictions (still open)

- `FINAL_REQUIREMENTS.md` (G4 Dec 5), `PROJECT_PLAN.md` (Dec 7), `STATUS.md` ("frozen at 1e24720", G4 Dec 11), TRACKER P5 and COURSE_ROLE_MAP (recording Sat 12-05) all disagree with #215. #215 and the official README control.
- The 12-03 checkpoint says the tool's strict date is 12-05; `columns.json`@939a445 says 2026-12-17.

## Not verified

Staff position on multi-agent roles; Braintrust deadline; finals signup details; recording status; hosted page content; branch protection; whether `validate` and `render` pass on a candidate configuration (not run).
