---
handoff_id: HO-TR3-CRITERIA-evaluation-specialist
task_id: TR3-CRITERIA
date: 2026-12-08 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-CRITERIA.md@main (28960da); reports/TR3-D6-ml-agent.md@b4ba9a0 (ml/TR3-D6); reports/TR3-RUNSPEC.md@c08d8d9 (ml/TR3-RUNSPEC); DECISIONS rows 283, 286, 287; QA clearance of lurk-spk1 (gate/LURK-FINAL-qa@99a3090, relayed by the orchestrator, report not read by me); agents/lurk_spike_aware.py@566b18d
source_branch: gate/TR3-CRITERIA
source_commit: the commit containing this file (base experiment/scroll@25f7f06)
reviewed_commit: n/a
verdict: ACCEPT WITH NOTES
---

# TR3-CRITERIA: evaluation-specialist report

Scope: frozen protocol, C9 detector, TR-2 control on all eleven cells (lurk-spk1 included, none pending), nine frozen thresholds, one manifest. No training, no H7/heldout, no V7 starts, no `--live`, no TR-3 row exists.

## FROZEN

**Final protocol checksum (SHA-256 of `evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json`):**

`12478b09f36a093471d77a9a74304383a21c647b037614acd41afe3dab006790`

This is the only checksum and it is final: all eleven cells are declared, status "FINAL", nothing pending. It is also in `PROTOCOL_MANIFEST.json.sha256`. The manifest was rebuilt twice from the same inputs and the bytes were identical. Any edit to the manifest, the evaluation code, the engine, the bots, the control file or the two test files it lists changes the checksum. The manifest holds: engine commit, the 64-condition start manifest, the 11 opponents with versions and source-file SHA-256, seeds, game counts, SHA-256 of the evaluation code, `pop/`, `agents/`, `tools/rl/`, the start distribution and the two test files, the control results file hash (`683f1e12...8093`, 7,744 rows), the control weights SHA (`254690a8...6ebab`) and all nine thresholds. Its inner `protocol_sha256` (the PROTOCOL dict) is `31a3d097...ff0dff`. The branch commit sha cannot sit inside the manifest; it is in the hand-off message.

| # | Frozen threshold (TR-3 must satisfy; greedy unless stated) | Control (TR-2) |
| --- | --- | --- |
| C1 | in-sample (b4-spk1, disguise-spk1, weapon-spk4, lurk-spk1; 256 games) wins >= **148** (Wilson lower bound above the control's upper bound 0.5143) | 116/256 = 0.453 |
| C2 | out-of-sample (weapon spk3/spk2/spk1, historical b4/disguise/weapon/lurk; 448 games) wins >= **205** (control rate minus 0.05) | 227/448 = 0.507 |
| C3 | learner spike deaths, 704 games <= **64** (half) | 128 |
| C4 | wins vs weapon-spk4 >= **20** and vs weapon-spk2 >= **18** (of 64 each; control Wilson lower bounds 0.309 and 0.281) | 27 and 25 |
| C5 | `draw:time_up` in 704 games <= **71** (control + floor(0.05 x 704)); aborted = 0 | 36 |
| C6 | losses on the `tuning` starts p00..p07, 352 games <= **148** | 148 |
| C7 | policy_errors 0; no `weights.failed.json`; `checkpoint_chosen_by_score` false; completion verdict recorded; realised mix within 4 binomial SD of 26.7/20/26.7/26.7/0 (updates 1-5) and 20/15/20/20/25 (from update 6); `opponent_substituted` empty; `opponent_redistributed` 16 then 0 | not control-derived |
| C8 | 0 replay mismatches on 5 games per cell; key paths and legal digests unchanged; opponent source scan clean | TR-2 replay: 55 games, 0 mismatches |
| C9 | sweep-loop games (one guard knocked down >= 20 times with the learner's attack active) <= **12** greedy (of 704) and <= **124** sampled (of 7,040), separately | 12 and 124 |

Greedy gates C1 to C6; sampled-arm results are reported, not gated (#202 D5). A C9 fail is reported to Saad and does not by itself reject TR-3 on C1 to C8 (TR3-D6 1.6).

## Protocol

- Starts: the 64 conditions of `tr2_eval.conditions()` with `set == "train"` (16 pairs x 2 seats x 2 orders). The 16 V7 conditions are excluded as the brief says (TR3-RUNSPEC 5.1 had counted them; the brief overrides). **All 64 are in the trainer's start distribution** (p00-p07 are `TUNING_STARTS`, p08-p15 are the other T28-prep pairs), so there is no out-of-sample-start stratum. "Out-of-sample" below means opponents only.
- Arms: greedy seed 10000 (64 per cell); sampled T=1.0 seeds 60000..60009 (640 per cell; RUNSPEC's 20 seeds reduced to 10 to fit the budget). 704 games per cell, 11 cells, 7,744 per policy, about 16 minutes at 8 to 10 games/s on a loaded machine. Identical for TR-2 and TR-3: only `--weights`, `--sha` and `--label` change.
- Opponents: in-sample for TR-3 are baseline-4-spk1, baseline-disguise-spk1, baseline-weapon-spk4, baseline-lurk-spk1. Out-of-sample are weapon spk3, spk2, spk1 and the four historical bots. The historical bots were TR-2's training opponents, so they favour the control.
- C9 detector (`GuardSweepDetector`, tested): counts knockdown onsets (0 to positive) of the public guard field `knocked_down`, per guard name, every frame. It reads none of `_hearts`, `_stagger`, `_displaced`, `target`, `action`, `cooldown` (a test scans the source). Attribution: an onset belongs to a seat whose own `attack` is non-null on that frame or the previous. In the control the attribution is clean: no game has both seats at 20 or more.
- C8 replay: `python -m evaluation.tr3_thresholds replay` replays 5 greedy games per cell with the control; 55 games, 0 mismatches (state hash and result).

## Control results (TR-2, 64 greedy and 640 sampled games per cell)

| Cell | Greedy W (rate) | Sampled W (rate) | Spike deaths G/S |
| --- | --- | --- | --- |
| b4-spk1 | 35 (.547) | 353 (.552) | 14/150 |
| disguise-spk1 | 34 (.531) | 366 (.572) | 13/123 |
| weapon-spk4 | 27 (.422) | 334 (.522) | 14/137 |
| lurk-spk1 | 20 (.312) | 193 (.302) | 15/255 |
| weapon-spk3 | 27 (.422) | 316 (.494) | 12/154 |
| weapon-spk2 | 25 (.391) | 320 (.500) | 12/147 |
| weapon-spk1 | 29 (.453) | 325 (.508) | 12/138 |
| baseline-4 | 46 (.719) | 458 (.716) | 7/65 |
| disguise | 44 (.688) | 472 (.738) | 7/59 |
| weapon | 38 (.594) | 423 (.661) | 6/62 |
| lurk | 18 (.281) | 207 (.323) | 16/239 |

Sweep loops (learner-attributed, C9): greedy 12 of 704 (rate 0.017, Wilson [0.010, 0.030]), sampled 124 of 7,040 (0.0176, [0.015, 0.021]). They come from the two lurker cells (6 greedy each; 53 and 54 sampled) and a few from the spk bots in the sampled arm (b4-spk1 3, disguise-spk1 2, weapon spk1/2/3/4 3 each). Severity of affected games: greedy max 88, median 86; sampled max 108, median 84. All 12 greedy loop games and 95 of the 124 sampled ones end as `draw:time_up`. Any-cause counts are 16 and 150; the difference is the spk2/spk3 bots sweeping guards themselves (reported, not gated). TR-3 trains against lurk-spk1, so a lurker-driven stalemate is exactly where C9 will bite.

## Gate 2 headings

Leak findings: none found. Probed: the detector and runner hook are trusted-harness only (`on_frame` view, never handed to a seat); play uses `tr2_eval.play_game` unchanged; no encoder, observation, engine or trainer file is edited (the only existing-path addition is `agents/lurk_spike_aware.py`, the 566b18d file verbatim).
Baseline fairness: all bots use the shared factories at cadence 6 with the same macro affordances. The spk4 caveats in TR3-D6 1.6 stand. Not re-audited here.
Reward and training method: out of scope (no training). TR3-D6's departure (proportional pre-snapshot redistribution) is unchanged.
Checkpoint reproducibility: the TR-2 weights load through `load_checkpoint` with SHA `254690a8...6ebab`; the tool requires a SHA and refuses heldout/H7 paths and run-1 weights (tests). The TR-3 checkpoint must go through the same call.
Train / held-out separation: no `evaluation/heldout/**`, no V7, no designated test opponent opened or played (a test scans the protocol). But there is no train/eval start separation: all 64 starts are training starts. C1 to C6 measure in-distribution competence and cannot support a generalisation claim. V7 is left to a later decision by Saad.
Evaluation validity and confounds: one training seed per policy. The control ran on the final engine. Sampled seeds are fixed, but a different policy diverges, so a C9 count near 124 has natural noise of roughly plus or minus 22 and a pass or fail near the line is weak evidence. C5's slack (35 games) is as large as the control's own count; it is the pre-registered RUNSPEC rule, not tightened. C3 "half" is demanding (128 to 64). Attribution in C9 is best effort. Historical-bot cells favour TR-2.
Local inference performance: not measured as such; about 10 full games/s including a per-frame snapshot, 10-core machine at load about 6.5.
Replay and fallback: TR-2 replay 55 games, 0 mismatches. Fallbacks 0 and policy_errors 0 in all 7,744 control rows. Key-path and legal-digest checks and the opponent-kind source scan for C8 were NOT run by me; existing tests cover them and they must run at TR-3 time.
Training-run readiness: from the evaluation side, ready for Saad's approval once QA accepts the tool and the notes below are seen. Evaluating TR-3 takes about 16 minutes.

## Acceptance criteria to evidence

| Brief item | Met? | Evidence |
| --- | --- | --- |
| Frozen protocol, identical for both policies | Yes | `evaluation/tr3_criteria.py`, manifest |
| C9 detector without private guard state, severity | Yes | `GuardSweepDetector`, `sweep_stats`, tests |
| TR-2 control on all opponents including lurk-spk1 | Yes | `tr2_control.jsonl`, 7,744 rows |
| Frozen C1-C9 with SHA-256, entire protocol checksummed (#287) | Yes | table above, manifest |
| No V7/H7/heldout/test opponents/training/--live | Yes | protocol, test |

## Tests run

`uv run --frozen --extra play --extra train pytest -q tests/test_tr3_criteria.py tests/test_tr3_thresholds.py`: 17 passed. The full suite was not run (shared machine; the change adds only new files and `agents/lurk_spike_aware.py`).

## Findings

- [major, for Saad] All development starts are in the training distribution; with V7 excluded no start-out-of-sample claim is possible.
- [minor] RUNSPEC asked for 20 sampled seeds and V7 conditions; the brief and budget gave 10 seeds and no V7.
- [minor] C5 slack and C9 noise as above. C7 and part of C8 are checked at TR-3 time, not numerically frozen from the control.
- [minor] `agents/lurk_spike_aware.py` is on this branch via checkout from 566b18d; when LURK merges it must stay byte-identical (the manifest hashes it).

## Known limitations

TR-3 is not evaluated. Knockdown attribution uses the attack field, not a cause record. I did not read QA's 99a3090 report and relied on the orchestrator's message.

## Unresolved findings

None blocking.

## Requested next action

Orchestrator: record the checksum above and have QA check the tool. After Saad authorises training, run `python -m evaluation.tr3_criteria run --weights W --sha HEX --label tr3 --out FILE` then `python -m evaluation.tr3_thresholds judge CONTROL FILE`.

## Student decision required

No.
