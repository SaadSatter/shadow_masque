---
handoff_id: HO-TR-1A-qa
task_id: TR-1A
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/TR-1A-training-report.md@d007e7ca8ab5d898e8f879c836214208645290c8; docs/final/orchestration/RUN-scroll-run-2-record.md@origin/main
source_branch: gate/TR-1A-qa
reviewed_commit: d007e7ca8ab5d898e8f879c836214208645290c8
source_commit: head of gate/TR-1A-qa (the commit holding this file)
verdict: ACCEPT WITH NOTES
scope: Gate 1 independent verification of TR-1A numbers; no training, no H7, no production edits
next_action: Evaluation Specialist reviews methodology and wording (section 3 and demonstrated/hypothesis split)
student_decision_required: no
---

# TR-1A Gate 1 (QA)

Verdict: **ACCEPT WITH NOTES**. Every checked number reproduces. Notes are one header item and two provenance or wording items; no blocker or major finding.

## Acceptance criteria to evidence

| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | SHA-256 of the five artifacts equal the run record | met | `shasum -a 256` on the five files: all equal the record and the report (config 3fd48669..., log e9962095..., summary 059157b0..., weights a6fac3c8..., stdout 512c86cb...). Re-hashed after all my runs: unchanged. `git status` in the run worktree shows only `?? tools/rl/logs/`. I wrote nothing there. |
| 2 | `summary.json` fields | met | commit 03ead03f..., seed 0, updates 324, episodes 5184, steps 342733, wall 5133.9, stopped time_cap, policy_errors 0, weights_failed false, checkpoint_chosen_by_score false, weights sha a6fac3c8..., final check 120/8/0 of 128. All equal the report and the record. Last log row: episodes 5184, steps 342733. |
| 3 | `python -m tools.rl.completion` | met | Run by me from my worktree (tools/ identical to 03ead03) against the artifact folder: `successful true`, `integrity_ok true`, `floor_met true`, `learning_signal true`, first window 0.26523, last window 0.91083. |
| 4 | Commit and exact command | met with note | `summary.json` commit = 03ead03f...; `origin/experiment/scroll` = 03ead03; the report branch differs from it only under `docs/final/orchestration/reports/`. `config.json` has no command line, only resolved parameters (seed 0, total_seconds 5100, workers 2, mix 25/15/10/50, broad_eval_every 25, broad_eval_seeds 1, snapshot_every 5, pool 6). They match the command in READINESS-TR-1.md section 2. The command string itself is not stored in the artifacts (N2). |
| 5 | No weights written under `agents/rl/weights/**` | met | Folder holds only `ppo-run-1.json` (sha 80e4a110...ba4c, as the report states). `git diff --stat origin/experiment/scroll HEAD -- agents tools pop evaluation tests` is empty. No `weights.json` is tracked. |
| 6 | Recompute a sample of numbers from `log.jsonl` | met | `tr1a-qa/verify_log.py` (stdlib, my own code; output in `tr1a-qa/verify_log_output.txt`). See table below. |
| 7 | Re-run `dev_compare.py` under 10 min, table reproduces | met | 41.8 s wall (report: 39.7 s). Output JSON differs from the committed `dev_compare_results.json` only in the five timing fields (`seconds`, `total_seconds`); every outcome row is identical. Console: run-1 50/2/12 and 12/0/4; run-2 60/4/0 and 13/2/1. |
| 8 | No training, no H7 | met | None run. The dev script uses the tuning split only. |

## Recomputed numbers (all equal the report)

| Report claim | My value |
| --- | --- |
| Drawn: baseline-4 1,301, disguise 766, weapon 466, snapshot 2,651 | identical |
| Played: 1,348 / 766 / 466 / 2,604 | identical |
| 47 substitutions, all in updates 1 to 5; played mix in 1-5: 64/7/9/0 | identical |
| First usable snapshot update 6; pool cap 6 | identical |
| Played mix updates 6 on: 1,284 / 759 / 457 / 2,604 of 5,104 | identical |
| Per-opponent W/D/L: b4 1,047/46/255; disguise 631/18/117; weapon 372/16/78; snapshot 949/976/679 | identical |
| Ends win 2,999, loss 1,129, time_up 1,056 | identical |
| Snapshot time-ups: no sight 232, after sight 744; baseline-4 25 and 21 | identical |
| First/last-20 window 0.2652 / 0.9108 | identical |
| 12 broad checks; first 42/6/16 (6 stalemates), last 58/6/0 (6), 12 at updates 200, 225, 250; 0 aborts | identical, including the no-sight/after-sight split per check |
| 13 slow updates (>40 s) with the listed durations, 3,061 s total; final `elapsed_s` 5,101.0; others mean 6.6 s | identical (3,060.9 s; 6.56 s) |
| 0 fallbacks, 0 policy errors | identical |

## Findings

No blocker, major or reproduced defect.

- N1 [minor, header] The report front matter says `source_commit: 2cae5b3...`, but the report is committed at d007e7c (head of `ml/TR-1A`). Cosmetic provenance mismatch. I used d007e7c, as the brief says.
- N2 [minor, provenance] Neither `config.json` nor `summary.json` stores the launch command. It is established only by READINESS-TR-1.md section 2 and the run record, plus config parameters that agree with it. Not a TR-1A defect.
- N3 [wording, for the Evaluation Specialist] The report labels the run-1 column as weights `INVALID_FOR_ENCODER` on this line. I confirm the numbers reproduce but did not assess what the comparison means. I did not re-derive the 18/7 per-condition diff counts or the E1 interval values.

## Not checked

Section 3 intervals and per-condition diff counts (the JSON is identical to the committed one apart from timings); the section 5 window tables beyond the totals; macro-share and same-position statistics in section 7; the full test suite (no code changed, report-only); the hypotheses in sections 7 and 8 (untestable here).

## Tests

No new tests. Verification scripts only: `reports/tr1a-qa/verify_log.py` and `verify_log_output.txt`.
