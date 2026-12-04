---
handoff_id: HO-ML-SD1-3-qa
task_id: ML-SD1-3
date: 2026-12-04 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/ML-SD1-3-ml-agent.md@21322d3 (branch ml/ML-SD1-3); docs/final/orchestration/tasks/ML-SD1-3-qa.md (origin/main)
source_branch: gate/ML-SD1-3-qa
source_commit: 21322d3 (scripts and report under reports/sd13-qa/ are in the commit that adds this file)
reviewed_commit: 21322d3
verdict: ACCEPT WITH NOTES
---

# ML-SD1-3: QA report (Gate 1)

Status: done

Checkpoint SHA-256 a6fac3c8...89eb45 recomputed and matched before every run. Greedy, seed 10,000, read-only. No training, no sampled inference, no H7, no paid call. Game time: two full 248-game replays (31 s each), three single-game frame replays, one 3-game before/after probe; under 4 minutes in total.

## Verdict

**ACCEPT WITH NOTES.** Every checked number and the mechanism reproduce. Three notes (population definitions, one counting convention, "demonstrated" label wording). No finding above minor. The report's own recommendation (Option 0 or A, no macro change made) is for Saad, not this gate.

## Acceptance criteria

| # | Criterion (brief) | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Branch is docs/scripts only vs d0c6b86; no macro, gameplay, baseline or policy change | MET | `git diff d0c6b86 21322d3 --name-only` lists only `docs/final/orchestration/...` (14 files); `git diff --stat d0c6b86 21322d3 -- agents pop tools render` is empty. |
| 2 | 248/248 hash identity with SD-1 | MET | Own wrapper (`qa_recount.py`, `MacroExecutor.step` only, no `_do_blend` wrap) over all 248 games: state and trace hashes equal to `sd1_games.json@ef65746`: "hash identical to SD-1: 248 of 248". Run twice. |
| 3 | Turn-phase mechanism at `agents/macros.py:759-764`, read and replayed frame by frame on at least two loop episodes | MET | Code read: 759 `self._phase = "turn"`; 760-763 the turn block (exit only on `effect == "turned"`, else `"LEFT" if pose.facing > 0 else "RIGHT"`); 764 `return WAIT`. (The turn block is 760-763; 759-764 brackets it.) Frame replays from true engine state (`qa_frames.py`, `view.snapshot()` kid facing, plus the seat's own `me.motion`): `T:p04f:A:b4` frames 3084-3132 and `V:V7-1:B:b4` 3288-3318 (outputs in `qa_frames_*.txt`). WAIT complete (`me.motion=(waited,6)`) at 3096; RIGHT issued; facing flips at 3097; at 3102 `me.motion=(None,None)`, `last_result=turned`, facing right -> LEFT; flips back at 3103; repeats every 6 frames. Control: `T:p03l:A:b4` frames 60-96, WAIT at `mf 2` at 84, LEFT issued, at 90 `me.motion=(turned,2)` -> `done leg_done`. |
| 4 | Separator: 1,179 finished legs at WAIT 2 or 4 vs 654 looped at 6 | MET, with a count note (note N1) | Own recount: issue-time WAIT frame for episodes that reach the turn phase: done 1,179 (mf 2: 521, mf 4: 658); timeout 518 all mf 6; replaced at mf 6: 136. 518 + 136 = 654, all mf 6. No overlap in either direction: no finished leg at mf 6, no timeout at mf 2 or 4. |
| 5 | Size: 518 timeout episodes, 73/248 games, 17/80 baseline-4 games, 3 BLEND draws | MET | 518 timeout episodes (all learner seats; 21,238 decisions inside = 518 x 41); 73 of 248 games; baseline-4: 17 of 80 games, 9 of 40 distinct directional starts; the three timeout draws are `T:p04f:A:b4`, `T:p04f:B:b4`, `V:V7-1:B:b4`, each 12 timeouts in 17 BLEND episodes and 2,952 of 3,600 frames in timeout episodes. Scripted seats: 90 BLEND episodes (b4 18, wpn 16, dis 56), 6 finished, 84 replaced, 0 timeouts. (`qa_analyze.out`.) |
| 6 | `last_result.effect == "turned"` 17,895/17,895 | MET (note N2) | 17,895 of 17,895 in the decisions where `_do_blend` ran in the turn phase. Counting the 41st (timeout) decision too, 18,413 of 18,413 post-issue decisions. Consecutive facing flips: 17,895 of 17,895 pairs (own pairing includes the timeout row); the report's 17,377 is the same quantity without that row (17,895 rows minus 518 episodes). |
| 7 | observed / demonstrated / hypothesis labels | MET with note N3 | See below. |
| 8 | No training, no sampled inference, no H7; game time under 10 min | MET | Greedy replays only; none touch `evaluation/heldout/`. |

## Independent check beyond the brief: the cause is the exit test

`qa_optA_probe.py` monkeypatches `_do_blend` inside the script only (no production edit; this is a probe, not a proposal) so the turn phase also ends on `last_result.effect == "turned"`. Output `qa_optA_probe.out`:

- `T:p04f:A:b4` and `V:V7-1:B:b4`: BLEND timeouts 12 -> 0; both still draw (hashes change). So removing the loop alone does not rescue these two games, as the report says (criterion 5 there, "no outcome predicted").
- `T:p03l:A:b4` (no timeout in baseline): state and trace hash identical before and after, as the report's Option A prediction states.

This supports the cause claim by intervention, not only by correlation. Only three games; it does not check the report's full 175-games-identical prediction (that is for the experiment, not this gate).

## Notes (none block)

- **N1 (minor, population).** The report's "1,833 episodes that reached the turn phase" counts episodes in which a turn-phase decision (phase_in `turn`) ran. My count of episodes where the turn input was issued is 2,269: the extra 436 issued the turn at WAIT mf 2 (8) or 4 (428) and were replaced by the policy before the next decision, so they are listed in the report's 784 "replaced in the walk phase" (784 = 348 never issued + 436 issued then replaced). This does not contradict any claim (those 436 are all at mf 2 or 4, the non-loop side), but "replaced in the walk phase" mislabels them: 436 of the 784 had already left the walk phase. Same effect on the mod-3 table, which is restricted to episodes that reached a turn-phase decision; with all learner episodes the remainder-1 row is done 488, replaced 631.
- **N2 (minor, convention).** "Turn-phase decisions inside timeout episodes" 17,895 excludes the 41st decision, on which `_do_blend` is not called (the timeout fires first). Including it the figure is 18,413, still 100 percent `turned`. State the denominator in the report.
- **N3 (minor, label).** Section 0 item 5 and the section 4 headings label the separator "demonstrated". The 1,179/654 split is an observation over 248 replays plus a code reading that explains it; the intervention above is what makes it a demonstration. The report's own conclusion is right; the label was earned by my probe, not by the report's evidence alone. Everything labelled "hypothesis" (policy-side cycle, shipped policy relying on BLEND as idling, 29 percent) was not tested by me and is correctly not claimed. The blocker-type table (section 4) and "29 percent of no-figure picks" were not recounted by me (not in the brief).
- **N4 (observation).** Also checked in the frame replays: `last_result` at the leg_done decision is `waited`, not `turned` (the turn is in progress, `me.motion=(turned,2)`). Option A's `last_result == "turned"` test therefore fires one decision later than the current `motion` test on the finishing path; the report says finishing legs keep their path and the probe confirms the control game is byte-identical, so this is only a caveat for how Option A is worded ("in addition to" is correct).
- **N5 (observation).** The facing in the engine flips at the first frame after the turn input (frames 3097, 3103), while the turn lock lasts 4 frames of `me.motion`. The report's "a turn is 4 frames" refers to the motion, not the facing; consistent.

## Reproduce

From the repository root of this branch (the checkpoint path is hard-coded in `sd1_replay.py`):

```
uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13-qa/qa_recount.py OUT.json   # 31 s
python3 docs/final/orchestration/reports/sd13-qa/qa_analyze.py OUT.json                                           # qa_analyze.out
uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13-qa/qa_frames.py "T:p04f:A:b4" 3084 3132
uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13-qa/qa_optA_probe.py "T:p04f:A:b4" "V:V7-1:B:b4" "T:p03l:A:b4"
```

Independence: my wrapper and episode splitter are new (they use the harness `play()` and `plan()` from `sd13/sd1_replay.py`, a byte copy of the SD-1 harness; I did not use `sd13_trace.py`, `sd13_episodes.py` or the report's analysis scripts). I did not re-run the repository test suite: the diff has no code, and the report's 3,376-passed line is the ML Agent's; I did not verify it.

## Findings

None at blocker or major. N1 to N3 minor (report wording), N4 and N5 observations.

## Student decision required

No.
