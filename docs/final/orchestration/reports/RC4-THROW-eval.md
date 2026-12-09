---
handoff_id: HO-RC4-THROW-eval
task_id: RC4-THROW-eval
date: 2026-12-09
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-THROW-eval.md@4dc3ae7, reports/RC4-THROW-r1-tech-lead.md@bde708a, reports/RC4-THROW-qa.md@7cc6edf (gate/RC4-THROW-qa)
source_branch: gate/RC4-THROW-eval
source_commit: see the commit that adds this file (the receiver records it)
reviewed_commit: bde708ae4d72872bcd041555284714a1157ce0f3
verdict: ACCEPT WITH NOTES
scope: Gate 2 on throw release 4, strip index = frame, display-only epilogue (#289, #290.4); base 25f7f06
next_action: Gate 3 (orchestrator); QA-THROW-1 server forfeit fix runs separately (RC4-THROW-fix)
student_decision_required: no
---

# RC4-THROW-eval: evaluation-specialist report

Status: done. Verdict: **ACCEPT WITH NOTES** (no leak reproduced, no rule change beyond the release frame, TR-2 unchanged; notes below).

No training, no H7, no `--live`, no held-out file read. Load average 8 to 11 throughout. Dev geometry and the
standard tuning set only (`tuning`, `tuning_ledge`, `validation_b`).

## Work completed
Read the brief, both consumed reports, and the code diff `25f7f06..bde708a` (`pop/versus.py`, `pop/display_view.py`,
`render/versus_view.py`, `web/bridge.py`, `server/match.py`, `play.py`). Added independent tests and three evaluation
scripts, ran four measurements (below), and re-ran the existing boundary, PT-1R, r1 and PT-4 eval tests.

## Paths (committed)
- `tests/test_eval_rc4_throw_boundary.py` (9 tests)
- `evaluation/rc4_throw/throw_grid.py` (natural and forced throw grids), `evaluation/rc4_throw/tuning_deltas.py`
  (tuning-set base vs branch), `evaluation/rc4_throw/__init__.py`
- this report. Scratch summaries in `/tmp/rc4eval/` (not committed; numbers below are from them).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | No display-only key reaches an AI observation, encoder input, legal list or live wire seat_view; epilogue exposes nothing hidden | Met | Section "Leak findings" |
| 2 | Targeted throws that actually happen, base vs branch, both seats, seeds | Met | Section "Throw scenarios" (2,160 natural + 1,120 forced runs per release) |
| 3 | TR-2 hash, loads, no fallbacks, tuning-set deltas | Met | Section "TR-2 and tuning set" |
| 4 | What TR-3 must learn; what TR-2 needs first | Met | Section "TR-3" |

## Leak findings
None found. Probed (each independent of QA's four tests, which I also re-ran):
- **Whole games, real controllers**: weapon-spk2 and weapon-spk4 against TR-2 and against Baseline-4, one decision per 6
  frames, 4 games; every `observe(seat)` and `legal_actions(seat)` copy of both seats scanned recursively for
  `death_age, epilogue, impacts, died_at, epilogue_done`: none; every observation key is inside `V.OBSERVATION_KEYS`.
  A guard test confirms the probe game contains a real THROW (else the scan would be empty of meaning).
- **Encoder input**: twin duels, one with its `impacts`/`died_at`/`epilogue` poisoned every tick; the encoder's track state
  and the outcome are identical tick for tick over 400 frames. `agents/rl/encoder.py` reads `obs["swords"]`
  (nearest sword, flying flag, dx, dy), and `observe()` builds `swords` without the display-only impact swords
  (the extra "sword that met a body" entries are added only in `display_observation`). The AI therefore sees no
  impact artefact.
- **Epilogue is frozen**: after the end, `EPILOGUE_TICKS + 5` calls of `epilogue_tick()` leave `observe()` and
  `legal_actions()` of both seats, `outcome()` and `_duel.snapshot()` byte-identical (JSON compared); `epilogue_done` becomes true.
- **What the epilogue shows a seat**: the display record after the end differs from the record at the end only by
  `death_age` on figures (plus motion frames and impact swords); no new top-level key; no identity, trap ownership, hearts
  or room data. The other rival's `death_age` can appear on its figure after the end (game over; the same figure
  rule as before).
- **Online wire**: Match, 4 live ticks then the kill then 12 epilogue ticks, every message to both seats: no display key
  during live play; after the end the only addition is `death_age`; `STATE_FIELDS` still copies only the seat's own payload fields.
Not probed: browser JS and `play.py` (no display), `death_age` on a disguised rival after the end beyond the
figure rule (moot, the result text names the winner). I did not mutate the engine to prove the tests fail on a leak.

## Throw scenarios (item 2)
Harness: `evaluation/rc4_throw/throw_grid.py`, real `VersusRunner`, pre-armed duel, arena geometry. "rel3" runs the branch
code with `THROW_RELEASE` patched to 3 (the only rule difference in `pop/versus.py`; the rest of the diff is display state),
"rel4" is the branch as shipped. The tuning-set comparison below uses real base code and agrees with this patch approach.

**A. Natural throws** (legacy and weapon bots decide for themselves): thrower in {weapon, weapon-spk1..4, TR-2} x target
{wait, Baseline-4, TR-2} x 10 geometries (short 2 to 6, cross-room 3, 5, 7, far, spikes between) x seat A/B x
target hearts 1/3 x 3 seeds = 2,160 runs per release.
- Throws: rel3 220, rel4 220 (each of the 5 weapon bots 44; TR-2 0). Hits (target loses a heart): 95 and 95. Contact incl.
  deflect: 95 and 95. Throws by the target: 0.
- Where throws happen: `short5` 95 (30 hit), `short6` 60 (0 hit), `cross7` 60 (cross-room, 60 hit), `spikes` 5 (5 hit). None
  at distance 2 to 4, none on cross 3/5/far (the bots close in and lunge, or the target is outside the thrower's window).
  Victims: Baseline-4 40 throws (35 hit); TR-2 180 throws (60 hit, all in `cross7`); the stand-in `wait` target 0 throws (the bots walk up).
- Thrower result (rel3 and rel4 identical): 1,732 won, 201 lost, 227 draw/timeout. 65 of 2,160 run pairs differ, all of them
  runs with a throw and all by a few frames or hearts only (same winner). Real runner stats: 0 fallbacks, 0 errors, 0 timeouts in all
  4,320 games; 227 per release reach the 900-frame cap (reported, not dropped).
- TR-2 as thrower: 0 throws.

**B. Forced throws** (test fixture `ForcedThrower`, throws once after 0 to 3 decisions; not a product bot): 10 geometries
(short 2, 3, 4, 5, 6; cross-room 3, 5, 7, far; spikes) x 7 targets (wait, Baseline-4, weapon-spk1..4, TR-2) x seat A/B x
target hearts 1/3 x 4 delays = 1,120 runs per release; every run has exactly one throw.

| outcome of the throw | rel3 (base rule) | rel4 (branch) |
| --- | --- | --- |
| hit (target loses a heart) | 340 | 340 |
| contact, no hit (deflected: armed target, same stance, facing; or invulnerable) | 676 | 588 |
| no contact (target moved, out of reach, wall, gate, spikes) | 104 | 192 |
| hit on a 1-heart target: target dead | 270 of 270 | 270 of 270 |
| hit on a 3-heart target (non-fatal first hit) | 70 | 70 |

- Hit/miss flips between releases for the same start and delay: **0 of 1,120**. What moved is deflections that became
  no-contact (88): with the release one frame later the target has one more tick to move before the blade arrives. That is the
  expected, small defender-side effect of #289, not a defect.
- Seat swap: A and B thrower identical (170 hits of 560 each; fatal 142/142; non-fatal 28/28 at rel4).
- Cross-room: hits and fatal and non-fatal outcomes occur (cross 3, 5, far); `cross7` is mostly out of reach when forced
  (10 fatal, 2 non-fatal of 112) yet 60 of 60 natural throws there hit TR-2.
- Stationary armed target (`wait`) deflects all 160 throws in both releases (same stance and facing); legacy targets and
  TR-2 take the hits.
- Time from THROW input to impact: rel3 3 to 7 frames (plus a few late hits at 57 to 69), rel4 4 to 8, i.e. +1 frame as designed.
- Real runner stats: 0 fallbacks, 0 errors, 0 timeouts; 292 (rel4) and 296 (rel3) runs ended at the 900-frame cap, reported, none dropped.
- Spikes between thrower and target: 14 fatal and 2 non-fatal hits, 96 no-hit at either release; the blade crosses the
  spike cell and spikes do not stop it, consistent with the r1 spike test.
Confound: the forced fixture throws regardless of range and stance, so hit rates here are about geometry, not bot skill.
Deterministic bots: 533 of 720 natural-grid cells vary with the seed, so the seeds are not duplicates.

## TR-2 and tuning set (item 3)
- Weights SHA-256 computed from the file on both checkouts: `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`
  (base 25f7f06 and branch bde708a). `git diff 25f7f06..bde708a --name-only` touches nothing under `agents/`, `tools/rl`, or weights.
- Real base worktree vs real branch, seed 0, every dev start of `tuning`, `tuning_ledge`, `validation_b`, both seats, stand-in
  and Baseline-4 opponents (156 runs per bot; 780 per side):

| bot | base W/L/D | branch W/L/D | identical outcome+frames | throws base->branch |
| --- | --- | --- | --- | --- |
| TR-2 | 80/52/24 | 80/52/24 | 156/156 (final snapshot hashes too) | 0 -> 0 |
| weapon-spk1 | 91/33/32 | 90/34/32 | 152/156 | 22 -> 22 |
| weapon-spk2 | 85/29/42 | 85/29/42 | 150/156 | 21 -> 21 |
| weapon-spk3 | 84/31/41 | 83/32/41 | 152/156 | 19 -> 19 |
| weapon-spk4 | 90/39/27 | 89/40/27 | 152/156 | 19 -> 19 |

  W/L/D is from the bot's seat; the first number is wins. TR-2: 0 fallbacks, loads by hash, no errors.
- Differing runs: 4 to 6 per spk bot, all with one throw. The only result flip is `tuning_ledge B2La` (seat A, Baseline-4)
  for spk1, spk3, spk4 (win at frame 378/777 becomes a loss at 273) and spk2 (loss 345 becomes loss 273); the others shift
  by 1 to 2 frames with the same winner. This agrees with QA's patched measurement (same three bots lose one win each).
- This is dev starts, one seed: not a strength claim and not H7.
- TR-2 identical on all 156 runs is expected rather than evidence of safety: TR-2 has no way to throw (next section).

## TR-3: what it must learn (item 4)
1. **TR-2 cannot throw by construction.** The macro vocabulary is `BLEND, DISGUISE, WAIT, FOLLOW, STRIKE, FLEE, CLIMB,
   SEARCH` (`agents/macros.py:35`); the stock executor never emits THROW (zero occurrences of THROW in `agents/macros.py`,
   `agents/rl/*.py`). Only the scripted weapon executor throws. So "TR-3 learns to throw" is impossible with the present
   interface; it needs a macro or a primitive that issues THROW. That is a macro-vocabulary change, owner approval
   (CQ-1), and an encoder/mask change, which is not mine to make.
2. **TR-2 can only react to an incoming blade through the observation, not through a dedicated reaction.** The encoder
   gives the nearest sword (flying flag, dx, dy) and `FLEE`/`STRIKE` are generic. Natural play: 60 of 180 throws at TR-2 hit it, all of them
   the 60 `cross7` throws (a sustained approach it does not answer); forced: 60 of 160 hit TR-2 against 56 of 160 for each scripted
   target. TR-2 takes a blade about as often as the scripted bots; the natural number is dominated by one geometry.
3. **The new timing is one frame slower.** A throw now takes 4 frames to leave, so a defender that steps or changes stance
   inside that window avoids it (88 more no-contact outcomes). Any TR-3 reward or opponent mix that includes throwers
   was tuned (if at all) against release 3; spk1/3/4 changed outcomes on one start under release 4.
4. **Before TR-3:** (a) decide whether the AI should throw at all (vocabulary approval); (b) if opponents in the training mix
   include weapon-spk bots, note they now behave slightly differently on `B2La`; the training start set is unchanged;
   (c) the only evidence TR-2 meets throws as a target is natural play against the weapon bots (180 throws, essentially one geometry), too thin to
   claim anything; a dedicated "thrown-at" scenario family with a fixed seed and a defender-success metric would let
   TR-3 be compared fairly. I did not add one to the frozen suite.

## Baseline fairness
Unchanged: spk and weapon bots use the same observation and macros plus the scripted throw rule (3 to 6 cells, same row,
not on the last heart). Release 4 gives them no new information. They throw 19 to 22 times on the dev starts (156 runs each); TR-2 can
throw 0 times. That asymmetry (the scripted baseline has a THROW the policy lacks) predates this change and should be
disclosed in `MACROS.md` if it is not already.

## Reward and training method
Not touched; no training. No reward or shaping change. The throw timing is part of the environment, so any checkpoint
trained before this change was trained at release 3; TR-2 (scroll-run-3) is therefore stale relative to the engine by one throw frame.

## Checkpoint reproducibility
Hash verified (above). No weights, summary or trainer change on the branch.

## Train / held-out separation
Held-out and H7 files not read by anything I ran (scripts use `FILES = tuning, tuning_ledge, validation_b` and arena geometry). The
branch does not touch `tools/rl` or `evaluation/heldout`.

## Evaluation validity and confounds
Dev starts, one seed for the tuning set, 3 seeds for the grids, deterministic scripted bots, nearest-figure targeting; forced
throws are a fixture. No Wilson intervals: these are exact counts on deterministic scenarios (0 of 1,120 flips), not a sample estimating a rate. The
rel3 grid is a runtime patch on the branch code, cross-checked against real base code on the tuning set (agrees with QA's
patch result and mine).

## Local inference performance
Not re-measured (measured: none). The change adds display-only counter increments after the end; no inference path touched.
TR-2 ran 3,000+ games across both checkouts in this session without an error or fallback; no latency figure claimed.

## Replay and fallback
No replay change: the epilogue is outside the snapshot and the trace (`snapshot` JSON unchanged by 15 epilogue ticks, `outcome()`
unchanged). Fallbacks: 0 in every run (runner `seats[...]["fallbacks"]`, read for the tuning set and for both grids). No run aborted.
`runner_terminal` = `max_frames` only where I set a 900-frame cap in the grids.

## Training-run readiness
Not applicable to this task. For TR-3: not ready until the throw-vocabulary question (CQ-1) is decided; TR-2 weights unchanged and valid under
the new rule for non-throw play (156/156 identical).

## Findings
- [note] Natural throws occur only in `short5`, `short6`, `cross7` and `spikes`; `cross7` (60) is the only natural cross-room throw. The
  forced grid covers every geometry.
- [note] QA-THROW-1 (server forfeit in the epilogue window) is out of scope here and is open as RC4-THROW-fix.
- [note] `VERSUS_REPIN` needs a combined re-pin with RC4-DK-r1 at integration (QA flagged).
- [note] One test-hygiene point: the "fatal" label in my forced grid summary is "target hearts 0 at the end"; I count "hit on a 1-heart
  target -> dead" separately (270/270).

## Known limitations
No browser, no `play.py`, no art review, no mutation test of my own probes, no H7, no latency measurement, one seed on the tuning set.

## Unresolved findings
None blocking. QA-THROW-1 stays with the Bug Fix Agent.

## Requested next action
Orchestrator: Gate 3 on bde708a with the notes above; merge only after QA-THROW-1 is fixed and the combined `VERSUS_REPIN` with RC4-DK-r1 is set.

## Student decision required
None.
