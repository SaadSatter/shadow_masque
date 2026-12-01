# T28 retraining: final proposal after preparation (T28-prep Step B)

Author: Tech Lead worker. Base: `eval/T28-prep-dist` at 2029fff. Decisions applied: #164 to #169,
#172, #174 to #176. **Nothing here starts training (#172).** No training, no smoke, no H6 run, no
paid call; no H7 or validation start was generated or sealed. This file adds to
`T28-retrain.md`@0e63b4a (still the long argument) and to `T28-start-distribution.md`@2029fff; where
they differ, this file and PROTOCOL.md 3.2 win. Step C (Evaluation Specialist) reviews it.

**Amended in T41 (2026-12-01, decisions #179 to #183):** section 5 is rewritten (final command,
budget, completion definitions, criteria, rollback); section 6 lists what changed. The encoder diff is
now implemented; the rest of this file is as Step B wrote it.

## 1. What H7 measures (stated plainly)

H7 measures **generalisation to unseen starting configurations (start pairs and guard layouts) on a
known, fixed map**. It does not measure generalisation to new maps. The policy may learn the one
arena's layout (it will, if the `view_left` / `view_top` inputs are approved). The pool is about 95 %
ledge cells, so H7 is reported by stratum and makes no ground-floor claim. Cell-disjoint is not
neighbourhood-unrelated: 83 of 83 pool cells share a room and floor with some training cell; the S2
keep-out (#175) removes the cells one column from a training cell.

## 2. The five step-0 corrections (Gate 2 review 263ed10)

| # | Correction | Where it is now |
| --- | --- | --- |
| 1 | Guard spans lie in one room (46 of 236 candidate spans straddled two) | PROTOCOL.md 3.2 rule 3; `post_candidates` in `tools/eval/h7_rule.py`; test `test_generate_post_candidates_never_straddle_two_rooms` |
| 2 | Floor test named | `evaluation.spec._floor_ok`, PROTOCOL.md 3.2 "Definitions" |
| 3 | Criterion 3 wording | `T28-retrain.md` section 7, item 3: "both seat orders" dropped (no defined reference in a mirror); draws count as half a win in the Wilson interval; the baseline mirror runs after the seal in the same CLI call |
| 4 | H7 against batch (b) | H7 first, from the full pool; batch (b) over what is left; H7 alone gives the same eight starts (test) |
| 5 | Encoder reads `view` only from `obs["view"]` | `tests/test_t28prep_encoder_view.py`. **The encoder change does not exist on this branch** (it needs Saad's approval, CQ-1), so the test passes today because no `view` read exists; it asserts no hidden source is named, no `.view` attribute, and that any future `"view"` read is `obs["view"]`. It must pass before the seal |

## 3. What changed in code (no run)

- `tools/rl/env.py`: `TRAIN_STARTS` (16 pairs), `TRAIN_WEIGHTS`, `TRAIN_IDS`, `TRAIN_COMBOS` (96 entries;
  `COMBOS` keeps its old 32 because existing tests pin it) loaded from `evaluation/t28prepdist/train_distribution.json`; the 8 old ground pairs come
  first; `TUNING_STARTS` (8) keeps its meaning, so no existing test changed. `tools/rl/train.py`
  reads `env.TRAIN_STARTS` and `TRAIN_COMBOS`. The final pure-Python check plays each distinct combo once per seed;
  its default seeds went from 4 to 2 so its cost stays 128 episodes (64 distinct combos x 2; it was
  32 x 4). Training keeps the default two guard posts (#176).
- `evaluation/monitors.py`, `evaluation/spec.py`: D1 reading `on_screen="sight"` (#168), the engine's
  4-column, 1-row rule on world cells, with a parity test against `Duel.sees_figure`. The evaluator's
  `make_monitor` uses it for every D1 start. The bare monitor class keeps the #59 room reading
  as its default because existing tests build D1 states under that reading and may not be edited
  without Saad. Existing `tuning.json` D1 text still cites #59; the evaluator now scores it with
  #168.
- `tools/eval/h7_rule.py`, PROTOCOL.md 3.2: the rule and the pool counts; `main` prints counts only.
- `evaluation/scenarios/tuning_ledge.json`: eight ledge tuning starts (D1L, B2L, I3L, F5L; two each;
  seat A is the subject; no seat-B mirrors, which is a difference from `tuning.json` and is
  disclosed). Rival cells are the 12 new training cells, except the two I3 decoy cells (2 to 3
  columns from the subject on the same floor; they cost two pool cells). Not yet added to any
  scenario-suite default list: it is a second tuning file.

Pool after all inputs (`python3 tools/eval/h7_rule.py`): 136 floor cells, 54 used, pool 62 (upper 34,
mid 25, ground 3), 19 guaranteed disjoint 9-column pairs against 16 needed (was 21 before the two I3
decoys and the ledge scenarios' cells). The rule fails rather than adjusts if it runs short.

## 4. Consistency check against the final gameplay rules (#152 to #163, #170)

- Training episodes use `VersusEpisode(arena.situation("A"), ...)` and the same `step`/`tick` path as
  play and evaluation: the one scrolling-line engine (world, 10 x 3 window, 4-column figure sight
  #157, guard sight 4 #161). Time limit 3,600 frames, 6-frame cadence, the macro vocabulary and
  legal-action mask are unchanged (#5, #23, #24).
- The opponent is baseline-4 (path margin 1) or an earlier snapshot, 50/50 (#167); evaluation is
  against baseline-4 (path margin 1) only.
- #170 (human trap key) adds a keyboard binding that maps to the same RIG_TRAP input the macro
  expands to; it changes no RIG rule, count (4 per rival, one-shot) or observation, so training and
  the held-out protocols are unaffected. T38 is not on this base; I could not check its code.
- The held-out protocol (3.2) uses the same engine commit it is sealed on and freezes the engine,
  baseline and encoder between seal and run.
- **Not consistent yet, and not mine to change:** the encoder still carries `SIGHT = 5` and room
  counters; training on it would teach stale inputs (`T28-retrain.md` section 1). Approval of the
  encoder diff is a precondition to training, below.

## 5. For Saad: what happens if you approve a run (rewritten in T41, decisions #179 to #183)

**Status of the preconditions.**
1. Encoder diff (#179): **done in T41**, awaiting QA and Gate 2. `SIGHT = 4`, `FIG_RANGE = 4`, tracks in
   world coordinates, `view_left` / `view_top` in place of `rooms_seen` / `in_room`, 251 features,
   action interface unchanged. Position is read only from `obs["view"]`. The shipped `ppo-run-1.json`
   is untouched; on this line it loads with a `UserWarning` and `encoder_valid = False`.
2. H7 margin (#180): accepted (62-cell pool, 19 disjoint pairs for 16 needed); the rule still fails
   rather than relaxes.
3. Frozen H7 decision rule (#182): PROTOCOL.md 3.3 and `evaluation/h7_decision.py`, test-checked.
4. **Not done, and not authorised (#182, #183):** sealing H7 and batch (b) (T42), then your explicit
   word for step 3, the run. Nothing is generated, sealed or trained before that.

**Exact command** (from the repository root, on the experiment line, after the seal commit):

```
uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-1 --seed 0 --seconds 5100 --workers 2
```

This is decision #183's configuration: seed 0, two workers, 5,100-second wall-clock budget, no API
call, the approved 50/50 mix (baseline-4 or an earlier snapshot, `snapshot_prob = 0.5`), one arm from
scratch (#164). No additional attempt without your approval.

**Budget.** Wall-clock cap 5,100 s (85 minutes) on a laptop, 2 workers. Steps: an estimate of 0.5 to
1.5 million macro decisions, not measured on a training run (ledge starts lengthen episodes; the
first logged updates show `elapsed_s`). The final pure-Python check adds about 128 full-length games
after the loop. API cost: **$0**, no keys, no provider, no `--live`.

### 5.1 Cap, minimum useful progress, successful completion (decision #183)

Three different things. Defined here, before any run; implemented read-only in
`tools/rl/completion.py` (`python -m tools.rl.completion tools/rl/logs/scroll-run-1`), which reads
`summary.json` and `log.jsonl` and changes nothing.

```
COMPLETION_WALL_CAP_SECONDS = 5100
COMPLETION_MIN_UPDATES = 100
COMPLETION_MIN_STEPS = 50000
COMPLETION_SIGNAL_WINDOW = 20
```

- **Wall-clock cap: 5,100 s.** A ceiling, not a target. The loop checks it between updates, so a run
  may overshoot it by one update plus the final check. Reaching it is a normal stop, not a failure.
- **Minimum useful progress** (a floor on what was done, not on how strong the policy is):
  at least 100 PPO updates (1,600 episodes), at least 50,000 macro decisions, and a learning signal
  in the logs: the mean `train_win_rate_vs_baseline` over the last 20 updates is greater than over
  the first 20 (updates that played no baseline episode are ignored). The numbers are my proposal,
  about a tenth of the estimated 0.5 to 1.5 million decisions; they are fixed here and frozen with
  the seal.
- **Successful completion** = the integrity checks pass **and** the floor is met, whether the run
  stopped at the cap (`stopped: time_cap`) or ended normally before it (`stopped:
  max_iters`; the final command sets no `max_iters`, so the cap is the usual stop, and the record
  exists so that an earlier ordinary end is classed correctly). A normal end before the cap is not a
  failure if the floor is met. Integrity: stop reason is one of those two, `policy_errors` is 0 in
  every logged update and in the summary, weights were exported and are not `weights.failed.json`,
  the pure-Python final check passed, and every logged number is finite. Parity of numpy and
  pure-Python outputs on at least 150 observations stays a separate test (criterion 1).
- A crash, a policy error, a failed final check, or a missed floor is **not** a successful completion:
  report it as it is and keep it as a result; a second run needs a new decision from you.
- The trainer's `summary.json` already records which stop reason occurred, in its `stopped` field
  (`time_cap`, `max_iters`, `policy_error`, or `final_check_policy_error` when the final check
  fails). T41 left `tools/rl/train.py` as it was: a Gate 1 test pins the summary's key set, and the
  field already answers the question. The cap itself is `total_seconds` in `config.json`;
  `tools/rl/completion.py` reads both.

**Acceptance criteria** (PROTOCOL.md 3.2 and 3.3; `T28-retrain.md` section 7):
1. Integrity: as above, plus pure-Python and numpy parity on at least 150 observations, determinism
   for a fixed seed, and no hidden-information test failing (the encoder tests of T41 included).
2. Screening on validation (not a claim): D1 (sight reading, #168), B2, I3, F5 on `tuning.json` and
   `tuning_ledge.json`, and the 16 validation duels of batch (b). Screening limitation (#181): the
   eight ledge scenarios have **no seat-B ledge mirrors**, so seat-B behaviour on ledges is not
   screened; both seat orders are kept in H7.
3. H7, once, for the one arm: the **frozen rule of PROTOCOL.md 3.3** (FAIL, ACCEPT, INCONCLUSIVE; 8
   independent starts, 16 total games, matched baseline-4 reference in the same CLI call, strata only
   at 4 or more starts). ACCEPT does not establish statistical superiority over the baseline. Claim:
   unseen starting configurations on a known, fixed map. The one sentence for an ACCEPT:
   "not collapsing relative to baseline-4 on 8 unseen start configurations of the known map".
   Never "beats", "navigates" or "reads the screen" (the policy sees `view_left` and `view_top` on a
   fixed map, so it can learn the map by position), and never generalisation to other maps.
4. Behaviour: QA reviews a recorded sample for walking into the next guard, fleeing past an edge,
   and a policy that waits; WAIT share and fallbacks are reported (a draws-only result passes the
   H7 arithmetic, so this check is what catches it).
5. Time: `summary.json` with commit, SHA-256, stop reason and wall seconds, recorded in
   `RL_POLICY.md`.

**Rollback.** The shipped rival on `main` (`agents/rl/weights/ppo-run-1.json`, SHA-256
`80e4a110...5aba4c`) and `agents/rl/**` on `main` are not touched. New weights get a new name
(`agents/rl/weights/ppo-scroll-run-1.json`) and live only on the experiment line. Do not ship them
if any of: a policy error, parity failure, divergence or crash; the run is not a successful
completion (5.1); criterion 2 fails or H7 is FAIL; QA finds a leak or an out-of-observation read;
H7 was read before the seal or the seal does not precede the run. INCONCLUSIVE is reported as
inconclusive; whether to ship on it is your decision, not this rule's. One run, no second try on H7; a failed run is reported and
kept; a second run needs a new decision from you.

## 6. Open items and honest limits

- Settled by you in this task: the encoder diff (#179), the 19-pair margin (#180), no seat-B ledge
  mirrors (#181, a screening limitation), the H7 criteria to be frozen before the seal (#182).
  Still needs you: the numbers I propose in PROTOCOL.md 3.3 (the 0.5 and 0.25 Wilson bounds, 4 starts
  per stratum) and in 5.1 (100 updates, 50,000 decisions, a 20-update window), which freeze at the
  seal, and the explicit go for step 3.
- The encoder keeps its tracks in world rows as well as world columns (the proposal said columns
  only): the window also scrolls vertically, and a row in window coordinates would break the track
  the same way. Reads are still only `obs["view"]["left"]` and `["top"]`.
- Reuse of the old weights is blocked by a warning and a flag, not a refusal: the shipped file must
  still load for the history rows and for tests that run it.
- One existing test, `tests/test_rl_encoder.py::test_encoder_reads_only_what_a_human_sees`, now fails:
  its allow-list of observation keys (`SHOWN_TOP`) lacks `"view"`, which decision #179 makes a
  legitimate read. It needs a one-word edit (see the T41 report); I did not make it (no existing-test
  edits).
- The movement graph that defines "strong" is the baseline's room model, not the engine. Every
  training pair was loaded in the real engine (both seats, both orders, 120 frames, no policy error),
  which is the only engine evidence; trap and guard-sight interactions on routes are unchecked.
- I3 ledge decoys sit on the same floor as the subject, 2 to 3 columns away, by my rule; the
  scenarios were checked to load and run 90 frames with their monitors, not for difficulty.
- The 5-column-era D1 result rows were scored by the #59 room reading; they are history and are not
  re-scored.
