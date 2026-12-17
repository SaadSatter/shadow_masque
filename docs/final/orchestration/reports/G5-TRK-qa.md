---
handoff_id: HO-G5-TRK-qa
task_id: G5-TRK
date: 2026-12-17 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G5-TRK-tech-lead.md@36d79fa
source_branch: gate/G5-TRK-qa
reviewed_commit: 36d79fac52a3c9e4ff612cdf5cd3c48936dbe420
verdict: ACCEPT WITH NOTES
scope: documentation only (facts and integrity); no gameplay verified
---

# G5-TRK: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. No blocker or major. Four minor notes and two cosmetic items below. No tests added (documentation task); no production file touched.

## Acceptance criteria
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Scope: documentation only | met | `git diff` base..36d79fa lists only `tracker/**`, `tools/tracker/export.py`, `g5/PT-ISSUE-DRAFTS.md`, `FINAL_PLAYTEST_LOG.md`, the TL report. `LOG.md` diff against 36d79fa is empty. |
| 2 | Export regenerates with no diff | met | `python3 tools/tracker/export.py` (no `--refresh-gh`) printed 315 review rows, 69 task rows, 10 checks, 363 decisions, 109 PRs, 24 issues; `git status` clean. |
| 3 | Counts and rows match sources | met | `gh` now returns 84 dev PRs, 23 dev issues, 25 official PRs = CSV rows. 12 random `review_log.csv` rows (seed 7) equal their source line verbatim. 8 post-Gold rows (TUT-1 ... WEB-PARITY) plus 5 G5 rows present. 23 merge commits for PRs #56-#87 cited by the drafts match `dev_prs.csv`. Decisions #247, 249, 258, 264, 289, 295, 300, 358, 361, 362 match the quoted wording. Nothing invented found. |
| 4 | PT drafts: classification supported | met, with notes | All 23 cited commits exist; every cited report exists on `g5/closure`; sampled figures verified (3936 passed, 432 frames, 71/2,208, 0.685 to 0.410, 4254 passed, 4050 passed, 33,600, 3786, 3582, 3501, 916 of 5,196). No "resolved" lacks a verification line. Weakest: #52 rests on "acceptable for now" and the draft says the PT-1R-A2 follow-up has no build record; #67 has no dedicated QA for PR #87 and says so. Nothing posted. |
| 5 | Final Playtest Log vs rubric criterion 5 | met, with notes | Observations precede findings in each section; chain tables carry real links; P04 shows `baseline-4-spk1` (2) then TR-3 (3) and labels the SPK-DEATH link as the Tech Lead's inference; P02 conflict shown, "pending Saad (#352)"; P03 and CS-1 consent "pending Saad"; CS-1 uses an anonymous code; sections 6 and 7 mark every field "Saad to provide"; Appendix A excludes CKUM, EDGX, KTYV, SRRV, XRBW; human play (sections 4, 5) separated from automated QA (section 8). Quotes checked against REVIEW_LOG rows 481-487. |
| 6 | Links resolve | met | Script checked every relative link and `#anchor` in the log, drafts and tracker README: 0 broken. |
| 7 | Touched tests | met | `tests/test_frontend.py tests/test_staged_image_check.py`: `65 passed, 2 skipped`. Full suite not rerun (docs only; TL reports 5075 passed). |

## Findings
Reproduced:
- **[minor] Participant first name in tracker.** `tracker/dev_prs.csv` (PR #101), `tracker/official_prs.csv` (PR #22) and `tracker/raw/*_prs.json` contain the PR title "docs(playtest): Cold Start Notes (<first name>)". The brief asks for no participant names and the log omits it; the export copies the public PR title verbatim. Repro: `grep -il noah tracker/*`. Expected: redacted, or the README says titles are verbatim. Saad's call (#352: anonymisation is not consent).
- **[minor] Stale text after g5/closure moved on (07b6d8a).** `PT-ISSUE-DRAFTS.md` evidence limit (b) says PT-4/5/6 QA reports (`5e40037`, `6938f37`, `0294fd1`) and PT-456-ML are "gate branch, not on main"; they are now on `g5/closure`, so update the citations to the preserved files. Likewise the log (4.2, "pending Saad") says the Telemetry Analyst "is investigating"; `G5-P02-telemetry.md` now exists.
- **[minor] P02 section not yet reconciled with `G5-P02-telemetry.md`.** Consistent on the 2 losses, 813 and 257 frames, no win, no other logs. It omits points the report adds: telemetry covers about 8 min 50 s of about 30 min; LOG.md:172's TLTB-001 attribution has no Saad row or quote; no spike rows exist in the telemetry, so the "died to spikes early" observation is neither supported nor contradicted. "1 rematch event" for TLTB-002 is imprecise (rematch pressed in 001; disconnect and rematch false in 002). Not a contradiction; LOG.md untouched.
- **[minor] Snapshot lag.** The export is from base e2b5098: `tracker/review_log.csv` has 315 dated rows while `g5/closure` now has 318; PR lists lack G5 PRs. The README already says to rerun with `--refresh-gh` after merge. Rerun at close.
- **[cosmetic] RC5 date.** Decision #295 is 2026-12-10; draft #52 says RC5 "2026-12-09" ("2026-12-09 and 10" in #63). 
- **[cosmetic] Dates.** The TL's open date discrepancy (issues #63-66 created 2026-12-06 vs findings dated 12-09) is correctly left to Saad; not a defect.

Unverified: whether PT-9 "20 Chrome runs" and PT-1/PT-3 report figures match their reports line by line (only the figures listed under criterion 4 were checked); the `gh` Projects claim (token reads 0 projects) was not re-run; commit `6b3f840` and `94083ec` exist in git but I did not trace them to a PR/REVIEW_LOG row.

## Evidence images
None taken.
