---
handoff_id: HO-TR3-LAUNCH-eval-evaluation-specialist
task_id: TR3-LAUNCH-eval
date: 2026-12-08 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-LAUNCH-eval.md@main (0616948); reports/TR3-LAUNCH-qa.md@3318747 (gate/TR3-LAUNCH-qa); reports/TR3-D6-r2-ml-agent.md@70c991a (ml/TR3-D6); reports/TR3-D6-ml-agent.md@b4ba9a0 (ml/TR3-D6); reports/TR3-CRITERIA.md@c85c081 (gate/TR3-CRITERIA) with its PROTOCOL_MANIFEST.json; DECISIONS rows 280, 283, 284, 286, 287
source_branch: gate/TR3-LAUNCH-eval
source_commit: 70c991a
reviewed_commit: 70c991a (code b7edb92)
verdict: ACCEPT WITH NOTES
scope: Gate 2 on the TR-3 training commit under the frozen protocol; no training, no H7, no heldout, no V7 play, no --live; protocol not re-frozen
next_action: orchestrator names FREEZE_SHA as 70c991a merged with c85c081 (notes N1 to N3), then Saad's run approval
student_decision_required: no
---

# TR3-LAUNCH-eval: evaluation-specialist report

Status: done. I read the three named reports, the manifest, and the diffs; I ran only read-only checks (a hash comparison, a start-set comparison, a fork-pool construction of the four opponent controllers). I started no training and no game evaluation.

## Verdict: ACCEPT WITH NOTES (fit to launch under the frozen protocol; no re-freeze needed)

No leak, no held-out reachability, no protocol-changing difference. Three notes the orchestrator must act on at the freeze (N1 to N3).

## 1. Protocol consistency

Method: `/private/tmp/.../cmp.py` and `h.py` (scratchpad; not committed) hash every file in the manifest's `code_sha256` (70 files: agents 19, evaluation 20, pop 18, start distribution 1, tests 2, tools/rl 10) against the tree at 70c991a. The manifest file hashes to `12478b09f36a093471d77a9a74304383a21c647b037614acd41afe3dab006790`, equal to its `.sha256` file (checked).

| Pinned file | Pin vs 25f7f06 | Pin vs candidate 70c991a | Can it change an evaluation result? |
| --- | --- | --- | --- |
| all 19 `agents/**` (incl. `lurk_spike_aware.py` `4e8bedec...`), all 18 `pop/**`, 19 of 20 `evaluation/**`, `train_distribution.json`, all other `tools/rl/*.py` pins | equal | equal | n/a |
| `evaluation/controllers.py` (`eb97956c...` to `3eb818e2...`) | equal | **differs** (+8 lines, `LURK_AWARE`, one factory branch, error-text tuple) | No. `tr2_eval` and `tr3_criteria` never import it (grep); they build opponents through their own `OPPONENTS` factories (`importlib`, e.g. `agents.lurk_spike_aware.make_lurk_spike_aware`). Reached only by the name `baseline-lurk-spk1` via `make_scripted`, which no TR-3 evaluation calls. QA M2 stands: additive, accept explicitly. |
| `tools/rl/env.py` (`5c463c43...` to `b2114e22...`) | equal | **differs** (+21 -2: `SPK_KINDS`, `specialist_opponent`, a `make_opponent` branch) | No. `tr2_eval` imports `env` and reads only `TUNING_STARTS`, `TRAIN_STARTS`, `COMBOS`, `TRAIN_COMBOS` (lines 123-125). None of those lines is in the diff; `train_distribution.json` is pinned and equal. The new branch is reached only for the five spk kind names. |
| `tools/rl/train.py` (`dd962674...` to `14a26c15...`) | equal | **differs** (gate, redistribution, mix validation) | No. The evaluation tools do not import `tools.rl.train`. It is the trainer; it is not on any evaluation path. |
| `evaluation/tr3_criteria.py`, `tr3_thresholds.py`, `tests/test_tr3_criteria.py`, `tests/test_tr3_thresholds.py` | n/a | **absent on the candidate** (they live only on gate/TR3-CRITERIA) | They must arrive by merge. On `gate/TR3-CRITERIA` their hashes equal the pins (`47ce9f9f`, `db63d72a`, `493cd2d7`, `74474257`). `git merge-tree 70c991a gate/TR3-CRITERIA` produces a clean tree (no conflict). |

Unpinned code on the candidate: `tools/rl/snapshot_gate.py`, `tools/rl/train_tr3.py` (new; trainer side only) and 15 `evaluation/t28*/**` scripts (not imported by the TR-3 tools). None affects an evaluation result.

Does the protocol need re-freezing? **No.** The three differing files are all trainer wiring or an unused factory branch; the protocol's checksum covers the evaluation implementation, opponents, starts, seeds, counts and thresholds, and every one of those inputs is byte-identical. Re-freezing would change the checksum without changing any result, and it is not mine to do. What Saad and the orchestrator should know, exactly:

- **N1.** The manifest records `env.py`, `train.py` and `controllers.py` at their 25f7f06 hashes. At the launch commit these three files will differ from the manifest by design. Anyone who regenerates the manifest on the launch tree will get a different checksum than `12478b09...6790`. Do not regenerate it. Record in the freeze note the three expected differences, with the candidate hashes above, and the reason (table). If Saad wants the checksum to describe the launch tree literally, that is a re-freeze for him to order; I do not recommend it.
- **N2.** The candidate does not contain the evaluation tool or the control. `FREEZE_SHA` must be 70c991a merged with c85c081 (clean by `merge-tree`); after the merge, re-run the hash comparison: expect exactly the three differences above and zero others (the four TR-3 files then equal their pins).

## 2. Methodology

**Pre-snapshot redistribution.** The departure is as #284 asks and is small: at most 80 episodes (updates 1 to 5), proportional rescaling to 26.67 / 20 / 26.67 / 26.67 / 0, one `rng2.random()` per episode in both phases so the stream is not shifted (QA reproduced the shares over 40,000 planned draws within 0.8 points; I read the `_plan` hunk and agree). It removes the TR-2 baseline-4 substitution rather than adding any. It is documented in `config.json` (`opponent_rule`, `redistribute_no_snapshot`). C7 checks it against binomial noise. Fine.

**spk4 as the sword bot.** Decided by #286. Caveats stand: it lunges a disguised rival it saw knocked down (PT-7-p2-qa2 N2) and changes stance first (N1); I did not re-validate it (out of scope; its QA and eval are ACCEPT WITH NOTES per STATUS). For training it is the right choice on the evidence in the record: it is the only sword bot with zero guard-loop games. A learner trained on it faces a bot that treats a disguised, knocked-down rival differently from the other three, so some of what TR-3 learns about disguise is specific to spk4. That limits interpretation, not launch.

**Opponent mix against the protocol.** Mix names exactly four scripted kinds (`baseline-4-spk1`, `baseline-disguise-spk1`, `baseline-weapon-spk4`, `baseline-lurk-spk1`) plus snapshot. These are the protocol's four "in" cells (manifest stratum). The "out" cells (weapon spk3, spk2, spk1; historical b4, disguise, weapon, lurk) are not in the mix; `SPK_KINDS` also wires `baseline-weapon-spk3` but the command does not use it, and spk2 and the historical bots are not wired at all (validator rejects them; QA tests). Caveat for reading C2, not for launching: the "out-of-sample" opponents are ancestors of the in-sample ones (spk4 = spk3 + lunge = spk2 + hold + lunge; b4-spk1 and lurk-spk1 derive from the historical bots), so C2 and the weapon cells of C4 test near-neighbours, not independent opponents. No generalisation claim should rest on them.

**Starts.** The trainer's start set is `TRAIN_STARTS` (16 pairs) and `TRAIN_COMBOS` (96 entries), unchanged by the candidate (`train_distribution.json` pinned and equal; `env.py` diff does not touch them). I compared the 8 V7 duel starts (`evaluation/scenarios/validation_b.json`, 16 distinct cells) with the 28 trainer cells: **0 overlapping cells, 0 overlapping pairs**. `tools/rl/*.py` contains no reference to `heldout`, `evaluation.` or V7 in code (only a prose mention of H7 in `completion.py`); the existing tests that scan for this (`test_gate_w3_qa_T07_rl`, `test_t28prep_train_starts`, `test_t28prep_h7_rule`) were run by QA's full suite. So designated test opponents (spk2, historical bots) and V7 starts stay outside training. The protocol's 64 evaluation conditions are all training starts (CRITERIA already says so): C1 to C6 are in-distribution competence, not generalisation.

**C9 detector applicability.** `GuardSweepDetector` reads the public `knocked_down` field and the seat's own `attack`, no private guard state (CRITERIA, source-scan test). It is applicable to TR-3: same engine, same field, attribution by the learner's own attack, and it was calibrated on a different network but the same game. Two honest limits. (a) The greedy limit (12) equals the control count with zero slack, and 12 of the control's 12 come from the two lurker cells, which TR-3 trains against; a one-game overshoot fails C9 on noise (CRITERIA already notes plus or minus 22 on the sampled side). (b) Training has no loop penalty and no loop opponent except lurk-spk1 (spk4 removes loops), so C9 is genuinely open, which is what #283 wants. A C9 fail is reported and does not reject TR-3 by itself (D6 1.6).

**Snapshot-gate rules (N = 2, K = 15) for a 5,100 s run, snapshots every 5 updates.** Sensible. Updates are about 1.7 s in TR-2 (estimate 1,200 to 3,000 in TR-3), so 240 to 600 snapshot events. N = 2 consecutive rejections fires at update 10 at the latest (second snapshot); K = 15 is only reached if the first snapshot was rejected and the schedule sparse, so with `snapshot_every=5` K never binds before N; it is a backstop for other schedules. What the gate catches: non-finite or malformed weights, logits that overflow, an invalid softmax. What it deliberately does not: a collapsed but finite policy (no competence threshold), which PPO's own `policy_errors` guard and the final check must catch. A single transient bad snapshot stops nothing and is logged. One consequence for C7: a run with even one rejected snapshot is flagged (`opponent_invalid_fallback` non-zero), and frozen C7 requires `opponent_redistributed` 16 then 0; such a run would fail C7 as written and need investigation, which is what #287 intends. A run that passes the gate cleanly satisfies C7 as written.

## 3. Risks

| Risk | Assessment |
| --- | --- |
| `workers=2` untested in stubs (QA) | Low. `_run` and the fork pool (`mp.get_context("fork")`) are unchanged; the task dict carries only the opponent dict `{"kind": str}`; the controllers are built inside the child by lazy import. I constructed all four scripted controllers through `env.make_opponent` inside a 2-process fork pool: all four returned with the right `.name` (read-only check, no training). The gate and the plan run in the main process only. Residual: no full rollout through a 2-worker pool with the new kinds; TR-2 ran this path with workers=2 for 5,115 s. |
| In-run broad eval uses baseline-4 | Logging only. Not evidence; not comparable with the TR-2 log on those columns. It adds the same overhead as TR-2 (same flags). No selection uses it (`checkpoint_chosen_by_score` false; last weights exported). |
| lurk-spk1 residual spike deaths (2 of 156, LURK-FINAL-qa) | Acceptable. 2 of 156 starts is small; the TR-2 control itself dies on spikes against this bot (15 greedy, 255 sampled), so the opponent is a spike-hazard environment either way. Relevant to C3: the learner has no spike-avoidance reward (#280 D5 not proposed), so C3 (halve 128 to 64) rests only on the changed opponent mix and is the criterion most likely to fail. A fail is a result, not a retry. |
| Update count lower than TR-2 | Spk4 and the lurker lengthen games; fewer updates than 3,018 is plausible. The run is wall-clock capped, so it cannot overrun; an undertrained policy is a result. |
| One seed | One training seed, as TR-2; no multi-seed claim. Unchanged from CRITERIA. |

## Acceptance criteria to evidence

| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Pinned-file differences stated, and whether they can change a result; re-freeze reported, not done | Yes | section 1 (3 differ; none on an evaluation path; no re-freeze needed; N1, N2) |
| 2 | Methodology: redistribution, spk4, mix vs protocol, test opponents and V7 outside training, C9, N and K | Yes | section 2 |
| 3 | Risks: workers=2, in-run eval, lurk spikes, using only existing fixtures | Yes | section 3; no PPO training run |

## Tests run

```
python3 cmp.py (manifest hashes vs 70c991a)            -> 70 pinned; differ: controllers.py, env.py, train.py; missing: 4 TR-3 files (on gate/TR3-CRITERIA)
uv run --frozen --extra play --extra train python sep.py  -> V7 cells 16, trainer cells 28, overlap [] ; pair overlap []
uv run --frozen --extra play --extra train python fork.py -> 4 opponents built in a 2-process fork pool, names equal kinds
git merge-tree --write-tree 70c991a gate/TR3-CRITERIA   -> clean tree (no conflict lines)
```
I did not run the suite (QA ran it: 4337 passed, 0 failed at 70c991a) and I added no tests.

## Gate 2 headings

Leak findings: none found. Probed: the candidate's diff against 25f7f06 touches no encoder, observation, interface or runner file (`agents/rl/**`, `pop/**` hash-equal to the pins); the new opponent controllers are built from the same observation and macro affordances at cadence 6 (`EVERY`) and the wiring test scans their sources for `pygame`, `evaluation`, `tools` and engine imports; the evaluation tool's detector reads public fields only; the gate's probe vectors are synthetic and not learner data.
Baseline fairness: all four training opponents use the shared factories with the same macro affordances and cadence 6 as the policy. spk4's disguised-rival lunge and stance change are disclosed caveats. The "out" cells are not independent of the "in" cells (section 2). Compute and memory asymmetry unchanged from TR-2 (stateless policy vs scripted bots with per-episode state).
Reward and training method: unchanged from TR-2 (terminal +/-1 dominates, shaping +/-0.1 and +0.05, draw 0); departures are the mix (#284), the proportional pre-snapshot redistribution (about 80 episodes) and the snapshot integrity gate (#286, #287). Last weights exported; no checkpoint chosen by score. PPO hyperparameters, architecture and encoder byte-identical (`ppo.py`, `agents/rl/**` equal to the pins).
Checkpoint reproducibility: not yet applicable (no TR-3 weights). The run records seed 0, config.json, per-update log and SHA-256 in `summary.json`; the evaluation tool refuses weights without a SHA and refuses heldout/H7 paths and run-1 weights. Same seed with one worker reproduces; the TR-3 run uses two workers as TR-2 did, so bit-reproduction of the weights is not claimed. Pure-Python versus numpy parity is covered by existing tests and QA's full suite.
Train / held-out separation: V7 starts share no cell and no pair with the trainer's 28 cells (checked); no code under `tools/rl/` references `evaluation/heldout/**`; H6 separation recorded in `evaluation/t28prepdist/check_separation.out`; test opponents spk2 and the four historical bots are not in the mix and are not wired. Limit: all 64 protocol conditions are training starts, so C1 to C6 cannot support a start-generalisation claim; no V7 or H7 has been run.
Evaluation validity and confounds: protocol frozen, identical for TR-2 and TR-3, checksum `12478b09...6790` (intact; N1, N2). Confounds: one training seed; in-sample starts; "out" opponents derive from "in" opponents; C9 greedy limit has zero slack and sampled noise of about 22; C5 slack 35 games; C3 "half" is demanding; the historical-bot cells favour TR-2 (its training opponents). Wilson intervals are in the criteria tool.
Local inference performance: not measured in this task; no weights exist. TR-2 inference is the same pure-Python policy path (about 10 full games per second including snapshots on this 10-core machine at load about 6.5, from CRITERIA: measured then, not now). Inference runs at the runner's 6-frame cadence unchanged.
Replay and fallback: TR-2 replay 55 games, 0 mismatches (CRITERIA); the TR-3 C8 replay is to be run at evaluation time with `python -m evaluation.tr3_thresholds replay`. The labelled WAIT fallback is unchanged (not in the diff); the training run uses `fail_on_policy_error` so a policy error stops the run instead of falling back. Key-path and legal-digest checks and the opponent-kind scan for C8 still have to run at TR-3 time (CRITERIA).
Training-run readiness: **ready for Saad's approval**, subject to N1 to N3. Estimated wall time about 86 to 90 minutes (5,100 s cap plus final check; estimate from TR-2's 5,115 s), then about 16 minutes of evaluation; nothing else may load the machine during the run.

## Findings

| ID | Severity | Where | What |
| --- | --- | --- | --- |
| N1 | minor | manifest vs launch tree | `env.py`, `train.py`, `controllers.py` differ from the manifest pins by design; no effect on any evaluation path. Record the expected differences; do not regenerate or re-freeze unless Saad orders it. |
| N2 | minor | freeze mechanics | The candidate lacks `evaluation/tr3_*.py`, their tests and the control results. `FREEZE_SHA` must be 70c991a merged with c85c081 (clean merge). Re-run the hash comparison after the merge. |
| N3 | minor | interpretation | C2 and the weapon cells of C4 are near-neighbour tests; C9 greedy has zero slack; C3 is the criterion most likely to fail without learner-side spike avoidance. Report each criterion as it falls; no tuning against any of them. |

No blocker, no major finding. No Gate 2 defect for the Bug Fix Agent.

## Known limitations
No training, no TR-3 weights, no evaluation game played. I did not re-validate spk4, lurk-spk1 or the control (CRITERIA and QA own those). The two-worker check is a controller-construction check, not a rollout.

## Unresolved findings
None blocking. N1 to N3 are for the orchestrator's freeze note.

## Requested next action
Orchestrator: name `FREEZE_SHA` as the merge of 70c991a and c85c081, run the hash comparison on it (expect exactly the three differences in section 1), record N1 to N3, then take the run to Saad for approval (D6 command as in TR3-D6 section 1.1).

## Student decision required
None for this report. Saad's approval of the run (D6) remains his.
