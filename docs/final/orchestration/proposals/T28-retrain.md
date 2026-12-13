# T28 retraining proposal (prepared, not executed)

**Superseded in part by `T28-prep-final.md` (T28-prep Step B, 2026-11-30): the rule is now PROTOCOL.md 3.2; section 5.2 below is kept as history. T41 (2026-12-01): the encoder diff of section 1 is applied (decision #179) and criterion 3 below is the frozen rule of PROTOCOL.md 3.3 (decision #182).**

**Amended 2026-11-30 (T28-fix4-prop)** after the Gate 2 review (`reports/T28-fix4-eval.md`@31522d7,
"Retrain proposal"). Changes: a written H7 selection rule for the 30 x 6 world (section 5.2);
validation split from the claim and a mandatory full-duel batch if two arms run (sections 3, 5);
criterion 3 restated with its interval and effective n, and H7 run once for one arm with the engine
frozen (sections 5.3, 7); the exact training opponent mix, the position-memorisation disclosure,
the 0.5 to 1.5 million step range and the D1 definition (sections 1, 4, 6). Still not executed: no
code, no starts generated, no training.

**Label.** "baseline-4 (path margin 1)" means the shipped scripted baseline on this line: sight
model 4 in its tells (`SIGHT = 4`), path planning that avoids 5 cells (`AVOID_MARGIN = 1`,
`agents/macros.py`). On the tuning starts it is trace-identical to the old sight-5 baseline (Gate 2,
640 duels); a margin-0 variant plays differently, and why margin 0 fails five tests is unexplained.
It is never called a plain "4-column baseline".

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
- **Disclosure: absolute position lets the policy memorise a fixed public arena.** The arena, its
  tiles and its guard posts are the same every game. With `view_left` / `view_top` the policy can
  learn where things are on this one map, as the old policy learned six room layouts. That is
  learned map knowledge, not a leak of hidden state (R-V42 puts the window position in the seat's
  own observation). It means H7 tests unseen start pairs and guard layouts on the same map, never
  unseen maps, and the claim wording must not go further. The encoder reads `view` only from
  `obs["view"]`; a test asserts that no other source (no `owner`, seed, `_duel`, `GameState`) is
  read.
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
  training starts, same budget. The arm is chosen on the **validation** split alone (section 5),
  never on held-out and never mid-run by score (`checkpoint_chosen_by_score: false` stays). Two
  arms make the full-duel validation batch of section 5.1 **mandatory**: the 23 scenario starts
  are scenario-level and cannot rank arms at duel level.
- **Tie-break, fixed before either arm runs (proposed):** on the 16 validation duels, the arm
  with more wins minus losses is chosen. If they are equal, the arm with fewer `policy_errors`
  and fallbacks; if still equal, the scratch arm (the simpler claim). A margin below 2 in wins
  minus losses is reported as "no evidence of a difference" and also resolves to scratch. No
  other rule, no re-run, no looking at H7.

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
- With the same config (2 workers, 85 minutes, 5,100 s) the honest range is **0.5 to 1.5 million
  steps** (about 8,000 to 25,000 episodes at 44 to 59 steps each), ending on the time cap. The
  rollout figure is a lower bound on per-episode cost (no learning update, short episodes) and
  259 steps per second is one process, so neither bounds the real rate tightly. The lower end
  allows the 1.5x window slowdown plus longer competent episodes. 85 minutes per arm (170 for
  two) is the wall time; all of it is an estimate, none measured on a training run.
- More workers would shorten a fixed-step run; the machine has 10 cores, but a worker count above
  2 is untested in this repository and I did not measure it. A first smoke of 3 minutes
  (`max_iters`, then discard) would give the real step rate before the full run. Not run now.
- One arm: one 85-minute run, about 5,100 s wall on a laptop. Two arms: sequential 170 minutes, or
  concurrent with half the workers each (not measured).
- **Cost:** no API calls, no keys, no provider. $0 in credits; electricity and a laptop that is
  busy for the run. The game's fallback and the LLM rival are not involved.

## 5. Train, validation and held-out separation

Three disjoint sets of configurations (a configuration is both rival starts plus the guard
layout):

| Set | Contents | Who may read it | Use |
| --- | --- | --- | --- |
| Train | `TUNING_STARTS` (8 pairs, 32 combos) and the default arena `STARTS` / `GUARD_POSTS`, as T07 | the trainer | the only rollouts |
| Validation | (a) the 23 tuning scenario starts (D1, B2, I3, F5, with mirrored seat-B starts), as in `evaluation/scenarios/tuning.json`; (b) a full-duel batch of 8 starts (16 duels, seats swapped) | anyone, never inside the trainer | monitoring, screening, arm choice |
| **Held-out H7 (new)** | 8 full-duel starts and 16 guard posts, generated by the world rule of section 5.2 | the CLI only, through a hash check | one claim, run once |

### 5.1 What validation may and may not claim

Validation is used to monitor the run, to screen the result and, if two arms run, to choose
between them. **Criterion 2 is therefore a screening gate, not a claim**: passing it means the
chosen arm is worth spending the one H7 run on. The only claim this work makes is the H7 result.
Batch (b) is mandatory if two arms run (section 3) and optional for one arm. Its 8 starts come from
the same written rule as H7 (section 5.2) with the tag `v7|` in place of `h7|`, committed before
any run, and are excluded from H7 by construction.

### 5.2 H7 selection rule for the 30 x 6 world (committed before any start exists)

PROTOCOL.md section 3.1 is defined on rooms 1 to 6, row 2 and "a different room", and its guard
posts are `(room, row, span)` tuples. None of that is meaningful on the scrolling world, so it is
not reused. **Step 0 of the work is to commit the rule below (as a new section 3.2 of PROTOCOL.md,
plus the tool and its test) in a commit that precedes the generation of any H7 or validation
start**, as decision #74 did for H6-5 to H6-8. The rule reads the world map and lists of used cells
only, never a policy, a baseline result, a checkpoint or a run log; no start may be kept or dropped
because of how any controller plays it.

Inputs: the world map (R-V37, 30 columns, 6 rows); the eight `TUNING_STARTS`; every start cell and
guard post of every tuning scenario (seat-B mirrors included); the default `STARTS` and
`GUARD_POSTS`; and H6-1 to H6-8 exactly as frozen (`HELDOUT_SHA256`, `d013152a...a5266`), each
mapped to world cells through the engine's own room-to-world offset (stated in the rule commit).

Definitions. `H(s)` is the lowercase hexadecimal SHA-256 of the ASCII string `s`; candidates are
ordered by `H` ascending. A *floor cell* is a world cell `(col, row)` where the engine's standing
test passes (floor under it, open cell, not a wall or a pit). Used cells `U` are the rival start
cells of all inputs above; used posts `P` are their guard-post tuples `(row, c0, c1)` in world
columns.

1. Rival cell candidates: every floor cell not in `U`, ordered by `H("h7|cell|<col>|<row>")`.
2. For k = 1 to 8 in turn: seat A takes the first candidate not yet taken. Seat B takes the first
   candidate not yet taken with `|col_B - col_A| >= 9`, whatever the row (the window is 10 columns
   wide, so the rivals cannot share a window at the start and must search; this replaces "a
   different room"). Both cells then count as used. Facing is +1 if `col < 15`, else -1 (toward
   the middle of the 30 columns). Hearts 3, no disguise, no forced seat. The value 9 is
   **proposed**; it is fixed in the rule commit and not changed afterwards.
3. Guard post candidates: a world row and a span of 2 to 4 columns `(c0, c1)`, every cell a floor
   cell, whose tuple is not in `P`, which contains neither rival cell of this start, and whose
   cells are at least 5 columns (sight 4 plus margin 1) from both rival cells when the rows are
   the same or adjacent. Ordered by `H("h7|post|<row>|<c0>|<c1>")`. Guard 1 takes the first
   candidate; guard 2 takes the first candidate at least 9 columns from guard 1's span; both
   tuples then join `P`. Facing is +1 if the first byte of `H("h7|face|<row>|<c0>|<c1>")` is even,
   else -1. Names `h7<k>-g1`, `h7<k>-g2`.
4. Check, and fail the build rather than adjust: every new rival cell is outside `U`; no new post
   tuple is in `P`; no new start repeats a training or tuning configuration; H7 and validation
   batch (b) share no cell or post.

The tool (a new file next to `tools/eval/select_heldout_starts.py`) regenerates the sets from the
inputs and compares them with the frozen files, in the style of `tests/test_eval_t08fix1_h6.py`.

### 5.3 Sealing H7 (proposed; the Evaluation Specialist carries it out; I have not generated it)

1. The rule commit (5.2) lands first. The tool then generates validation batch (b) and H7 in a
   second commit, with no run between them.
2. H7 is written to `evaluation/heldout/H7.json`; its SHA-256 goes into `evaluation/manifest.py`,
   `docs/final/evaluation/PROTOCOL.md` and a committed note, **in one commit that precedes the
   training command**. The ledger gets no row until the run.
3. A test fails the build if `agents/rl/**` or `tools/rl/**` reads `evaluation/heldout/` (as for
   H6) or if the H7 hash does not match. The training command records its starting commit, and
   `git log` must show the seal commit earlier.
4. **H7 runs once, for one arm only** (the ledger key is weights plus engine commit). **The engine
   and baseline are frozen between seal and run**: no file under `pop/`,
   `agents/versus_baseline.py`, `agents/macros.py`, `agents/rl/encoder.py` or the evaluation
   harness changes. A rule change after sealing changes the engine commit the claim is keyed to,
   so it voids the seal and needs a new seal and a new decision.
5. H6 is not reused. It was claimed once for the old weights on the old engine; it may be
   reported as a second, historical-engine row only.

Leakage notes: the scenario starts are validation, so the training starts must not equal any of
them (`tests/test_rl_fix1_starts.py` checks the eight; extend it to batch (b)). No reward shaping,
prompt or hyperparameter is tuned on held-out results; the only choice (scratch vs fine-tune) is
made on validation by the tie-break in section 3.

## 6. Evaluation against the 4-column baseline

- **Training opponent, exactly.** As `tools/rl/train.py` stands, each training episode's opponent
  is baseline-4 (path margin 1) or, once a snapshot exists, an earlier snapshot of the learner:
  `snapshot_prob = 0.5`, a pool of 6 snapshots taken every 5 updates, so about half the episodes
  after the first snapshot are self-play. The greedy evaluation episodes each update are against
  baseline-4 (path margin 1) only. The self-play share is part of the method and is reported with
  the result (`opponent_mix` in the log); "trained against the baseline" is not said without it.
  Whether to keep 50/50 or train against the baseline alone is for Saad (default: keep the T07
  settings unchanged).
- Evaluation opponent is baseline-4 (path margin 1). Training against the old sight-5 baseline
  would be a different opponent from the one reported against.
- Evaluation, as T09: scenario suite D1, B2, I3, F5 on validation starts; the H7 full-duel set
  run once through the CLI (16 duels: 8 starts, both seat orders); baseline-4 (path margin 1) against baseline-4 (path margin 1)
  on the same starts as the reference. Wins, draws and losses per start, Wilson intervals, the
  effective-n caveat (deterministic controllers, mirrored layouts).
- The 5-column baseline results stay as history, in their own files. New results are new files.
- **D1 "on screen" (#59), a blocker before any validation run.** It meant "in the agent's room".
  The scrolling line has no rooms in view, so it needs a definition. Proposed: the other rival is
  on screen when it is inside the agent's `view` window (10 columns x 3 rows) in the engine
  state at the sampled frame; D1 succeeds if that never holds during the scenario. Only the
  scenario checker reads the engine state, never a seat. A narrower choice is "within figure
  sight, 4 columns and 1 row" (what the agent can actually see). The two differ because the
  window is wider than the sight. Saad decides; nothing is run until he does.

## 7. Acceptance criteria (proposed)

Numbers here are proposals. None changes an approved value.

1. **Integrity:** `policy_errors` 0 in every update and in the final pure-Python check; no
   `weights.failed.json`; pure-Python and numpy outputs match on at least 150 observations
   (the E-2 parity test); the run is deterministic for a fixed seed; no hidden-information test
   fails (new tests on `view` and the encoder).
2. **Screening on validation (not a claim):** the scenario criteria D1, B2, I3, F5 as written in
   PROTOCOL.md (with the D1 definition from section 6), judged as T09 judged them, and, if two
   arms ran, the section 3 tie-break on the 16 full-duel validation duels. Passing allows the H7
   run; it supports no claim.
3. **Held-out H7, once, for one arm; the frozen rule is PROTOCOL.md 3.3** (T41, decision #182, which
   replaces the T28-prep step 0 wording that had two readings and a wrong cut-off). Run a single time
   for the arm chosen on validation, on the sealed engine commit (section 5.3). Unit of analysis: 8
   independent start configurations; 16 total games (each start played twice with the seats swapped);
   the effective n is between 8 and 16. Reference: baseline-4 (path margin 1) against itself on the same 16 games,
   run after the seal in the same CLI call. Score: W = 1, D = 0.5, L = 0 (a draw counts as half a win); the share `s` and its 95 %
   Wilson interval over the 16 games. **FAIL**: any policy error or aborted game, or the Wilson upper
   bound below 0.5 (4.0 win-equivalents of 16 or fewer). **ACCEPT**: not FAIL, wins minus losses at
   least the reference's, the Wilson lower bound at least 0.25 (7.5 or more), and at least 4 wins
   (#185: a draws-only result, 0 W, 16 D, 0 L, is INCONCLUSIVE). **INCONCLUSIVE**:
   neither. The numbers are frozen at the seal. ACCEPT does not establish statistical superiority over
   the baseline, and a tie does not read as "the rival works". Strata (ground, ledge) are reported
   separately only where a stratum has at least 4 starts; below that, "insufficient sample, no claim";
   no ground-floor claim is made from an insufficient sample. Claim wording: "unseen starting
   configurations (start pairs and guard layouts) on a known, fixed map", not "unseen cells" or
   "unseen maps". H7 is about 95 % ledge. Implementation: `evaluation/h7_decision.py`, tested by
   `tests/test_t41_h7_decision.py`. Screening limitation (#181): no seat-B ledge mirrors in the eight
   ledge tuning scenarios.
4. **Behaviour, not only score:** a recorded sample of duels is checked by QA for the failure the
   scripted baseline had on the window (walking into the next guard, flee past the edge) and for a
   policy that waits (WAIT share and fallbacks reported).
5. **Time and completion (decision #183):** the 5,100 s cap is a ceiling, not a target. A run is a
   successful completion when the integrity checks pass and the minimum useful progress is met,
   whether it stopped at the cap (`stopped: time_cap`) or ended normally before it
   (`stopped: max_iters`); definitions and numbers in `T28-prep-final.md` section 5.1,
   `tools/rl/completion.py`. A result needs `summary.json` with commit, SHA-256, stop reason and
   wall seconds, recorded in `RL_POLICY.md` the way `ppo-run-1` is.

## 8. Rollback conditions

The rival on `main` is not touched at any point: `agents/rl/weights/ppo-run-1.json` and
`agents/rl/**` stay as they are on `main`. New weights get a new name
(`agents/rl/weights/ppo-scroll-run-1.json`), never overwriting the old one.

Roll back (do not ship the new weights; the scroll line keeps the baseline as its labelled rival
or keeps the old policy marked not valid, as now) if any of:

- any `policy_errors`, a failed final check, or a parity failure;
- the run does not finish at its cap (crash, out of memory, divergence: NaNs in the log);
- criterion 2 or 3 fails, or the policy is worse than baseline-4 (path margin 1) on validation;
- QA finds a hidden-information leak or an encoder read outside the seat's own observation;
- the held-out set was read, or the seal commit does not precede the run.

One run, no second try on held-out. A failed run is reported and kept as a result; a second
run needs a new decision from Saad (as with the old one).

## 9. What I am asking for

1. Approve or change the encoder diff (section 1), including whether `view_left` / `view_top`
   are allowed as inputs (CQ-1).
2. Scratch only, or scratch plus the fine-tune arm (section 3).
3. The D1 "on screen" definition on the window and the 50/50 training opponent mix (section 6),
   and the proposed separation value 9 in the H7 rule (section 5.2). The full-duel validation
   batch is mandatory if two arms run.
4. The acceptance criteria and rollback list (sections 7 and 8).
5. Then, in order: the Evaluation Specialist commits the world rule (5.2), then seals H7; a smoke run of a few updates to read the
   real step rate; the full run.

Nothing in this document has been run beyond the rollout timing in section 4. No weights were
produced.
