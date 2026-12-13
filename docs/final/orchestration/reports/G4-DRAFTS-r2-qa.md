---
handoff_id: HO-G4-DRAFTS-r2-qa
task_id: G4-DRAFTS-r2
date: 2026-12-12 23:30 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/G4-DRAFTS-r2-tech-lead.md@4752179 (brief tasks/G4-DRAFTS-r2-qa.md@1cb94ea)
source_branch: gate/G4-DRAFTS-r2-qa
source_commit: see "Commit" line in the final message (tests and this report; a report cannot name its own sha)
reviewed_commit: 4752179c5936ecb023a6d2d33e6b82823adf5d1b
verdict: ACCEPT WITH NOTES
scope: Gate 1 QA of student-decision packet r2, R-C in both QA files, staged-image check, official-push files
next_action: orchestrator Gate 3; Saad signs the first-person sections
student_decision_required: yes (sign-off of drafted first-person sections; unchanged from the Tech Lead's report)
---

# G4-DRAFTS-r2: QA report

Status: done

## Work completed
Branch `gate/G4-DRAFTS-r2-qa` created from 4752179 (`git rev-parse HEAD` = 4752179c5936...). I diffed T1 to T4 and P02 against main, read the whole packet against decision #322 item by item, spot-checked every cited commit and decision, read the R-C diffs, exercised the image check with real `git commit` runs, and applied the official patch to my own clone of the official repo at 939a445 (origin remote removed; nothing pushed) and ran `validate` and `render`.

## Paths
- `tests/test_g4_drafts_r2_qa.py` (new, 14 tests, QA's own; no existing test edited)
- this report. No production code touched.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | T1 to T4 and P02 sections 1 to 7 byte-for-byte unchanged | met | Script: every paragraph of T1 to T4 from main's `SAAD-TEXTS-2026-12-12.md` appears verbatim in the packet (T3 and T4 as `> ` blockquotes; T1 and T2 inside the origin-note code blocks and, again, in both official origin notes in drafts/official and in the patched scratch clone). Every non-blank line of `PLAYTEST-P02-2026-12-11.md` except its title line appears verbatim in packet 6.4 (the document title is omitted; sections 1 to 7 are complete). |
| 2a | No "did / did not read" statements | met | grep for read-statements: only "No statement here says what Saad read" (disclaimers) and "I did not read the transcripts" (the worker's own limit). |
| 2b | T43 sentences labelled recorded (with a real decision row) or retrospective; no invented approvals | met | 3.2 splits H1 to H4. Every quotation I checked is in the decision rows verbatim: #187, #194 (three quotes), #201, #202, #218 "Use T43 (Recommended)". H3 says plainly "No decision about the H3 report itself is recorded". |
| 2c | No delay/time-saved or retraining-delay claims | met | Only "Not claimed" statements and the explicit removal of the 43.5 hours figure. |
| 2d | No "TR-2 passed" / "TR-3 passed" claim; TR-2 = selectable alternative, WAIT = failure fallback | met | Line 474 states the removal. T4 is intact. One residual: 6.2C quotes row #306 "TR-2 stays fallback" (verbatim in the row) but labels it and says the failure fallback is WAIT. Also T4 itself says "TR-3 passed seven of nine criteria", which is his text and accurate (7 of 9). |
| 2e | REJECT, C1 146/256 vs >=148, C5 186 vs <=71, #300 intact | met | T4 plus the 6.3 table and the #300 quotation (verified in the row). |
| 2f | P02 fields not in his record say "not recorded"; no credit for verifying a fix; P03 pending | met | 6.4 table: build commit, telemetry, seeds, consent option, round counts, questionnaire all "not recorded". The two local telemetry duels are explicitly not attributed to P02 (both human losses). The e7a3145 build is cited as the approved build (#301 says "Approve the P02 TR-3 playtest build at e7a3145") with the statement that the build run in the session is not recorded. P02 "not verification of a corrective change"; P03 "pending". |
| 2g | Gold: student requests from instructor for one build; blockers split from evidence gaps | met | 6.5 (A technical, B assignment-evidence) and 6.6; SHA left as a placeholder. |
| 2h | Cited commits and decision numbers exist and say what is claimed | met | I resolved every 7-hex sha in the packet (all exist, except 939a445, which is the official repository's, and exists there). Spot-checked subjects and dates for T20/T41/T43 chain, 3286e3e/d984ab2 (each adds one PNG), 76b18b8, cddd4db/43fbab1, 83f0cad, 967f9d9 (merge of PR 82), e7a3145; 5700c42 is a Gate 2 REJECT as claimed. Decision rows exist for every `#n` I checked (187, 194, 195, 201 to 203, 218, 227, 285, 300 to 303, 306, 307, 312, 313, 317, 319 to 321, 62, 63, 52 to 55, 152, 264, 191, 5, 8, 140, 146, 215, 305, 311, 288 to 290) and the 22 quotations I extracted occur verbatim. |
| 3 | R-C in both QA files, dated, citing 3286e3e, d984ab2, 76b18b8, cddd4db, 43fbab1, #201, #202; routing fix separate | met | `83f0cad` edits only the two QA files and states 2026-12-12; both contain all seven citations (my test `test_both_qa_files_carry_dated_rc_and_cite_the_incidents`); the old "save screenshots as evidence" is gone. Routing fix is the separate commit `184cca8` (one file, 3+/2-). The incident narrative is correct: 3286e3e and d984ab2 each added a PNG, 76b18b8 is the Gate 3 defect/#201, cddd4db and 43fbab1 removed them. |
| 4 | Image check catches staged additions (including .jpg/.jpeg) and already-tracked images; failing-test-first; no existing test edited; CI limited | met | `tests/test_g4_drafts_r2_qa.py`: a real `git commit` through `tools/hooks/pre-commit` (core.hooksPath) is blocked for .png, .jpg, .jpeg, .JPG and a path with spaces and a non-ASCII name; text notes pass; a rename to an image name is blocked; modifying a tracked image is blocked; deleting one is allowed; `--tracked` exits 1 on an already-committed .jpeg; `--tracked` on this repo exits 0. `c4e5e2b` adds only the test file and `tools/check_staged_images.py` does not exist in that tree (so it failed first). `git diff --diff-filter=M --name-only 500e9d0 4752179 -- tests` is empty. CI diff is exactly two added lines (one step). The claim that the older test ignores .jpg is confirmed by my test. |
| 5 | drafts/official reproducible in a scratch clone; Bug Fix not misclassified | met | Clean clone of the official repo at 939a445, origin removed. `git apply --check` and apply succeeded; `python3 -m team validate` printed `agents=3 origin_notes=1`, exit 0; `render` exit 0, regenerated the same 7 files, a second state diff was empty (idempotent); the coverage map shows `qa ... revised`, `bi agent game/.claude/agents/ml-agent.md`, `release student`, "Agents: 3 of 3 by G4. Origin notes: 1 of 1 by G4." The Bug Fix Agent is absent from the map, team.json and board; it is documented in `external-agents.md` with course id "none" and in `agent-team/external-agents/`. This matches the Tech Lead's `VALIDATE-RENDER-OUTPUT.txt`. See finding F1 (cosmetic). |
| 6 | Full suite in a clean worktree at 4752179 with all extras | met | see "Tests run" |

## Tests run
```
uv run --extra online --extra train --extra play pytest -q   (my worktree at 4752179, clean tree at start; my QA test file was added after collection began, so the 2402 does not include it)
2402 passed, 11 skipped, 5 xfailed, 2 warnings in 651.70s (0:10:51)
uv run pytest -q tests/test_g4_drafts_r2_qa.py
14 passed in 6.08s
```
Load average at start 6.8 to 10 (other sessions on the machine). The Tech Lead's own line was `2325 passed, 48 skipped, 5 xfailed` (2325 passed, 48 skipped, 5 xfailed). The difference is consistent with the `play` extra turning skips into passes; I did not reconcile it further.

## Findings
No blocker or major.

- F1 [cosmetic] `agent-team/external-agents.md` (drafts/official/external-agents.md:13-14) names `handoffs/2026-12-1X-student-to-bi.md` and `external-agents/2026-12-1X-student-to-bug-fix.md`, but the patch creates `2026-12-12-student-to-bi.md` and `2026-12-12-student-to-bug-fix.md`. Reproduce: apply the patch to 939a445 and `grep -n 1X agent-team/external-agents.md`. Expected: the companion points at the files that exist. Actual: two dangling paths (placeholder date not updated). Fix when the sign-off date is known.
- F2 [minor, wording] Packet 6.2C quotes the row for #306, "TR-2 stays fallback". It is verbatim and labelled, but a reader skimming it sees "fallback" next to TR-2, which #322 item 11 asked to avoid. Consider quoting it only with the clause "(the failure fallback is the labelled WAIT action)" in the same sentence, or dropping the quotation.
- F3 [note] The "Linked records" blocks are the Tech Lead's addition (declared). The T20 and T41 narrative lines (5700c42, abc5769, etc.) were checked against commit subjects and one verdict line, not against full reports.
- F4 [note] The pre-commit hook is local; it only protects clones that run `git config core.hooksPath tools/hooks`. CI covers only `--tracked`. The Tech Lead disclosed this. My tests show the hook works when enabled.
- F5 [note] Packet 6.4 cites local, uncommitted launch records (`sm-play-rc4-tr3`, a server log banner `build d4d9b110`) as context. They are labelled uncommitted and not attributed to P02. They cannot be verified from the repository.
- F6 [note] T4 says "improvements in combat and environmental interactions"; #300's rationale lists win rate, sword combat, spike avoidance and guard interactions. Disclosed by the Tech Lead; not reconciled; not a defect (his text).

## Not checked
- I did not re-run the official repository's CI or push anything; official `validate` and `render` ran only locally in my clone at 939a445.
- I did not re-verify every non-cited line of packet 6.1 (the "Gap" column) or section 1's State column; the Tech Lead flagged both as not rechecked.
- I did not read the full T20/T41/T43 reports behind each linked-record sentence.
- Browser build and Playwright: not applicable (documentation and a repository-hygiene check).
- Gate 2 does not apply (no knowledge-boundary or AI change); `git diff` outside docs, `.claude/agents/qa.md`, `.github/workflows/ci.yml`, `tools/check_staged_images.py`, `tools/hooks/pre-commit` and two test files is empty.

## Known limitations
The full suite shares the machine with other sessions; timing-sensitive tests could fail under load, see the load note above.

## Unresolved findings
F1 (cosmetic), F2 (minor wording). The rest are notes.

## Requested next action
Orchestrator Gate 3. Route F1 and F2 to the Tech Lead as an optional doc touch-up (not blocking); Saad signs the first-person sections.
