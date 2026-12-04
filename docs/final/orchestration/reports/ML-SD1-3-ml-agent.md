---
handoff_id: HO-ML-SD1-3-ml-agent
task_id: ML-SD1-3
date: 2026-12-04 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/ML-SD1-3.md@6264ae6 (origin/main); backlog/ML_BACKLOG.md@ef65746 (ML-SD1-3); reports/SD-1-ml-agent.md@ef65746 (4.3); reports/SD-1-eval.md@70e60de; DECISIONS #208 item 6
source_branch: ml/ML-SD1-3
source_commit: dd922c4 (scripts and data; this report was edited after)
reviewed_commit: n/a
verdict: n/a
scope: read-only diagnosis of why the BLEND leg loops (turn in place) on the SD-1 replays; options and acceptance criteria proposed, none implemented
next_action: QA reproduces section 2 and checks the tables against reports/sd13/*.out and sd13_episodes.json; Evaluation Specialist reviews labels (section 0) and the frozen-before-experiment criteria (section 6)
student_decision_required: no (any macro change is for Saad; none is decided here)
---

# ML-SD1-3: why the BLEND leg loops (ml-agent)

Status: done

Labels: **observed** (read from a replay), **demonstrated** (follows from code read plus a check that separates the cases), **hypothesis** (not tested). No performance claim. All numbers are descriptions of the 248 SD-1 games (greedy, seed 10,000, checkpoint SHA-256 a6fac3c8...89eb45, same conditions as SD-1).

## 0. Findings in short

1. **The leg is not "blocked" in the sense the backlog assumed; blocking is how BLEND is designed to end a walk.** BLEND walks until the cell ahead is not walkable, pauses two waits, turns, and reports the leg done (`agents/macros.py` `_do_blend`, `leg_done`). In the loop, the walk ends at once on a spike tile (`^`) and the executor goes to pause then turn. That part works. **Observed/demonstrated.**
2. **The loop is in the turn phase and it is a macro-executor property.** The turn phase finishes only when the seat's own `me.motion.effect == "turned"` is seen at a decision. Otherwise it sends the turn input the other way (it recomputes the direction from the *current* facing) and never returns to the walk phase. A turn is 4 frames (`pop/physics.py` `TURN`), the decision cadence is 6 frames. If the turn starts on the cadence boundary it is over before the next decision, so `me.motion` is `None` and the macro never sees "turned". **Demonstrated** (section 4): in all 1,833 BLEND episodes that reached the turn phase, the leg finished in 1,179 of 1,179 episodes in which the WAIT observed when the turn was issued was 2 or 4 frames in, and looped or was replaced in 654 of 654 in which that WAIT was 6 frames in (complete). No overlap.
3. **The same observation already contains the answer.** In every one of the 17,895 turn-phase decisions inside timeout episodes the seat's `obs["last_result"]["effect"]` was `"turned"` (17,895 of 17,895), and the facing flipped at 17,377 of the consecutive pairs. The executor does not read `last_result`. **Observed.**
4. **Why the policy sees it as a loop, not a one-off.** Facing alternates left/right each decision, so the executor's "stuck" check (`sig` includes facing) never fires; only `MAX_DECISIONS["BLEND"] = 40` ends it (`timeout`, 41 decisions = 246 frames). After the timeout the policy's next picks restart BLEND from an aligned state (the 4 retry waits are 6-frame waits), and a walk of 3 careful steps is 24 frames = 4 decisions, so alignment is kept. **Demonstrated for the steps relation, hypothesis for the policy-side cycle** (section 5).
5. **Classification: executor property (cadence interaction), not an engine or geometry defect, with the policy choice as the second ingredient.** Geometry only supplies the first block (spike, floor gap, wall: the outcome does not depend on which, section 4). The engine behaves as specified (a reverse is a turn only, 4 frames, R-D20). The policy contributes by choosing BLEND again; it can leave the loop (136 turn-phase episodes were replaced by another macro) but mostly does not. **Demonstrated** (executor and engine), **observed** (policy).
6. **Size.** 518 timeout episodes in 73 of 248 games (21,238 decisions inside them). Against baseline-4: 17 of 80 games, 9 of 40 distinct directional starts. The three baseline-4 BLEND draws spend 2,952 of 3,600 frames inside timeout episodes (12 timeouts in 17 BLEND episodes each). All 518 are the learner's; the scripted seats ran 90 BLEND episodes (baseline-4 18, baseline-weapon 16, baseline-disguise 56; 6 finished, 84 replaced by another macro) with 0 timeouts. **Observed.**

## 1. Provenance

- Branch `ml/ML-SD1-3` from `origin/experiment/scroll` d0c6b86. Checkpoint read-only, SHA-256 recomputed by every script before use (`a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45`).
- **The wrappers do not change a game.** `sd13_trace.py` wraps `MacroExecutor.step` and `_do_blend` at class level inside the script; each wrapper calls the original and returns its value. Check: all 248 games reproduce SD-1's final-state and trace hashes (`sd13_analyze1.out`: "hash identical to SD-1: 248 of 248"; SD-1's `sd1_games.json` read from ef65746). Production files are untouched (`git diff d0c6b86 --stat` shows only `docs/final/orchestration/`).
- `sd1_replay.py` in `reports/sd13/` is a byte copy of `reports/sd1/sd1_replay.py@ef65746` (the harness, imported by the new scripts).
- No training, no optimiser step, no sampled inference, no paid call, no H7, no file under `evaluation/heldout/`, no macro, gameplay, baseline or policy change.

## 2. What was run and how to reproduce

From the repository root of a checkout of this branch (`uv run --frozen --extra play --extra train python`):

| Script | Command | Output |
| --- | --- | --- |
| `sd13_trace.py` | `... sd13_trace.py "T:p04f:A:b4" OUT.json 3054 3126` | per-decision trace (hashes `04522bd64f04a3b9` / `1321fd0697f5a884`, as SD-1) |
| `sd13_episodes.py` | `... sd13_episodes.py sd13_episodes.json` | every BLEND episode, 248 games |
| `sd13_analyze1.py` | `python3 sd13_analyze1.py sd13_episodes.json sd1_games.json` | `sd13_analyze1.out` |
| `sd13_analyze2.py` | `python3 sd13_analyze2.py sd13_episodes.json` | `sd13_analyze2.out` |
| `sd13_analyze3.py` | `python3 sd13_analyze3.py sd13_episodes.json` | `sd13_analyze3.out` |

Excerpts: `sd13_excerpt_loop_T-p04f-A-b4.txt`, `sd13_excerpt_loop_V-V7-1-B-b4.txt`, `sd13_excerpt_success_T-p03l-A-b4.txt`.

**Runtime (measured, one process):** the 248-game episode run took 36.0 s, 45.2 s and 38.5 s on three runs (the script was extended twice); single-game traces about 1 s each. Total game time in this session about 3 minutes.

## 3. Frame-by-frame: the loop (`T:p04f:A:b4`, seed 10,000)

Columns: frame, macro, state, executor decision `n`, learner pose (row, col, facing), phase before and after, the tile ahead, `me.motion.effect` and its frame (`mf`), `last_result.effect`, input returned. Full text in `sd13_excerpt_loop_T-p04f-A-b4.txt`.

```
3060 BLEND n 1  (1,4,left) walk>walk  ahead _  eff waited          -> STEP_LEFT
3066 BLEND n 2  (1,4,left) walk>walk  ahead _  eff moved           -> STEP_LEFT
3072 BLEND n 3  (1,4,left) walk>walk  ahead _  eff moved           -> STEP_LEFT
3078 BLEND n 4  (1,4,left) walk>pause ahead ^  eff moved           -> WAIT        (walked 3 careful steps, 24 frames; spike ahead)
3084 WAIT done                                                      -> WAIT        (the policy picked WAIT)
3090 BLEND n 1  (1,4,left) walk>pause ahead ^  eff waited, mf 6    -> WAIT        (blocked at once)
3096 BLEND n 2  (1,4,left) pause>turn          eff waited, mf 6    -> RIGHT       (turn issued while the WAIT is complete)
3102 BLEND n 3  (1,4,right) turn                eff None, last_result turned -> LEFT   (turn was over; macro sees no motion)
3108 BLEND n 4  (1,4,left)  turn                eff None, last_result turned -> RIGHT
...  alternating, 40 decisions
3030 (previous cycle) BLEND n 41 -> failed: timeout
```

The same cell and the same sequence occur on `V:V7-1:B:b4` (`sd13_excerpt_loop_V-V7-1-B-b4.txt`: n 32 to 40 alternate, n 41 `failed: timeout`).

**A leg that finishes** (`T:p03l:A:b4`, `sd13_excerpt_success_T-p03l-A-b4.txt`): the pause's WAIT is observed at frame 2 (`mf 2`), so the turn input is queued behind it and starts 4 frames after the decision; at the next decision the turn is running (`eff turned`), and the executor returns `done: leg_done`.

## 4. Where the leg finishes and where it loops (all 248 games; learner seats, 2,617 BLEND episodes)

Outcome by episode (`sd13_analyze1.out`, `sd13_analyze2.out`):

| End | Episodes | Reached turn phase | "turned" effect ever seen |
| --- | --- | --- | --- |
| `done: leg_done` | 1,179 | 1,179 | 1,179 |
| `failed: timeout` | 518 | 518 | 0 |
| replaced by another macro in the walk phase | 784 | 0 | n/a |
| replaced in the turn phase | 136 | 136 | 0 |

**Separator (demonstrated).** At the decision where the turn input is issued, the WAIT in progress is `mf 2` or `mf 4` in all 1,179 finished legs and `mf 6` in all 518 timeouts and all 136 turn-phase replacements. The turn then runs 4 frames from the end of that WAIT: with `mf 6` it ends before the next decision; with `mf 2` or `mf 4` it is still running (turn frame 2 or 4). It follows from `TURN = 4`, `WAIT = 6` (`pop/physics.py`) and a decision every 6 frames (`DEFAULT_DECISION_EVERY`).

**What sets the alignment (demonstrated by count, mechanism read from code).** A careful step is 8 frames, so steps move the cadence off the 6-frame grid; WAITs in sequence do not. Legs by steps taken in the walk phase, mod 3: remainder 1 and 2 finish in 488 and 502 episodes (timeouts: 0 and 34); remainder 0 times out in 484 of 793 (done 189, replaced 120). Three steps are 24 frames = 4 decisions, which restores alignment. The residual counts (remainder 0 that finish, remainder 2 that time out) mean the starting alignment also matters (what the previous macro left); that is why `mf` at the pause, not the step count, is the exact separator.

**Blocker type does not matter (observed).** First blocking cell and episode end (`sd13_analyze1.out`):

| Cell ahead at the block | leg_done | timeout | replaced |
| --- | --- | --- | --- |
| `.` (open space, unsupported) | 310 | 316 | 90 |
| `#` (wall) | 387 | 30 | 4 |
| `^` (spikes) | 214 | 74 | 12 |
| `G` | 252 | 28 | 14 |
| `L` (loose floor) | 16 | 46 | 8 |
| `p` | 0 | 24 | 8 |

Every blocker type is followed by both outcomes. The block is therefore not what decides the loop. (The raw counts differ by blocker partly because policy and start differ; they are not rates for a blocker type.)

## 5. Questions the brief asked

**Where does the movement leg become blocked?** At the end of the walk phase, by design (`ahead` not walkable, barred, or unsupported). On `T:p04f` and `V7-1` seat B the learner stands at (1,4) facing left with a spike tile at (1,3): blocked on the first decision after BLEND begins (`n 1`, no steps). **Observed.**

**Geometry, executor or policy?**
- Geometry: sets only the first block. Not a defect (**demonstrated**: both outcomes follow every blocker).
- Engine: behaves as specified. The turn is a 4-frame move; the observation reports it truthfully in `last_result` (**demonstrated**).
- Executor: the turn phase decides completion from `me.motion` at the next decision, which is a transient that a 4-frame move on a 6-frame cadence can miss, and it has no other exit but `timeout`; its direction input is recomputed from the current facing and so reverses every decision (**demonstrated**, code `agents/macros.py:759-764` and the 518 of 518 episodes). This is the cause.
- Policy: chooses BLEND again after `timeout` and after `leg_done`; in 136 turn-phase episodes it left the loop. Whether the shipped checkpoint relies on BLEND as an idling action is a **hypothesis**: it picks BLEND in 29 % of no-figure picks (SD-1), and a BLEND that loops is, in effect, a long sequence of 4-frame turns.

**Re-decision cadence.** The 6-frame cadence is a precondition (a 4-frame turn is invisible on it when aligned); the policy's own 4-decision macro cadence is not (the executor, not the policy, runs the leg).

**Matched populations for timeouts (#208 qualification).** All timeout counts here come from the same 248 games (the SD-1 set, identical hashes), split by condition (`sd13_analyze3.out`):

| Set | Games | Games with a timeout | Timeout episodes |
| --- | --- | --- | --- |
| train, baseline-4 | 64 | 16 | 42 |
| train, baseline-disguise | 64 | 16 | 42 |
| train, baseline-weapon | 64 | 16 | 42 |
| V7, baseline-4 | 16 | 1 | 12 |
| self-play proxy, training starts (both seats are the learner) | 32 | 22 | 358 |
| self-play proxy, V7 | 8 | 2 | 22 |

The three training rows are the same trajectories (SD-1 4.x: the learner's path does not depend on the opponent until the opponent is met), so they are one population counted three times, not three samples. Independent units: 9 of 40 distinct directional starts against baseline-4 have at least one timeout; 3 of them are the draws. Any later timeout comparison must be made on the same games, with the same starts and seed, before and after, and must not be pooled over opponents or seats. A timeout rate across different populations (for example this table against a retrained policy's games) is not comparable.

## 6. Options (proposed, not implemented) and acceptance criteria (to freeze before any experiment)

All options change macro semantics (Saad, with Tech Lead implementing). All are development-start only; never H7.

**Option 0: record only.** Disclose that BLEND `timeout` is an executor artifact with this cause; change nothing. No effect on any number. Cost: none. Keeps every measured hash and the shipped policy's behaviour.

**Option A (smallest): complete the leg when the turn is confirmed by the seat's own observation.** In the turn phase, end the leg when `obs["last_result"]["effect"] == "turned"` or when the facing differs from the facing at the moment the turn was issued, in addition to the current `motion` test. Uses only the seat's own observation (no hidden information). Prediction, from the data and checkable: every game with no timeout episode is **byte-identical** (state and trace hash) because the finishing path is unchanged; games with a timeout move. Games that may move: the 73 of 248 listed in `sd13_episodes.json` (those with at least one timeout episode); the other 175 must not.

**Option B: exit the turn phase on the first turn input and re-enter the walk.** Equivalent in the finishing cases to A but also changes which decision the leg reports done at; larger hash movement; not recommended without A first.

**Option C: change the cadence or the turn length.** Changes every game and the observation timing; rejected (contract change, CQ-1; moves every baseline).

**Option D: policy-side avoidance** (mask BLEND after a timeout, or penalise). Training change; not authorised here (#183, #192).

Proposed acceptance criteria (frozen before any experiment; to be adopted or changed by Saad):

1. **Population.** The 248 SD-1 games, seed 10,000, greedy, the same checkpoint; development starts and V7 (tuning split) only.
2. **Identity.** Games with zero BLEND timeout episodes before the change (175 of 248): state hash and trace hash equal to the pre-change run, all of them.
3. **Mechanism.** In every game, 0 episodes with `reached_turn` and no `turned` confirmation that reach `timeout` after the change.
4. **Matched comparison.** For the 73 games that may move, report per game: result, frames, number of BLEND timeout episodes (before and after). No pooled rate across opponents; report per-start.
5. **No regression.** No game won before becomes a draw or loss; the 3 BLEND draws (`T:p04f` seats A and B, `V7-1` seat B) are reported as their own stratum and no outcome is predicted for them (the loop is removed, but the learner may still never sight the rival).
6. **Baselines.** The scripted baselines ran 90 BLEND episodes in these games (baseline-4 18, baseline-weapon 16, baseline-disguise 56), none timed out, 6 finished. Under Option A their finishing path is unchanged, so their hashes should not move; confirm on these 248 games and name any baseline whose hash moves. Keep the pre-change executor as a named comparison opponent.
7. **Disclosure.** Any retrained or re-evaluated number is labelled with the executor version.

Not predicted: whether the shipped policy, which learned under the old executor, behaves the same under the new one (a hypothesis to test by criterion 4, no retraining implied).

## Tests run

```
uv run --frozen --all-extras pytest -q -rfs
```

Run on the committed tree dd922c4 (before this line was added, report-only change):

```
3376 passed, 33 skipped, 6 xfailed, 21 warnings in 525.34s (0:08:45)
```

Skips include `tests/test_web_build.py:122` (PIL not installed).

## Paths

- `docs/final/orchestration/reports/ML-SD1-3-ml-agent.md`
- `docs/final/orchestration/reports/sd13/` (scripts, `sd13_episodes.json` 1.4 MB, `*.out`, excerpts)

## Findings

- [minor] SD-1 4.3 and the backlog said the leg "is blocked at once so it turns, and the policy picks BLEND again" and that "why the leg is blocked is unverified". Corrected: blocking is by design and finishes 1,179 legs; the failure is the turn phase not seeing its own turn (section 0).
- [minor] The SD-1 count "1,645 decisions with `BLEND:timeout`" counts decision rows with the failed status (the timeout row and the waits after it); this report counts episodes (518) and decisions inside them (21,238). Different units, not a conflict.
- [observation] `agents/macros.py` `_expand`: the BLEND `stuck` rule cannot fire in the loop because the facing in `sig` flips each decision. Not changed.

## Unresolved

Whether the shipped policy depends on the looping BLEND (hypothesis). Whether removing the loop changes the 3 BLEND draws (unpredicted).

## Requested next action

QA: reproduce sections 2 and 4. Orchestrator: carry section 6 (Options 0 and A and criteria) to Saad; no macro change is made or asked for here.

## Student decision required

No.
