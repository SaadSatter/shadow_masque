# T28 retraining: final proposal after preparation (T28-prep Step B)

Author: Tech Lead worker. Base: `eval/T28-prep-dist` at 2029fff. Decisions applied: #164 to #169,
#172, #174 to #176. **Nothing here starts training (#172).** No training, no smoke, no H6 run, no
paid call; no H7 or validation start was generated or sealed. This file adds to
`T28-retrain.md`@0e63b4a (still the long argument) and to `T28-start-distribution.md`@2029fff; where
they differ, this file and PROTOCOL.md 3.2 win. Step C (Evaluation Specialist) reviews it.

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

## 5. For Saad: what happens if you approve a run

**Preconditions, in order** (each is a separate step; none is done):
1. You approve the encoder diff (`T28-retrain.md` section 1, including `view_left` / `view_top` as
   inputs) under CQ-1. A Tech Lead task applies it with its tests (`tests/test_t28prep_encoder_view.py`
   already guards the one allowed read).
2. Step C review READY FOR SAAD, then your explicit training approval (#172).
3. The Evaluation Specialist generates H7 and batch (b) with `real_generate`, seals H7 (hash in
   `evaluation/manifest.py`, PROTOCOL.md and a note, one commit), all before the training command.
4. `git log` shows the seal commit earlier than the training start commit.

**Exact command** (from the repository root, on the experiment line, after the above):

```
uv run --frozen --extra play --extra train python -m tools.rl.train \
  --out tools/rl/logs/scroll-run-1 --seed 0 --seconds 5100 --workers 2
```

**Compute budget.** One arm, from scratch (#164). Wall-clock cap 5,100 s (85 minutes) on a laptop,
2 workers; the run stops at the cap (`stopped: time_cap`) and exports the last weights, not a
score-picked checkpoint. Steps: an estimate of 0.5 to 1.5 million macro decisions, not measured on a
training run; ledge starts lengthen episodes and the real step rate is unknown (the first logged
updates show `elapsed_s`). The final pure-Python check adds about 128 full-length games after the
cap. API cost: **$0**, no keys, no provider, no `--live`.

**Acceptance criteria** (PROTOCOL.md 3.2 and `T28-retrain.md` section 7, with criterion 3 as corrected):
1. Integrity: `policy_errors` 0 throughout and in the final check; no `weights.failed.json`;
   pure-Python and numpy parity on at least 150 observations; deterministic for a fixed seed; no
   hidden-information test fails.
2. Screening on validation (not a claim): D1 (sight reading), B2, I3, F5 on `tuning.json` and
   `tuning_ledge.json`, and the 16 validation duels of batch (b).
3. H7, once, for the one arm: wins minus losses not below baseline-4's own on the same starts,
   draws as half a win in the interval, reported by stratum, baseline mirror run after the seal in
   the same CLI call. A tie is not "the rival works". Claim: unseen starting configurations on a
   known, fixed map.
4. Behaviour: QA reviews a recorded sample for walking into the next guard, fleeing past an edge,
   and a policy that waits; WAIT share and fallbacks are reported.
5. Time: `summary.json` with commit, SHA-256 and wall seconds, recorded in `RL_POLICY.md`.

**Rollback.** The shipped rival on `main` (`agents/rl/weights/ppo-run-1.json`, SHA-256
`80e4a110...5aba4c`) and `agents/rl/**` on `main` are not touched. New weights get a new name
(`agents/rl/weights/ppo-scroll-run-1.json`) and live only on the experiment line. Do not ship them
if any of: a policy error, parity failure, divergence or crash; the run does not reach its cap;
criterion 2 or 3 fails; QA finds a leak or an out-of-observation read; H7 was read before the seal
or the seal does not precede the run. One run, no second try on H7; a failed run is reported and
kept; a second run needs a new decision from you.

## 6. Open items and honest limits

- Needs you: the encoder diff (precondition 1); whether the cost of two lost pool cells and 19 (not
  21) disjoint pairs is acceptable (the rule still has room for 16).
- The movement graph that defines "strong" is the baseline's room model, not the engine. Every
  training pair was loaded in the real engine (both seats, both orders, 120 frames, no policy error),
  which is the only engine evidence; trap and guard-sight interactions on routes are unchecked.
- I3 ledge decoys sit on the same floor as the subject, 2 to 3 columns away, by my rule; the
  scenarios were checked to load and run 90 frames with their monitors, not for difficulty.
- The 5-column-era D1 result rows were scored by the #59 room reading; they are history and are not
  re-scored.
