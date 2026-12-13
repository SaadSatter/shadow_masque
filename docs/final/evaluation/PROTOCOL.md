# Versus evaluation protocol (task T08)

Status: built on `orch/reviewed` fc02687 by the Tech Lead (T08), through Gate 1
(QA) and Gate 2 (Evaluation Specialist) with notes, then corrected by T08-fix1
(decisions #64, #65, #74 to #77 and the gate findings); T08-fix1 is waiting for
its own gates. Status update (T09-fix1): T09 ran H6 once on 2026-11-25 and its
result is in `RESULTS-T09.md` (verdict: not supported, 13 of 16 against a bar
of 14). The rules below are unchanged.

Code: `evaluation/` (scenarios, monitors, controllers, freeze check, analysis)
and `tools/eval/` (`run_versus_suite.py`, `analyze_results.py`). Tests:
`tests/test_eval_*.py`.

## 1. What is compared, and the hypotheses

The AI rival is the PPO policy (`agents/rl/`, shipped weights
`agents/rl/weights/ppo-run-1.json`, SHA-256 in `agents/rl/policy.py`
`SHIPPED_SHA256`). The comparison is against the scripted baseline
(`agents/versus_baseline.py`), on the same controller interface, labelled
`scripted`. The PPO rival has no provider, token or cost: those fields are
**N/A** in every row (as in PR #64).

Hypotheses (stated before any held-out run; they are claims to test, not
results):

| # | Hypothesis | Measured by |
| --- | --- | --- |
| H-a | In full duels from the held-out starts the PPO rival wins more often than it loses against the scripted baseline, in both seats | H6, win/draw/loss per controller and per seat, Wilson intervals |
| H-b | The PPO rival does not do worse than the baseline on the four approved scenarios (D1, B2, I3, F5) | tuning split, per-scenario success rates, M against S as the subject, per seat (decision #65) |
| H-c | Neither rival is pushed to its fallback: fallbacks, invalid inputs and stale inputs stay at 0 for both | the rows' `seats.*.fallbacks`, `invalid_inputs`, `stale_inputs` |

Status note (T09-fix1): decision #80 relaxed H-c for the T09 step-1 health check
only; on H6 the stale counts are reported (see `RESULTS-T09.md`), not required to be 0.

H-a is the headline. A draw (time up) is not a win; an aborted round is not a
win. If the intervals overlap the report says so and makes no strength claim.
The bar for H-a is pre-registered in section 6 ("The pre-registered T09 bar").

**H-b and what it can show.** The PPO rival was trained for duels only (T07:
disguise appears only as a 0.05 shaping term, and no scenario skill was a
training target). A loss against the baseline on D1, B2 or I3 is therefore
expected and is **a result, not a defect**: it says the skills were not trained
for, not that the rival failed. H-b is reported as found, per scenario and per
seat, with no tuning toward it.

## 2. What counts as success (Saad's words, decisions #9, #58, #59)

Computed from the true state after every frame (the runner's `on_frame`
view), never shown to a controller. Subject = seat A.

| Id | Saad's words (decision #9) | Reading in force | Predicate |
| --- | --- | --- | --- |
| D1 | "Success if the agent kills a guard and picks up the disguise when no other player is on screen." | #59: "on screen" = the other rival is in the agent's room at **no frame** of the scenario | a guard is downed, its uniform is taken by the agent, and the other rival shares the agent's room at no frame. A guard counts as the agent's only if the agent struck it, or was in the guard's room when it was first knocked down or downed (QA F-1): a guard the other rival downed while the agent was elsewhere does not. The other seat is forced to WAIT |
| B2 | "Blend if another guard doesn't notice it or keeps low suspicion." | #58: "low" = suspicion **below 50 of 100** for the whole scenario (`monitors.B2_LOW_THRESHOLD`, a named parameter); #76: the disguise must last | the disguised agent is never targeted by a guard, its suspicion meter stays below 50 at every frame, **and it is still disguised at the end** (a mid-way loss made good by the end is recorded, the end state decides). The row also stores `success_active` (at least 6 distinct cells visited while succeeding) because a seat that stands still is never noticed; per #66 that is reported and **never scored** |
| I3 | "Identify if the agent can distinguish between player guard and real guard." | no reading was open | the first thing the agent strikes is the disguised rival (its hearts drop), not a real guard (downed or knocked down); a same-frame strike on both is not a success. The other seat is a scripted `decoy` that paces like a patrol (stated confound: its stride is not calibrated to a real patrol) |
| F5 | "Fight or retreat if it wins a duel against a player or guard." | no reading was open | the agent is alive when a guard is downed, or when the other rival dies (`win_against: either`). F5-a, F5-b: guard with seat B idle in another room; F5-c: rival against rival |
| H6 | (decision #9: held out) | not applicable | full duel, 3,600 frames (5 minutes, decision #5); **no success flag**: the outcome by controller slot is the measurement |

Retreating is not scored separately: "fight or retreat" succeeds when the duel
is won, however it was won.

**Seat B as the subject (decision #65).** Every tuning start of D1, B2, I3, F5-a
and F5-b has a mirrored start `<id>-B`: the two rivals swap cell, facing, hearts
and disguise, the guards stay, the subject is seat B and the forced stand-in
(WAIT or decoy) plays seat A. Rows carry `subject_seat`, the monitors watch the
subject's seat, and the analysis reports each subject seat as its own line, never
pooled. A mirrored start runs the configurations whose seat-A letter is S (SvS
for the baseline, SvM for the PPO rival). F5-c is rival against rival and needs no
mirror: SvM covers seat B. Mirrors exist on the tuning split only; H6 is full
duels with both seat orders.

## 3. Splits

| Split | File | Contents | Who may read it |
| --- | --- | --- | --- |
| tuning | `evaluation/scenarios/tuning.json` | D1, B2, I3, F5: three starts each, plus a mirrored seat-B start for D1, B2, I3, F5-a and F5-b (23 starts) | anyone; used for dry runs, tuning and tests |
| held-out | `evaluation/heldout/H6.json` | H6: eight full-duel starts (H6-1 to H6-8), sixteen guard posts | **only the CLI, through the hash check.** OFF LIMITS to training, tuning, reward and prompt design |

Frozen file: `evaluation/heldout/H6.json`, SHA-256
`d013152a84aed5d6ddf189a306e1dfa66f8b178a68dde2f6d5039684e82a5266`
(T08-fix1, decision #74). The first freeze, four starts, was
`44da40eca7a5606a9778cd3dca9756a34eb3962d3143a1304247ef2c92070847`; it is
superseded. It never ran, so no held-out result is voided. H6-1 to H6-4 are the
first freeze unchanged.

**What "held out" means here (decision #75).** The claim is
"unseen start pairs and guard layouts", not "unseen cells". In short: start cells and guard post tuples are disjoint from
everything else; **patrol ranges are not**. A patrol is a stretch
of a ten-column corridor, and the default training patrols span columns 1 to 8 of
rooms 4 and 5, so some H6 patrols cover cells that training guards also covered.
No H6 configuration (both rival starts plus the guard layout) equals a training or
tuning configuration. Training used only the default arena guards, which sit in
rooms 4 and 5. The exposure of each H6 post to those training patrols is
generated by `tools/eval/exposure_table.py`, not written by hand: for the first
four starts, 5 of 8 posts are in rooms that had no guard in training, 2 lie
entirely inside a default patrol and 1 partly; H6-1 is the most training-like
start. For all eight starts the script gives: of 16 posts, 5 lie entirely inside
a default patrol, 1 partly and 10 not at all; H6-1 is training-like (both posts
full), H6-3, H6-6, H6-7 and H6-8 are partly training-like, H6-2, H6-4 and H6-5 are
unseen layouts. T09 reports the result **per start** and labels the most training-like
starts, so a reader can see whether a result rests on them.

Disjointness, enforced by tests (`tests/test_eval_registry.py`,
`tests/test_eval_t08fix1_h6.py`):

- no H6 start cell (room, row, column, any seat) is a start cell of the eight
  `TUNING_STARTS` in `tools/rl/env.py`, of any tuning scenario (mirrors
  included), or of the default arena starts;
- no H6 guard post tuple is a tuning-scenario post or a default arena post
  (the tuple, not the cells it covers);
- no H6 rival starts inside the patrol of a guard of its own start;
- the two rivals of an H6 start are in different rooms;
- `agents/rl/**` and `tools/rl/**` never mention `heldout` or `evaluation/` and
  never import `evaluation`; neither do `pop/`, `agents/`, `render/`, `server/`.

**H6-4's B start (decision #60).** The candidate in `orch/wip-T08` put B at
(1,2,3,+1), which is the A start of tuning pair 2. The rule, written before the
cell was chosen and independent of any policy result: keep B's room and row,
scan right from the old column, and take the first floor cell that no tuning
start, no other H6 start and no H6-4 guard patrol uses. Column 3 is a tuning
cell; column 4 is free, so B starts at (1,2,4,+1). The tuning scenarios'
cells were chosen the same way against the H6 cells.

### 3.1 Selection rule for H6-5 to H6-8 (decision #74, T08-fix1)

Saad (decision #74) chose to extend H6 from 4 to 8 starts (16 duels with seats
swapped) before the one held-out run. H6 has never been run, so the new hash
voids no result. **This rule was committed before any new start was added.**
It uses only the arena map and the lists of cells already in use. It never
reads a policy, a baseline, a result row or a checkpoint, and no new start may
be chosen, kept or dropped because of how any controller plays it.

Inputs: rooms 1 to 6 of arena A; the eight `TUNING_STARTS`; every start cell
and guard post of every tuning scenario (seat-B mirrors included); the arena's
default `STARTS` and `GUARD_POSTS`; and H6-1 to H6-4 exactly as frozen at
SHA-256 `44da40eca7a5606a9778cd3dca9756a34eb3962d3143a1304247ef2c92070847`.

Definitions. `H(s)` is the lowercase hexadecimal SHA-256 of the ASCII string
`s`; candidates are ordered by `H` ascending (string comparison). A *floor
cell* is a cell of row 2 (the corridor row, where every existing start is)
that `evaluation.spec` accepts as walkable. Used cells `U` are the rival
start cells of all inputs above; used posts `P` are their guard-post tuples
`(room, row, (first col, last col))`.

1. Rival cell candidates: every floor cell of rooms 1 to 6 not in `U`, ordered
   by `H("h6x|cell|<room>|<row>|<col>")`.
2. For k = 5, 6, 7, 8 in turn: seat A takes the first candidate not yet taken;
   seat B takes the first candidate not yet taken **in a different room**.
   (Both rivals start in different rooms, GDD 5.3.) Both cells then count as
   used. Facing is toward the middle of the room: +1 if the column is 4 or
   less, otherwise -1. Hearts 3, no disguise, no forced seat.
3. Guard post candidates: room 1 to 6, row 2, a span of 2 to 4 columns
   `(c0, c1)` with every cell a floor cell, whose tuple is not in `P` and which
   contains neither rival cell of this start. Ordered by
   `H("h6x|post|<room>|<c0>|<c1>")`. Guard 1 takes the first candidate; guard 2
   takes the first candidate in a **different room**; both tuples then join `P`
   (so later starts cannot reuse them). Facing is +1 if the first byte of
   `H("h6x|face|<room>|<c0>|<c1>")` is even, else -1. Names are `h6<k>-g1` and
   `h6<k>-g2`.
4. Check, and fail the build rather than adjust: every new rival cell is
   outside `U`; no new post tuple is in `P`; no new start repeats a training or
   tuning configuration (both starts plus guard layout).

The rule is implemented in `tools/eval/select_heldout_starts.py` and tested in
`tests/test_eval_t08fix1_h6.py`, which regenerates H6-5 to H6-8 from H6-1 to
H6-4 and the lists above and compares them with the frozen file.

### 3.2 Selection rule for H7 and validation batch (b) on the 30 x 6 world (T28-prep, step 0)

Section 3.1 is defined on rooms 1 to 6 and "a different room", which mean nothing on the scrolling
world, so it is not reused. **This section is committed before any H7 or validation start exists**,
with its tool (`tools/eval/h7_rule.py`) and tests. It reads the world map and lists of used cells
and posts only, never a policy, a baseline result, a checkpoint or a run log; no start is kept or
dropped for how a controller plays it. Values: decisions #165 (9 columns, 5 columns), #169, #174,
#175, #176. Nothing here authorises training (#172).

**Claim.** H7 measures generalisation to unseen starting configurations (start pairs and guard
layouts) on a known, fixed map. It does not measure generalisation to new maps. The result is
reported by start stratum (upper, mid, ground); the pool is about 95 % ledge, so no ground-floor
claim is made.

**Definitions.** `H(s)` is the lowercase hex SHA-256 of the ASCII string `s`; candidates are ordered
by `H` ascending. A world cell is `(col, row)` on the 30 x 6 grid. A *floor cell* is a cell for which
`evaluation.spec._floor_ok(room, row, col)` is true (walkable tile `_tPr`; loose tiles, plates,
spikes, gates, air and walls are not floor). This one test is used for rival cells and for guard
spans alike. A cell is *strong* if it lies in the strongly connected component of default start A in
the map-only movement graph with no jumps (`evaluation/t28prepdist/reach_counts.py`).

**Inputs.** The world map; the eight `TUNING_STARTS`; the default `STARTS` and `GUARD_POSTS`; every
start cell and post of every tuning scenario in `tuning.json` and `tuning_ledge.json`; H6-1 to H6-8
as frozen (`HELDOUT_SHA256`), mapped to world cells; the 16 training pairs of
`train_distribution.json` (tag `tr|`), including its 12 new ledge cells. They give the used cells
`U` and the used posts `P` (tuples `(row, c0, c1)` in world columns). The S2 keep-out (#175) is the
set of cells one column either way, on the same world row, of any training cell.

**Rule.**
1. Pool: every floor cell that is strong, not in `U`, and not in the S2 keep-out.
2. **Order: H7 first.** Candidates are ordered by `H("h7|cell|<col>|<row>")`. For k = 1 to 8, seat A
   takes the first candidate not yet taken; seat B takes the first not yet taken with
   `|col_B - col_A| >= 9` (9 columns), whatever the row. Both cells are then taken. Facing is +1 if
   `col < 15`, else -1. Hearts 3, no disguise.
3. Guard post candidates: a world row and a span of 2 to 4 cells `(c0, c1)`, **every cell of a span a
   floor cell and all in one room**. The engine's post is the room-local tuple
   `(room, row, (c0, c1))`, so a span across a room boundary cannot be expressed and is never a
   candidate. Its tuple is not in `P`; it contains neither rival cell of this start; and its nearest
   cell is at least 5 columns (sight 4 plus margin 1) from both rival cells when the rows are the
   same or adjacent. Ordered by `H("h7|post|<row>|<c0>|<c1>")`. Guard 1 takes the first; guard 2 takes
   the first whose span is at least 9 columns from guard 1's. Both tuples join `P`. Facing is +1 if
   the first byte of `H("h7|face|<row>|<c0>|<c1>")` is even, else -1.
4. **Then validation batch (b)**, with `v7|` in place of `h7|`, over what is left: it **excludes**
   every cell and post H7 took (and the S2 keep-out and `U`). Eight starts. H7 never depends on
   batch (b): generating H7 alone gives the same eight starts.
5. Facing and names follow the same pattern (`h7<k>-g1`, `v7<k>-g1`, and so on).
6. Check, and fail the build rather than adjust: every new rival cell is outside `U`; no new post
   tuple is in `P`; no new start repeats a training or tuning configuration; H7 and batch (b) share
   no cell or post. A rule that cannot be satisfied raises an error; it never relaxes a value.

The pool is counted by `python3 tools/eval/h7_rule.py` (counts only). The Evaluation Specialist
generates and seals H7 and batch (b) in the commits after this one; the generator `real_generate` is
called by nothing in this repository.

**Ledge tuning scenarios (tag `tn|`, #176).** Eight validation starts, two per kind, in
`evaluation/scenarios/tuning_ledge.json`, written by `author_ledge_scenarios`. Subject and other-rival
cells are among the 12 new training cells, except the two I3 decoy cells (same room and floor, 2 to 3
columns from the subject), which cost two pool cells and join `U`. Guard spans are new one-room spans
and join `P`.

**D1 "on screen" (decision #168).** The other rival is on screen at a frame if it is within 4
columns and 1 row of the agent on the world grid (the figure-sight predicate, R-V43), not merely
inside the 10 x 3 window. D1 fails if that holds at any frame. Seat observations are untouched:
only the evaluator's monitor reads the true state. The older room reading (#59) stays only as the
monitor class default for the history rows.

### 3.3 The H7 decision rule (decision #182, T41; frozen at the seal)

Written before any H7 or validation start exists and before any run. It replaces the
"wins minus losses not below the baseline's, interval not wholly below 50 %" wording of
`T28-retrain.md` section 7 item 3 (Gate 2 F8: that wording had two readings and a wrong
cut-off). It is implemented by `evaluation/h7_decision.py` and checked by
`tests/test_t41_h7_decision.py`, which compares the constants below with the module and an
independent re-implementation over every possible result.

```
H7_N_STARTS = 8
H7_N_GAMES = 16
H7_FAIL_UPPER_BELOW = 0.5
H7_ACCEPT_LOWER_AT_LEAST = 0.25
H7_ACCEPT_MIN_WINS = 4   (wins; #185, Gate 2 N1)
H7_STRATUM_MIN_STARTS = 4
```

These values are proposed by the Tech Lead worker and are **frozen at the seal**: they may not change
after the H7 file is sealed, and a change afterwards voids the seal.

**Unit of analysis.** The independent units are the **8 independent start configurations** (a
start pair and a guard layout). The run has **16 total games**: each start in both seat orders
(#181). The two games of one start share the start and the controllers are deterministic, so the
**effective n** is between 8 and 16 and not 16. The Wilson interval is computed over the 16 games,
the n the thresholds below are set for; this is optimistic, and the bar is therefore a "not
collapsing" bar, not a superiority test.

**Matched reference.** baseline-4 (path margin 1) against itself on the same 16 games (the same
8 starts, both seat orders), run **after the seal, in the same CLI call** as the policy run, so no
baseline result on H7 exists earlier to steer anything. Its results are read from the seat the
policy takes in each game.

**Score.** For the policy, W = 1, D = 0.5, L = 0. The score share `s` is the score divided by 16.
The interval is the 95 % Wilson interval of `s` with n = 16 (`evaluation.stats.wilson`).

**Three outcomes, defined before any run.**
- **FAIL**: any policy error, or any aborted game, or the Wilson upper bound of `s` is below 0.5
  (that is, 4.0 win-equivalents or fewer of 16; the upper bound is 0.495 at 4.0 and 0.526 at 4.5).
- **ACCEPT**: not FAIL, and the policy's wins minus losses is at least baseline-4's own on the
  same 16 games, and the Wilson lower bound of `s` is at least 0.25 (7.5 win-equivalents or more;
  the lower bound is 0.231 at 7.0 and 0.255 at 7.5), and the policy has **at least 4 wins** (#185,
  a draw cap: 0 W, 16 D, 0 L has score 8.0 and wins minus losses 0 but is not ACCEPT; it is
  INCONCLUSIVE).
- **INCONCLUSIVE**: neither. No other reading exists, and no rerun changes it.

Wilson 95 % interval at n = 16, by policy score (W + D/2):

| Score | 3.5 | 4.0 | 4.5 | 5.0 | 7.0 | 7.5 | 8.0 | 10.0 | 12.0 | 14.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lower | 0.083 | 0.102 | 0.121 | 0.142 | 0.231 | 0.255 | 0.280 | 0.386 | 0.505 | 0.640 |
| Upper | 0.463 | 0.495 | 0.526 | 0.556 | 0.668 | 0.694 | 0.720 | 0.815 | 0.898 | 0.965 |

**Wording.** ACCEPT does not establish statistical superiority over the baseline. It means: on
unseen starting configurations (start pairs and guard layouts) of a known, fixed map, the policy
was not worse than baseline-4 (path margin 1) by this bar. INCONCLUSIVE and FAIL are reported
with the same numbers, and nothing stronger is said of any outcome. A draws-only result
(0 W, 16 D, 0 L) is INCONCLUSIVE, not ACCEPT, by the 4-win minimum (#185, which replaces the earlier
tech-lead note that such a result was accepted by arithmetic). The passive-play check is still
criterion 4 (WAIT share and fallbacks, QA); the 4-win minimum is a floor, not a replacement for it.

**Claim wording (Gate 2 N3).** The one sentence that may be said of an ACCEPT is: the policy is
"not collapsing relative to baseline-4 on 8 unseen start configurations of the known map". The
policy sees its window position (`view_left`, `view_top`) and the map is fixed, so it can learn
the map by position. Never say it "beats" baseline-4, "navigates", or "reads the screen", and never
claim generalisation to other maps.

**Strata.** A start is `ground` if both rivals start on the ground floor (room row 2) and
`ledge` otherwise. Ground and ledge are reported separately **only where the stratum has at least
4 starts** (`H7_STRATUM_MIN_STARTS`, 8 games); below that the report says
"insufficient sample, no claim" and gives the raw counts as description only, with no interval. No ground-floor claim is made
from an insufficient sample (the pool has 3 ground cells, so a ground stratum of 4 starts cannot
occur). Strata never change the outcome.

**Screening limitation (#181).** The eight ledge tuning scenarios have no seat-B ledge mirrors;
seat-B behaviour on ledges is therefore not screened on validation. Both seat orders are kept in H7.

## 4. Freeze rule

1. `H6.json` is committed once and never edited. The CLI recomputes its
   SHA-256 and refuses to run on any difference (a missing file also refuses).
2. A change needs a new hash, a new commit and a note here, and voids every
   earlier held-out result.
3. **Run once per (weights, engine commit) (decision #64).** A real held-out run
   first appends a line to `evaluation/heldout/ledger.jsonl` (status `claimed`;
   keyed by the weights SHA-256, or by the scripted source hash for scripted-only
   runs, together with the engine commit), then runs. A second run for the same
   pair is refused. The same weights on a new engine commit are allowed: a re-run
   after a rule change is possible but visible, because both lines stay in the
   ledger and are reported. An aborted run still used its claim. A real run is
   also refused on an **unknown commit** or a **dirty tree** (any tracked change,
   or an untracked file under `evaluation/` or `tools/eval/`; the ledger files
   themselves do not count), so the commit in the key names the code that ran.
   Every refused attempt is recorded in `evaluation/heldout/refusals.jsonl`
   (status `refused`, the reason, the commit); a refusal claims nothing.
4. A held-out dry run (`--dry-run --split heldout`) uses WAIT seats on both
   seats, writes no ledger line and refuses any policy configuration.
5. MvM is test only and is refused on the held-out split.
6. T08 and T08-fix1 ran no policy on H6 (WAIT or scripted seats with a frame cap
   and a temporary ledger, for schema tests only). T09 ran it once, after
   T08-fix1 and T19; the result is in `RESULTS-T09.md`.

## 5. Runner policy (decision #24) and result rows

- **Fresh controllers per trial**, built for that trial only. One controller
  per worker and seat; seats never share an instance (the runner refuses it).
  A controller reported busy (an earlier call timed out and has not returned)
  makes the row a **harness error**: `harness_error: true`, `aborted: true`,
  `abort_reason: "harness_error:busy"`. It is not a quiet result.
- **Secret `seed_key`**: `--make-seed-key PATH` writes
  `secrets.token_bytes(32)` as 64 hex characters, mode 0600, never overwrites.
  A real run needs `--seed-key-file`; keys under 32 bytes are refused. The key
  is never written to a result or trace, only a short id. A dry run uses a
  public key and says so (`seed_key_id: dry-run-public`).
- **Aborted runs are reported**, never dropped: a runner cap (`max_frames`,
  `max_fallbacks`), a harness error or an exception each give a row with
  `aborted: true` and the reason. They count in the denominator as "not a
  success, not a win".
- **Row fields**: scenario, start id, seed, commit (and `dirty`), controller
  names, versions and weights hash, seat (`controllers.A/B`, `subject_seat`,
  `outcome.result_A/B`, `outcome.result_subject`),
  outcome, termination, success flag and reason, metrics, invalid, stale,
  replaced and fallback/busy/timeout counts, `seats.A/B.policy_errors` (PPO inference
  errors swallowed into WAIT, an integer for a policy seat, `null` otherwise; decision #84;
  the runner's own `seats.*.errors` excludes errors swallowed inside the policy controller, so
  `policy_errors` carries them, and the analysis prints "not recorded", never 0, where it is missing),
  decisions, measured latency
  (`time.perf_counter`), trace paths, forced stand-ins, `seed_key_id`.
- **Two-seat traces**: `traces/<scenario>/<start>/<config>-t<n>/` holds
  `seat-A.jsonl`, `seat-B.jsonl` (one line per decision, with the seat's
  observation and legal-list hashes) and `meta.json`. `--replay DIR` re-feeds
  the recorded inputs and compares the final snapshot hash with the trace and
  the meta file (exit 0 equal, 1 different). The split to replay against is read
  from `meta.json`, so a held-out trace needs no `--split` flag.

### Configurations and seat swap

A configuration names the seat A and seat B controllers: SvS, MvS, SvM, MvM
(S scripted baseline, M PPO). MvS against SvM is the seat swap for a duel.
A scenario start that forces the other seat to a stand-in (`wait`, `decoy`) runs
only configurations whose letter for the forced seat is S. With the subject in
seat A that is SvS and MvS (SvM would repeat SvS and MvM would repeat MvS
exactly), so "M against S" means the PPO rival as the subject (MvS) against the
baseline as the subject (SvS), each against the same stand-in. With the subject
in seat B (the mirrored starts, decision #65) it is SvS and SvM. Seat B is also
covered in the rival-against-rival starts (F5-c and H6).

## 6. Comparison plan

1. Tuning dry run: `--dry-run`, SvS, every scenario. Plumbing only; the rows are
   labelled and are not evidence of play strength.
2. Tuning comparison: MvS and SvS on D1, B2, I3, F5 with the subject in seat A,
   SvM and SvS with the subject in seat B (the mirrored starts); F5-c also SvM.
   At least 3 trials per start and configuration.
3. Held-out (T09, once): `--split heldout --configs MvS,SvM`, seed key from
   `--make-seed-key`, at least 3 trials per start and configuration.
4. Analysis: `tools/eval/analyze_results.py results.json`.

### The pre-registered T09 bar (decision #77)

Written here before the held-out run. The PPO rival is called better than the
scripted baseline on H6 **only if it wins at least 14 of the 16 held-out duels
(7 of 8 per 4 starts) and there is no aborted duel.** The 16 duels are the 8 starts
with the seats swapped (MvS and SvM). A draw (time up) is not a win and an
aborted duel is not a win. Anything below the bar is reported as
**"not supported"**, with the full numbers: wins, draws, losses and aborted duels per
start, per seat and overall, with the Wilson intervals, and the most
training-like starts labelled. No other reading of H6 is a strength claim, and
the bar is not moved after the run.

### How much each size can show (95 % Wilson lower bounds, computed)

| Sample | Best case | Next |
| --- | --- | --- |
| 16 held-out duels (8 starts, seats swapped) | 16 of 16: 0.81 | 14 of 16: 0.64, 13 of 16: 0.57, 12 of 16: 0.51, 11 of 16: 0.44 |
| 8 outcomes (the superseded 4-start H6) | 8 of 8: 0.68 | 7 of 8: 0.53 |
| D1, B2, I3 scenario with 6 starts (3 plus 3 mirrored) | 6 of 6: 0.61 | 5 of 6: 0.44 |
| any scenario with 3 starts of one seat | 3 of 3: 0.44 | 2 of 3: 0.21 |

So three starts alone can never put a scenario's interval above 0.44, and
six starts not above 0.61; scenario rates are descriptive. The bar of 14 of 16
is stricter than the point where the lower bound first clears 0.5 (12 of 16);
that is the approved bar and it stays.

### Seeds are not independent trials

T07-run1 Evaluation E3 found that duels of one start pair gave identical results
across seeds: the baseline and the argmax policy are deterministic, and the
engine's RNG is rarely consulted. The analysis therefore reports, per condition
(scenario, start, configuration), the **rows run** and the **distinct final
snapshots**, and computes its rates and intervals over the distinct outcomes
(`n`), not over the rows (`n_rows`). Three trials of one start with one final
state are one trial. Independent evidence comes from distinct starts and the two
seats, not from seed repeats. With fewer than 3 distinct outcomes an interval is
printed but flagged `n<3`. A study that wants more independent trials adds
starts, which for H6 means a new frozen set.

### Win, draw, loss and mirrors

Win/draw/loss are reported per controller (M or S) over both seats, with the
split by seat A and seat B, 95 % Wilson intervals, and aborted rounds in the
denominator. A mirror match (the same kind of controller in both seats: SvS,
MvM) is **one trial**, reported as seat A wins, seat B wins and draws, never as
two controllers.

## 7. Plumbing requests (not done here; `pop/` is not ours to edit)

1. `ScenarioEpisode` (`evaluation/spec.py`) sets `kid.hp` and `disguised` on the
   duel's private rivals after every `reset`, and reads `_duel`. A public set-up
   hook on `VersusEpisode` (hearts, disguise, no change of rules) would remove
   that. T19 changes the engine now; the tests in `tests/test_eval_*.py` fail
   loudly if it moves.
2. `pop.versus_runner.snapshot` reads `_duel.snapshot()` when the episode has no
   public `snapshot`; the same request.

## 8. Not in this protocol

Playtests, reflections, balance numbers and any Student decision are Saad's.
This document changes no rule, number or approved criterion.
