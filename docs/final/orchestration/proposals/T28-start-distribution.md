# T28 start distribution for training and tuning (proposal, Step A of T28-prep)

Decision #169 (Saad, 2026-11-30): include valid upper-ledge starts in training and tuning; propose a
distribution covering ground-floor and upper-ledge starts; keep strict separation from the held-out
starting configurations. Decision #172: this prepares; it does not authorise training.

Author: Evaluation Specialist worker, task T28-prep Step A. Base: 263ed10 (review of
`proposals/T28-retrain.md`@0e63b4a). **Nothing here is wired into the trainer** (Step B does that),
**no H7 or validation start was generated, hash-ordered or sealed**, no training, no H6 run, no paid
call. Every number marked (proposed) is for Saad to accept, change or refuse. All counts come from
read-only scripts in `evaluation/t28prepdist/`, with their saved output next to them.

## 1. The finding that shapes everything

The 30 x 6 world has 136 walkable floor cells (the `evaluation.spec._floor_ok` test). By the room row
of the cell: 45 ground (room row 2, a room's bottom walk), 41 mid (row 1), 50 upper (row 0). **All 40
cells used so far (training, default starts, tuning scenarios, H6) are ground cells.** So 91 of the 96
cells that are still free are upper or mid ledges, and only 5 are ground.

Consequence for the plan: H7 is drawn from what is free, so it will be about 95 % ledge starts
whatever the training set is. Training only on ground starts would test H7 on terrain the learner
never saw. The proposal below puts half of the training start slots on ledges, so the stratum H7
mostly measures is also trained. This is why #169 matters; it is not a matter of taste.

## 2. Definitions

- **Ground start**: a walkable cell on a room's row 2. **Ledge start**: a walkable cell on room row 0
  (upper) or row 1 (mid). "Valid" means: a floor cell by `_floor_ok` (not a loose tile, plate, spike,
  gate, air or wall), and connected (section 3).
- **Cell identity**: a world cell `(col, row)` on the 30 x 6 grid, from `pop.window.build_world`.
- **Pair**: the two rival cells of one duel; the trainer already plays both seat assignments and both
  start orders of every pair (`COMBOS`).

## 3. Reachability check (map only)

`evaluation/t28prepdist/reach_counts.py` builds a directed movement graph over the world tiles with
no engine, policy or run log. Moves follow the baseline's own room model (`agents/baseline.py`
`RoomView.predict`): walk to an adjacent supported cell; step off an edge and fall (2 rows hurts, 3
kill, spikes kill, off the world kills); hang and drop (one row less); climb up to the ledge ahead
and above when the cell above is air; spikes, loose tiles under delay and plates are not modelled
as hazards beyond "do not stand on spikes". A second level adds standing and running jumps of 3 and 4
cells. The **trunk** is the strongly connected component of the default start A. A cell is
**strong** when it is in the trunk, which means it can reach every other trunk cell and be reached
from them. (Output: `reach_counts.out`.)

| Level | Trunk size | Floor cells strong | Not strong |
| --- | --- | --- | --- |
| no jumps | 136 nodes | 126 of 136 (upper 50, mid 41, ground 35) | 10, all ground, rooms 4 and 5 bottom row, behind spikes |
| with jumps | 146 nodes | 136 of 136 | 0 |

- Every upper and mid cell is strong without jumps. A ledge is never a dead end on this map: either a
  climb or a drop brings a rival back to the trunk.
- The 10 non-strong ground cells (world cols 1 to 5 and 24 to 28 on row 5) need a jump over the spike
  at the middle of rooms 4 and 5. Three of them are **existing training starts** (`(4,5)`, `(24,5)`,
  `(25,5)`); they work because the baseline and the policy can jump. They stay; the 12 new cells are
  strong without jumps.
- Not checked: whether a plate closes a gate on a route, whether a particular guard sees a route, and
  whether the real engine agrees with the baseline's model on every edge. The check is conservative
  on movement (no jumps) and optimistic on traps. The Tech Lead's wiring step should add a test that
  plays every proposed pair in the engine for a few frames and fails if a start is rejected.

## 4. The proposed distribution (proposed)

### 4.1 Training set T: 16 pairs, 28 cells, three kinds

Built by a written rule with its own hash tag `tr|` (`propose_training_set.py`, a tag that H7 `h7|`
and validation `v7|` never use). The rule reads the world map and the used-cell lists only:

1. Eligible new ledge cell: a floor cell on room row 0 or 1, strong without jumps, not in `U_old`
   (training, default, scenario or H6 cells), and not on the same world row within 5 columns of a
   default guard post (sight 4 plus margin 1). 91 cells qualify (50 upper, 41 mid).
2. Per room, take the first by `H("tr|cell|<col>|<row>")` among upper cells and among mid cells: 6 rooms
   x 2 = **12 new ledge cells**, two in every room.
3. Four **ledge-ledge** pairs: in `H("tr|pair|...")` order, each cell takes the first unused cell in a
   different room at least 9 columns away (the H7 separation, #165).
4. Four **ground-ledge** pairs: each of the four left-over ledge cells takes the first existing
   training ground cell (by `H("tr|ground|...")`) in a different room at least 9 columns away.
5. Facing: `+1` if the first hex digit of `H("tr|face|...")` is even, else `-1`. Hearts 3, no
   disguise.
6. The 8 existing ground-ground pairs (`TUNING_STARTS`) stay unchanged.

| Kind | Pairs | New cells | Multiplicity | Share of pair weight |
| --- | --- | --- | --- | --- |
| ground-ground (existing `TUNING_STARTS`) | 8 | 0 | 1 | 33 % |
| ground-ledge | 4 | 4 (one ledge cell per pair) | 2 | 33 % |
| ledge-ledge | 4 | 8 | 2 | 33 % |

The multiplicity is how often a pair's four combos (2 seats x 2 orders) appear in the trainer's
round-robin list: 24 pair units, **96 combos per cycle** against 32 today. Start slots by stratum
(weighted): ground 24 of 48 (50 %), mid 12 (25 %), upper 12 (25 %). Ledge slots 50 %. No trainer
sampler change is needed beyond repeating combos in the list. (Output: `check_separation.out`.)

The 16 pairs are in `evaluation/t28prepdist/train_distribution.json` (generated, not committed to any
trainer path). The 12 new cells, as `(room, row, col, facing)` per start, are in the report and the
JSON. Pair separation is 9 columns or more for the 8 new pairs and for 3 of the 8 old ones (11 of 16
pairs, 79 % of weight). Old pairs with a smaller gap stay; H7 pairs are at least 9 apart, which is a
disclosed shift toward "must search" at test time.

Guards: **training keeps the two default posts** (`arena.GUARD_POSTS`, both on world row 5).
That is the existing scheme. H7 changes the guard layout, so "unseen guard layouts" remains part of
the H7 claim and is not covered by this distribution. Optional (Saad's choice, not proposed as
default): train on 3 to 4 extra guard layouts from the 167 new within-room spans, added to the used
posts `P` so H7 stays disjoint. It adds a trainer-input change and a second axis of variation; I
would not add it in the same run as the start-row change, because a good or bad result could not be
attributed.

### 4.2 Tuning (validation batch (a)): extend with ledge scenarios, rule only (proposed)

The 23 tuning scenario starts (D1, B2, I3, F5) are all ground cells. They are validation, so I did
not generate or edit any. Proposal for Step B: add **8 ledge scenario starts, two per kind**, drawn
by the same hash rule with a new tag `tn|`, whose **rival cells come from the 12 new training ledge
cells** (validation may share cells with training, as the existing scenarios and training already
do) and whose guard spans are new within-room spans not in `P`, added to `P`. They cost no H7 pool
cells. Monitors and scenario definitions are unchanged; only the geometry is new. Because they are
validation, they are authored once and committed in the same commit as the H7 rule, before any run.

### 4.3 Not proposed

Starts on loose tiles, plates, spikes, gates or air; starts that depend on a jump to reach the trunk;
changing hearts or disguise at the start; weighting by performance (never; no weight may be set from
a result).

## 5. Strict separation from H6 and the H7 / validation pool

**Rule for the separation (proposed, to be written into the Step 0 rule): every cell used by
training, default starts, tuning scenarios and H6, and every post in `P`, is an input `U` / `P` of
the H7 rule, and so is excluded from H7 and validation batch (b) by construction.** The 12 new cells
join `U`. Counts (all from `check_separation.out`, `reach_counts.out`):

| Check | Result |
| --- | --- |
| T cells (28) intersect H6 cells (16) | empty |
| 12 new cells intersect any used cell (training, default, scenario, H6) | empty |
| Old training cells intersect H6 | empty (as T07-fix1) |
| H6 file hash | `d013152a...a5266`, equals `HELDOUT_SHA256`; ledger 1 row (read, not changed) |
| Training guard posts | the default two; no H6 or new post used in training |
| `agents/rl/**`, `tools/rl/**` read `evaluation/heldout/` | no (docstring in `env.py` only) |

Pool left for H7 and batch (b), as a plain set difference (strong, floor, not used), before any hash
ordering:

| Quantity | Before T | After the 12 new cells (proposed) |
| --- | --- | --- |
| Free strong cells | 95 | 83 (upper 44, mid 35, ground 4) |
| Disjoint 9-column pairs guaranteed (col <= 10 against col >= 19) | 35 | 29 (L 29, R 30) |
| B options per A at 9 columns | min 36 | min 32, median 38, max 57 |
| Needed | 16 pairs for H7 (8) and batch (b) (8) | same |

The pool still has 29 guaranteed disjoint pairs against 16 needed, so the H7 rule's "fail rather than
adjust" step will not trip on cell exhaustion. World rows of the pool: row 0: 23, row 1: 14, row 2: 1,
row 3: 21, row 4: 21, row 5: 3. By room: 12, 14, 12, 15, 14, 16.

**Neighbourhood, an honest limit.** Cell-disjoint is not the same as unrelated. 83 of 83 pool cells
share a room and a room row with some training cell, and 19 sit exactly one column from a training
cell on the same row. H7 then tests unseen cells and pairs on a known map, not a different kind of
terrain; this is the claim #172 states and the claim wording must keep. Option **S2** (proposed as
default, Saad's choice): also keep out of H7 and validation every cell within one column, on the same
world row, of any training cell. It removes 19 more: pool 64 (upper 35, mid 26, ground 3), disjoint
pairs 21 against 16 needed, B options min 23. It still satisfies the rule and removes the weakest
exposure. If Saad prefers more room for the rule's own filters, plain cell-disjoint (29 pairs) is
the fallback; I would not go below it.

**H7 stratum, stated plainly.** After training, the free pool is ledge-only except 3 or 4 ground cells,
so H7 will be 94 % to 96 % ledge. Training now sees ledges for 50 % of its start slots, which matches
the intent of #169, but H7 cannot report a ground-floor result of any size. The result report must
tabulate H7 by stratum and not claim ground-floor generalisation. A stratified H7 (for example 4
ground rival cells) is impossible without reusing H6 or training cells, which breaks the separation;
I do not propose it.

## 6. What Step B must do with this

1. Add the 12 new cells (and the 8 `tn|` scenario guard spans once authored) to the H7 rule inputs
   `U` and `P`; add the S2 keep-out if Saad takes it. State the stratum definition and the pool
   filter (strong, floor) in the rule text, with `evaluation.spec._floor_ok`.
2. Wire `train_distribution.json` into `tools/rl/env.py` as the training start list, with the
   multiplicities above as repeated combos. This changes the trainer's start list, so the trainer
   comment "ONLY the tuning starts" and any test that names 8 starts and 32 combos change with it.
3. Tests, failing first: (a) every training cell is a `_floor_ok` cell and strong in the graph;
   (b) T has no cell in H6 (read through the hash-checked loader in the test, never in `tools/rl`);
   (c) once H7 exists, T and `U` are disjoint from H7 cells and `P` from H7 posts; (d) training
   code still never reads `evaluation/heldout/`; (e) each pair loads in the real engine.
4. Report the new training set size honestly in the training record: 16 pairs, 28 cells, 96 combos
   per cycle, ledge slots 50 %, default guards only.

## 7. Confounds and risks

- Training time per episode changes with ledge starts (longer searches). The 85-minute estimate in
  the retrain proposal is unmeasured for this mix; the first minutes of a run will show it.
- 50 % of start slots on ledges lowers the share of the old ground-only starts the baseline is tuned
  on. That is the point of #169; it changes what "the training distribution" means and must be
  disclosed next to the claim.
- The distribution was chosen before any H7 start exists and without a policy result, so it cannot
  be tuned to H7 (the pool is the complement of this choice, not the other way round).
- The movement graph is the baseline's model, not the engine. A cell it calls strong could still be
  awkward in play (a trap on the route). The in-engine load test in section 6 is the cheap guard.

## 8. Reproduce

```
python3 evaluation/t28prepdist/reach_counts.py
python3 evaluation/t28prepdist/propose_training_set.py
python3 evaluation/t28prepdist/check_separation.py
```

Saved output: `reach_counts.out`, `propose_training_set.out`, `check_separation.out`. The scripts
read the world, `TUNING_STARTS`, the tuning scenarios and H6 cells and posts as rule inputs; they do
not hash-order, write or seal any H7 or validation start.

## 9. Decisions for Saad

| Choice | Proposed |
| --- | --- |
| Ledge share of training start slots | 50 % (alternative: any other; lower leaves H7's stratum under-trained) |
| Pair mix | 1/3 ground-ground, 1/3 ground-ledge, 1/3 ledge-ledge |
| Neighbourhood keep-out S2 | on (one column, same row) |
| Extra guard layouts in training | off (default guards only) |
| 8 ledge tuning scenarios | add, rule only; authored in Step B |
