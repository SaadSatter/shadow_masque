---
handoff_id: HO-G4-MATRIX-2-requirements-auditor
task_id: G4-MATRIX-2
date: 2026-12-13 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-MATRIX-2.md@6a2cf1f; docs/final/orchestration/reports/G4-FINAL-AUDIT-requirements-auditor.md@d5b568e (my previous matrix); docs/final/orchestration/DECISION-340-G4-PUBLICATION-2026-12-13.md; docs/final/orchestration/reports/G4-PUB-tech-lead.md@771e13f
source_branch: audit/G4-MATRIX-2
source_commit: see the commit that adds this file (the sha is returned in the final message; a file cannot name its own commit)
reviewed_commit: n/a (dev PR #85 @ 771e13fe2336d4dc7c9e2d5f2398510b7bce517f; official PR #8 @ a6431ad4d3183996d334ddadda9cc04b897301b2)
verdict: n/a
scope: Re-review of my G4 matrix against the state proposed by the two open documentation PRs, using Saad's eight G4 categories (#340 section 2, recorded in #341). Read-only. Nothing pushed except this report, no tag moved, nothing merged.
next_action: Saad decides whether to merge PR #85 and PR #8 after independent QA (G4-PUB-qa, not yet on record) and the remaining Student decisions in section 5.
student_decision_required: yes
---

# G4-MATRIX-2: requirements auditor report

Status: done. Read-only.

## 0. Method, sources and limits

- **Two columns of status.** "Now" is what a grader sees on official `main` f5c2cc0 (verified live today: `main` = f5c2cc0, tag `gold` = tag object 02f224a -> f5c2cc0) and dev `main` 6a2cf1f. "After merge" is what the open PRs propose, read by me at their head commits. Nothing in the "After merge" column is done; it is met only once Saad merges PR #8 (official) and PR #85 (dev), and only if QA and CI do not find a defect.
- **Subjects read.** Dev PR #85 head 771e13f (extracted with `git archive`); official PR #8 head a6431ad (tarball via `gh api`, read-only); dev tag `gold` (eb997e6, tag object 579cd8f, `git ls-remote` today); `drafts/G4-SAAD-2` (local ref at c0acd43; see section 4).
- **Sources.** FR = `inputs/FINAL_REQUIREMENTS.md` (labels `[R]`, `[G1]`, `[+]` as written there); GDF = `docs/gdf.md` Gate 4; TEAM = official `team/README.md` line 7; CAT = Saad's eight categories (decision #340 section 2, quoted verbatim in `DECISION-340-G4-PUBLICATION-2026-12-13.md`). Where a row is a category requirement only, its label is `[CAT]`. The announcement itself is still not in any repository I can read; the eight categories come from Saad's own words in #340, which also closes my earlier finding that the post's headings could not be compared with the announcement (the post now uses them in the same order and with the same titles, checked line by line).
- **Not done by me.** I did not run the test suite (CI is the source, read from run pages; the PR runs were still `pending` when I looked), did not run `python -m team validate`/`render` (I read the Tech Lead's output), did not cold-start `game.zip`, did not open any Drive or CourseWorks link, did not re-run the seven-test fallback command.
- **Re-verified live today (read-only `gh`/`git`/`curl`):** both `gold` tags unchanged; dev release assets and digests unchanged (`game.zip` c5e16318...ba67, `SHA256SUMS` 5e59b26e...823f, source archive 0a50ce3c...cba); live manifest build `140aa513`, weights `7723bcee...f0de7ab`; official Gate decisions issue #1 open with zero comments; official `main` is the same f5c2cc0.
- **Allowlist and identity recomputed myself.** `git diff --name-only gold 771e13f`: 37 paths, every one matches `docs/final/**/*.md`, `README.md`, `agent-config.json` or the named `evidence-artifacts.tsv` (the Tech Lead counts 36; the 37th is its own report, added after the count). Official PR #8 `game/` against dev `gold`: no differing path outside `docs/final/`, `README.md` and `agent-config.json` (`diff -rq`, ignoring my own `.git`/`.venv`/`__pycache__`/`CNAME` scratch noise; official has no `CNAME`, as before). `evidence-artifacts.tsv` is a judgement call the Tech Lead flagged; it is not Markdown, it is an index with no runtime reader.
- **Both PRs: CI was still pending.** PR #85: `smoke` pass, `pytest (Python 3.11)` and `(3.12)` pending. PR #8: `Agent team and your tests` pending. I report no CI result for either PR.

## 1. What changed since my G4-FINAL-AUDIT matrix (d5b568e)

Closed in the PR text (read at 771e13f and a6431ad; closure is by grep and reading, not an exhaustive re-read of every line):

- Dive-kick art no longer marked pending (`GDD.md` lines 15, 23, 66; no `PENDING (Saad's art session)` marker remains outside orchestration records).
- P02 added to `playtest/LOG.md` as version 1.1, section 11, citing decision #339 item 2; P01 untouched; "not recorded" fields kept ("consent option (a) or (b)", session times, questionnaire, telemetry attribution all stay "not recorded"; no telemetry file attributed to P02); "no new fixes were requested" and "not verification of a corrective change" are carried verbatim.
- Tracker: G4 release row, TR3-DEFAULT row and G4-DOCS row updated to the Gold facts (PR #83, PR #84, tags, official PR #7, CI run ids); a gap note says no PPP exists for 29 Nov to 13 Dec.
- `README.md`: the `<LINK: ...>` placeholders are gone; CI run and release links filled; relationship paragraph present (dev README lines 95 onward; official root README "How official main, official gold, development gold and the deployed build relate").
- Official root README: a "G4 deliverables" table in Saad's eight categories, with the G2/G3 table kept as history.
- Official `agent-team/external-agents.md` no longer says "not pushed"; official T18 handoff file is marked as copied and the Student decision section still empty by design.
- `agent-config.json`: `agent_team` now has the ML Agent and the Bug Fix Agent (loaded as JSON; nine entries).
- TR-2 "fallback" wording replaced with "selectable alternative policy; the fallback is `WAIT`" plus "Superseded 2026-12-12" markers on the history paragraphs; "four-test" no longer appears.
- Packet DRAFT headings kept as history under a one-line signed-status note (decisions #324, #325).
- The Gold request draft now quotes #340 on holds 3 and 4, keeps the signed 6.6 text unchanged, and says "byte-identical" only "at the official tag `gold`", not for `main` (grep at 771e13f).
- A documentation-only allowlist (`docs/final/G4_DOC_ALLOWLIST.md`) exists.

Still open after the PRs, found by reading (these are evidence gaps, not accurate disclosures):

- `docs/final/REQUIREMENTS_CHECKLIST.md`: the gate table rows for G4 (lines 43 and 44, "Gold build recording" and "Final GDD and Configuration; Harness; Gold build; Playtest Log update") still read "not started"; a dated status banner (line 17) says the opposite and the table is declared history. A grader opening the table sees two statements.
- `EVIDENCE_INDEX.md` line 8 still reads "Updated 2026-11-16" and is declared a G1 snapshot with a pointer. Same pattern.
- The CI-required-to-merge disclosure (section 3) is recorded only in decision #341's row; it is not stated in the README, `RELEASE_ALIGNMENT.md` or the tracker of either PR (grep for "required to merge", "ruleset", "branch protection", "manual merge" over the PR trees finds nothing outside orchestration records).

## 2. Compliance matrix

Labels as in FR; `[CAT]` marks a row that exists only because of Saad's eight categories. Status vocabulary: PASS, PARTIAL, MISSING, BLOCKED, N/A. A requirement whose evidence is genuinely missing stays PARTIAL or MISSING even when the absence is accurately disclosed (brief rule; #340 section 4).

"Now" = official `main` f5c2cc0 and dev `main` 6a2cf1f. "After merge" = if PR #8 and PR #85 are merged as they stand.

### Category 1: Recording

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 1 | Recording, 3 to 5 minutes, by Mon 2026-12-14 23:59 ET (#215) | [R] FR 6 G4; [CAT] 1 | MISSING | MISSING | No recording or link exists. Official README at a6431ad says "Not recorded or uploaded as of 2026-12-13"; the post keeps the one `<LINK: ...>` placeholder; script is `G4_RECORDING_SCRIPT.md` (script only, not evidence) | Saad records and uploads; then fills the link in the post and in the official README row 1 |

### Category 2: Official repository and gold tag, with README deliverable index

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 2 | One identified Gold build, tags preserved | [R] FR 6 G4 | PASS | PASS | Dev `gold` -> eb997e601fb6...; official `gold` object 02f224a -> f5c2cc064372...; both re-read today; release assets and digests unchanged. Tech Lead's identity block printed `ALIGNED` (report 771e13f; not re-run by me) | None. Tags remain frozen (#338, #340) |
| 3 | Official README links game, gate documents, agent-team, tracker, launch/replay, attribution | [R] FR 2 | PASS | PASS | Official root README at f5c2cc0 (G2/G3 era) and at a6431ad | None |
| 4 | README deliverable index covers every G4 deliverable, including P02 and the revision commits | [CAT] 2 | MISSING | PASS | Now: official root README "G2/G3 deliverables" only; it says "No formal production agent has been added since G1, so there are no origin notes" (same text I flagged before). After: a6431ad root README has a "G4 deliverables" table of eight rows plus the relationship paragraph, read by me | Met only once PR #8 is merged. Recording row is "not recorded" (row 1). Link resolution after merge not tested: documentation links point at official `main` and 404 or show old text until the merge |
| 5 | Corrected authoritative documentation present on official `main`, the graded push | [R] FR 2 (last push to `main`); #340 section 1 | MISSING | PASS | Official `main` = f5c2cc0 holds the pre-correction text (stale art marker, LOG without P02, tracker "release not started" at `gold`). PR #8 carries 36 doc files + root README + 2 agent-team files; allowlist 0 violations (recomputed) | Met only once PR #8 is merged before the deadline. Independent QA (G4-PUB-qa) is not on record: `gate/G4-PUB-qa` is at 771e13f with no QA report |
| 6 | No force push on `main` | [R] FR 2 | PASS | PASS | Official ruleset `protect-main` (id 27810164, enforcement active) has `deletion` and `non_fast_forward` rules (read today via `rules/branches/main`). Official PR #7 was a merge commit | This is the one technically enforced rule. Dev `main` has no ruleset and `protected: false` |
| 7 | Gold request posted in the Gate decisions issue; Holds checked and resolved | [R] FR 2; GDF Gate 4 | MISSING | MISSING | Official issue #1 open, zero comments (read today). Draft `G4_GOLD_REQUEST_DRAFT.md` exists; signed 6.6 text unchanged; #340/#341 clarify holds 3 and 4 | Saad's post (an agent never posts it); the instructor's reply is outside my reach |
| 8 | Midterm record preserved separately | [R] FR 2 | PASS | PASS | Official root README "The midterm record" at both heads | None |
| 9 | Scope changes since G1 have dated Saad decisions | [G1] FR 1 | PASS | PASS | #300, #302, #306, #313, #333, #324, #325, #339, #340, #341 in `DECISIONS-2026-11-28.md` and the verbatim #340 file | None |

### Category 3: Deployed browser link, how to play, local release instructions

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 10 | Deployed in-game AI is TR-3 by default | [R] FR 6 G4; #306 | PASS | PASS | `https://saadsatter.github.io/shadow_masque/manifest.json` returns build `140aa513`, weights `7723bcee...f0de7ab` (curl today). Pages serves the Gold build | Browser latency unmeasured; two-machine online duel not exercised (both disclosed). Neither is evidence |
| 11 | Archived runnable release exists | [R] FR 6 G4 | PASS | PASS | Dev release `gold` with `game.zip`, `SHA256SUMS`, source archive; digests match the post | None |
| 12 | The release runs when cold-started by another person | [R] FR 6 G4; GDF "runnable by another person" | PARTIAL | PARTIAL | Brief #341 item 4 asked for a clean-extraction launch smoke of `game.zip`; the QA task for it (`G4-PUB-qa`) has no report. My previous audit also did not cold-start it | A QA report with the browser version and a clean extract; until then no one has shown it in this chain. Closes by that report |
| 13 | Release instructions complete and runnable (no placeholders) | [R] GDF:240 | PARTIAL | PARTIAL | Now: README table has unfilled `<LINK: ...>` placeholders and branch-relative text (I-17). After: grep finds no `<LINK` in the dev README or GDD/CONFIGURATION; links filled | Placeholders are gone, but "runnable by another person" is untested (row 12) |
| 14 | Deterministic fallback demonstrated | [R] FR 6 G4 | PASS | PASS | README fallback taxonomy and seven-test command; dev CI on the Gold commit: Python 3.11 and 3.12 each "4745 passed, 72 skipped, 49 xfailed" (run 49094967543, read from logs in my previous audit) | I did not re-run the seven-test command. The CI result includes those tests |
| 15 | Replay instructions | [R] FR 6 G4 | PASS | PASS | README replay snippet and `VERSUS_RUNNER.md` | Not run by me |

### Category 4: Final GDD and Configuration Document, agent extension manifest, coverage map

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 16 | Final dated GDD and Configuration with "Changes since the last gate" | [R] FR 3, 6 G4 | PARTIAL | PASS | Now: G4 blocks contain stale statements (art "pending", release "not on main", TR-2 as "fallback", "four-test"). After: each checked item above is corrected in the PR text | Checked by targeted grep of the previously listed issues, not by re-reading every line. Met only after merge |
| 17 | Executable extension with a complete manifest | [R] FR 3, 6 G4 | PARTIAL | PASS | `agent-config.json`: now lacks ML and Bug Fix agents and carries WIP/branch wording; at 771e13f it has nine `agent_team` entries including both, loads as JSON, `limits` and `test_command` equal `gold` (Tech Lead, and I loaded the JSON) | Met after merge |
| 18 | Coverage map: every development role one line | [R] FR 4 | PASS | PASS | Official `agent-team/coverage-map.md`; `other-roles.md` | ML counted under `bi` only nominally (disclosed) |
| 19 | At least three production agents counted by the course tool | [R] FR 4; TEAM:7 | PASS | PASS | Official CI "Validate your agent team" success on f5c2cc0 (runs 49096167836, 49096658737). Tech Lead's validate at a6431ad: `agents=3 origin_notes=1`, exit 0; render exit 0 (reported by the Tech Lead; the PR #8 CI run is pending) | The tool counts `origin_notes=1` and does not count the Bug Fix Agent (decisions #218, #220: kept outside). A discrepancy between the requirement and the validator, reported, not reclassified |
| 20 | In-game rival kept separate from production agents | [R] FR 4; TEAM:7 | PASS | PASS | `agent-config.json` `agent_team` against `model_choice` | None |

### Category 5: Handoffs, origin notes, evidence-driven agent revision

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 21 | Origin note with two dated friction instances before the first agent commit | [R] FR 4; TEAM:7 | PASS | PASS | ML note `agent-team/handoffs/2026-12-12-student-to-bi.md`; Bug Fix note `agent-team/external-agents/2026-12-12-student-to-bug-fix.md`; "Why this agent" paragraphs are Saad's (T1, T2, signed #324) | Linked-records blocks are agent-prepared and labelled so (#324) |
| 22 | Chain of three roles, two handoffs, each with the student's decision | [R] FR 4; TEAM:7 | PARTIAL | PARTIAL | T43 chain commits da00e71, 91aaa92, a518c71, ec1267c; index in `agent-team/external-agents.md`; Saad's decisions in the signed packet (#325). The T43 reports say "Student decision required: None"; the packet says "one representable handoff plus a table" | The tool sees one representable handoff and has no chain logic. The decisions on the other handoffs are in the packet, not on the handoff files. Not machine-checked |
| 23 | An agent revised because a handoff exposed a weakness (R-C) | [R] FR 4; TEAM:7 | PASS | PASS | Commits 83f0cad and 8a38361, both ancestors of `gold`; `agent-team/roles/qa.md`; T3 signed #324 | None |
| 24 | Student decisions retained and signed | [R] FR 4, 6 | PASS | PASS | #324 and #325 record the packet signed 2026-12-13; DRAFT headings now sit under a status note | None |
| 25 | T18 handoff's Student decision (the tool counts this file as a handoff) | [R] FR 4 (handoff with student decision) | PARTIAL | PARTIAL | Official `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md`: "Student decision" section empty by design ("Saad writes this section in his own words"); recorded answers #62 "Its fine the way it is", #63 "let's add the server crash fix" appear in the follow-up evidence | Saad's section. Whether T18 is required for G4 given the T43 chain is not determined by any committed record: the Tech Lead task for it (G4-SAAD-DRAFTS2) has produced nothing (section 4) |

### Category 6: Evaluation harness and results, including CI and live evaluation records

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 26 | Evaluation harness and results recorded (model/config, latency, cost, unavailable or failed runs) | [R] FR 5; GDF:240 | PARTIAL | PARTIAL | `evaluation/`, `tools/eval/`, `TR3-EVAL.md` (REJECT: C1 146/256 vs 148, C5 186/704 vs 71, 7 of 9), Evaluation A local run, cost $0, no provider call. The post and the README state C1 and C5 failed and nowhere say "passed" | Harness and local results exist. The REJECT is a disclosed exception (#300, #340 item 3), not a pass: disclosure is not evidence of strength. Latency figures on two conditions (6.5 ms loaded, 0.37 ms idle) |
| 27 | Repeated live-model evaluation; small live suite when the model changes, fuller suite before gates | [R] FR 5 | MISSING | MISSING | The post states "no live-model or paid evaluation was run, and no live-evaluation record exists"; decisions #8, #146, #312 B (deferred); no H7 (#312 C held) | Genuinely missing. Only a paid live run (Saad's approval, under $1 total, #8) or an explicit Student interpretation of the requirement closes it. I record no interpretation |
| 28 | Deterministic CI on every PR | [R] FR 2 | PASS | PASS | Dev PR #83 run 49090498296 and push on eb997e6 run 49094967543: Python 3.11 and 3.12 each 4745 passed, 72 skipped, 49 xfailed. Official PR #7 run 49096167836 and push run 49096658737 success | Runs for PR #85 and PR #8: pending at the time of reading; no result to report |
| 29 | Passing checks required to merge | [R] FR 2 | PARTIAL | PARTIAL | See section 3: technically not enforced in either repository; manual policy only | Disclosure is not in a README or tracker (section 1). A technical fix needs a ruleset on dev `main` (Saad's repository setting); official settings are not readable by me |
| 30 | CI and live-evaluation records linked in the discussion post | [CAT] 6 | PASS | PASS | Post item 6 cites four CI runs and states that no live evaluation exists | The links resolve only after PR #8 for documentation paths |

### Category 7: Updated Playtest Log, revised encounter, release triage, verification evidence

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 31 | External core-loop playtest at G2/G3 | [R] FR 5 | PASS | PASS | P01, 2026-11-27, session XGJT, LOG sections 3, 4, 6 | None |
| 32 | External release playtest after Alpha, before the Gold recording | [R] FR 5 | PARTIAL | PASS | P02, 2026-12-11. Now: Saad's record is in orchestration only; official LOG has no P02. After: LOG v1.1 section 11 with Saad's text verbatim (#324 signed), launch record facts (build commit, weights hash, `SM_RIVAL=tr3`) | Met after merge. The session is the only one; it ran before the Gold tag (2026-12-13) |
| 33 | At least two distinct external players across G2 to G4 | [R] FR 5; GDF:236 | PARTIAL | PASS | P01 and P02. After merge both are in LOG section 3 (line 72 adds P02) | P02 is "a friend of the developer" (Saad's characterization, kept in the log); no further check of independence exists |
| 34 | External test of a revised encounter, finding linked to a change | [R] FR 5; GDF:236 | PARTIAL | PARTIAL | The post and the README both say no revised-encounter finding was linked to a change by an external player; P02 requested no change ("No new fixes were requested or implemented") | Evidence is missing: the disclosure is accurate and is not the evidence. Changes in the log come from Saad's own playtests. Closes only by a further external session (not planned in any record) or by Saad's decision on what satisfies the line |
| 35 | Triage findings and verify fixes | [R] FR 5, 6; GDF:234 | PARTIAL | PARTIAL | P02 triage table (section 5 of Saad's record, four rows); fixes verified by internal QA reports PT-DK-qa5, PT-6-impl-qa, RC4-THROW-fix2-qa | No external verification session, P03 not held; the verification protocol is "a template that was not used". Internal QA verification is not external verification, and the LOG states the difference |
| 36 | Final playtest log: hypotheses, consent, observations before interpretation, build/config, changes, verification, recommendations | [R] FR 5 | PARTIAL | PARTIAL | After merge LOG v1.1 has P02 observations before interpretation, build identity, "changes made because of P02: none", recommendation retained from Saad's record | P02 consent option, who read it, session times, round outcomes, questionnaire, observer notes, telemetry attribution: "not recorded" (genuinely missing, not a disclosure issue); no external verification entry |
| 37 | Playtests of three classmates' builds, between G4 and G5 | [R] FR 5 | N/A | N/A | Not due at the G4 gate (between G4 and G5); no record on file | Saad's; no record to audit |

### Category 8: Tracker, updated Risk Register, accepted defects

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 38 | Tracker with tasks, tests/decisions links and Risk Register current through G4 | [R] FR 2; GDF:328 | PARTIAL | PARTIAL | Now: G4 release row "not started". After: rows updated with PR numbers, tags, CI runs and the dated correction; risk note of 2026-12-12 in `PROJECT_PLAN.md` | Risk ratings are not re-scored (Saad owns them, stated in the file). Tracker updates are agent-written records of dated facts, not Saad's ratings |
| 39 | Weekly PPP for each week | [R] FR 2 | MISSING | MISSING | Tracker holds one PPP (23 to 28 Nov, Saad's text, #141). The gap note "No PPP exists for the weeks of Nov 29 to Dec 13" is in the PR | The PPP is Saad's own text. The brief G4-SAAD-DRAFTS2 asked a Tech Lead worker for drafts; none exist (section 4) |
| 40 | Accepted defects and deterministic fallback identified | [R] GDF:240 | PARTIAL | PASS | "Known limitations (G4)" in the GDD; the stale art limitation is removed in the PR (line 66 now a removal note) | Met after merge |
| 41 | Documentation changes limited to the allowlist; runtime, assets, weights, results, releases unchanged | [CAT]; #340 sections 1 and 5 | N/A (no PR merged) | PASS | `G4_DOC_ALLOWLIST.md`; my recomputation: dev 37 paths, 0 outside allowlist; official `game/` differs from dev `gold` only in documentation; Tech Lead's builds at `gold`, dev head and official `game/` give identical `manifest.json` (8b66ca08...5fe7) and `game.zip` (c5e16318...ba67) | The build comparison is the Tech Lead's report; I did not rebuild. "Byte-identical" is now claimed only "at the official tag `gold`" (Gold request draft, line 22) |
| 42 | Independent QA approval of both PRs before merge | [CAT]; #340 section 5 | MISSING | MISSING | `gate/G4-PUB-qa` at 771e13f has no QA report; brief `G4-PUB-qa.md` exists | The gate is not passed. Not a documentation gap |

### Outside the eight categories

| # | Requirement | Label | Now | After merge | Evidence | Gap |
|---|---|---|---|---|---|---|
| 43 | Discussion post in Saad's eight categories, posted before the deadline | [CAT] FR 6 G4 | MISSING | MISSING | Draft at 771e13f uses the eight titles and order of #340 section 2 verbatim; one placeholder (the recording); not posted (Saad posts; item 7 of its checklist) | Not posted. Draft is a proposal in his voice for him to rewrite. Its documentation links resolve only after PR #8 |
| 44 | Three Braintrust replies before class | [R] FR 6 G4 | MISSING | MISSING | No record in either repository | Saad's. They may exist outside the repositories; I cannot see them |
| 45 | The packet's Hold 9 ("No LOG record exists for the P02 session") | #325 packet 6.6 | PARTIAL | N/A | Hold text is signed and unchanged. True at `gold`; after PR #8 the LOG has P02 | The hold's wording is Saad's; whether it is cleared by LOG v1.1 is his call |

### Tally

45 rows, counted by script from the two status columns of this table.

| Status | Now | After merge |
| --- | --- | --- |
| PASS | 18 (rows 2, 3, 6, 8, 9, 10, 11, 14, 15, 18, 19, 20, 21, 23, 24, 28, 30, 31) | 26 (rows 2, 3, 4, 5, 6, 8, 9, 10, 11, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 28, 30, 31, 32, 33, 40, 41) |
| PARTIAL | 16 (rows 12, 13, 16, 17, 22, 25, 26, 29, 32, 33, 34, 35, 36, 38, 40, 45) | 10 (rows 12, 13, 22, 25, 26, 29, 34, 35, 36, 38) |
| MISSING | 9 (rows 1, 4, 5, 7, 27, 39, 42, 43, 44) | 7 (rows 1, 7, 27, 39, 42, 43, 44) |
| BLOCKED | 0 (rows none) | 0 (rows none) |
| N/A | 2 (rows 37, 41) | 2 (rows 37, 45) |

Rows that change only if PR #8 and PR #85 are merged as they stand: 4, 5, 16, 17, 32, 33, 40, 41, 45. "After merge" is a projection from reading the PR text; it is not done, and it depends on QA and CI, neither of which has reported. Rows 5, 41 and 42 depend on the QA gate that is not yet on record.

## 3. CI enforcement finding (brief item 3; decision #341)

Read-only API reads today:

| Repository | `main` protection | Rulesets / rules | Result |
|---|---|---|---|
| Dev `SaadSatter/shadow_masque` | `branches/main` says `protected: false`; `branches/main/protection` returns 404 "Branch not protected" | `rulesets` returns an empty list | No technical enforcement. A PR can be merged with failing or pending checks |
| Official `columbia-university-ai-games/final-saadsatter` | `branches/main` says `protected: true`, from the ruleset; `branches/main/protection` (classic) returns 404, which here cannot be read by me and cannot be taken as "not protected" | One ruleset, `protect-main` (id 27810164, enforcement active, created 2026-11-21): rules `deletion` and `non_fast_forward` only (`rules/branches/main`) | Deletion and force-push are technically blocked. No required status check and no required review is in the active ruleset. Classic branch protection is unreadable (not an admin) |

Consequence for the requirement "passing checks required to merge" (FR 2 `[R]`): **CI exists and ran on every PR I checked, but merging after green CI is a manual policy, not a technical control.** In both repositories a merge with failing or pending checks is possible. I can neither confirm nor rule out a required check configured in classic protection or an organisation rule on the official repository. Row 29 stays PARTIAL.

Specific to the two open PRs: both are still `pending` as I write; PR #85 `mergeStateStatus` is `UNSTABLE`. Nothing technical stops Saad merging them before those runs finish.

## 4. State of the Saad-side drafts (`drafts/G4-SAAD-2`)

- No remote branch `drafts/G4-SAAD-2` exists (`git ls-remote --heads origin` shows none). A local ref `drafts/G4-SAAD-2` exists at c0acd43, which is dev `main` at the task's creation: it has no `T18-STUDENT-DECISION-DRAFT.md` and no `G4-PPP-DRAFTS.md`, and no `G4-SAAD-DRAFTS2-tech-lead.md` report.
- So the T18 analysis and proposed decision, and the G4 weekly progress drafts that #340 section 3 asked for, **do not exist** in any committed form I can read. Rows 25 and 39 depend on them, and I do not infer their content.

## 5. Remaining Student decisions and submission tasks (every item is Saad's)

Decisions and writing only he can do:

1. Whether to merge official PR #8 and dev PR #85, and in which order, after independent QA (G4-PUB-qa, not yet written) and CI on both PRs (pending). PR #8 is the one that changes what the course grades (`main`); until then official `main` carries the older text in rows 4, 5, 16, 17, 32, 33, 40.
2. The T18 Student decision (official `agent-team/handoffs/2026-11-24-qa-eval-to-tech-T18.md`, empty) and whether T18 is needed for G4 at all given the T43 chain (row 25).
3. The G4 weekly PPP for 29 Nov to 13 Dec (row 39).
4. Re-scoring the Risk Register ratings (row 38); he owns them.
5. Whether the packet's Hold 9 and hold wording need any note now that LOG v1.1 has P02 (row 45); the signed text stays as is.
6. What, if anything, satisfies the "repeated live-model evaluation" line (row 27) and the "revised encounter" line (row 34): a paid live smoke (#8, under $1) and a further external session are the only evidence routes on record; or his own interpretation. I record none.
7. Whether to add a ruleset requiring the CI checks on dev `main`, and whether to state the manual merge policy in a README or tracker line (row 29).
8. Whether the manual-policy statement and the `REQUIREMENTS_CHECKLIST.md` G4 rows (lines 43, 44) get a one-line cleanup so the table and the banner agree (section 1).
9. Whether `evidence-artifacts.tsv` stays in the allowlist (Tech Lead's flagged judgement call).

Submission tasks (outside the repositories or his act):

10. Record and upload the 3 to 5 minute G4 recording, fill the link in the post and in the official README row 1 (row 1). Deadline Mon 2026-12-14 23:59 ET.
11. Open every link of the post in a private window, make the Drive link shareable, and post it (row 43).
12. Post the Gold request in the Gate decisions issue, if he chooses (row 7).
13. Three Braintrust replies (row 44).
14. Check the Gate decisions issue for any instructor reply and resolve Holds (row 7).

## 6. G2/G3 blockers, G4 blockers, contradictions, friction

**G2/G3 blockers:** none open. Historical rows are in the tracker.

**G4 blockers, in priority order for submission by 2026-12-14 23:59 ET:**
1. Row 1: no recording (Saad).
2. Row 5 and row 4: corrected documentation and the G4 README index are not on official `main` until PR #8 is merged (Saad), and QA (row 42) and CI on both PRs are outstanding.
3. Row 43: the discussion post is a draft, not posted, with one placeholder (the recording).
4. Row 39: no PPP for the G4 weeks (Saad's text).
5. Row 7: Gold request not posted (Saad's choice).
6. Row 12: no cold-start evidence for `game.zip` (QA).

**Not blockers but genuine unmet or partial evidence, stated plainly (not softened by disclosure):** row 27 (no live evaluation), row 34 (no external finding linked to a change), row 35 (no external verification), row 36 (P02 particulars not recorded), row 22 (chain not machine-checked; decisions in the packet, not on the handoff files), row 29 (CI not a technical merge gate).

**Contradictions between documents:**
- `REQUIREMENTS_CHECKLIST.md` lines 43 and 44 read "not started" while the banner at line 17 says met (declared history, still a contradiction on the page). Same for `EVIDENCE_INDEX.md` line 8.
- Dated orchestration records still say "official `game/` is byte-identical to the Gold candidate" (G4-FINAL-DRAFTS and G4-FINAL-FIX reports, STATUS history); the Tech Lead recorded this and left completed reports unedited. The three active documents (Gold request, post, README) are corrected.
- The requirement says three production agents and the validator reports `origin_notes=1` with the Bug Fix Agent outside its count (decisions #218, #220). Reported, not reclassified.
- The official Gate decisions issue and the hold clarification: #340 item 3 says the REJECT is an accepted exception; the signed 6.6 text still says "Gate 2 verdict on the graded build is REJECT" as a hold. The request draft carries both. Which reading governs is Saad's.

**Friction on record (path and date only, nothing inferred):** `docs/final/orchestration/reports/G4-KIT-tech-lead.md:50` (2026-12-12, announcement list of eight not found; now closed by #340 section 2); `docs/final/orchestration/DECISIONS-2026-11-28.md` rows #218 and #220 (2026-12-05, the course tool cannot count the Bug Fix Agent); `agent-team/external-agents.md` (2026-12-12, same limitation); `docs/final/orchestration/reports/G4-PUB-tech-lead.md` Findings (2026-12-13, links to official `main` 404 or show old text until PR #8 merges; the `evidence-artifacts.tsv` judgement call).

## 7. Files read and commands run

Read: `tasks/G4-MATRIX-2.md@6a2cf1f`; `agents/requirements-auditor.md`; my previous report at d5b568e; `DECISION-340-G4-PUBLICATION-2026-12-13.md`; `DECISIONS-2026-11-28.md` row 341; `inputs/FINAL_REQUIREMENTS.md`; at PR #85 head 771e13f: `README.md`, `agent-config.json`, `docs/final/{G4_DISCUSSION_POST,G4_GOLD_REQUEST_DRAFT,G4_DOC_ALLOWLIST,GDD,CONFIGURATION,TRACKER,REQUIREMENTS_CHECKLIST,EVIDENCE_INDEX,RELEASE_ALIGNMENT}.md`, `playtest/LOG.md`, `orchestration/reports/G4-PUB-tech-lead.md`, the packet; at PR #8 head a6431ad: root `README.md`, `agent-team/external-agents.md`, the T18 handoff, `agent-team/` file list.

Commands (read-only): `git show`, `git archive`, `git diff --name-only/--name-status`, `git ls-remote`, `gh pr view/checks`, `gh api` (rulesets, rules, branches, tags, tarball, issues), `gh release view`, `curl` of the public Pages manifest, `diff -rq` against extracted trees in the scratchpad, `grep`. No test suite, no training, no paid call, no push of anything but this report.
