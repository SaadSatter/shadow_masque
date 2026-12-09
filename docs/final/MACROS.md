# Macro layer and scripted versus baseline (task T05)

Status: implemented on `task/T05`, awaiting QA (Gate 1) and the Evaluation
Specialist (Gate 2). Everything marked *proposed* needs Saad's approval; the
macro vocabulary is a CQ-1 item.

Code: `agents/macros.py` (executor, controller), `agents/versus_baseline.py`
(policy). Tests: `tests/test_macros.py`, `tests/test_versus_baseline.py`.

## Vocabulary (*proposed*)

| Macro | What the executor does | Done when / fails when |
| --- | --- | --- |
| `BLEND` | Careful steps along the floor, pause two waits (about 12 frames) at the end of the stretch, turn (4 frames). Matches a guard's patrol shape (step 8, pause 12, turn 4) | done after one leg; fails on timeout |
| `DISGUISE` | Walk to the nearest figure whose posture is `downed` (own cell or the cell ahead), `TAKE` (always legal, R-V26; a `last_result.effect` of `no_uniform`, acting seat only, means the body was already stripped) | done when `me.disguised`; fails `no_target`, `unreachable`, `no_uniform` (cell remembered, not retried) |
| `WAIT` | `WAIT` | done at once |
| `FOLLOW` | Approach the nearest suspected figure to 3 cells, same row, face it | done `in_range`; fails `no_target`, `unreachable` |
| `STRIKE` | Draw when within 5 cells (3 if disguised), approach, face, then: `LUNGE` if the target is unarmed, knocked down or facing away; `SWEEP` if it is armed and facing me (a sweep is not blocked by a blocker, and a lunge on a knocked-down body always hits, R-V12); a different stance if its stance is low | done when the target is gone after an attack; fails `no_target`, `unreachable` |
| `FLEE` | Leave the room by the edge away from the nearest armed figure or rival, else the other edge, else a pit in the bottom row, else a shaft up that is known to work (T05-fix1) | done on a new room or no threat; fails `cornered` |
| `CLIMB` | Change floor, both ways (**confirmed by Saad, decision #31**). Parameter `direction`: `up` plans to a pose from which `UP` climbs to a higher row, or tries `UP` in the top row to leave by a shaft (one column and facing at a time, remembered); `down` walks off a ledge for a fall of one row, or hangs from the ledge (`DOWN`) and lets go (`DOWN`) so that a two-row fall costs no heart (R-D17), or leaves through a pit in the bottom row. No direction: the nearest of either, up first | done when the row changed (`climbed`, `dropped`) or the room changed (`new_room`); fails `no_climb` |
| `SEARCH` (*addition*) | Leave the room by the exit toward the room seen least recently (never-seen first): a side edge, a pit down, or a shaft up. Rooms this seat fled from are tried last. Careful steps when disguised, leaps only if walking cannot reach the exit. `prefer: down` (the baseline asks for it) puts the pit first among unseen rooms, so the lower floor is seen early | done on a new room; fails `no_edge` |
| `RIG_TRAP` | Reserved; reported `failed: reserved`, never played | |

`SEARCH` is not in the G1 list. Without it nothing moves a seat between rooms
(the rival starts in another room), so the PPO rival would need it too.

## Executor rules

- Deterministic; plans only from the observation and legal tuple. A target is
  chosen from observed attributes (position, posture, motion, armed). The
  figure `kind` is read only for the label `"rival"` (visible: an undisguised
  rival is shown as a rival); a disguised rival is found by tells, not by id.
- **Queue-ahead.** Each decision plans from `me.motion.to` (where the current
  move ends), so the returned input starts the frame the move finishes. A step
  (8 frames) always chains without a gap at the 6-tick cadence; a run (4)
  leaves 2 idle frames per decision, so blending walks.
- **Re-validation.** Every returned input is checked against the current legal
  list; an input legal only later (for example `TAKE` before arriving) is
  replaced by `WAIT` and asked again (counted in `executor.substituted`).
- **Reporting.** `executor.events` has `macro_done` / `macro_failed` with a
  reason; `MacroController.log` has one row per decision. A failed macro is not
  re-run for 5 decisions, and a stuck pose (5 decisions, no motion) or more
  than a per-macro decision cap fails it (`stuck`, `timeout`).
- **Moves that end out of sight.** While a move is in progress and the observation masks where it ends (`motion.to` is null: a climb up a shaft, a flip over the edge), the executor sends `WAIT`. An input queued then would run in a room not yet seen, and a direction pressed during a hop turns it into a flip (R-V22). A finished wait keeps the `to` of the move before it, so the planned pose ignores `to` for a wait.
- **Vertical planning (T05-fix1).** `FieldView` adds the engine's fall rules to the room model, from this room's tiles only: a fall of one row is safe, two rows cost a heart, three kill, and a fall from a hang counts one row less (R-D17). A pit in the bottom row is planned as leaving the room downwards, assuming a floor at the top of the room below (a pit looks the same whether or not a room lies below, so the view cannot know). A climb up needs the cell above open and the cell ahead of it floor, so the top-row climb is tried per column and facing. Cells in front of a standing guard-looking figure cost extra when this seat is not disguised.
- The room model is `agents/baseline.py` `RoomView` (the midterm baseline's
  published-rules model), extended so that standing figures stop a walk but a
  jump flies over them (R-V22).

## Baseline heuristics (`VersusBaseline`, `kind: scripted`)

> **Engine rules changed since this section was written (DOCS-PT9, #248 to #284).** The bot code below is unchanged
> (historical baselines keep their names and byte-identical sources), but the engine it plays on is not. A lunge on a
> knocked-down body no longer hits: it is spent (R-V12, the "always hits" remarks below are history). A careful step
> onto a spike cell now kills a rival (R-V51); `baseline-4-spk1`, `baseline-disguise-spk1` and `baseline-weapon-spk1` to
> `spk4` (`agents/spike_aware.py`, `agents/protected_aware.py`, `agents/hold_aware.py`) are the corrected versions
> (R-V54, R-V57, R-V58). A guard has 2 hidden hearts (R-V59), so "one clean hit" fights against a guard take two hits.
> A thrown sword continues into the next room (R-V49). No macro, action or observation changed.

First match wins: (0) a knocked-down figure within 3 cells in the row, not
disguised: `STRIKE` (a lunge always hits, R-V12); (1) one heart and an armed or
suspected figure within 4 cells in the row: `FLEE` (an unarmed rival cannot cost
a heart, so it is not fled from); (2) a rival, or a guard with a tell: `STRIKE` (`WAIT` if currently
unreachable); (3) a guard with a weak tell: `FOLLOW`; (4) not disguised and a
downed guard in view: `DISGUISE`; (5) not disguised, exactly one standing
guard in view (T05-fix1; an armed guard wins too often to fight at will):
`STRIKE` only when the matchup favours it, that is full hearts and the guard
knocked down, or unarmed with its back to me; if it is armed or sees me (its row,
in front, within 4, no wall; #161) within 3 cells, `FLEE` the room when it is more
than 2 cells away and `STRIKE` when closer (running from an engaged guard costs
more hearts than the fight); if it is unarmed and cannot see me, `WAIT` up to 40
decisions for its patrol to turn its back; if it is on a lower row and I have full
hearts, `CLIMB` down to its row; otherwise go on to (6); (6) disguised and suspicion
over 50, or one heart: `BLEND`; (7) `SEARCH` (`prefer: down`).

Tells (all visible to a human): a "guard" that jumps, climbs or flips; one
that runs unarmed (real guards run only chasing, sword drawn); one motionless
over 24 frames while unarmed (a patrol pause is 12); one facing me in its
4-cell sight line that has not drawn within 12 frames while I am not
disguised (a real guard draws within 3). Weak tell: motionless 12 frames or
in sight and unreacting. The sight range 4 is a published rule (R-V14), not
hidden state. The baseline never receives the other seat's observation, the
episode or the seed.

Known limits: no trap rigging; stance play is one-step (a sweep, then a lunge
inside the 10 knocked-down frames); a lone-guard fight can still cost a heart
or two when the guard is adjacent at the start; the shaft-up search is blind (it
tries one column and facing at a time and remembers what worked); a mirror
match is decided by seat order (seat A resolves first), see Results.

## What the baseline remembers (disclosed; Gate 2 asked for this)

All of it is this seat's own observations, in plain counters. `reset(seed)`
clears all of it.

| Keeps | Lives | Used for |
| --- | --- | --- |
| Figure tracks in the current room: per standing guard-looking figure, frames motionless, frames in sight without drawing, whether it ever leapt or ran unarmed | until the room changes | tells (rules 2, 3) |
| Rooms visited, by opaque label: visit count, the decision it was last seen, which neighbour each exit led to | whole duel | room bookkeeping for `FLEE` and exits; no longer the `SEARCH` memory (see the next two rows) |
| `seen_cells` (T28): every world cell this seat has had in its 10 x 3 window, as scroll origin plus window cell, with the decision it was last in the window (`agents/macros.py`) | whole duel | `SEARCH` order: head for never-seen cells first, then the least recently seen |
| `rival_seen` (T28-fix1): the other rival's last world cell and the decision it was seen, from `figures` only; cleared when this seat is within 4 columns and 1 row of the spot and the rival is not there | up to 30 decisions (`PURSUE_FOR`) | chase a rival that has stepped out of the 4-column sight; `STRIKE` and `FOLLOW` head for the spot |
| Rooms fled from: the decision and the hearts it fled at | 120 decisions (about 12 s), or the whole duel if it fled on its last heart | `SEARCH` tries them last |
| Top-row (column, facing) pairs that climbed out of a room, and pairs tried that did nothing | whole duel | blind shaft search, `CLIMB up` |
| Downed bodies whose uniform was already taken | whole duel | `DISGUISE` does not retry them |
| Macros that failed recently | 8 decisions | no immediate retry |
| Guard-wait counter | until no figure is in view | the 40-decision wait in rule 5 |

The PPO rival (T07) keeps no such memory unless its encoder is given it; read
the comparison with that in mind.

## Results (this sandbox, Python 3.13)

Fixed starts, seats swapped, 2 seeds each, 5-minute duels, win = baseline wins.
Tuning starts (used while fixing bugs; two starts x 2 seats x 2 seeds):
vs WAIT 8/8, vs Random 8/8. Held-out starts (four starts, first run after the
fixes; no thresholds were changed after looking at them): vs WAIT 16/16, vs
Random 16/16. The start lists are in `tests/test_versus_baseline.py`. Caveat:
the baseline was debugged on the default arena start, which is also tuning
start 1; both opponents are passive, so these numbers show competence against
passive seats only, not against the PPO rival.

### T05-fix1 (this worktree, Python 3.13.5 via `uv run`)

- Default arena start, vs WAIT, 4 seeds x 2 seats: rooms 4 and 5 both reached
  8/8, uniform obtained 8/8 (`test_from_the_default_start...`). Before the fix:
  rooms 4 and 5 not reached from the lower floor, no uniform (Gate 2, Gap 1).
- Lone guard from a guard-room start (rooms 4 and 5, 2 seeds x 2 seats): 0
  deaths in 8/8 (before: 8/8 lost).
- Lower-floor tuning starts (two, seats swapped, 2 seeds): vs WAIT 8/8, vs Random 8/8.
  New held-out lower-floor starts (seven, frozen before the fix): vs WAIT 28/28, vs Random 27/28.
  Older top-row held-out starts: 16/16 and 16/16.
- Random starts in every room (40 duels, sampler seed 99, seats alternating, 3,600
  frames, vs WAIT): 39 wins, 0 losses, 1 timeout (QA's earlier sweep: 22 W, 8 L, 10 T).
  Vs Random (sampler seed 7): 37 W, 3 L, 0 T.
- Baseline vs baseline, default starts, 12 swapped duels: 0 draws, all won by seat B
  (the same trace every time, as the baseline is deterministic; seat A resolves
  first). Random starts (24 duels): 10 W, 7 L, 7 T from one side's view.

Throughput (baseline vs Random, 5 seeds x 2,000 frames, cadence 6, decisions
counted for both seats): default runner about 2,100 per second; fast path
(`copy_mode="json"`, `threaded=False`) about 3,000 per second.

## `baseline-disguise`: the disguise specialist (task T43, ARCH-2 backlog)

A second scripted opponent, `agents/disguise_baseline.py`, labelled `kind: scripted`, name
`baseline-disguise`. Baseline-4 (`agents/versus_baseline.py`, path margin 1, the one the evaluation
compares the PPO policy with) is unchanged byte for byte; a test pins the hashes of its three source
files and its input traces on fixed starts. No engine, observation, action or macro-vocabulary
change: the same executor, the same nine macros, the same `MacroController`.

It reads one observation and the legal list, like every seat. It imports only `agents.macros` and
`agents.versus_baseline`; a test fails if it reaches for the engine, `random`, `time`, the evaluator
or `agents/rl`.

| Situation | Baseline-4 | `baseline-disguise` |
| --- | --- | --- |
| Not disguised | its rules | the same rules, except a lone guard is worth fighting at 2 hearts, not 3 (`FAVOUR_HP`) |
| Disguised, rival or moving suspect in view | STRIKE | STRIKE (the same), on foot while a guard faces it |
| Disguised, a guard-looking figure that only stands still | STRIKE it (a stationary guard counts as a tell) | leave it: striking a guard breaks the cover for nothing |
| Disguised, a guard faces it in sight | SEARCH, which may leap a gap | BLEND (careful steps, a pause, a turn) up to 12 legs; leaps raise a meter at +6 per frame (R-V19, R-V24) |
| Highest suspicion seen | BLEND above 50 | BLEND above `CALM` = 35, under the B2 "low" line of 50 (decision #58; this is the bot's own margin, not a B2 criterion) |
| Disguised, a maybe-guard to look at | FOLLOW | FOLLOW only below 20 suspicion |
| One heart left | FLEE or BLEND at suspicion | BLEND (keep the disguise) |

Selectable by name beside baseline-4, defaults unchanged: `agents.modes.make_controller("baseline-disguise")`,
`python -m server --rival baseline-disguise`, `web.bridge.make_game(rival="baseline-disguise")`,
page `?play=baseline-disguise` (or `?rival=baseline-disguise`). It is not a menu mode: `MODE_IDS`, the
manifest and the chooser keep the three of T22.

Measured on the tuning and validation-b starts (recorded episodes in
`docs/final/orchestration/evidence/T43/`, replayed by `tests/test_t43_evidence.py`): B2 starts, highest
suspicion 24 against 88 for baseline-4 and all six starts under 50. Where baseline-4 already takes the
uniform (D1, F5) the two take it at the same frame. It does not search for guards or for the rival
better than baseline-4: both inherit SEARCH, which can pace one room for the rest of a duel when no
guard is in view (V7-1, V7-2, V7-7 in 3,600 frames).

## `baseline-weapon`: the weapon specialist (task T44, ARCH-2 backlog)

A third scripted opponent, `agents/weapon_baseline.py`, labelled `kind: scripted`, name
`baseline-weapon`, for diversity of play style in the opponent pool (#194), not dominance: it is not
meant to beat baseline-4. Baseline-4 and `baseline-disguise` are unchanged byte for byte (a test pins
the hashes of their sources and their input traces on fixed starts). No engine, observation,
action-contract or macro-vocabulary change: the same eight macro names, the same `MacroController`,
and the same inputs a human sends (DRAW, THROW, DOWN, SWEEP).

How it is built: the policy (`WeaponBaseline`) is baseline-4's rule list plus one override, and the
executor (`WeaponExecutor`) plays three existing macros a little differently, as `DisguiseExecutor`
does. Nothing is added to `MACROS`. A scripted-only parameter, `FOLLOW` with `fetch: True`, means
"walk to the nearest loose sword in view and kneel for it"; the PPO policy cannot ask for it, and a
learned retrieve or throw would need a new macro or action (CQ-1, not approved, #197).

| Situation | Baseline-4 | `baseline-weapon` |
| --- | --- | --- |
| Sword gone (thrown or knocked away; `me.armed` false, DRAW not legal), a loose sword in view | no way to pick it up; it searches on unarmed | FOLLOW with `fetch`: walk to the sword, DOWN to take it (R-V09, 6 frames). Not while an armed figure or a rival is within two cells in the row, or a standing figure is between it and the sword |
| Armed, target in its row 3 to 6 cells ahead, no wall between, throw cannot be blocked | walks up and lunges | THROW (R-V08), then retrieve. Cannot be blocked means: the target is unarmed, or its stance is not the thrower's, or its back is turned. Not on the last heart, not at a knocked-down target, at most 4 per duel. T44-c1: only when the sword can be recovered, meaning the target's cell is solid floor in view and the cell behind the target is free floor in view (a hit pushes the target off the sword; otherwise the target would keep standing on it, and a body stops a walk) |
| Target in its row, not yet armed | draws within 5 cells | draws at once (`ARM_RANGE` is 8, baseline-4's is 5, but a rival is seen only within 4 columns, so both draw at the same moment on every dev start; no behavioural difference, measured: T44 Gate 2, N1) |
| No sword, a target beside it | waits (a lunge and a draw are both illegal) | SWEEP (needs no sword, R-V11) |
| Everything else | its rules | the same rules |

T44-c1 (Gate 2 finding M1): a seat that waits to kneel because an armed figure or rival is within two cells
gives up waiting after 8 decisions (48 frames) and goes for the sword anyway, so a rival that stays near
without attacking cannot keep it unarmed for the match.

The rival is seen only within four columns and one row (#155), so in practice the throw happens at
three or four cells and the earlier draw rarely matters; the retrieve and the sweep do the work.

Selectable by name beside baseline-4, defaults unchanged: `agents.modes.make_controller("baseline-weapon")`,
`python -m server --rival baseline-weapon`, `web.bridge.make_game(rival="baseline-weapon")`, page
`?play=baseline-weapon` (or `?rival=baseline-weapon`); it ships in `game.zip` (`AGENT_MODULES`, with a
test that the unpacked archive loads it). Not a menu mode.

Measured (recorded episodes in `docs/final/orchestration/evidence/T44/`, replayed by
`tests/test_t44_evidence.py`; synthetic starts and validation-b V7-4 only): after it loses its sword
it re-arms in 30 frames where baseline-4 never does; against an unarmed rival four cells ahead it
throws once, takes the sword back and wins as baseline-4 does; on V7-4 against baseline-4 it wins where
baseline-4 (as A) loses. On the validation-b V7 starts (seed 0, 1,200 frames, against the start's stand-in and against
baseline-4) its trace differs from baseline-4's in 3 of 16 runs (V7-4, V7-5, V7-6; the other starts are identical,
because no rival comes within four columns or no sword is lost), and it throws only in those. Known limits: it throws
rarely (the rival must be visible, so within four columns); it re-sheathes when SEARCH asks for UP
(the executor's stock rule), so it is not armed all the time; a thrown sword that lands behind a
standing rival is not fetched until the rival moves or is swept.

## `baseline-lurk` and the WAIT-only seat: training and evaluation references (task TR-2-I, #210, #211)

> **Measured under the previous combat rule (before R-V22a, #228).** Every TR-1 and TR-2 development number, threshold and result quoted in this document was produced before the airborne-lunge rule R-V22a (#228, #229). Historical text and numbers are unchanged; see `docs/final/PT2_IMPACT.md`.

Two scripted seats in `agents/lurk_baseline.py`, both labelled `kind: scripted`. Neither is a baseline in the
sense of the headline comparisons, neither is a strength claim, and neither is offered in `agents.modes`, the
server or the web build. Baseline-4 (`agents/versus_baseline.py`) is not edited: a test pins its outcome hashes
on fixed starts and that the file is identical to its 8e35b97 text.

| Seat | Name | What it does | Why it exists |
| --- | --- | --- | --- |
| Lurker | `baseline-lurk` | Baseline-4's rule list with exactly one change: its last rule, the fallback `SEARCH` when it has no information about a rival, answers `WAIT`. It keeps FOLLOW of tracked maybes, the STRIKE chase of a last-seen rival and CLIMB toward an off-floor rival, and it fights as baseline-4 does once a rival is in view or has been seen. It does not go looking for a rival it has never found, so first contact has to be initiated by the other seat; after first contact it can approach and chase | A training opponent for TR-2 (`tools.rl.train --opponent-mix baseline-lurk=...`) and a diagnostic evaluation stratum. Against the TR-1 checkpoint (greedy) it drew 78 of 80 development conditions in the proposal's read-only check, which is the weakness the opponent exposes |
| WAIT-only | `wait-only` | Answers `WAIT` to every decision for the whole game (`make_wait_only()`; the same as `pop.seats.WaitController` at the input level, wrapped as a macro seat so it runs next to a macro controller) | An out-of-distribution evaluation probe for discovery. It never moves, so any first sight of it and any win against it is the other seat's own initiative. Baseline-4 does not find it on some starts (SD-1: 6 of 6 draws on the four problem starts), so it is a hard target for a seat that does not search, not a measure of fighting strength |

Both read one seat's observation and legal list and import neither the engine nor the duel. The WAIT-only seat
and the lurker are disclosed here and frozen before any evaluation table includes them (Gate 2). Any table that
uses them says so in its title; no number from them is pooled with a baseline-4 result.
