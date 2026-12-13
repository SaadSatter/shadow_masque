# PPO rival: encoder, trainer, inference (task T07)

> **Measured under the previous combat rule (before R-V22a, #228).** Every TR-1 and TR-2 development number, threshold and result quoted in this document was produced before the airborne-lunge rule R-V22a (#228, #229). Historical text and numbers are unchanged; see `docs/final/PT2_IMPACT.md`.

> **Update 2026-12-12 (G4-DOCS, decisions #291, #296, #299 to #303, #306).** The AI trained rival is now **TR-3**, not TR-2 or ppo-run-1; the paragraphs below are history for those policies and are not rewritten.
>
> - **Weights:** `rival_weights/tr3-run-1.json`, SHA-256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, 446,687 bytes, `sm-ppo-mlp-1`, MLP 263-64-64-11, greedy. Code: `agents/rl/tr3.py` (the TR-2 encoder's 251 features unchanged, then 2 `last_macro_*` slots and 10 own-observation features; slots `THROW` and `KICK` appended after `RIG_TRAP`, which stays masked). TR-2's files are byte-identical.
> - **Vocabulary (CQ-1, #291):** `BLEND, DISGUISE, WAIT, FOLLOW, STRIKE, FLEE, CLIMB, SEARCH, RIG_TRAP, THROW, KICK` (11 slots). `THROW` and `KICK` are legal only when the engine's legal list for that seat says so.
> - **Training (#296):** one run, seed 0, 5,100 s cap, 2 workers, mix 15/11/15/14/20/25 (the kicker is 20 percent of the training pool and is never an H7 opponent): 1,722 updates, 27,552 episodes, 2,486,210 steps, 0 policy errors, last weights exported.
> - **Evaluation: REJECT, shipped by a documented exception.** On the frozen protocol ([`TR3-EVAL`](orchestration/reports/TR3-EVAL.md), from `gate/TR3-EVAL` f511ea5; results in `evaluation/results/TR3-EVAL/`; 8,448 games, 0 aborted, 0 policy errors, 0 fallbacks) TR-3 met 7 of the 9 numbered criteria C1 to C9 and **failed C1 (146 wins, threshold 148) and C5 (186 time-up draws, cap 71)**. TR-3-FT (a fine-tune) gave no meaningful improvement. Saad selected TR-3 as a student-directed, documented exception (#300) and finalized it after his remote smoke test (#302, #303). All nine thresholds are unchanged and **TR-3 is never described as having passed**. Every evaluation start is a training start, no H7 was run, and Saad's P02 record (`orchestration/PLAYTEST-P02-2026-12-11.md`) is one external player and is not a quantitative result.
> - **Default:** TR-3 is the default "AI Model (trained)" rival (#306): `sm_playtest.py:31` `DEFAULT = "tr3"`, installed by `play.py:611-612`, `server/__main__.py:164-166` and `web/__init__.py:8`; `tools/web/build.py` bundles it by default (`:141,191`). TR-2 stays as the immutable, selectable alternative policy (TR-2) (#300); WAIT, not TR-2, is the deterministic failed-decision fallback.
> - **Fallbacks:** the table below is the project's single fallback taxonomy.

**Fallback taxonomy (G4-DOCS, 2026-12-12; one table, the same text in the GDD, Configuration, RL policy, game modes and README).** The word "fallback" names seven different things. Rows 1, 2 and 5 are choices someone makes; row 3 is the only runtime fallback; row 4 is a refusal, not a fallback.

| # | What it is | When and what happens | Label, limit and locator | G4 role |
|---|---|---|---|---|
| 1 | **Trained rival** (mode `ai`, "AI Model (trained)") | The rival a player gets. TR-3 (`rival_weights/tr3-run-1.json`, SHA-256 `7723bcee...7ab`, greedy) is the default (decision #306): `sm_playtest.py:31` `DEFAULT = "tr3"`, installed by `play.py:611-612`, `server/__main__.py:164-166` and `web/__init__.py:8`, and bundled by `tools/web/build.py:141,191`. TR-3 failed its frozen evaluation (REJECT: C1 146 wins against 148, C5 186 time-up draws against a cap of 71) and ships by Saad's documented exception (#300, #302), not as a pass | Loaded by SHA-256 only: `agents/modes.py` `make_controller`, `agents/rl/tr3.py:186` `load_net_tr3`, `sm_playtest.py:52-68` `_tr3_rival` | The graded rival. Not a fallback |
| 2 | **Scripted baseline** as a chosen rival mode (mode `baseline`, "Baseline (scripted)") | A player or operator picks it; it is never substituted by itself. Decision #217 names it the rollback rival | `agents/versus_baseline.py` `make_baseline`, `kind: scripted`, listed in `agents/modes.py` | Selectable mode and manual rollback. Not the demonstration |
| 3 | **Model-unavailable, inference-error or too-slow fallback** | The seat's controller raises, answers illegally or answers late. Evaluation runner: that decision is replaced by `WAIT` with `"source": "fallback"` after 5.0 s, counted per seat; a seat over `max_fallbacks` ends the run as "aborted", never dropped. Game seat (pygame, page): no input for that decision, logged `{"source": "fallback", "reason": ...}`. Online: a 0.04 s answer budget, a late answer is no input, counted in `slow`, kept in the server trace and never sent to a client. Inside the policy an exception returns `WAIT` and counts one `policy_error` | `pop/versus_runner.py:48` `FALLBACK_ACTION = "WAIT"`, `:50` `DEFAULT_TIMEOUT_S = 5.0`, `:70` `max_fallbacks`; `server/rival.py:18` `DEFAULT_BUDGET_S = 0.04`; `agents/modes.py:207-242` `_answer` and `fallback_log`; `agents/rl/policy.py:148-152` and `agents/rl/tr3.py:229-233` | **The G4 "deterministic fallback" demonstration** (command below) |
| 4 | **Weights unavailable or wrong** | A missing file or a wrong SHA-256 raises `WeightsError`: the game, the server (exit 2) and the web build refuse to start. There is no quiet switch to the baseline or to TR-2 | `agents/rl/policy.py:91` `load_net`; `server/__main__.py:119-124`; `tools/web/build.py` | Fail-closed, by design. Not a fallback |
| 5 | **The immutable, selectable alternative policy (TR-2)** (decision #300) | TR-2 (`agents/rl/weights/ppo-scroll-run-3.json`, SHA-256 `254690a8...6ebab`, 8 macros plus the masked `RIG_TRAP`) stays byte-identical and selectable. An operator chooses it (`SM_RIVAL=tr2`, read by `sm_playtest.py:40-49` `active_rival`) or rebuilds the page with `python tools/web/build.py --rival tr2` (`tools/web/build.py:191`); it is not switched on inside a running duel | `agents/rl/policy.py:41-42` `RIVAL_WEIGHTS`, `RIVAL_SHA256`; pinned by `tests/test_int_i_pin.py` | Rollback if TR-3 must be withdrawn. Not the demonstration |
| 6 | **Legacy midterm LLM runner** (`play.py --watch model-history --live`, `evaluate.py --live`) | A timed-out, failed or unparseable model call is replaced by `WAIT` with `"source": "fallback"`. The midterm text said "scripted-baseline action" and "5 s"; the code says `WAIT` and 20 s | `pop/runner.py:37` `DEFAULT_CALL_TIMEOUT_S = 20.0`, `:38` `FALLBACK_ACTION = "WAIT"`; provider client 15.0 s and 0 retries (`agents/providers.py:97,106`) | Not the final rival. No live-model trial exists in G4 |
| 7 | **Release-level rollback** (not game code) | The previous official snapshot (official `main` 939a445, the G2/G3 build) if the G4 push must be withdrawn (#217) | `docs/final/RELEASE_ALIGNMENT.md` | A repository state, not a runtime behaviour |

**Which row satisfies the G4 "deterministic fallback" demonstration:** row 3, the labelled `WAIT` fallback. Forced failure, no network, no key, no paid call, and no tight timing bound (an injected clock for the runner; wide margins elsewhere):

```sh
uv run --frozen --extra online --extra train --extra play pytest -q \
  tests/test_versus_runner.py::test_slow_decision_on_injected_clock_is_a_labelled_timeout_fallback \
  tests/test_t22_server.py::test_the_default_budget_is_forty_milliseconds_and_a_slow_ai_seat_is_a_logged_fallback \
  tests/test_t22_modes.py::test_a_policy_error_is_a_labelled_fallback_too \
  "tests/test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_fallback_never_sent" \
  tests/test_tr3_default.py::test_pygame_ai_seat_recovers_from_a_tr3_inference_error \
  tests/test_qa_FB_COUNT_c1.py::test_f1_seat_rival_unique_failed_decisions_is_one \
  tests/test_qa_FB_COUNT_c1.py::test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both
```

The first test forces a 6 s decision against the 5.0 s limit and checks every answer is `WAIT`, `"source": "fallback"`, reason `timeout`. The second forces an online seat that sleeps 0.5 s against a 0.01 s budget and checks the fallbacks are logged and never sent to the client. The third forces a policy error in the game seat. The fourth (`tests/test_qa_T22_probes.py`, the "slow policy" probe) blocks the policy and checks that the tick never waits for it. On this base that probe has no wall-clock bound (T28-fix4 item 3, comment at the test); the timing failure the G4-AUDIT-2 report saw (`worst advance() 0.153 s vs 0.15 s`) was on `main` e6e22d9, which has the older version. The game-seat policy-error test builds the default rival, so it exercises TR-3 (`sm_playtest.py:31`). `tests/test_tr3_default.py` adds forced-failure tests for the TR-3 rival at the pygame seat, the online server seat and the versus runner. One failed decision is one counted fallback in every front end: `trace["fallbacks"]` lists diagnostic entries (about 2 per failed TR-3 decision: `controller_failed_no_input` and `policy_error`), and `trace["failed_decisions"]` is the count of failed decisions (`web/fallback_count.py`, `server/match.py`, `play.py:414-415`). The TR-3 policy error path itself is `agents/rl/tr3.py:229-233`.

Status: **built, tested, and the full run finished (run 1, decision #51)**; its
weights are committed as `agents/rl/weights/ppo-run-1.json` (constants
`SHIPPED_WEIGHTS`, `SHIPPED_SHA256` in `agents/rl/policy.py`) with the evidence in
`tools/rl/runs/run-1/`. Not yet wired into `play.py`, the web build or the server
(follows T19). Awaiting QA and the Evaluation Specialist re-check; no held-out (H6)
result exists yet.

> **Playable rival since INT-I (2026-12-05, decisions #213 to #216).** `agents/rl/policy.py` has a second
> pair, `RIVAL_WEIGHTS` = `agents/rl/weights/ppo-scroll-run-3.json` and `RIVAL_SHA256` =
> `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (428,208 bytes, a byte copy of TR-2
> scroll-run-3 `weights.json`, last weights, single seed). `agents/modes.py` loads it for the `ai` mode, and
> pygame `play.py`, the web build (`tools/web/build.py`; only this file is bundled) and the online server all
> read it through that module and refuse any other hash. Greedy only; `RIG_TRAP` stays masked, so the rival
> does not set traps. `SHIPPED_*` stays ppo-run-1 (legacy, history rows and tests; encoder-invalid on the
> scrolling line). Not evaluated by H7; no human has played it. Rollback: `proposals/INT-I-rollback.md`.

> **Not valid on the scrolling line (T28-fix1, decisions #155, #156).** The shipped
> weights `ppo-run-1` were trained on the one-room view. On `experiment/scroll` the
> tile block is a 3 x 10 scrolling window, `me_row`/`me_col` are window-relative,
> the other rival is seen only within 4 columns and 1 row, and `rooms_seen` /
> `in_room` change meaning. The 251-feature shape is unchanged, so the weights still
> load and run, but their behaviour there is unmeasured and no claim, evaluation or
> pinned result about them holds on this line. No retraining, no new weights (#111,
> #152). Retraining needs Saad's approval and a re-tuned baseline first.

> **Experiment line (`experiment/scroll`, T41, decisions #179 to #183), nothing trained yet.**
> *Encoder.* `agents/rl/encoder.py` now matches the scrolling game: `SIGHT = 4` and `FIG_RANGE = 4`
> (a figure is never farther than 4 columns, so figure `dx` is scaled by 4), figure tracks kept in
> world columns and rows so a scroll does not reset the still and no-reaction counters, and the two
> features `rooms_seen` / `in_room` replaced by `view_left` / `view_top` (the window origin over the
> 30 x 6 world). Still 251 features and the same 9 macro slots. The window origin is read only from
> `obs["view"]`, the seat's own observation, never from the engine, a seed or the other seat
> (`tests/test_t41_encoder.py`). Disclosure: absolute position lets the policy memorise this one
> fixed map; H7 tests unseen starting configurations on it, not unseen maps.
> *Shipped weights.* `ppo-run-1.json` is unchanged and still loads, but `load_net` now raises a
> `UserWarning` and sets `net.encoder_valid = False` for its hash (`INVALID_FOR_ENCODER` in
> `agents/rl/policy.py`): it was trained on the one-room encoder and no claim about it holds on this
> line. A warning rather than a refusal, so the history rows and existing tests can still run it.
> *Completion.* The wall-clock cap (5,100 s) is a ceiling, not a target. Minimum useful progress is
> at least 100 updates, 50,000 macro decisions and a rising win rate against the baseline in the
> logs; successful completion is integrity checks passing plus that floor, whether the run stopped
> at the cap or ended normally before it. `summary.json` already records the stop reason in `stopped` (`time_cap`, `max_iters`,
> `policy_error`, `final_check_policy_error`; T41 changed no key); `python -m tools.rl.completion <run>`
> reads `summary.json`, `log.jsonl` and `config.json` of a finished run and says which case it was.
> Details and the exact command: `docs/final/orchestration/proposals/T28-prep-final.md` section 5.

Decisions followed: DECISIONS #3 (small PPO policy we train, PR #64 pattern),
#23 (macro vocabulary), #24 (6-frame cadence, labelled `WAIT` fallback);
PLAN v2 (numpy for training only, stdlib inference, no game dependency);
GATE-T01-eval (no `minutes_left`, no `outcome()` in features); GATE-T04-fix1
(fast path, fresh controllers per trial); GATE-T14-eval (inference stdlib-only,
weights a plain JSON list, loadable in the browser build).

Code: `agents/rl/encoder.py`, `agents/rl/policy.py` (shipped, stdlib only);
`tools/rl/env.py`, `tools/rl/ppo.py`, `tools/rl/train.py` (training only).
Tests: `tests/test_rl_encoder.py`, `tests/test_rl_policy.py`,
`tests/test_rl_train.py`.

## What the rival sees

**Disclosure (PT-1R, #242).** The evidence below holds for the AI's observation (10 x 3 window, figures within 4 columns and 1 row). A human playing against it sees the whole 11 x 3 camera viewport and figures up to 5 columns either side, while TR-2 sees figures only up to 4 columns and 1 row (R-V43), one column less, so human-versus-TR-2 games are an asymmetric matchup and are not pooled with mutual-sight or H7 results. Between two humans, camera clamping at the world's left and right edges makes some sightings one-way: 916 of 5,196 ordered "A sees B" pairs over the 168 non-wall cells (17.6%). That is an enumeration of cell pairs, not an observed gameplay frequency. Sources: decisions #240 to #245; `orchestration/reports/PT-1R-eval.md`.

The encoder (`Encoder`) turns **one seat's observation** into 251 floats. It
keeps its own history (below). It reads only: room tiles, edges, `me`,
`figures`, `swords`, `suspicion`, and the controller's own `status` (last macro
and its state). It never reads `minutes_left`, the task text, `last_result`,
`outcome()`, an id, or the seed (tests: key-access spy, source scan, and a
changed `minutes_left` leaves the vector unchanged). Elapsed time is also not
a feature: the history counters are capped and per room, so the policy cannot
count the duel clock. A disguised rival and a real guard with the same observed
fields give identical features (test over a real engine, step by step).

| Group | Count | Features |
| --- | --- | --- |
| Room tiles | 150 | for each of 3x10 cells: wall, air, spikes, loose tile, special (gate, plate, exit) |
| Edges | 2 | an exit left, an exit right |
| Me | 19 | row, column, facing, posture (standing, hanging, falling, other), hearts / max, one heart left, stance (none, low, mid, high), sword drawn, disguised, knocked-down timer, moving, leaping |
| Suspicion | 2 | highest meter on screen, meter of the nearest guard |
| Swords on the floor | 4 | nearest: present, dx, dy; count |
| Figures | 3 x 20 | the K=3 nearest by distance, ties broken by observed fields (never list order): present, dx, dy, same row, ahead of me, faces me, label "rival", posture (standing, downed, knocked down, other), sword, stance (4), moving, has leapt/run unarmed, frames motionless (cap 48), frames in my sight line without reacting (cap 24) |
| History | 15 | last macro (9 slots + none), last macro running / done / failed, distinct rooms seen (cap 6), decisions in this room (cap 60) |

The two per-figure counters and the leap flag are kept by the encoder from
what it has seen at each decision (tracks matched by place, no ids). They are
the raw tells the scripted baseline thresholds; the policy learns its own
thresholds.

## Actions

The nine macro slots of `agents/macros.py`: `BLEND, DISGUISE, WAIT, FOLLOW,
STRIKE, FLEE, CLIMB, SEARCH, RIG_TRAP` (unchanged; `RIG_TRAP` keeps its slot and
is always masked).

**The PPO rival does not set traps in G2/G3.** Traps are human-only, by Saad's
decision #43 ("Train without traps", 2026-11-24). `RIG_TRAP` stays reserved and
masked, so the rival never rigs; it can still be hurt by a human's trap. Say so
wherever the rival is described to players or in results. Mask (`macro_mask`): `WAIT`, `SEARCH`,
`BLEND`, `CLIMB` always; `FOLLOW`, `STRIKE`, `FLEE` need a figure that is not
downed; `DISGUISE` needs a downed figure and no disguise; with no legal input
only `WAIT`. The mask is a cheap necessary condition; the executor can still
fail a macro, and reports it in the next decision's `status`.

Cadence: the runner asks at 6-frame decisions. The policy picks a macro when
the last one is no longer running, or every `MACRO_EVERY = 4` decisions (2 s),
otherwise the running macro continues. **Target rule:** the macro's target is
the nearest figure that is not downed (fixed rule on observed positions);
the learned part is when to strike, follow, flee or blend. This is a known
limit: the policy cannot choose a farther figure.

Fallbacks: an inference error returns `WAIT` and is counted
(`PolicyMacro.errors`); a runner-level failure is the runner's labelled `WAIT`
fallback, counted per seat.

## Reward

Terminal: +1 win, -1 loss, 0 draw (also a time-up draw). Shaping
(`RewardConfig`, default on, `--no-shaping` turns it off): +0.1 per heart the
opponent loses, -0.1 per heart I lose, +0.05 when I become disguised; at most
a few tenths against the +-1 terminal. Shaping is read from the runner's
`on_frame` view (training only); the policy never sees hearts of the other
seat.

## Trainer

PPO in numpy (`tools/rl/ppo.py`): actor and critic MLPs 2x64 tanh, masked
softmax, GAE (gamma 0.995, lambda 0.95), clip 0.2, Adam lr 5e-4, 4 epochs,
minibatch 256, value coef 0.5, entropy 0.01, gradient norm 0.5. Per update: 16
episodes on 2 forked worker processes. Opponents: the scripted baseline, or
(50%, once a snapshot exists) one of the last 6 snapshots of the learner,
snapshotted every 5 updates. The learner's seat, start pair and which of the
pair's two starts it takes cycle through all 8 combinations every episode
(seats swapped every episode). Rollouts use `copy_mode="json"`,
`threaded=False` and a fresh controller per episode. All seeds are fixed
(`--seed`); two runs with one seed give the same weights (tested with one
worker; ordering is fixed with two).

**Held-out starts and tuning starts.** Training uses **only the eight tuning
starts** in `tools/rl/env.py: TUNING_STARTS`: the two the midterm `MACROS.md`
records, and six added in T07-fix1 by Saad's decision #44 (2026-11-24), recorded
here **before any training run**. The held-out H6 starts belong to the Evaluation
Specialist (T08); training does not read them.

The six added starts (A start, B start; room, row, col, facing; row 2 is the bottom walkable floor row):

| # | A | B | Lower rooms (4, 5, 6) |
| --- | --- | --- | --- |
| 3 | (1, 2, 8, -1) | (4, 2, 4, +1) | B in 4 |
| 4 | (2, 2, 6, -1) | (5, 2, 4, +1) | B in 5 |
| 5 | (3, 2, 1, +1) | (6, 2, 6, -1) | B in 6 |
| 6 | (4, 2, 9, -1) | (2, 2, 1, +1) | A in 4 |
| 7 | (5, 2, 5, -1) | (1, 2, 9, -1) | A in 5 |
| 8 | (6, 2, 3, +1) | (3, 2, 0, +1) | A in 6 |

How they were picked: by hand, from floor cells on row 2 (not holes, spikes,
plates, gates or posts), with the rule that no start **cell** (room, row,
column, ignoring facing) equals a cell used by any held-out list on this base
(`HELD_OUT_STARTS` and `LOWER_HELD_OUT_STARTS` in `tests/test_versus_baseline.py`)
or by the candidate H6 in the unreviewed WIP `orch/wip-T08` @ 25e4587. Each pair
is in two different rooms, three pairs put a rival in each lower room, and no
new pair or cell repeats another. `tests/test_rl_fix1_starts.py` checks
disjointness from the lists on the base, and from the candidate H6 cells written
into the test as facts. **T08 must re-check against the H6 it actually freezes.**
Training cycles through the 8 starts x 2 seats x 2 orders = 32 combinations. The
per-update evaluation uses the first 8 combinations (`_combo(0..7)`,
`tools/rl/train.py`), so the in-loop curve covers start pairs 0 and 1 only, the two
midterm starts. `final_check` loops over **all 32 combinations**
(`for i in range(len(env.COMBOS))`), 128 pure-Python duels with the default 4 seeds,
so it covers all eight starts. Eight starts are still few:
expect some over-fitting, and report tuning-start numbers as such, not as
general strength.

Note for T08 (not changed here): the existing midterm tuning start
`(1, 2, 3, +1)` equals the **B** slot of candidate H6-4 as a cell.

**Logging and stopping.** One JSON line per update in `<out>/log.jsonl` (steps,
episodes, mean return, mean terminal reward, win rate vs the baseline on
tuning starts from 8 greedy episodes, training win rate, opponent mix,
fallbacks, losses, elapsed seconds). Training stops at the time cap (default
5,100 s, cap 90 min) or `max_iters`. The **last** weights are exported;
no checkpoint is chosen by score. `summary.json` records the commit, seed,
steps, wall time, the weights hash, and a final check of the exported file
through the pure-Python rival against the baseline.

Command used for the one full run (run 1, 2026-11-24; the first-written example, out `run-0` with a 5,100 s cap, is not what ran): seed 0, 4,800 s cap, 2 workers, out `tools/rl/logs/run-1`
(`orchestration/reports/T17-evaluation-specialist.md`):
`uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/run-1 --seed 0 --seconds 4800 --workers 2`

Speed (estimate, not a measurement of the full run): Gate 2 measured 8 untrained,
early-ending duels in 2.7 s on an Apple M4 (about 0.34 s per duel). The earlier
sandbox figure of about 6 s per update (2 cores, 16 training plus 8 evaluation
episodes) is superseded. Full 5-minute duels and a trained policy will differ, so
treat any total as an estimate until the run's `summary.json` reports wall time.

**Errors are visible and fatal (T07-E4).** `TrainPolicy` counts any exception in
`choose` (it answers WAIT and carries on for that episode), a snapshot opponent's
`PolicyMacro.errors` is added, and `play_episode` returns `policy_errors`. Each
`log.jsonl` row and `summary.json` carry `policy_errors`. **Decided (#47, Saad):**
the run stops on the first update with any such error, writes no weights, and
`python -m tools.rl.train` exits with status 2 and a message on stderr
(`TrainConfig.fail_on_policy_error`, default true). The shipped rival's
controller exposes `policy_errors()` (the count of swallowed inference errors).
The per-update greedy evaluation episodes are counted too: each row has
`eval_policy_errors`, included in `policy_errors`, and with the switch on an error
there stops the run as well. `final_check` reads `policy_errors()` of the exported
policy on every duel and writes `policy_errors` and `failed` into the
`final_check_vs_baseline_tuning_pure_python` block of `summary.json`; a count above 0
sets `stopped` to `final_check_policy_error` and the command exits with status 2.
**Decided (#50, Saad):** in that case the exported file is renamed `weights.failed.json`, so
no `weights.json` exists; `summary.json` carries `weights_file`, `weights_failed` (true) and
the `weights_sha256` of the failed file. A clean run still writes `weights.json`.
With `fail_on_policy_error` off (diagnosis only) an update whose episodes are all
empty skips the PPO update instead of crashing.

## Weights and inference

`agents/rl/policy.py`: `load_net(path, sha256)` refuses a missing or wrong
SHA-256 of the file; the format is `sm-ppo-mlp-1`, plain JSON lists of floats
(`sizes`, `macros`, per-layer `w` as rows of inputs and `b`). Inference is pure
Python, argmax over allowed macros by default (lowest slot wins a tie), no
numpy, no pygame. `make_rl_rival(path, sha256)` returns a `MacroController`
labelled `kind: "policy"`. Parity test: the pure-Python logits equal the numpy
forward pass to 1e-9 on 200 recorded observations.

| Weights file | SHA-256 | Commit | Steps | Wall time |
| --- | --- | --- | --- | --- |
| `agents/rl/weights/ppo-run-1.json` | `80e4a1100fddbdbbb8a4504fc8f7a2aa1b6d8a28bb4b053519634d742b5aba4c` | `f08c1a87acc70dc27465d422ff2ac6d0d3a7bfbf` | 1,487,955 (1568 updates, 25,088 episodes) | 4812.6 s (stopped at the 4,800 s cap) |

## In the game

The shipped weights are the in-game AI (decisions #3, #87, #88; task T22). One mode list,
`agents/modes.py`, offers **AI Model (trained)**, **Baseline (scripted)** and **Human vs
Human** in `play.py`, the hosted page and the online server (`docs/final/GAME_MODES.md`).
"AI Model" builds `make_rl_rival(SHIPPED_WEIGHTS, SHIPPED_SHA256)` and refuses a wrong or
missing file with a `WeightsError` (never a quiet switch to the baseline); the hosted build
ships the stdlib policy and the same weights file, so the page runs the same hash check. The
AI seat gets its own seat's observation and legal tuple through the same seat hook as the
baseline, on the 6-frame cadence. A failed answer or an inference error (counted by
`policy_errors`) is "no input" for that decision, recorded as `"source": "fallback"`; online it
stays in the server trace and log and has a 0.04 s answer budget (#45, #49). The in-game
rival does not rig traps (#43).

## Results

Run 1 (decision #51, "Go, 4,800 s cap"), seed 0, from commit f08c1a8, on Saad's Mac,
2026-11-24 20:40:05 to 22:00:26 EST, exit 0, `stopped: time_cap`, 4812.6 s wall,
1568 updates, 25,088 episodes, 1,487,955 steps, `policy_errors` 0, no failed weights
file, last weights exported (`checkpoint_chosen_by_score: false`). Evidence:
`tools/rl/runs/run-1/` (`config.json`, `summary.json`, `log.jsonl`, `run-1.meta`,
`run-1.stdout`).

Final check through the pure-Python rival against the scripted baseline (**tuning
starts, 128 duels, seat-swapped; not held-out**): 120 wins, 8 draws, 0 losses
(win rate 0.9375), 0 policy errors. This is a smoke check on the starts the policy
trained on. It is not a strength claim. The held-out H6 result is T09's, run once on
2026-11-25: 13 wins, 2 draws, 1 loss of 16, short of the pre-registered bar of 14,
"NOT SUPPORTED" ([`evaluation/RESULTS-T09.md`](evaluation/RESULTS-T09.md)). The rival does not set traps (#43).

## Open items for Saad

- Approval of the feature set, the macro cadence of 4 decisions, and the
  nearest-figure target rule (CQ-1).
- Decided: eight tuning starts (#44), train without traps (#43). T08 must confirm
  the frozen H6 shares no start cell with the eight.
- Decided (#47): the full run stops on the first policy or encoder error (above).
- Whether training may randomise the duel limit (the encoder already has no
  clock, so this is not needed for the leak rule).
