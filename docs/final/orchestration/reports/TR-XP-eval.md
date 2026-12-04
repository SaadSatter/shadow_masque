---
handoff_id: HO-TR-XP-evaluation-specialist-gate2
task_id: TR-XP
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: RUN-TR-XP-record.md@origin/main (ed19185); reports/TR-XP-qa.md@99d86ec (gate/TR-XP-qa); proposals/TR-X-greedy-vs-sampled.md@769e06c; reports/SD-1-eval.md@70e60de; backlog/ML_BACKLOG.md@ef65746; tasks/TR-XP-eval.md@origin/main (ed19185); output folder sm-xp-runs/TR-XP-d0c6b86 (read-only)
source_branch: gate/TR-XP-eval
source_commit: 99d86ecd1e90aea11adbec64211719e5fd88e74e
reviewed_commit: 2088faf668be1fe754accf7ad177a2538cc39c7e (code d0c6b86)
verdict: ACCEPT WITH NOTES
scope: Gate 2 of the TR-XP Option 1 run (greedy vs sampled, baseline-4): method, validity, classification, interpretation, follow-up proposal
next_action: orchestrator takes reports/TR-XP-results.md to Saad with the criterion-ambiguity questions (its section 8) and the unauthorised follow-up proposal (section 9)
student_decision_required: no
---

# TR-XP Gate 2: Evaluation Specialist report

This file replaces the earlier execution-package report at this path (`eval/TR-XP`, commit 2088faf); that text stays in git history and QA's `consumed:` line still resolves to it. The interpretation is in `reports/TR-XP-results.md` (same branch).

Status: done. No new game, no training, no H7, no paid call, nothing under `evaluation/heldout/**` opened. My only computation was a stdlib read of the two rows files in the output folder (scratchpad script, not committed), which reproduced the runner's twelve W/D/L figures.

## Verdict

**ACCEPT WITH NOTES.** The run follows the pre-registered protocol: arms, seeds, conditions, replay gate, hash-before-validation order, and the section 8 wording. All six cells are labelled by the pre-registered rule and the result is reported as mixed (catch-all line). No leak, no held-out contact, no production change, no Gate 2 defect for the Bug Fix Agent. Notes are about reading the result, not about the run.

## Work completed

Consumed the run record, QA's Gate 1, the TR-X protocol, the SD-1 Gate 2 and ML-SD1-1. Recomputed per-cell, per-start and per-condition draw and loss counts from the rows; checked them against `report.txt` and QA's recompute (agree). Wrote the interpretation report with per-cell wording unchanged, E1 counts, N1 robustness, tuning versus validation, the F3 disclosure verbatim, the ML-SD1-1 comparison and a follow-up proposal.

## Paths

- `docs/final/orchestration/reports/TR-XP-results.md` (new)
- `docs/final/orchestration/reports/TR-XP-eval.md` (this file, replaces the package report)

## Acceptance criteria to evidence

| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Per-cell outcomes, pre-registered wording unchanged | met | results section 1; text copied from `report.txt` |
| 2 | E1 reporting: starts, conditions, replicates | met | results section 2 (8 starts, 32 and 16 conditions, 16 replicates, greedy duplicates counted once) |
| 3 | Per-start draw and loss rates | met | results section 3, plus per-condition table for the greedy-draw conditions |
| 4 | QA N1 robustness | met | results section 4; S1 label rests on greedy's single V7-6 loss; S05 label rests on greedy's exact draw count (note E3 below) |
| 5 | Tuning in-sample vs validation | met | results section 5; the two tables disagree in direction and are not combined |
| 6 | F3 disclosure verbatim | met | results section 6 |
| 7 | ML-SD1-1 against the provisional 20-per-draw-start threshold, and the criterion ambiguity | met | results sections 7 and 8; no pass or fail declared |
| 8 | Follow-up proposed, not authorised, frozen criteria | met | results section 9 |
| 9 | No recommendation to change inference; greedy default; no new games, training or H7 | met | stated in both reports |

## Tests run

```
python3 -I <scratchpad>/an.py   (stdlib; reads rows-tuning.jsonl and rows-validation.jsonl)
rows 1632, main 1584: win 1424, draw 119, loss 41; per-cell counts equal report.txt
```
No pytest run: no code changed.

## Findings

No blocker, major or minor defect. Notes:

- **E1 [note]** The result is mixed and must stay per cell. Tuning (in-sample) shows no reduction; validation shows fewer draws. The T4 start (a training start) shows S1 at 42 % and S05 at 50 % of games drawn against greedy's 2 of 4 conditions, so the validation reduction does not carry over to every draw start. Say "per cell, as observed" and nothing across cells.
- **E2 [note]** The validation draw effect is carried by two starts (V7-1 and V7-5), and differs between them (V7-5 seat A: S1 1 of 16 drawn; V7-1 seat B: 8 of 16; S05 15 and 9 of 16). Do not quote the table-level share as a general rate.
- **E3 [note, extends QA N1]** The S1 "without more losses" half rests on one greedy loss (V7-6 B). The S05 "fewer draws" half is as fragile: 0.1055 against 0.125, and one fewer greedy draw (1 of 16) would flip it to "No reduction". Both labels are correct under the rule and neither supports a stronger statement than the cell text.
- **E4 [note]** Sampled inference produced draws and losses on starts greedy wins: S1 17 losses in tuning (0 for greedy), 15 of them in the second start order (cause unverified); 10 new draws on 4 tuning starts. Any reading of "fewer draws" must carry this cost beside it.
- **E5 [note]** Option 1 covers 3 of ML-SD1-1's 4 draw starts (`p11l` is not in the tuning pairs, an inference from `TUNING_STARTS` being the first 8 `TRAIN_STARTS`; hashes not compared), with 16 replicates per condition. It cannot meet the provisional 20-per-draw-start threshold in the condition reading, and the threshold's unit is ambiguous (results section 8). Preliminary evidence only (#208).
- **E6 [note]** The SEARCH share of sampled picks was not recorded, so the proposed mechanism (SEARCH reaching the exit) is untested. The pattern S05 resolving less than S1 is consistent with SD-1's E7 arithmetic, nothing more.
- **QA N2 and N3** carried: `report.json` key order is not byte-reproducible (values equal); the F3 limits are in the results report.

## Known limitations

Reproducibility verified on macOS-26.5.2-arm64, Python 3.13.5, numpy 2.5.5 only. The 1,208 non-replayed games were not independently re-derived. One checkpoint, one opponent, 8 starts per table, V7 previously read. Held-out and H7 not touched, so nothing here is out-of-distribution evidence.

## Unresolved findings

None for the Bug Fix Agent. Open for Saad: the five clarification questions in results section 8, and whether to authorise the follow-up in section 9.

## Requested next action

Orchestrator: bring `reports/TR-XP-results.md` sections 1, 4, 7 and 8 to Saad; do not turn the follow-up into a brief without his decision on the "start" unit.

## Student decision required

No.

## Gate 2 headings

Leak findings: none found. Probed: the output folder only (rows, headers, replay record); no encoder or observation code was changed or re-read for this run, and the SD-1 Gate 2 probe of `PolicyMacro.choose` stands for the same checkpoint. Not a re-audit of the encoder.

Baseline fairness: baseline-4 only, same macro executor and `_attack` rule as the policy (SD-1 Gate 2). Its SEARCH does not find a stationary rival (SD-1 C2 control), a limit of the reference that shares a blind spot with the learner. Specialists were not run (Option 1).

Reward and training method: not touched by this run. The checkpoint is the last exported weights of the TR-1 line (`INVALID_FOR_ENCODER` run-1 weights not used); sampled inference changes only the action choice at evaluation time, not the weights.

Checkpoint reproducibility: SHA-256 `a6fac3c8…89eb45` in both headers and in every row; QA re-hashed the file. Replay gate passed on 424 games (same process, fresh processes, replay without the policy), recorded platform only.

Train / held-out separation: tuning table is in-sample (training starts, labelled). Validation V7 is a dev file, previously read, labelled so. Seeds 30000 to 30015 were checked against public seeds in the protocol (P4). No held-out file opened by the run or by me; H7 untouched.

Evaluation validity and confounds: the unit is the start (8 per table); replicates and greedy duplicates are not independent starts. The greedy arm is one game per condition (n = 16 and 32), so every greedy share moves by 0.03 to 0.0625 per game. Draw effect on 3 starts. Confounds: nearest-figure targeting, baseline-4's shared blind spot, start-order asymmetry in sampled losses (unverified cause), mixed tables not pooled.

Local inference performance: measured on this machine under load, from per-game latency in the rows: median per-game decision latency 0.10 to 0.15 ms in all arms; worst per-game p95 6.3 ms (S05 tuning); worst single decision 29.6 ms. Pure-Python `Net.logits`. Not a claim for the browser build or another machine.

Replay and fallback: 0 fallbacks, 0 sampler fallbacks, 0 policy errors, 0 aborted in 1,584 main games. A replay is not counted as new evidence. Every draw, loss, abort or fallback sampled game is in the replay set (424 ids).

Training-run readiness: not asserted and not in scope. No training approval follows from this run.
