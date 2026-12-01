---
handoff_id: HO-T28-fix4-eval-evaluation-specialist
task_id: T28-fix4
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T28-fix4.md@a365d92; reports/T28-fix4-tech-lead.md@a1ff8c1; reports/T28-fix4-qa.md@584bf39; reports/T28-fix3-eval.md@d35c2ca; docs/final/orchestration/proposals/T28-retrain.md (at 584bf39); decision #163
source_branch: gate/T28-fix4-eval
source_commit: see the commit that adds this file (branch tip)
reviewed_commit: 584bf39 (code ad005a6, QA tests 4e7239d)
verdict: ACCEPT WITH NOTES
---

# T28-fix4: evaluation-specialist report (Gate 2)

Status: done. No production code, test, encoder, trainer or criterion changed. No training, no H6 run (the file was not opened for content; only its SHA-256 was checked), no paid call. New files only: `evaluation/t28fix4/` and this report. The five-column results in `evaluation/t28/` and `evaluation/t28fix3/` are untouched.

## Work completed
1. Re-ran the sword-tell probe (`evaluation/t28fix3/n1_sword_tell.py`) on 584bf39 and read the baseline diff `d35c2ca..584bf39` for any observation read.
2. Ran the seat-swapped scripted comparison on the reviewed tree and two in-memory variants, 6 runs x 320 duels, into new files.
3. Read `proposals/T28-retrain.md` against `tools/rl/env.py`, `agents/rl/encoder.py`, `evaluation/manifest.py`, `docs/final/evaluation/PROTOCOL.md` section 3.1 and the held-out freeze rule.

## Paths
New: `evaluation/t28fix4/variant_compare.py` (patches constants in memory, no production file edited), `run_all.sh`, `summarise.py`, `fix4_{shipped,m0,s5}_{mirror,base_rand}.json`, this report.

## Acceptance criteria to evidence
| # | Criterion (brief, Gate 2) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Hidden information after items 1-2 | Yes | Leak findings |
| 2 | Baseline results at sight 4, new file, 5-column kept | Yes, with a labelling caveat | Baseline fairness (table, N1) |
| 3 | Proposal reviewed (split separation, criteria, rollback) | Yes: sound in outline, four changes needed before sealing | Proposal review |
| 4 | No H6, no training | Yes | H6 SHA-256 `d013152a...a5266` equals `HELDOUT_SHA256`; ledger still 1 row (the old policy's single run); nothing run |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_eval_t08fix1_h6.py tests/test_rl_encoder.py tests/test_rl_fix1_starts.py tests/test_t28_fix4_sight.py tests/test_t28_fix4_sword.py tests/test_t28_fix4_timing.py
52 passed, 4 skipped in 4.34s
```
I did not run the full suite (QA's clean run on 4e7239d: 2472 passed, 33 skipped, 6 xfailed). Comparisons: `sh evaluation/t28fix4/run_all.sh` then `python3 evaluation/t28fix4/summarise.py` (tuning starts only, 32 combos x 10 seeds = 320 duels, `vary` seeds).

## Findings

### Leak findings
- The baseline diff `d35c2ca..584bf39` changes two constants, one comment and one range bound (`SIGHT + AVOID_MARGIN`). No new observation field is read; the baseline still reads only `obs`. `agents/rl/**` is not in the diff.
- Sword tell re-run: B's `swords` differ at gap 4 only (38 of 40 frames), 0 at gaps 2, 3, 5, 6, 7, 8. Frame 2 at gap 4: disguised rival case shows a flying sword at col 3, guard case a landed sword at col 3. This agrees with the Tech Lead and QA: the guard is inside its sight of B, draws and steps to col 3, so the sword lands one cell earlier. No sword rule differs between guard and disguised rival. No figure-identifying leak found at any gap.
- **QA N5 rating (guard draws when it faces B within 4 columns, a disguised rival does not): minor, designed, pre-existing, accepted.** It is the R-V15 reaction tell. It needs no sword, because B already sees both within the same 4 columns (R-V43) and sees the guard draw. It leaks no hidden state (no owner, identity or layout); it is the one cue the design leaves a player for telling a disguise from a guard, and the baseline's NOREACT logic and the PPO `noreact` feature exist to use it. The only thing a thrown sword adds is a position cell that moves with the guard's step, which the visible step already shows. I would not change it without a design decision from Saad. One consequence worth knowing: a disguised rival that stays in sight of a guard for 3 or more frames without a reaction is a tell the other way (the guard sees it as a rival and attacks), as the browser run showed.
- QA N3 (no human key places a trap) is a design question, not a leak.
- Client payloads and the served bundle: relied on QA's automated scan (no layout, owner, seed or opponent state); not repeated.

### Baseline fairness and results at "sight 4" (QA N1)
Same observation and macro set as before; the baseline's own sight model is now 4 (`_in_sight`, tells), as in the engine. Numbers, tuning starts only, 320 duels each, seat-swapped, no fallbacks, no aborts, no draws, exploratory, not a strength claim:

| Variant (in memory except row 1) | Sight in tells | Path-avoid cells | Mirror W/L (by seat) | Mean frames | vs random wins | Wilson 95 % | By seat A / B | Mean frames |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **shipped 584bf39** | 4 | 4 + margin 1 = 5 | 160/160 (80-80, 80-80) | 387.6 | 303 / 320 | 91.7 to 96.7 | 153-7 / 150-10 | 283.8 |
| `m0` margin 0 | 4 | 4 | 160/160 (80-80, 80-80) | 481.5 | 310 / 320 | 94.3 to 98.3 | 155-5 / 155-5 | 301.1 |
| `s5` old baseline | 5 | 5 | 160/160 (80-80, 80-80) | 387.6 | 303 / 320 | 91.7 to 96.7 | 153-7 / 150-10 | 283.8 |

Findings:
1. **The shipped "sight 4" baseline is trace-identical to the old sight-5 baseline on these 640 duels.** Final-state hashes of the first-seed duels are equal, and every aggregate matches (mirror frames 387.6 and base-vs-random 303/320, 283.8 frames, both equal to the fix3 five-column rows). So the margin does exactly what QA said (restores the old plans), and on tuning starts the sight 4 in the tell logic changes no outcome.
2. Setting the margin to 0 gives different play (mirror 24 % longer, 481.5 frames; 310/320, a gain of 7 wins that is within the intervals), and this matches the `fix3_S4` numbers. That variant is the one that actually avoids only 4 cells. So the brief's "4 columns" is realised in what the baseline believes, not in how it plans.
3. **Labelling (N1): "baseline at sight 4" is fair only if stated as "sight model 4, path-avoidance 5 (margin 1)".** The margin is a competence choice on the safe side; it hides no information and does not weaken the baseline. It is not unfair to a policy opponent (the policy reads the same obs). Required: every report, table and the proposal call it "baseline-4 (margin 1)", and the tuning-start results are not read as showing the sight change had any effect. Why margin 0 breaks five tests was not found by anyone (Tech Lead, QA, me); a short root-cause (for example a path that plans onto the 5th cell and is then seen when the guard turns) is a reasonable follow-up for the Tech Lead, not a blocker.
4. The mirror remains split by the start pair, 14 distinct final states in 320 duels: effectively 14 trials. The random opponent never disguises on purpose. Tuning starts are 8 pairs; this is the same confound set as T28-eval and fix3.

Files: `evaluation/t28fix4/fix4_*.json` (new); the five-column files are as before.

### Retraining proposal review (`proposals/T28-retrain.md`)
The proposal is honest about what it did not run (rollout timing only, no weights) and keeps the shipped rival untouched. In outline it is sound: scratch as the main arm, a pre-registered second arm, an arm chosen on validation never mid-run, a new held-out sealed by hash before the command, a new weights name, an explicit rollback list, no API cost. Points to fix before Saad approves, in order of weight:

1. **H7 selection rule does not exist for the world.** Section 5 says run "the PROTOCOL.md section 3.1 rule" with an extended `U` and `P`. That rule is defined on rooms 1 to 6, row 2 floor cells, "a different room" for the two rivals, and guard posts as `(room, row, span)` tuples (PROTOCOL.md lines 124 to 160). On the 30 x 6 world a room-keyed rule is not meaningful: a "different room" constraint says nothing about distance or sight. A new, written rule (cell candidates on the world, a minimum distance or "start outside each other's 4-column, 1-row sight", guard posts by world cells, a new hash tag) must be committed before any H7 start is generated, like #74 did. Changes: state it in the proposal, or treat "write the rule" as step 0.
2. **Validation does double duty.** Section 5 uses the tuning scenario starts for monitoring, arm choice and tuning, and criterion 2 (competence on validation) judges the chosen arm on the same data. That is selection then confirmation on one set. Either call criterion 2 a screening gate and make H7 the only claim (say so), or split validation. Also, the 23 scenario starts are scenario-level (D1, B2, I3, F5), not full duels; arm choice by full-duel play needs the "extra 8 full-duel starts", which should be mandatory if two arms run, not optional. A pre-registered tie-break rule for the two arms should be written before they run.
3. **Criterion 3 is weak.** "Wins minus losses on H7 at least the scripted baseline-4's, paired" compares against a reference that is about zero: baseline-4 against baseline-4 with seats swapped is split evenly (160/160 above). So the criterion reduces to "the policy is not net negative against the baseline", and 16 duels, which are effectively fewer independent trials (deterministic controllers, mirrored seats), cannot tell that from chance. State it plainly, give the Wilson interval and the effective n up front, and decide in advance what "not worse" means with that n. A tie must not read as "the rival works". Add: H7 runs once, for one arm only (the ledger rule is per weights and engine commit), and the engine and baseline commits are frozen between seal and run (a rule change after sealing changes the claim's engine commit).
4. **Name the opponent exactly.** "Baseline-4" must say margin 1 and give the opponent mix used in training (the proposal section 6 says the opponent in training is the baseline; `tools/rl/train.py` as it stands plays the baseline or, once one exists, an earlier snapshot of the learner, a 50/50 mix). State which, since a self-play share is part of the method and a confound for "trained against baseline-4".
5. **Absolute position input (`view_left`, `view_top`, world constants).** Allowed (the seat's own observation, R-V42), and the proposal names the choice for Saad. Add that it lets the policy memorise a fixed public arena; this is learned map knowledge, as the old policy had for six rooms, not a leak of state. It makes H7 a test of new starts and guard layouts on the same map, so the claim wording the proposal already gives ("unseen start pairs and guard layouts") must stay. Add a test that the encoder never reads `owner`, the seed or `_duel` (proposed already) and that the `view` read cannot come from anything but `obs["view"]`.
6. **Cost range.** The measurement (259 steps/s, one process, no learning step, 44 steps per episode) is a lower bound on episode cost and an upper bound on speed. Against the prior 309 steps/s with two workers and learning, 0.7 to 1.5 million steps is plausible but 0.5 to 1.5 million is the honest range, and "85 minutes per arm, 170 for two" is the right wall time; both are estimates, not measured on this line. No smoke has been run; the proposal's step 5 (a 3-minute smoke to read the real rate) is the correct way and needs Saad's go-ahead only if it exceeds 10 minutes. Dollar cost $0, no API. I agree.
7. **Encoder diff factual check.** Line numbers and names match `agents/rl/encoder.py` at this commit (`SIGHT = 5` line 29; `rooms_seen` and `in_room` names line 58; `ROOM_CAP`; the sight test at line 123; the room-reset logic lines 99 to 101; the `rooms`/`in_room` features line 198). `N_FEATURES` stays 251 as claimed (two features swapped for two); not run. The shipped weights' tile and position inputs do change meaning, so "loadable, not meaningful" is right and I support scratch as the primary arm.
8. D1 "on screen" has to be fixed before any validation run (pending since #59); the proposal says so. Keep it as an explicit blocker.

None of this is blocking T28-fix4 itself (the proposal is not executed). Items 1 to 3 should be fixed in the proposal before Saad is asked to approve it.

### N2: encoder `SIGHT = 5`
Correctly left alone: it feeds the shipped weights, which are marked not valid on this line (#156) but still load. Effect on the shipped rival: its "a guard can see me" feature is one column wider than the rule, a conservative error; it does not read anything hidden. The proposal's diff changes it to 4 for a retrain; a retrain is the right place. I confirm nothing else in `agents/rl/` changed (diff empty).

## Reward and training method
Untouched; no training run. The proposal's reward sections are not new (terminal reward and shaping carry over); the proposal does not change them.

## Checkpoint reproducibility
Not applicable: no weights produced or changed. The shipped file's recorded hash in the proposal (`80e4a110...5aba4c`) was copied from `RL_POLICY.md` and not recomputed here.

## Train / held-out separation
Unchanged today: training reads `TUNING_STARTS` only; a `grep` of `tools/rl` and `agents/rl` finds `heldout` only in a docstring of `env.py`; the H6 file's SHA-256 equals `HELDOUT_SHA256`; the ledger holds one row (old weights). The proposed H7 separation needs the changes above before it can be called separated.

## Evaluation validity and confounds
Tuning starts only (8 start pairs, effectively 14 distinct outcomes in the mirror); deterministic baseline, so seeds add nothing in the mirror; the random opponent never disguises on purpose; baseline-vs-random is not a pre-registered metric. Variants are patched in memory by `variant_compare.py`; the shipped row is the tree itself. The PPO was not run. Nothing here bears on the hypothesis.

## Local inference performance
Not measured (PPO not run). Wall time of the scripted runs on this host: 17 to 26 s per 320 duels with six processes in parallel (measured, host not otherwise recorded).

## Replay and fallback
Not re-run; a sight constant and a path-cost margin do not touch replay or the fallback label. No fallbacks and no aborts in any of the 1,920 duels above (`fallbacks: 0`, `aborted: 0` in every file).

## Known limitations
The cause of the margin-0 failures is still unknown. The 4-column baseline results use only tuning starts and are statistically thin. The proposal's numbers are estimates. Browser and client-payload checks are QA's, not repeated.

## Unresolved findings
- [minor] N1: label must read "baseline-4 (path margin 1)"; results identical to sight 5 on tuning starts; margin-0 cause open.
- [minor] N5: designed guard-reaction tell; pre-existing; accepted. N3 (human trap key) is Saad's question.
- [proposal] Items 1 to 3 (H7 rule on the world, validation reuse, criterion 3 strength) to fix before approval; items 4 to 8 to fold in.
- [note] N2: encoder `SIGHT = 5`, deferred to the retrain.
- QA N4 (`tests/test_rl_train.py` wall-clock bound) is the orchestrator's.

## Requested next action
Orchestrator: Gate 3. Ask the Tech Lead to amend the proposal (items 1 to 4 in particular) before Saad reads it, and call the baseline "baseline-4 (margin 1)" in the records.

Leak findings: none found. Probed: baseline diff for new obs reads, sword tell at gaps 2 to 8 (only gap 4 differs, guard walking), the N5 reaction tell (designed, accepted).
Baseline fairness: same obs and macros; sight model 4, planning avoids 5; results identical to the sight-5 baseline on the tuning starts (303/320 vs random, mirror 160/160).
Reward and training method: untouched.
Checkpoint reproducibility: not applicable (no weights).
Train / held-out separation: unchanged and intact (H6 hash matches, ledger 1 row, `tools/rl` and `agents/rl` do not read it); H7 plan needs a world selection rule.
Evaluation validity and confounds: as above (8 start pairs, 14 distinct mirror outcomes, no PPO run).
Local inference performance: not measured.
Replay and fallback: not re-run; 0 fallbacks, 0 aborts in 1,920 scripted duels.
Training-run readiness: not ready for Saad's approval until the proposal is amended (H7 rule, validation split, criterion 3, opponent naming) and D1 is defined; estimated 85 minutes per arm (estimate), $0 API.

## Student decision required
none
