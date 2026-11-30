# T28 retraining proposal (prepared, not executed)

Author: Tech Lead worker, task T28-fix4, item 5. Base: `experiment/scroll` at d35c2ca plus
the T28-fix4 commits. Decision #163: no training, no weights, no paid calls. Nothing here
changes a number Saad has approved. Every value marked **(proposed)** is for Saad to accept,
change or refuse, and the Evaluation Specialist reviews the split and criteria at Gate 2.

## 0. Where things stand

- The shipped rival is `agents/rl/weights/ppo-run-1.json`, SHA-256
  `80e4a1100fddbdbbb8a4504fc8f7a2aa1b6d8a28bb4b053519634d742b5aba4c` (one-room engine, 1,487,955
  steps, 25,088 episodes, 4812.6 s on 2 workers, `RL_POLICY.md`). It stays on `main`, untouched.
- On the scrolling line it is marked not valid (decision #156): it still loads and runs (the
  feature vector is the same size), but it was trained on a different game view. No claim about
  it holds here.
- The scripted baseline now assumes guard sight 4 (T28-fix4, `SIGHT = 4`). The PPO encoder still
  carries `SIGHT = 5` in `agents/rl/encoder.py`. I did not change it (it feeds the shipped rival's
  `noreact` feature, and the brief names only the baseline files). It is in the diff below.

## 1. Observation and action interface changes

### Action interface: none

The macro vocabulary (BLEND, DISGUISE, WAIT, FOLLOW, STRIKE, FLEE, CLIMB, SEARCH, RIG_TRAP) and the
9-slot mask stay as they are (#23). Output size 9, so the policy file format and the pure-Python
loader are unchanged.

### Observation seen by the encoder

The seat's observation already carries what changed (`view`, a 10 x 3 window, figures within 4
columns and 1 row, flying swords on the figure rule). The encoder was not updated for it. Exact
diff against `agents/rl/encoder.py` at d35c2ca (**proposed; changes what the learner sees, so it
needs Saad's approval under CQ-1 before any run**):

```diff
-SIGHT = 5                         # a guard sees 5 cells (R-V14, a published rule)
+SIGHT = 4                         # a guard sees 4 cells (R-V14 on the scrolling line, #161)
+FIG_RANGE = 4                     # every figure is visible within 4 columns (R-V43, #157)
+WORLD_COLS, WORLD_ROWS = 30, 6    # the world grid (R-V37); a fixed code constant, never read from obs

 # _names()
-    n += ["last_running", "last_done", "last_failed", "rooms_seen", "in_room"]
+    n += ["last_running", "last_done", "last_failed", "view_left", "view_top"]

 # _Track and Encoder.update: keep a track in WORLD columns so a scroll does not break it
-    room: str | None = None
-    in_room: int = 0
-    rooms: set
-        label = obs["room"]
-        if label != self.room:
-            self.room, self.in_room, self.tracks = label, 0, []
-            self.rooms.add(label)
-        self.in_room += 1
+        left = obs["view"]["left"]            # absolute window position (R-V42, #154)
+        ... a track stores `left + f["col"]` and is matched on that, so a scrolling window
+        ... no longer resets or breaks the still / no-reaction counters

 # Encoder.features
-    dx / 9.0                       (figure dx)
+    dx / FIG_RANGE                 (a figure is never farther than 4 columns)
-    [min(len(self.rooms), 6) / 6.0, min(self.in_room, ROOM_CAP) / ROOM_CAP]
+    [obs["view"]["left"] / (WORLD_COLS - 1), obs["view"]["top"] / (WORLD_ROWS - 1)]
```

Effects and costs:

- `N_FEATURES` stays 251 (two features swapped for two), so the exported JSON and
  `agents/rl/policy.py` need no format change.
- `edge_left` and `edge_right` now mean "window at the world edge"; kept, no code change.
- `obs["room"]` is no longer read by the encoder. It is still sent and the baseline's room memory
  still uses it; removing it is a separate schema change, not proposed here.
- Adding `view_left` / `view_top` gives the policy its own absolute position, which the seat
  already has (it is in the observation, R-V42). Using fixed world constants bakes the arena's
  size into the policy, as the old policy baked in six room layouts. If Saad prefers a policy
  with no map knowledge, replace the two with constants 0.0 (the size stays 251) and accept a
  weaker SEARCH. Stated so the choice is Saad's.
- Hidden information: unchanged. The encoder reads only the seat's own observation (the
  existing T07 test that the encoder reads no other fields extends to `view`, and a new test
  asserts no `owner`, seed or `_duel` access).

### Why not leave the encoder alone

The shipped weights read `tile_*` (150 features), `me_row`, `me_col`, `edge_*`, figure `dx / 9`
and the room counters. All of these change meaning on the window, so training on the old encoder
would teach on stale inputs (`rooms_seen` rising through the run, tracks reset every scroll).

## 2. Reuse of the existing weights

Loadable, not meaningful. The file has the right shape (251 -> 64 -> 64 -> 9 actor, plus critic),
so a warm start is mechanically possible. Meaning is the problem:

| Input group | Old meaning | New meaning | Reuse |
| --- | --- | --- | --- |
| 150 tile features | the whole room, fixed columns | the 10 x 3 window; the same wall sits at a different column each frame | none |
| `me_col`, `me_row` | position in the room | position in the window (col about 0.44, row about 0.5, almost constant) | none |
| `edge_left/right` | room has a door that way | window at the world edge | none |
| figure `dx / 9`, `dy`, `ahead`, `faces_me` | any figure in the room | figures within 4 and 1 row only | partial |
| status, mask, stance, hearts, disguise | same | same | yes |
| `rooms_seen`, `in_room` | room counters | replaced | none |

The hidden layers learned a room-bounded play style (FLEE ends at a room edge, SEARCH is "find
the exit"). Those habits are exactly what the window breaks.

## 3. Scratch or fine-tune

**Recommendation (proposed): scratch, one 85-minute run, with one pre-registered fine-tune arm
only if there is compute to spare.**

- Scratch is the clean claim: "trained on this engine, against this baseline, with this
  encoder". It matches the course cap (90 min) and the previous run's budget.
- A fine-tune keeps the second hidden layer and the output layer, and zero-initialises the first
  layer's columns for the 150 tile features, `me_*`, `edge_*` and the two swapped features, so
  only the combat and disguise inputs carry over. Reasoning for: the combat reward signal is
  slow to find (the old run needed about 1.5 million steps), and these inputs are unchanged.
  Reasoning against: the second layer was shaped by the old tile and position inputs, the learner
  can lock into room-bounded habits, and it is harder to say what the result tests.
- If both arms run, they are two arms of one pre-registered experiment: same seeds, same
  training starts, same budget; the arm is chosen on the **validation** split alone (section 5),
  never on held-out and never mid-run by score (`checkpoint_chosen_by_score: false` stays).

## 4. Runtime, compute and cost

Measured now on this line, **rollouts only, no learning update, nothing exported**, on one Apple
M4 (10 cores), single process, `tools.rl.env.play_episode` with a random-initialised actor against
the scripted baseline, tuning starts, full-length limit (3,600 frames):

| Measure | Result |
| --- | --- |
| 32 episodes (untrained policy) | 5.42 s, 0.169 s per episode |
| Steps (macro decisions) | 1,403 in all, 43.8 per episode |
| Rollout throughput | about 259 steps per second per process |
| 6 baseline-vs-baseline duels | 0.26 s, about 10,600 engine frames per second incl. both baselines |

All 32 untrained episodes ended before the time limit (a heart count reached 0), so the average
is about 44 macro decisions, not the 600 of a full duel. The old trained run averaged 59 steps
per episode. The measure therefore does not say how long a competent policy's long duels cost;
that is what the first minutes of a real run will show, and the run logs `elapsed_s` per update.

Derived estimates (**estimates, not measurements of a training run**):

- The previous run's throughput was 1,487,955 steps / 4,812.6 s = about 309 steps per second with
  2 workers, including the 4 PPO epochs per update and 8 greedy evaluation episodes per update.
  The T28 report measured the window at about 1.5 times the per-frame cost.
- With the same config (2 workers, 85 minutes, 5,100 s) expect roughly 0.7 to 1.5 million steps
  and 12,000 to 25,000 episodes, ending on the time cap. The lower end is the 1.5x slowdown.
- More workers would shorten a fixed-step run; the machine has 10 cores, but a worker count above
  2 is untested in this repository and I did not measure it. A first smoke of 3 minutes
  (`max_iters`, then discard) would give the real step rate before the full run. Not run now.
- One arm: one 85-minute run, about 5,100 s wall on a laptop. Two arms: sequential 170 minutes, or
  concurrent with half the workers each (not measured).
- **Cost:** no API calls, no keys, no provider. $0 in credits; electricity and a laptop that is
  busy for the run. The game's fallback and the LLM rival are not involved.

## 5. Train, validation and held-out separation

Three disjoint sets of configurations (a configuration is both rival starts plus the guard
layout, as in PROTOCOL.md section 3.1):

| Set | Contents | Who may read it | Use |
| --- | --- | --- | --- |
| Train | `TUNING_STARTS` (8 pairs, 32 combos) and the default arena `STARTS` / `GUARD_POSTS`, as T07 | the trainer | the only rollouts |
| Validation | the 23 tuning scenario starts (D1, B2, I3, F5, with mirrored seat-B starts), kept as they are in `evaluation/scenarios/tuning.json`; a pre-registered extra batch of 8 full-duel starts only if Saad wants a duel-level validation (**proposed**) | anyone, never inside the trainer | monitoring, arm choice, tuning |
| **Held-out H7 (new)** | 8 full-duel starts and 16 guard posts, generated by the PROTOCOL.md section 3.1 rule with the used set `U` and `P` extended by **H6 and every validation start**, so H7 is disjoint from train, validation and H6 | the CLI only, through a hash check | one claim, run once per (weights, engine commit) |

Sealing H7 (**proposed**, for the Evaluation Specialist to carry out; I have not generated it):

1. A new selection tool or an extension of `tools/eval/select_heldout_starts.py` runs the same
   hash-ordered rule with a new tag (`h7x|...`) and the extended `U` and `P`. It reads cell lists
   only, never a policy, a result or a checkpoint.
2. The output is written to `evaluation/heldout/H7.json`, and its SHA-256 is recorded in
   `evaluation/manifest.py`, `docs/final/evaluation/PROTOCOL.md` and a committed note, **in one
   commit that precedes the training command**. The ledger gets no row until the run.
3. A test fails the build if `agents/rl/**` or `tools/rl/**` reads `evaluation/heldout/`
   (this test exists for H6) and if the H7 hash does not match. The training command records
   the commit it started from, and `git log` must show the seal commit earlier.
4. H6 is not reused as the new held-out set. It was claimed once for the old weights on the old
   engine. It may be reported as a second, historical-engine row only.

Leakage notes: the tuning scenario starts are reused as validation, so the training starts must
not equal any of them. `tests/test_rl_fix1_starts.py` already checks this for the eight training
starts; extend it to the extra validation batch. No reward shaping, prompt or hyperparameter is
tuned on held-out results; the only choice (scratch vs fine-tune) is made on validation.

## 6. Evaluation against the 4-column baseline

- Opponent in training and evaluation is the baseline after T28-fix4 (`SIGHT = 4`). Training
  against the old 5-column baseline would train against a different opponent from the one
  reported against.
- Evaluation, as T09: scenario suite D1, B2, I3, F5 on validation starts; the H7 full-duel set
  run once through the CLI (16 duels: 8 starts, both seat orders); baseline-4 against baseline-4
  on the same starts as the reference. Wins, draws and losses per start, Wilson intervals, the
  effective-n caveat (deterministic controllers, mirrored layouts).
- The 5-column baseline results stay as history, in their own files. New results are new files.
- Open scenario definition, not decided here: D1 "on screen" (#59) meant "in the agent's room"; on
  the window it needs a definition (for example "within the figure sight, 4 columns and 1 row").
  That is Saad's call and has to be fixed before the suite runs.

## 7. Acceptance criteria (proposed)

Numbers here are proposals. None changes an approved value.

1. **Integrity:** `policy_errors` 0 in every update and in the final pure-Python check; no
   `weights.failed.json`; pure-Python and numpy outputs match on at least 150 observations
   (the E-2 parity test); the run is deterministic for a fixed seed; no hidden-information test
   fails (new tests on `view` and the encoder).
2. **Competence on validation:** the scenario criteria D1, B2, I3, F5 as written in PROTOCOL.md
   (with the D1 definition from section 6), judged as T09 judged them.
3. **Held-out H7, once:** the trained policy's wins minus losses on H7 is at least the scripted
   baseline-4's on the same starts (a paired comparison), and no start is a loss in both seat
   orders where the baseline wins both. State the effective n; claim "unseen start pairs and
   guard layouts", not "unseen cells".
4. **Behaviour, not only score:** a recorded sample of duels is checked by QA for the failure the
   scripted baseline had on the window (walking into the next guard, flee past the edge) and for a
   policy that waits (WAIT share and fallbacks reported).
5. **Time:** the run stops at the cap (`stopped: time_cap`); a result needs `summary.json` with
   commit, SHA-256 and wall seconds, recorded in `RL_POLICY.md` the way `ppo-run-1` is.

## 8. Rollback conditions

The rival on `main` is not touched at any point: `agents/rl/weights/ppo-run-1.json` and
`agents/rl/**` stay as they are on `main`. New weights get a new name
(`agents/rl/weights/ppo-scroll-run-1.json`), never overwriting the old one.

Roll back (do not ship the new weights; the scroll line keeps the baseline as its labelled rival
or keeps the old policy marked not valid, as now) if any of:

- any `policy_errors`, a failed final check, or a parity failure;
- the run does not finish at its cap (crash, out of memory, divergence: NaNs in the log);
- criterion 2 or 3 fails, or the policy is worse than baseline-4 on validation;
- QA finds a hidden-information leak or an encoder read outside the seat's own observation;
- the held-out set was read, or the seal commit does not precede the run.

One run, no second try on held-out. A failed run is reported and kept as a result; a second
run needs a new decision from Saad (as with the old one).

## 9. What I am asking for

1. Approve or change the encoder diff (section 1), including whether `view_left` / `view_top`
   are allowed as inputs (CQ-1).
2. Scratch only, or scratch plus the fine-tune arm (section 3).
3. Whether to add the extra validation batch (section 5), and the D1 "on screen" definition on the
   window (section 6).
4. The acceptance criteria and rollback list (sections 7 and 8).
5. Then, in order: the Evaluation Specialist seals H7; a smoke run of a few updates to read the
   real step rate; the full run.

Nothing in this document has been run beyond the rollout timing in section 4. No weights were
produced.
