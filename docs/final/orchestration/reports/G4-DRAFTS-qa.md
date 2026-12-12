---
handoff_id: HO-G4-DRAFTS-qa
task_id: G4-DRAFTS
date: 2026-12-12 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-DRAFTS-qa.md@5146c61; docs/final/orchestration/reports/G4-DRAFTS-tech-lead.md@ed841b5
source_branch: gate/G4-DRAFTS-qa
source_commit: ed841b5 (base; the commit holding this report is the branch head)
reviewed_commit: ed841b56ae629a35248a8521ca6259f29b46dbee (release/G4-gold)
verdict: ACCEPT WITH NOTES
scope: documentation only; review packet drafts for Saad
next_action: orchestrator closes Gate 1; Tech Lead (optional) applies notes N1-N6 before Saad reads the packet
student_decision_required: no (the packet itself needs Saad's decisions; QA decides none)
---

# G4-DRAFTS: QA report

Status: done. No blocker or major finding reproduced. Gate 2 does not apply (no AI, observation or knowledge-boundary change).

## Work completed
Read the handoff and the packet (`drafts/G4-SAAD-REVIEW-PACKET.md`, 613 lines; `drafts/G4-RC-qa-image-rule.diff`) at ed841b5. Extracted every double-quoted string of 18+ characters and matched it by script against the decision files, P02 record, reports and requirements; hand-checked every miss. Resolved every cited sha with `git log -1`. Compared the TR-3 numbers to `gate/TR3-EVAL` f511ea5. Ran `git apply --check` at current main. Compared section 6.4 to the P02 record line by line. Checked the other-roles source lines against the tool facts in `G4-PKG-r1` F4/F5/F8/F12. Ran the full suite.

## Paths
- `docs/final/orchestration/reports/G4-DRAFTS-qa.md` (this report, the only file added). No tests added: the change is documentation only and none of the criteria is test-expressible beyond the existing suite.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Quotes of Saad/decision rows verbatim and correctly numbered (#62/#63, #93, #194, #201, #202, #218, #300, #302, #303, #306, #307) | yes, with notes N1, N2 | Scripted match: every decision-row quote in the packet is a substring of its row. Spot-checked row numbers: #62 and #63 (`DECISIONS-2026-11-24.md:129-130`; the chat line at :125 is one message, so quoting it across both rows is correct), #93 (:256), #194, #201, #202 ("I do not want a categorical ban on screenshot evidence" present), #216, #218 (all three quoted passages present), #300, #302, #303, #306, #307 ("Accept with monitoring"; "excessive avoidance could negatively affect match pacing. This remains a balance risk to monitor alongside the existing evaluation results." present in the P02 record). Also #187, #189, #191, #195, #197, #215, #227, #241, #242, #246, #264, #5, #8, #146, #152, #304, #305 checked. Times 21:46, 22:52, 23:17, 23:27 ET match REVIEW_LOG AUD-ROLES-2. See N1, N2 for quote marks around recorder text. |
| 2 | Commit hashes exist and say what is claimed (da00e71, 91aaa92, a518c71, ec1267c, 76b18b8, 9d50736) | yes, with note N3 | da00e71 tech-lead report 2026-12-02 21:38:47; 91aaa92 QA REJECT 22:43:53; a518c71 bug-fix 23:37:59; ec1267c QA ACCEPT WITH NOTES 2026-12-03 00:03:06; 76b18b8 "Gate 3 screenshot defect; decision #201" 03:17:28, adds `GATE3-screenshots-defects.md` whose text quotes "1 failed, 2901 passed" at 89b43cb; 9d50736 "ml-agent and bug-fix native agents" 21:18:38 (decision rows #187-#192 landed in 017eb00 at 21:17:23, one minute earlier, as claimed). Also resolved: 4685bad (22:45:55, #193-#195), 3286e3e and d984ab2 (the two PNG commits), 8077c4a, 07a141e, 927c02a, d1eb4a8, fb32de5, 461ee94, 98274fd, abc5769, b6bffa1, 8139bae, 5700c42, 5a6abcc/ed3b40e/be2f34a, 3bb36f5/2a76b0d, f511ea5, 73ce79a, e7a3145, f3fe8e1, 6535002, 70ed1e2. All exist. Diff stat of a518c71 matches (4 files, +70/-2). |
| 3 | No fabricated playtest, CI, approval or "passed" for TR-3; C1/C5 numbers match f511ea5 | yes | 6.3 and the draft statement say TR-3 failed C1 and C5 and forbid "passed" until TR3-DEFAULT clears. f511ea5 `TR3-EVAL.md` rows 80-88: C1 146 (Wilson 0.509-0.629) vs >=148, control 116; C5 186 vs <=71, control 36; C2, C3, C4, C6, C7, C8, C9 PASS; greedy 457 W / 61 L / 186 D vs control 343 / 323 / 38; lurk cells 114 time-ups; weights `7723bcee...0de7ab`; code 73ce79a. TR3-FT 180 time-ups confirmed on `gate/TR3-FT-RESULT-EVAL`. The packet cites CI only as REVIEW_LOG records it (PR #48, line 415). No approval is claimed: every section is headed DRAFT and section 7 lists items as unapproved. |
| 4 | Every inference marked [INFERRED — confirm]; every section headed DRAFT | yes, with note N4 | Sections 1-7 each carry "### DRAFT — for Saad's approval; not a decision."; the file opens with the same statement. Section 8 ("Not verified") is a list of limits, not a draft. Marker used about 25 times, including all "did not read" statements. One unmarked voiced stance, N4. |
| 5 | `git apply --check` of the diff at main; no contradiction of #202 or the image test | yes, with note N5 | `git apply --check` of `G4-RC-qa-image-rule.diff` against main 5146c61: clean (exit 0). The two edited files exist at the cited lines (`docs/final/orchestration/agents/qa.md:43-44` "save screenshots as evidence"; `.claude/agents/qa.md` has no screenshot line, and the diff adds a paragraph there). The extension list (.png .pal .dat .bmp .gif) equals the one in `tests/test_frontend.py:222-239`. The diff keeps screenshots welcome (consistent with #202 and `EVIDENCE_STORAGE.md`), points to the same `../shadow_masque_evidence_images/` and `evidence-artifacts.tsv`, and edits no test. |
| 6 | P02 content matches the record without reinterpretation | yes | 6.4 restates date, milestone, participant, build, consent and the five observations in the record's order and wording, copies no interpretation, tells Saad to copy his sections 4 and 6 unchanged, and says no fix was requested. 6.2 quotes the triage "Accept with monitoring" and the pacing sentence verbatim. It does not claim the build commit, weights or round counts (left as Saad fill-ins) and marks "friend of the developer" vs PROTOCOL "external person" as [INFERRED]. |
| 7 | Coverage-map draft uses only ids the tool accepts | yes | 5.1 uses `bi` and `release`, both in the eight ids (`G4-PKG-r1` F-table: producer, design, tech, art, narrative, qa, bi, release), in the `- <id>: agent <path>` form the auditor specified, one line per id (F5: no duplicates). Bug Fix is not given a fake id (F4) and its origin note goes in `agent-team/external-agents/` (F12), not `handoffs/` (F8). The ML note uses `to: bi`, `from: student`. H1 uses `from: tech`, `to: qa` (valid). Not run through the tool (see Not checked). |

## Tests run
```
uv run --frozen --all-extras pytest -q -p no:cacheprovider      (at ed841b5, clean worktree, load average 6.2 at start)
1 failed, 2395 passed, 10 skipped, 5 xfailed, 2 warnings in 922.20s (0:15:22)
FAILED tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back

Re-run of that one test alone, load average 24.7 (other agents' suites running):
1 failed in 96.79s  (assertion on its wall-clock bound, tests/test_rl_train.py:76)

```
`git apply --check docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff` at main 5146c61: exit 0 (patch taken from ed841b5 because the file is not on main).
Scope: `git diff --name-status d6f8ee7 ed841b5` adds exactly three files (the two drafts and the Tech Lead report). No production, test, agent, `.claude` or CI file changed. CI files (`.github/workflows/`, `ci/`) untouched.

## Findings
No blocker, no major. Notes (all minor or cosmetic; each reproduced by reading, none by a failing test):

- N1 [minor] `drafts/G4-SAAD-REVIEW-PACKET.md` section 6.2, row 1 ("time-ups are a significant known weakness, esp. vs lurk") and section 6.3 (the #300 integrity list "no retroactive threshold change, never describe TR-3 as passed; document as an explicit student-directed exception") and #303 ("significant non-engagement or another substantive weakness under #235") sit inside quote marks introduced as "Your decision, quoted". They are verbatim from the decision rows but the rows give them as the orchestrator's summary, not as Saad's quoted words (only #300's "Select Option 2 ...", "Preserve all nine original thresholds", "TR-2 remains an immutable fallback", and "If TR-3 exhibits significant non-engagement or another substantive gameplay weakness, return to me for a final policy decision" are inside Saad's quote marks in the row). Repro: `grep -h '^| 300 \|^| 303 ' docs/final/orchestration/DECISIONS-2026-11-28.md`. Expected: either his quoted sentence or "recorded as:" without quote marks.
- N2 [minor] Section 6.5 quotes "triage findings and verify fixes" (that is `FINAL_REQUIREMENTS.md:62`, verbatim) and "revised-encounter external test with a finding linked to a change" (the auditor's row says "linked to a fix", `G4-AUDIT-2` line 156). Paraphrase inside quote marks. Same for "clean in the main checkout" (STATUS line 671 says "local git-ignored playtest traces"; no such quotation).
- N3 [minor] Section 2.1 Evidence and section 4.1 cite 8077c4a as the commit that removed the images ("T43-c2 and T44-c2 (8077c4a, image files removed from git, #201)"; "`fix/T43-c2` 8077c4a"). 8077c4a is "T43-c2: copy of SCREENSHOTS-c bug-fix report" and adds one report file. The removals are cddd4db (`fix/T43-c2`, "remove tracked screenshot, add browser-check.md") and 43fbab1 (`fix/T44-c2`). Repro: `git show --stat 8077c4a cddd4db 43fbab1`. Saad would sign a first-person text that cites the wrong commit. Fix before he signs.
- N4 [minor] Section 3.2 H1 paragraph: "I do not accept the claim that the specialist 'takes a uniform early'" is a stance Saad has not recorded (#194 asks for diversity, not dominance; it does not reject the claim). It is not marked [INFERRED — confirm]. The facts under it are right (T43 report line 80-82 and QA-F2 in `T43-qa.md:64`). Likewise H3 "three changed lines" is loose (build.py +3/-1; the fix is one added name).
- N5 [minor] The R-C diff's "Never" list stops at `.png .pal .dat .bmp .gif`, while `EVIDENCE_STORAGE.md` line 8 says "PNG/JPG/GIF". A `.jpg` evidence file would not fail the repo test and would not be named by the revised QA text. Also `../shadow_masque_evidence_images/` resolves inside the main checkout's `.claude/worktrees/` when a QA worker uses its worktree (same as the existing EVIDENCE_STORAGE wording; not a regression).
- N6 [cosmetic] 8 "Not verified" omits that the 4.5 "80 gate/* branches" check could not be re-run from the packet alone (no script or list is committed). I did not re-run it. The packet already marks it [INFERRED — confirm].

Reproduced matches worth recording (no finding): #62/#63 time and text, BF/ML link dates, the T43 H1-H4 narrative (da00e71 gap, QA-F1 repro, strict xfail test name, 4 failures, 2825/33/6/21/1452.48s at REVIEW_LOG:333), the `bi`/`release` source lines, and the Tech Lead's own disclosed unsourced "TR-2 passed its criteria earlier" sentence (draft says strike it unless sourced; I agree).

- N7 [minor, not caused by this change] `tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back` failed in my full run and alone at load 24.7 on its wall-clock bound (line 76). T43 QA (ec1267c) and the orchestrator recorded the same test as a load flake that passes at load about 25 in their runs; here it did not. The change under review adds three documentation files only, so it cannot affect it. Tech Lead's run (2396 passed, 0 failed, 714.78s) had it passing. Not re-run at low load: the machine was shared.

## Known limitations of this check
- The unverified-claim review is by reading; no behaviour changed, so no new tests were written.

## Not checked
- `python -m team validate` / `render` (official tool not in this repo; source-read only, as the packet says). Official repository state (939a445, `roles/qa.md` line 135) not re-read; no network used.
- Statements about what Saad read or said outside committed files; the claim that no other ref holds the revision (I checked `.claude/agents/qa.md` and `docs/final/orchestration/agents/qa.md` history on this branch only).
- Section 4.5's 80-branch image scan and the 992-branch placeholder search.
- Sections 6.1 rows 1 (GDD, docs branch) and 6.2 REVIEW_LOG consequences beyond those listed in row notes; the decision rows #248-#283.
- Section 2.2 `ml-agent.md` details and section 5.2 table contents against `.claude/agents/*.md` (read for structure only).

## Requested next action
Orchestrator: close Gate 1 as ACCEPT WITH NOTES. Suggest the Tech Lead fix N3 and N4 (cheap, and N3 would otherwise be signed by Saad), and N1/N2/N5 at its discretion, before he reads the packet. QA made no Student decision and approved nothing.

## Student decision required
No for QA. The packet items in its section 7 remain Saad's.
