---
handoff_id: HO-ML-SD1-3-evaluation-specialist
task_id: ML-SD1-3
date: 2026-12-04 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/ML-SD1-3-ml-agent.md@21322d3 (ml/ML-SD1-3); reports/ML-SD1-3-qa.md@dea51e2 (gate/ML-SD1-3-qa); docs/final/orchestration/tasks/ML-SD1-3-eval.md (origin/main); reports/SD-1-eval.md@70e60de (context)
source_branch: gate/ML-SD1-3-eval
source_commit: dea51e2
reviewed_commit: dea51e2 (content of 21322d3 plus the QA report)
verdict: ACCEPT WITH NOTES
scope: Gate 2 interpretation review of the BLEND-loop diagnosis, QA N1-N5, options 0/A/B/C/D and the seven proposed acceptance criteria; priority consequence of "loop removed, draws remain"
next_action: orchestrator carries section 5 (rulings) and section 6 (what needs Saad) to Saad; the ML Agent corrects the identity criterion before any freeze
student_decision_required: no (priority and any macro change are Saad's)
---

# ML-SD1-3: Evaluation Specialist report (Gate 2)

Status: done. Held-out data not touched. No code change, no training, no sampled inference, no H7, no paid call. Checkpoint SHA-256 `a6fac3c8...89eb45` recomputed by the probe script before each run. Game time here: one 248-game x 2 probe, 60 s wall (measured). Labels: **observed**, **demonstrated**, **hypothesis**.

## 1. Verdict

**ACCEPT WITH NOTES.** The diagnosis is sound: the BLEND `timeout` is a turn-phase exit test that a 4-frame turn on a 6-frame cadence can miss, shown by code, by the WAIT-frame separator (1,179 / 654, no overlap) and by QA's intervention. It is not a defect of the engine, geometry or checkpoint, and it does not by itself explain the draws.

One finding is material and **reproduced by me**: the report's identity prediction (175 of 248 games byte-identical under Option A, acceptance criterion 2) is **wrong**. 59 of those 175 move (section 3). Criterion 2 as written would fail on a correct implementation, so it must not be frozen as is. This is a minor-to-major wording and prediction defect in a proposal, not in code, and no gameplay code exists to hand to the Bug Fix Agent. No leak, no held-out contact, no production change.

## 2. Spot checks (mine, observed)

| Check | Result |
| --- | --- |
| Branch content vs d0c6b86 | docs-only (QA criterion 1 re-read; `git status` clean before my files) |
| `qa_optA_probe.py ALL` (script-only monkeypatch inside the script; no production edit; greedy, seed 10,000; 248 games x before/after; 60 s) | `evidence: sd13-eval/optA_probe_all248.out`; analysis `sd13-eval/eval_compare.py` |
| Timeout games (73, learner or either seat in self-play, by the report's own episode file) | **73 of 73 move** (hash), 0 timeouts remain |
| Non-timeout games (175) | **59 of 175 move, 116 identical.** All 59 contain at least one turn-phase episode that was *replaced* at WAIT 6 (the report's 136 "replaced in the turn phase"); all 116 identical games contain none. 45 of the 59 differ in frame count; none changes result |
| Results over all 248 | win 193 -> win 193; draw 52 -> draw 52; loss 2 -> loss 2; one loss -> draw (`S:V7-6:A:self`, 480 frames -> 3,600). Draw total 52 -> 53 |
| The 3 BLEND draws on baseline-4 (`T:p04f` A and B, `V:V7-1` B) | still draws, all three, 0 timeouts after. The same holds for the other 4 `p04f` rows (disguise, weapon) and all 24 self-play draws that contained a timeout |

Not rechecked by me: the blocker-type table, the "29 % of no-figure picks" figure and the mod-3 table (QA also did not).

## 3. Interpretation review

**Executor-cadence cause.** Accepted as **demonstrated**: code at `agents/macros.py:759-764` (read again by me), separator over 1,833 episodes, frame replays (QA), and an intervention (turn exit on `last_result == "turned"`): timeouts 518 -> 0 over all 248 games. One qualifier: "the cause of the timeout" is demonstrated, "the cause of the stalemate" is not (next).

**Does the loop explain part of the BLEND draws?** The ML report says the executor is "the cause" of the loop and lists the loop as one ingredient with the policy; it never claims the loop produces the draws, but section 0 item 6 and the stratum in criterion 5 invite that reading. What the intervention shows: **removing the loop changes no draw into a non-draw anywhere in 248 games.** Seven loop games draw before and after; the 24 self-play draws that had timeouts also draw. So "loop explains part of the draws" is **not supported**; the supported statements are: (i) the loop occupies 2,952 of 3,600 frames in the three baseline-4 draws (observed), (ii) without the loop the games are still draws (observed), (iii) the loop is neither necessary nor sufficient for those draws, at least on this checkpoint (demonstrated by intervention, n = 7 loop-draw games on 2 start families, `p04f` and `V7-1`). What the learner does in those 3,600 frames after the loop is removed was not examined (unverified). The draws remain explained by the SD-1 co-causes: the checkpoint never sights or walks into the rival (never-sighted / WAIT-lock, SD-1 4.1) and baseline-4 does not search a waiting rival (SD-1 4.4, hash-identical control). I keep the SD-1 E2 caveat: the C2 control is an analogy, not a replica, for BLEND-loop starts.

**QA N1 to N5.**
- N1 (population label). Accept QA's reading and add: "replaced in the walk phase 784" must be split as 348 never issued the turn + 436 issued it and were then replaced (at WAIT 2 or 4). The 1,833 vs 2,269 difference is a definition of "reached the turn phase" (turn-phase decision ran vs turn input issued); the report must state which. It matters for criterion 3.
- N2 (denominator). Accept: state 17,895 (excludes the 41st, timeout, decision) and 18,413 (includes it), both 100 % `turned`.
- N3 (label). Accept. After QA's probe and mine, the separator is **demonstrated**; before them it was an observation plus a code reading. Labels in the report should say so. The 29 % idling claim stays a **hypothesis**.
- N4 (Option A fires one decision later than the `motion` test on the finishing path). Accept, and I add: it also fires one decision *after* the turn flip for the 136 mf-6 replaced episodes, which is exactly why those 59 games change (section 2). That is a feature of Option A, but it means Option A changes behaviour in games that never timed out.
- N5 (facing flips on the first frame, motion lasts 4). Consistent; no action.

**Prioritisation consequence of "loop removed, draws remain".** Option A is not a draw fix. It does not move a draw to a decision at all: 0 of the 7 loop draws and 0 of the 24 loop self-play draws, in the whole set. It does reduce executor failures (518 timeouts, 21,238 decisions, all the learner's, none the scripted seats') and turns a long sequence of 4-frame turns into a finished leg. It changes 132 of 248 games (73 + 59) and one result (a loss becomes a draw in self-play). So, in priority order, I would put it **below** the SD-1 ordering (ML-SD1-1 sampling experiment on the draw starts; ML-SD1-6 logging; ML-SD1-4 baseline blind-spot disclosure), and do Option 0 (disclosure) now. Reasons: its benefit to the headline problem is zero on current evidence; it moves a macro executor that every opponent and the shipped checkpoint share; the checkpoint was trained under the old executor, so a changed executor is a train/eval mismatch whose effect is unknown; and 132 games change. It stays worth doing as hygiene if Saad wants the macro to match its docstring ("one leg is done"), but not for the stalemate.

## 4. Options review

| Option | Ruling | Needs Saad |
| --- | --- | --- |
| 0 record only | Sound. Recommended now: state the cause and the "loop is not the draw cause" result in the Option 1 package and the backlog. No effect on any hash | no (documentation; orchestrator) |
| A turn exit on `last_result == "turned"` or facing change | Mechanically sound and uses only the seat's own observation (no leak). Prediction of 175 identical is wrong (section 2, 116). Cost: changes 132 games and baseline executor code | **yes** (macro semantics: changes what a BLEND leg completes on; and the executor is shared with the scripted baselines, so a published reference changes) |
| B exit the turn phase on first turn input and re-enter the walk | Not sound as described: re-entering the walk after one turn makes the macro walk back the other way (a patrol, not "one leg"), which is a different macro, not an executor fix. Also larger hash movement. Reject for now | yes (new macro meaning) |
| C change cadence or turn length | Reject: contract and physics change; moves every game and the observation timing (CQ-1, R-D20) | yes (CQ-1; Saad only) |
| D policy-side avoidance (mask BLEND after timeout, penalty) | Premature and a training or inference-time method change (#183, #192). The loop is not the draw cause, so it would not help the draws either | yes (training and method; no run without approval) |

## 5. The seven acceptance criteria

Can they be frozen? Not as written; with the edits below, yes.

1. **Population.** Sound. Add the file hash of `sd13_episodes.json` (the game list) and pin the checkpoint SHA, the scenario file hash for the development starts, the V7 split and the executor commit. Keep: development starts and V7 only; never H7. Freezable with the pins.
2. **Identity.** **Wrong as written.** Replace "175 games with zero timeout episodes" with "the 116 games that contain no BLEND episode that reached the turn phase and ended at WAIT mf 6 (timeout or replaced)", list them by id, and require state and trace hash equality on all 116. (The report's 175 includes 59 games with turn-phase replacements that must move.) Freezable after the fix. The predicted 116 is itself my observed result with a probe patch, so a real implementation must reproduce it, not just be tuned to; if it differs, that is a finding about the implementation, not a reason to rewrite the criterion.
3. **Mechanism.** Reword to "0 BLEND turn-phase timeouts in all 248 games" (the 518 are all turn-phase), and define "reached the turn phase" per N1. Freezable.
4. **Matched comparison.** Sound as descriptive. The unit is the start, not the game: 73 games are 9 distinct directional baseline-4 starts, shared trajectories across the three scripted opponents, and 24 self-play games; report per start, never pooled (the report says so). Say that 132 games, not 73, may move. Freezable.
5. **No regression.** Reword: "no win becomes a draw or a loss and no draw becomes a loss; any change of result in either direction is listed per game." Note the one observed change (a self-play loss becomes a draw) shows results do move. State what a violation means (a finding for Saad, not an automatic revert). The three BLEND draws as their own stratum with no predicted outcome: sound; now the observed expectation is "stay draws". Freezable.
6. **Baselines.** Add what is measurable: scripted seats had 90 BLEND episodes and 84 were replaced, so some may have been replaced at mf 6 in the turn phase. Whether any scripted hash moves is **not** answered by the report; my probe shows moves only where the learner (or a self-play seat) is involved and the set is not split by seat, so treat "baseline hashes should not move" as unverified and require the check. "Keep the pre-change executor as a named comparison opponent" needs an executor-version flag, which is a code and design decision (Tech Lead, Saad). Freezable once the check is named.
7. **Disclosure.** Sound. Add: the checkpoint was trained under the old executor; any number under the new one carries both labels.

Missing criteria I would add before freezing: (8) determinism, the same configuration run twice gives equal hashes; (9) 0 policy errors and 0 fallbacks over the 248 games (SD-1 had 0 of 248); (10) no file under `evaluation/heldout/` read and no H7; (11) the full test suite result line reported by whoever implements (this review did not run it); (12) the sealed H7 protocol (seal `aa2c0dd`) names the executor: a changed executor means any later H7 uses a new seal line under #192, which I own. The original seal is not touched.

## 6. What needs Saad, and options for him

Nothing in this review needs a Saad decision to close the Gate. The following do, if the work continues:

- **Whether to change BLEND completion at all (Option A).** Choices: **0** disclose only (recommended now; zero cost); **A** after ML-SD1-1 and ML-SD1-6, as hygiene, with the corrected criteria and an executor-version flag; **B, C, D** not recommended. A is his because it changes macro semantics (and indirectly the scripted baselines' code).
- **Whether a changed executor counts as a new rival version** (a checkpoint trained under the old executor, evaluated under the new one). If yes, a retrain or at least a documented version label and a revised protocol (my responsibility) is needed before any H7.
- Training or sampling methods (D, entropy, mask) are not in scope and need his approval as before.

## 7. Gate 2 checklist (scope: this task)

Leak findings: none found. Probed: the Option A test reads `ctx.obs["last_result"]` and the seat's own facing, both in the seat's own observation; the wrappers only record and return. No held-out read.
Baseline fairness: the macro executor is shared by the baseline and the policy, so any BLEND change moves both. Baseline timeouts 0 of 90 BLEND episodes (6 finished, 84 replaced). Per-seat identity of scripted hashes under Option A is unverified (criterion 6).
Reward and training method: not touched; the checkpoint was trained under the old executor (TR-1A).
Checkpoint reproducibility: SHA recomputed by the probe before use, equal to the report.
Train / held-out separation: all games are development starts and V7 (tuning split); nothing here is generalisation evidence.
Evaluation validity and confounds: one deterministic game per condition; effective n is starts (9 of 40 directional baseline-4 starts have timeouts; 7 loop-draw games on 2 start families); shared trajectories across opponents; self-play proxy is two copies of one policy; probe is an intervention on development starts, not a result for the shipped build.
Local inference performance: not measured (n/a).
Replay and fallback: replays deterministic (QA 248 of 248; mine reproduces the QA before-arm hashes on the three QA games and the base arm is the same code); no fallback counters examined beyond SD-1 (0 of 248).
Training-run readiness: not asserted by this task; nothing here supports or requires a training approval.

## Tests run

```
uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13-qa/qa_optA_probe.py ALL > docs/final/orchestration/reports/sd13-eval/optA_probe_all248.out   (60 s)
python3 docs/final/orchestration/reports/sd13-eval/eval_compare.py   (analysis printed in section 2)
```
I did not run the repository test suite (docs-only review; the 3,376-passed line is the ML Agent's and unverified by me).

## Paths

`docs/final/orchestration/reports/ML-SD1-3-eval.md`; `docs/final/orchestration/reports/sd13-eval/optA_probe_all248.out`; `docs/final/orchestration/reports/sd13-eval/eval_compare.py`. The probe script is QA's, unchanged.

## Findings

- [major, proposal, reproduced] ML report section 6 Option A prediction and criterion 2: "175 games must be byte-identical". Reproduction: `qa_optA_probe.py ALL` then `eval_compare.py`: 116 identical, 59 move, all 59 with a turn-phase episode replaced at WAIT 6. Expected vs actual: the criterion would fail a correct implementation. Fix: criterion 2 as in section 5. No code defect; no Bug Fix handoff.
- [minor] N1-N3 wording (see section 3), "demonstrated" labels as earned only after intervention.
- [minor] Section 0 item 6 and criterion 5: the "loop is one ingredient" wording can be read as a draw cause; state that removal rescues none of the 7 loop draws.
- [minor] Criterion 6 "baseline hashes should not move" is untested; split by seat before it is claimed.
- [observation] The probe changes one self-play loss into a draw; results are not frozen under Option A.

## Known limitations

Greedy, one trajectory per condition; the probe is the executor patch inside a script, not an implementation, so an implementation using the facing-change test could differ in the 59 games. Per-seat split of the scripted hashes not done. The learner's behaviour in the 3,600 frames after loop removal not examined.

## Unresolved findings

Why the `p04f` and `V7-1` learner still never reaches the rival once the loop is gone; whether scripted-seat hashes move under Option A; whether the shipped checkpoint relies on BLEND as idling (hypothesis).

## Requested next action

ML Agent (documentation only): correct criterion 2 to the 116-game set, reword criteria 3, 5 and 6, add criteria 8 to 12, apply N1 to N3, and state the loop-versus-draws result in section 0. Orchestrator: record Option 0 now, carry section 6 to Saad, and keep Option A behind ML-SD1-1 and ML-SD1-6.

## Student decision required

None.
