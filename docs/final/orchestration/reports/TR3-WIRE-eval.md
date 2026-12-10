---
handoff_id: HO-TR3-WIRE-eval-evaluation-specialist
task_id: TR3-WIRE-eval
date: 2026-12-09 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-WIRE-eval.md@2692649 (main); reports/TR3-WIRE-ml.md@1d38538 (ml/TR3-WIRE); reports/TR3-CRITERIA.md and reports/TR3-REFREEZE.md (read from the 1d38538 tree)
source_branch: gate/TR3-WIRE-eval
source_commit: the commit containing this file (base 1d38538)
reviewed_commit: 1d38538
verdict: ACCEPT WITH NOTES
---

# TR3-WIRE-eval: Gate 2

No training, no H7, no held-out file opened, no `--live`, no `git stash`; `../sm-play-rc4`, `../sm-play-rc5` and servers untouched. The machine was loaded (load 5 to 8) and QA ran in parallel. I played only the TR-2 control (a fixed checkpoint, no learning).

## Verdict: ACCEPT WITH NOTES

The wiring is coherent with the frozen protocol and the RC4 control reproduces every frozen threshold. Notes: the manifest must be regenerated from the RC4 control before the run is frozen, the kicker needs a decision, and two minor items below.

## 1. TR-2 control on the RC4 engine

Command (ML's, unchanged): `python -m evaluation.tr3_criteria control --out evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl --budget-s 540`, rerun until exit 0 (it resumed twice). Output: `evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl`, sha256 `846b67a4945d6def8ea5b1ccbccfb2b57a41c9a2e60efb02e79e0ece8c61f3cb`. All 7,744 rows carry engine `888172a`, label `tr2-control-rc4`, vocab `tr2`, weights sha `254690a8...6ebab`. policy_errors 0, fallbacks 0. Wall time about 35 minutes on the loaded machine. Analysis: `evaluation/results/TR3-WIRE-eval/compare_controls.py`, `.out`, `diff_breakdown.out`.

Comparison with the stale 7,744-game control (same gids, same order):

| | stale (25f7f06 line) | RC4 (888172a) |
| --- | --- | --- |
| win / loss / draw | 4110 / 3352 / 282 | 4108 / 3353 / 283 |
| state hash equal | 7,608 of 7,744 (98.2 percent); 136 differ (126 sampled, 10 greedy) | |
| result equal | 7,738 of 7,744; 6 sampled games flip | |
| cells with any difference | only weapon, weapon-spk1, spk2, spk3, spk4; b4, disguise, lurk and the three other spk1 cells are identical | |
| all 11 greedy cells | identical wins, spike deaths, time-up draws and loop counts | |
| sampled wins | equal except weapon-spk4 334 to 335, spk3 316 to 317, spk2 320 to 319, spk1 325 to 322 | |
| C9 loops | greedy 12 (lurk 6, lurk-spk1 6), sampled 124 | identical |

`tr3_thresholds.derive` on the stale and the RC4 control gives identical values for all nine thresholds. The stale control is numerically a valid stand-in, but the manifest should pin the RC4 file.

Thresholds proposed for Saad (not finalised by me; identical to the frozen values):
- C1 in-sample wins >= 148 of 256 (control 116; Wilson upper 0.5143)
- C2 out-of-sample wins >= 205 of 448 (control 227, minus 0.05)
- C3 spike deaths <= 64 of 704 (control 128)
- C4 wins vs weapon-spk4 >= 20 and vs weapon-spk2 >= 18 of 64 (control 27 and 25)
- C5 time-up draws <= 71 (control 36 plus 35), aborted 0
- C6 losses on tuning starts <= 148 of 352 (control 148)
- C9 loops <= 12 of 704 greedy and <= 124 of 7,040 sampled, separately (control 12 and 124)
- C7 and C8 not control-derived, as before.

The TR3-CRITERIA caveats stand: all 64 starts are training starts (no start-out-of-sample claim), C5 slack equals the control's own count, C9 sampled has natural noise of roughly 20, one training seed. Recommendation: keep the nine values; have ML regenerate the manifest with the RC4 control file and its hash and no provisional note (`python -m evaluation.tr3_thresholds manifest tr2_control_rc4.jsonl OUT.json`) before the frozen SHA is approved. I did not regenerate it (outside my brief, and it also covers code that moves with the final head).

## 2. Kicker: 12th measured cell or train-only

Control data (TR-2 against `baseline-kick-v1`, 704 games, `--opps kick`; `evaluation/results/TR3-WIRE-eval/tr2_control_rc4_kick.jsonl`, `kick_cell_summary.out`): greedy 36 of 64 (Wilson 0.441 to 0.677), sampled 389 of 640, 0 policy errors, 0 fallbacks. The kicker knocks the TR-2 rival down 157 times (124 games); 125 hearts were lost within 60 frames and 41 within 30; 114 of the knockdowns were on an armed victim; 14 disarms by kick. So the meter and the opponent work end to end, and the kicker is a real but not dominating opponent for TR-2.

Recommendation (Saad decides): train-only for the gates, plus a pre-declared, reported, ungated 12th cell in the evaluation.
- Adding it to C1 to C6 changes every denominator (704 to 768 games per cell set, 7,744 to 8,448 per policy) and re-derives thresholds frozen on eleven cells, and would count a training opponent as in-sample strength. Not worth a re-freeze.
- Reporting it is cheap: +704 games per policy (+9 percent), about 4 minutes here; the TR-2 side is already played.
- It is the only opponent that exercises KICK from the other side, so it is where KickMeter (30 and 60 frames, victim armed) says something.
- It is a training stratum, so it cannot support a generalisation claim; label it in-sample.
- If Saad wants a gate, one optional C10 can be derived from the control above. I propose no number now.
The manifest must list the cell (opponent version and source hash) before training if it is reported.

## 3. Evaluation protocol coherence for TR-3

- 11 actions: `vocab_for` selects TR-3 from input width 263; arrays 263 by 11; `final_check` and snapshots use the TR-3 loader; the TR-2 loader refuses a TR-3 file. I ran `tests/test_TR3_WIRE.py`, `test_tr3_criteria.py`, `test_tr3_thresholds.py`: 49 passed. The full suite is QA's.
- Kicker: `KICK_KINDS`, `make_opponent`, `validate_sampling`, counters and `OPPONENTS["kick"]` are consistent; a kicker in a `vocab=tr2` config is refused; it played end to end in my control cell.
- KickMeter: `hearts_lost_30f/60f` and `knockdowns_victim_armed` appear in `kick_learner` and `kick_opp` (zero for the TR-2 learner as expected, non-zero for the opponent in the kicker cell). Any-cause damage, not damage by the kicker: keep that wording in claims. The meter reads the Duel (harness only); a test shows the state hash and result are unchanged with it, and a source test shows no trainer or reward file mentions it.
- `mix_check` on a synthetic 60-update log (`synthetic_mix_check.py`, `.out`, seeded draws): the correct log passes (kicker 84 against expected 85.3 pre-snapshot, 26.67 percent; 682 against 704 after, 20 percent); a log with no kicker fails; a non-empty `opponent_substituted` fails; a wrong `opponent_redistributed` fails. Phase comes from `snapshot_pool_size`, logged in `train.py` before the pool is extended, so the phase matches the draw. Minor: the C7 text in `derive()` says "opponent_redistributed 16 then 0", `mix_check` compares with the episodes of the update; equal only at 16 episodes per update. Align the wording.
- No H7 or held-out file read: scans find only prohibitions in comments and `FORBIDDEN_OPPONENT_WORDS`; the control reads the 64 development conditions only.
- Not verified: `evaluation.tr3_criteria run` on a real trained TR-3 net (none exists; tests use random-init nets). `use_vocab` swaps module attributes process-wide.

## 4. Knowledge boundary for the TR-3 trainer path

No leak found. `EncoderTR3` reads `obs["me"]`, `obs["figures"]` (public posture, row, col), `obs["tiles"]`, `legal` and the controller's own last-macro status. The mask comes from `legal` and `obs`. `Tr3Executor` reads the same, and THROW and KICK are gated by the engine's legal list. `agents/kick_bot.py` imports no engine, duel or runner. Opponents run as labelled `rival` controllers through the shared macro controller. The meter reads of `Duel` stay in the harness, outside the trainer. The new features (flip phase, kicking flag, row, distance, wall between) are functions of the seat's own observation. The target is chosen by distance among live figures as in TR-2, with no identity input. No seat is handed the engine.

## Gate 2 headings

Leak findings: none.
Baseline fairness: unchanged; the kicker is a new training-only scripted opponent with the same macro affordances, not a test opponent.
Reward and training method: reward unchanged (a test asserts the knockdown reward is 0 and the meter is absent from trainer files). The pre-snapshot redistribution is the existing #284 rule (kicker 26.67 percent early, 20 percent after). The D6 command is not run by me and needs Saad's approval against the final frozen SHA.
Checkpoint reproducibility: TR-3 loads only through `load_net_tr3` with its sha; no TR-3 weights exist. The TR-2 control reproduces: 98.2 percent of states are identical across engines, every difference in a weapon cell.
Train / held-out separation: unchanged; all 64 starts are training starts, so C1 to C6 are in-distribution; held-out untouched.
Evaluation validity and confounds: the RC4 control equals the stale control on all thresholds; the sampled arm differs in 126 games, all weapon cells. One training seed. The kicker cell is in-sample.
Local inference performance: not measured; the control ran at 3 to 10 games per second on a loaded machine.
Replay and fallback: control fallbacks 0 and policy_errors 0 in 8,448 games. `replay` (C8) was not re-run on RC4; it must run at TR-3 time.
Training-run readiness: from the evaluation side ready once the manifest is regenerated from the RC4 control and Saad decides on the kicker cell.

## Acceptance criteria to evidence

| Brief item | Met? | Evidence |
| --- | --- | --- |
| 1 RC4 control full size, counts, comparison, thresholds proposed | Yes | `tr2_control_rc4.jsonl`, `compare_controls.out` |
| 2 Kicker recommendation | Yes | section 2, kicker control cell |
| 3 Protocol coherence, `mix_check` on a synthetic log | Yes | section 3, `synthetic_mix_check.out` |
| 4 Knowledge boundary | Yes | section 4 |

## Findings

- [major, for Saad] Kicker cell decision (section 2).
- [minor] The manifest still pins the stale control and calls the thresholds provisional; regenerate from the RC4 file.
- [minor] C7 wording "16 then 0" versus episodes per update.
- [note] C8 replay not run on RC4; Gate 2 N1 (middle-flip presses never occur at the 6-frame cadence) unchanged.

## Student decision required

Saad: kicker as a reported 12th cell (recommended) or train-only; which control file the manifest pins; approval of the D6 command against the final frozen SHA.
