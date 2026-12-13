# Shadow Masque versus spec: two seats, swordplay, guards, disguise

Status: **approved as written by Saad, 2026-11-17**, including every number
marked *proposed*, the observation fields (Section 6) and the key map
proposal (Section 2.3, OQ-7). The decisions in Section 1 are Saad's; the
numbers were drafted by the agent. Implementation follows Section 9. Each rule gets an `R-V`
id; it becomes a `design` row in `docs/RULE_SOURCE_MAP.md` when it is
implemented, with its failing test written first.

> **Branch note (T28-fix4, Saad #154 to #163).** This file describes the six-room
> rules as built on `main`. On `experiment/scroll` (the scrolling line, T28) the
> room rules below are replaced by a **view window**: the seat sees tiles in a
> 10 x 3 window centred on its own rival (R-V38), and sees **figures** (the other
> rival, any guard, a disguised rival) and everything derived from them only
> within **4 columns either way and 1 row either way** of its own rival
> (R-V43, one predicate, `Duel.sees_figure`). A guard sees by the same 4 columns
> (R-V14, #161). A flying sword follows the figure rule, a landed sword the
> window (R-V44, #160 and #158). Where a row below says "room", read "window"
> (tiles, loose swords, own traps) or "figure sight" (bodies, guards, sword
> flight) on that branch. The row ids and the rule-map rows
> (`docs/RULE_SOURCE_MAP.md`, R-V37 to R-V44) are the live record. The text
> below stays true for `main`.
>
> **Human screen (PT-1R, #240 to #242).** The 10 x 3 window and the 4-column,
> 1-row figure rule describe `observe(seat)`: what the AI seat and the wire's
> `seat_view` carry. A human's screen is drawn from `display_observation`
> (`pop/display_view.py`, display only): 11 x 3 cells, 5 columns either side,
> every figure on screen. It differs from what the AI observes (R-V48).

## 1. Decisions in force

| Decision (Saad) | Value |
| --- | --- |
| Damage (2026-11-17) | **Keep 3 hearts** (OQ-1 stands). Swordplay follows *Nidhogg*'s stances, matched-height blocks and disarms, but a clean hit costs 1 heart instead of killing |
| Moves in the first playable (2026-11-17) | Three stances (high, mid, low), block by matching height, disarm, **lunge, sword throw, dive kick, low kick / sweep** |
| Two-seat timing, CQ-1 (2026-11-17) | **Real-time ticks**: the server advances one shared game 12 frames per second and both rivals' moves overlap frame by frame |
| Disguise and guards, OQ-2 and OQ-5 (2026-11-17) | A guard is downed by a trap or by its last heart and stays down (2026-11-17: one clean hit; amended by PT-7 p2, #254, #264.3: a guard has 2 hearts, R-V16). DOWN beside a downed guard takes its uniform. Running, jumping, climbing, a drawn sword or striking near a guard raise that guard's suspicion of you; walking lowers it; full suspicion breaks the disguise and the guard attacks. A guard's meter is shown only to the rival it suspects |

The suspicion meter is therefore **in** scope (the GDD listed it as a cut
candidate). Swordplay is our own rules in the genre of *Nidhogg* (Messhof):
mechanics only, no names, art or code from it.

## 2. Two seats in one game (CQ-1)

### 2.1 Ticks

- `pop/versus.py` holds one `Duel` with one geometry, one `Mechanics`, two
  `Rival`s (seats `A`, `B`) and the arena's guards. Every random choice uses
  the duel's `random.Random(seed)`.
- Today's moves are already per-frame generators (`Game._run`, `_jump`,
  `_up` … yield once per frame). The duel keeps that: each rival has at
  most one move in progress; `tick()` runs **one world frame**
  (`Mechanics.tick`, falls, traps) and then advances each rival's move one
  frame, A then B, then guards, then resolves contacts (Section 3). Order
  inside a frame never decides a hit: contacts are resolved on the frame's
  end state, symmetrically. Order never decides where a move goes either:
  while the rivals advance, each plans against the other rival as it stood
  when the frame began (its cell, posture and landing cell), so seat A and
  seat B in the same position plan the same move (independent review
  2026-11-18; `tests/test_flip_review.py`).
- A seat's input starts a move only when that rival is *free* (no move in
  progress). Stance changes and blocks are the exception (R-V03). A seat
  holds at most one pending input: a newer input replaces an older one
  (the keyboard's latest press wins); the AI seat's macro-action is just an
  input.
- 12 ticks per second, as the midterm's display (R-D26). The server runs
  ticks on a clock; tests and replays call `tick()` directly, so they stay
  deterministic and need no clock.

### 2.2 The five operations, per seat

| Operation | Two-seat form |
| --- | --- |
| `reset(seed)` | New duel; returns nothing secret (each seat calls `observe`) |
| `observe(seat)` | That seat's view only (Section 6) |
| `legal_actions(seat)` | The inputs that seat may submit now |
| `step(seat, action)` | Validates and queues the seat's input; refused input changes nothing and is counted, as in the midterm |
| `outcome()` | `status` (`ongoing` or `terminal`) and `reason` (`won:A`, `won:B`, `draw:both_died`, `draw:time_up`, GDD 5.3), plus reporting counters: `frames`, `inputs`, `invalid_inputs`, `stale_inputs` and `replaced_inputs` (each per seat; added by T01; reporting and terminal reward only, never an observation feature) |
| runner and server only: `tick()` | Advances one frame; never exposed to a seat |

### 2.3 Inputs (action vocabulary)

The midterm's 11 movement actions stay. New inputs:

| Input | Keyboard (proposal, OQ-7) | Legal when |
| --- | --- | --- |
| `STANCE_UP`, `STANCE_DOWN` | Up / Down while standing with the sword drawn | Standing, armed |
| `LUNGE` | F | Standing, armed |
| `THROW` | Up + F | Standing, armed |
| `KICK` | F while airborne (dive kick) | During the airborne frames of a jump |
| `SWEEP` | Down + F | Standing or crouching |
| `TAKE` | Down beside a downed, uniformed guard | Standing next to one, facing it |
| `RIG` | E (seat A) or `;` (seat B), T38, decision #170; macro `RIG_TRAP`, CQ-1 | Standing, free, `traps_left > 0`, the floor cell ahead is plain floor with a floor below it in the same room, and holds no body (TRAPS_SPEC Section 1, R-V27) |

Up and Down keep their midterm meanings (climb, crouch, hang, drink) when
the sword is sheathed or nothing else applies. *Proposed:* while armed and
standing on open floor, Up/Down change stance; to climb or crouch, a rival
first sheathes with `SHEATHE` (S). This keeps one key map for both. This
needs Saad's approval (OQ-7, key map).

## 3. Swordplay rules (R-V01 to R-V12)

Frames are engine frames (12 per second). All numbers *proposed*.

| Id | Rule | Proposed numbers |
| --- | --- | --- |
| R-V01 | Hearts: each rival starts with 3; a stab, a thrown-sword hit, a guard's stab, a sprung trap or a damaging fall costs 1; 0 is death | (decided, OQ-1) |
| R-V02 | Stances: high, mid, low. A drawn sword is always in one; a new rival starts sheathed, then draws to mid | Draw 3 frames |
| R-V03 | Changing stance takes effect after a short delay and is allowed even during the opponent's attack (that is how disarms happen) | 2 frames |
| R-V04 | Lunge: windup, active, recovery. Hits a rival or guard in the cell ahead, same row, facing, during active frames | 2 + 2 + 4 = 8 frames, reach 1 cell |
| R-V05 | Block: a lunge is blocked if the defender is armed, facing the attacker and in the **same stance** at the active frame: no hit, and the attacker is pushed back | 1 cell, if the cell behind is free |
| R-V06 | Hit: a lunge that is not blocked costs the defender 1 heart, pushes them back 1 cell and gives them invulnerability so one exchange cannot take two hearts | 12 frames invulnerable |
| R-V07 | Disarm: if the defender's stance change lands **into** the attacker's height during the attacker's windup, the attacker's sword is knocked away and lands 1–2 cells behind them | Window = the 2 windup frames. A knocked-down defender cannot disarm (PT-7 p1, #273) |
| R-V08 | Sword throw: the sword flies along the thrower's row and hits the first rival or guard (1 heart); a defender in the thrower's stance deflects it; it lands where it stops. The thrower is unarmed | 2 cells per frame; PT-4 (#249): flies on into a linked room and stops at the first rival or guard, wall, closed gate or the end of the level (R-V49; `Duel._fly_swords`). A throw from the last column starts in the next room |
| R-V09 | Unarmed: cannot lunge, throw or block; can kick and sweep; picks a sword up with DOWN on its cell | Pickup 6 frames |
| R-V10 | Dive kick: during a jump's airborne frames, `KICK` drops diagonally forward. Blocked by a high stance; a hit knocks the target down (no heart lost) and disarms a drawn rival 1 time in 4 (PT-7 p1: one `randrange(4) == 0` roll, order cancel, roll, drop sword, knockdown) | RC4-DK: starts where the flip has got to, lands 1 cell ahead of that start (never past the flip's landing); hits the cell beyond the landing; knockdown 10 frames. See RULE_SOURCE_MAP R-V10 |
| R-V11 | Sweep: hits the cell ahead from a crouch. Avoided by a low stance or by being airborne; a hit knocks down (no heart); same 1-in-4 disarm roll of a drawn rival as R-V10 (PT-7 p1) | 6 frames; knockdown 10 frames |
| R-V12 | Knocked down: cannot act. PT-7 p1: a knocked-down rival or guard is **protected**: no damage, push or re-knockdown; a lunge on it is spent; a thrown sword is harmless; hazards (spikes, falls, crush, traps) still act. No disarm while down: a queued stance change does not disarm the attacker (R-V07) | Counter 10; protection covers 9 contact frames after the knockdown frame |

Rivals cannot walk or run through each other or through a standing guard
**in their own room**; they can jump over a knocked-down one, and a jump to
the side can flip over a standing one (R-V22). Every directional jump is a flip
(Saad #53, 2026-11-24), standing or running, over someone or over nobody, so it
can also clear holes and spikes, and so is a hop straight up turned by pointing
a direction mid-hop. A direction and a jump pressed within 2 ticks of each
other, in either order, are one flip that way (R-V35, Saad #54). A body in another room is out of
sight and never stops a move; a rival that arrives on someone settles beside
them (R-V23).

| Id | Rule | Numbers |
| --- | --- | --- |
| R-V22 | Flip (Saad, 2026-11-17; confirmed after playtest the same day: guards can be flipped over, and flips are automatic, with no separate key): **every directional jump is a flip** (Saad #53, 2026-11-24: standing or running, over someone or over nobody; it lands where the jump always landed, a jump into a wall is still a bump, and a jump pointed the other way faces that way and jumps with no separate turn); before #53 only a running jump and a standing jump over someone flipped. **Hop then point** (Saad, 2026-11-17): a direction input (with or without Up held) during a hop straight up (`UP` on open floor, not a climb to a ledge) ends the hop and starts a standing jump that way, always a flip, facing the pointed way without a separate turn. Any frame on which the seat still sees itself hopping counts, including the last (frame 8 of 8; kept by Saad, 2026-11-23); a direction after the hop has landed is an ordinary move. Any directional input counts, so a `RUN_JUMP_*` sent mid-hop becomes this 3-cell standing flip (the AI seat's action description must say so). A standing or running jump may fly over the other rival or a standing guard **in the jumper's own room**, and does not land on anyone. Walls and closed gates still stop it. A body in another room is out of sight: it neither stops the jump nor is flipped over (R-V23). A flip is one forward 360° somersault, shown to every seat in the room as motion effect `flipped` (and the same effect in the jumper's `last_result`). Otherwise it is a jump: dive kick allowed, suspicion as a leap, sweeps miss while airborne. The flipper keeps its cell until it lands (as every jump), so a guard facing the jumper sees it and stabs it mid-flip (kept by Saad, 2026-11-23; flip over a guard that faces away or has not seen you). **A rival's lunge, however, misses a flipping rival from move frame 7** (Saad #228, #229, 2026-12-05; standing flips: frames 7 to 12; running flips count from the start of the move, run-up included): take-off and run-up frames still hit and cancel the flip, an armed jumper still parries in the air (R-V05), and no one is invulnerable otherwise. Guards are unchanged. Its landing cell, when it is in the jumper's own room, is claimed for the flight: neither a guard nor the other rival (disguised or not) can step into it. A landing cell in the next room is not claimed, because nobody there can see it coming; if someone is standing there on arrival, R-V23 settles the jumper | Same span and frames as the jump (3 cells standing, 4 after a running jump's run-up); the arc rises 22 px higher on screen *(proposed)*; a running flip leaves the floor on its first frame |
| R-V23 | **Step in and settle** (Saad, 2026-11-23, after the independent review of 2026-11-18): a standing body or landing cell **in another room** never stops a move, so a move never reveals someone out of sight. A rival that ends a frame standing on someone (a body it could not see when it started, or one that arrived after its move began) moves to the nearest free cell **of the room it arrived in**, on the same row: back toward where it came from first, then forward, never past a wall or closed gate, never onto spikes, a hole or a claimed landing cell. Walking into someone standing in a doorway cell therefore puts the mover just past them. A move it had just started from the cell it was moved off is planned again from the new cell. Two rivals that arrive in one cell in the same frame both go back where they were (R-V00); so do two whose settle cells would be the same. Only if the row has no free cell does a mover go back where it was | Nearest free cell: 1 back, 1 forward, 2 back, … |

Swords dropped in a room stay there; they are visible to whoever is in that
room. (`experiment/scroll`: a loose sword is visible to whoever has its cell in
the window; a flying one to whoever has it within 4 columns and 1 row.)

## 4. Guards (R-V13 to R-V16)

Scripted, not AI (GDD). Hostile to both rivals equally.

| Id | Rule | Proposed numbers |
| --- | --- | --- |
| R-V13 | Patrol: each guard walks its post's cells (arena `GUARD_POSTS`) back and forth at step speed, turning at the ends | Pause 12 frames at each end |
| R-V14 | Sight: a guard sees a rival in its room, same row, in front of it, within range, with no wall or closed gate between | 5 cells on `main`; **4 cells on `experiment/scroll`** (Saad #161, 2026-11-30: a guard sees what a seat sees) |
| R-V15 | Attack: on seeing an undisguised rival (or one whose disguise broke) a guard draws, advances and lunges when adjacent. It copies the rival's stance after a reaction delay, so a quick stance change can beat it | Reaction 6 frames; lunge at most every 16 frames |
| R-V15a | **Intentional tell (Saad #171, 2026-11-30, finding N5):** a guard that faces a rival within 4 columns draws; a disguised rival does not make it draw. This is the one designed cue for telling a disguise from a guard. It is a behavioural tell, not an implementation leak: it uses only what both seats already see within the same 4 columns (R-V43), and reveals no owner, identity, layout or trap. It stays unless Saad decides otherwise. Implementation leaks (hidden state reaching an observation, id, order, error or log) are defects and are tested for separately | as R-V15 |
| R-V16 | Downed: a trap, or the guard's last heart, downs it for the rest of the duel. PT-7 p2 (#254, #264.3, #278): a guard has **2 hearts**, private (`Guard._hearts`; never in an observation, a trace or the `Guard.snapshot`). A standing hit (a rival's lunge or a thrown sword) costs one: the guard faces the attacker (a hit from behind turns it), is invulnerable and does nothing for 12 frames, and is pushed one cell away if that cell is free (a blocked push still costs the heart). A hit during the 12 frames does nothing. The last heart downs it, as one hit did before. A knocked-down guard is protected (R-V12); a rig or loose-floor fall downs it at once; it cannot be disarmed. A downed guard keeps its uniform until a rival takes it (once). Rows: R-V59 to R-V61 | 2 hearts; 12 frames |
| R-V16a | Guards and spikes (PT-6, #258, #259, #262): a guard is **immune** to spikes (it walks, is pushed or lies downed on a spike cell and lives) and **springs** them (the three cells within one block of a standing guard). A guard standing on spikes is therefore a real guard: an intentional, observable disguise clue, since a disguised rival there would die (R-V51 to R-V53) | — |
| R-V16b | After a hit (PT-7 p2, #278): a guard pushed off its post walks back to it one cell at a time while it sees no rival; if the next cell is blocked, the cell it stands on becomes a one-cell post. A kick or sweep that knocks a standing guard down also turns it to face the attacker. Chase wander is unchanged (R-V60) | — |

## 5. Disguise and suspicion (R-V17 to R-V21)

| Id | Rule | Proposed numbers |
| --- | --- | --- |
| R-V17 | `TAKE` beside a downed, uniformed guard: the rival kneels, takes the uniform and is disguised; its sword is sheathed under it. `DOWN` over, or beside and facing, the same body does the same (Saad, decision 94, 2026-11-25); a dropped sword on the kneeling cell is picked up first (R-V09), with the sword then drawn, `SHEATHE` then `DOWN`, or `TAKE`, takes the uniform (Saad, decision 98). At a ledge edge, where `DOWN` would start a hang-down, `DOWN` still hangs and only `TAKE` takes the uniform (Saad, decision 101) | 12 frames |
| R-V18 | A disguised rival is drawn, and observed by the other seat, **exactly** as a guard (Section 6). Guards ignore a disguised rival whose suspicion is not full | — |
| R-V19 | Suspicion: each guard has a meter 0–100 **per rival**. It rises only while that guard sees the disguised rival (R-V14 sight) | Running +4/frame; jumping or climbing +6/frame; standing still within 1 cell for over 2 s +1/frame (a re-sent `WAIT` counts as standing still; Saad, 2026-11-23, "Yes, fix it") |
| R-V20 | It falls when the rival walks (`STEP`), stands still out of reach, or is out of sight | −2/frame |
| R-V21 | The disguise breaks at once on: drawing, any attack, or any guard's meter reaching 100 (decided); also a stance change and losing a heart (approved 2026-11-17), and **picking up a dropped sword** (`DOWN` onto a sword, PT-7 pickup, #277; `Rival._pickup`), so a pickup never yields a drawn disguised rival. A struck disguised rival is revealed (R-V18, R-V25). Then it is gone for the rest of the duel (one uniform per downed guard) | — |
| R-V24 | A hop straight up (`UP` on open floor, not a climb) by a disguised rival in a guard's sight raises that guard's suspicion (Saad, 2026-11-23: "Hopping should raise suspicion") | +6/frame, the jumping or climbing step *(proposed, for Saad to confirm)* |
| R-V26 | `TAKE` is legal whenever a downed guard is in this rival's own cell or the cell ahead, **whether or not its uniform is still there** (Saad, 2026-11-23, decision 15: "TAKE always legal"). With a uniform it is R-V17. Without one the input is accepted, plays the same 12 `TAKE` frames, changes nothing else and reports `last_result.effect: "no_uniform"` to the acting seat. The other seat sees the same frames either way | 12 frames |

## 6. What each seat sees (leak rules)

Each seat's observation is today's (room tiles, gates, plates, loose floors,
its own rival) plus:

- `figures`: everyone else **in the same room** (on `experiment/scroll`: within 4 columns and 1 row of the seat's own rival, R-V43), each as
  `{kind: "rival"|"guard", row, col, facing, posture, stance, armed}`,
  sorted by position. A disguised rival appears with `kind: "guard"`, a
  guard's posture set and no extra field. There are no ids, seats or
  names in `figures`.
- `motion` (added in implementation, 2026-11-17, **for Saad's review**): on `me`
  and on each figure, the move in progress as it looks on screen: effect,
  frames done, length, and its planned end cell only if that cell is in the
  same room (`to` is `null` otherwise, so up/down links stay hidden). A
  client needs it to animate a move while it runs; it shows nothing a player
  watching the screen would not see. Not a seat's pending input.
- `swords`: dropped swords in the room, as cells (on `experiment/scroll`: loose swords on the 10 x 3 window, R-V38 and #158; a sword in flight only within 4 columns and 1 row, `flying: true`, R-V44 and #160).
- `view` (`experiment/scroll` only, R-V42, #154): `{left, top}`, the window's absolute position on the world grid. The seat's own position; the world's size and layout are never sent.
- `me`: the seat's own rival, adding `stance`, `armed`, `disguised`,
  `knocked_down_frames`.
- `suspicion`: a list of `{row, col, level}` for guards **in view** whose
  meter concerns **this** rival only.
- `my_traps` (T06b, decision #22, R-V34): a list of `{row, col, kind}` for **this
  seat's own** unsprung rigs in its current room, sorted; the key is present for
  both seats and never holds a cell the seat did not rig. `me.traps_left` is the
  seat's own budget (4 at the start). A rigged cell is a plain `_` in `tiles`
  for everyone, the owner included. See `TRAPS_SPEC.md`.

Never in a seat's observation: the other seat's suspicion meters, which
figure is the disguised rival, guard scripts or posts, trap ownership, other
rooms (on `experiment/scroll`: anything outside the window, and any figure outside 4 columns and 1 row), the seed, or the other seat's inputs.

Leak tests, failing first: (1) seat B's observation with a disguised A is
identical, field for field, to the observation where that figure is a real
guard in the same pose; (2) seat B never receives A's suspicion; (3) the
server's outgoing message to B equals `observe("B")` and nothing more.

## 7. AI seat and runner

The AI seat submits the same inputs (Section 2.3) from its own observation,
about one every 4 s (decided). It will fence poorly against a human at that
cadence; whether that is playable is OQ-9 and is measured at the first
playtest, not assumed. The runner counts every input and call per seat and
applies per-seat timeouts; a timed-out seat's labelled fallback is `WAIT`.

## 8. Art (ready or in progress)

PixelLab animations, side view, for both the rival and the guard: three
stances, three lunges, sword throw, dive kick, sweep, taking a uniform; plus
the existing walk, strike, hit and downed clips. A disguised rival is drawn
with the guard's own frames. Suspicion is drawn in code above the guard, for
the suspected seat only.

## 9. Order of work after approval

1. Rule-map rows R-V01 to R-V21 (`design`) and the leak tests, failing.
2. `pop/versus.py`: two rivals and ticks, movement only, through the five
   operations; per-seat observation; determinism test (same seed and the
   same per-tick inputs give an identical trace).
3. Swordplay R-V01 to R-V12, one test per rule.
4. Guards R-V13 to R-V16, then disguise and suspicion R-V17 to R-V21.
5. Renderer for two rivals, guards, swords and the suspicion meter; then the
   server and browser client (OQ-11).

Each step ends with `uv run pytest -q` and an independent review
(`rules-reviewer` or `game-rules-audit`) before the next starts.

## 10. Implementation notes (2026-11-17, for Saad's confirmation)

Built on branch `final/versus-engine` in stages 1-4 (`pop/versus.py`,
`pop/guards.py`; tests `tests/test_versus.py`, `test_swordplay.py`,
`test_guards.py`, `test_disguise.py`). Where this spec was silent the
implementation chose the values below; each is a constant and can change.

| Where | Choice |
| --- | --- |
| R-V00 timing | A move's arrival is applied at the start of the next frame (the inherited macros place the kid after their last frame); same for both rivals and guards |
| Sheathe | 3 frames, like drawing |
| Throw | 8 frames; the blade leaves on frame 4 (RC4-THROW-r1, #289), drawn at strip index 4, the forward swing; a sword and a body swapping cells meet |
| Dive kick | 4 frames, active on the last 2; lands 1 cell ahead of where the jump is |
| Sweep | Active on frames 3-4 of 6 |
| Guards | Chase at run pace (4 frames per cell); cannot be disarmed; a kick or sweep knocks a guard down for 10 frames instead of taking a heart; patrol starts at the end its post faces from |
| Disguise | TAKE works from the downed guard's own cell (standing over it, either facing) or from the cell ahead, facing it; the own cell was added after Saad's playtest (2026-11-17), where T over the body did nothing. A disguised rival is observed with the guard's sheathed look (stance null, armed false) |
| Observation | Two additions: `motion` (Section 6) and flying swords in `swords` (`flying: true`); `motion.effect` gains the value `flipped` (R-V22) |
| Flip (R-V22) | The inherited jump asks `_can_vault(cell)` for each cell it would fly over; single-player answers no, so midterm traces are unchanged. A running jump still needs a free run-up cell, so it cannot flip over someone directly in front; a standing jump can. A running jump plans its flight after the run-up; `motion.frame` counts the flight from take-off (1-8), not from the start of the run (it used to report 5-12 of 8, so the picture began mid-flight; `test_regression_running_jump_flight_counts_its_own_frames`). A running flip's picture skips the standing jump's grounded lead-in, so it is airborne from frame 1 (`render/versus_view.pose`) |
| Review fixes (2026-11-23) | From the audit and independent review of 2026-11-18 (`docs/audits/AUDIT-2026-11-18-flip-r-v22.md`, `docs/reviews/INDEPENDENT-REVIEW-flip-r-v22.md`): `Rival.blocks` counts bodies and landing cells only in the rival's own room (R-V23); `Duel.claims` claims landing cells only in the jumper's own room, against guards and the other rival; `Duel.tick` gives both rivals the frame-start view while they plan (`Duel._view`); `Duel._settle_arrivals` replaces `_separate`; the jump's `last_result.effect` equals its motion effect. Tests: `tests/test_flip_review.py`; `test_a_rival_in_the_next_room_does_not_stop_the_jump` replaces the test that asserted the old room-edge block |
| Either control set (Saad #55, 2026-11-24) | Human vs AI (page `mode=ai`) and online: WASD, F, G, T, left Shift and the arrows, `.`, `/`, `'`, right Shift both drive the player's own seat and combine; local two-player keeps the split below |
| Local test keys | `play.py ARENA --versus`: A uses WASD, F attack, G draw/sheathe, T take, E rig a trap; B uses arrows, `.` attack, `/` draw/sheathe, `'` take, `;` rig a trap. The trap key sends the same `RIG` as an AI seat (T38, #170): a refused RIG is refused identically, and it adds nothing to the other seat's observation. One keyboard, two panels, each drawn from its own seat's observation; not the online key map (OQ-7). Up + direction while running in that direction is a running jump (a flip, R-V22), as in the original game; from a standstill it is a standing jump unless Shift is held. Before Saad's playtest of 2026-11-17 it needed Shift even mid-run, so a run never turned into a flip |

Not done yet: the independent review after each stage (Section 9 asks for
one before the next stage; it must run in a separate session to be
independent), the game server and browser client, the AI seat in versus
play, and traps set by rivals.

Duel time limit (OQ-3, closed by Saad 2026-11-23: "Make the duel time limit
5min"): 5 minutes, 3,600 frames at 12 per second (`pop/versus.py:DUEL_FRAMES`,
the default for `Duel`, `VersusEpisode`, `arena_episode` and
`play.py --versus`). The limit ends in `draw:time_up`; a seat's
`minutes_left` counts down from the duel's own limit.

## Historical recordings and PT-7 part 1 (note, #276)

PT-7 part 1 changes how the engine consumes its seeded RNG: a kick or sweep on a drawn rival now makes one
`randrange(4)` roll (and, on a roll of 0, one `choice((1, 2))` for the drop distance), and a protected
(knocked-down) body takes no effect. Same seed plus same actions therefore no longer gives the same trace as
before PT-7, from the first such contact on. Traces, replays and recordings made before PT-7 (engine
references older than the PT-7 p1 re-pin, `e94b5d0` in `tests/test_t44c1_qa.py`) do not replay on the current
engine and must not be read as if they did. They are preserved as they were, together with the engine
references they were made on; nothing is regenerated. Evidence that depends on one names the engine commit it
was made on. Determinism itself is unchanged: on one engine, same seed plus same actions is an identical trace.

## Duel rules added by PT-5, PT-6 and PT-7 (DOCS-PT9, decisions #248 to #284)

Rule-map rows are in `docs/RULE_SOURCE_MAP.md` (R-V49 to R-V61; the old `R-V-PT` ids are kept in each row). Single-player
(`Game`, the frozen midterm suite) is unchanged by all of them.

| Rule | What the engine does | Row, locator |
| --- | --- | --- |
| Cross-room throw (PT-4, #249) | A thrown sword continues into the linked room and stops at the first rival or guard, wall, closed gate or the end of the level. A seat still sees a flight only by the figure rule (R-V44, R-V48) | R-V49; `Duel.release_sword`, `Duel._fly_swords` |
| Gate cut (PT-5, #249) | A run, careful step, flip or standing climb whose path crosses a gate that bars on **any frame** of the move ends on the last open cell before that gate, with no damage; if that is the starting cell the move is spent in place. Hang climbs and hit pushes are not cut | R-V50; `Rival._gate_cut` |
| Lethal spikes (PT-6, #258, #259) | A **grounded** rival on a spike cell dies (`died:spikes`) by any route (run, walk, **careful step**, climb, landing, fall, a hit's push or a block's recoil), sprung or not, at any hearts, disguised or not. Airborne passage (a flip over the cell) survives. A knocked-down body is not pushed. Two deaths in one frame are `draw:both_died` | R-V51; `Duel._spike_check` |
| Guards and spikes (PT-6) | Guards are immune to spikes and spring them (R-V16a): standing on spikes is a clue that a figure is a real guard | R-V52, R-V53; `Duel._guard_near_cells` |
| Protected body (PT-7 p1, #248, #250, #254) | A knocked-down rival or guard takes no sword damage, no push and no re-knockdown (protection covers 9 contact frames of the 10-frame counter); a lunge on it is spent and a thrown sword is harmless. A downed rival cannot disarm by a queued stance change. Spikes, falls, crush and traps still act | R-V12, R-V07, R-V56; `Duel._contacts`, `Duel._sword_meets` |
| Disarm roll (PT-7 p1, #251) | One roll (`rng.randrange(4) == 0`) per applied kick or sweep knockdown of a rival with a drawn sword; on 0 the sword drops. The guaranteed dive-kick disarm is gone. No roll for a sheathed, unarmed or disguised rival, a guard or a blocked hit. No counter-disarm: a stance change cannot disarm the attacker while the defender is down | R-V10, R-V11, R-V55 |
| Pickup breaks the disguise (PT-7 pickup, #277) | `DOWN` onto a dropped sword picks it up and breaks the disguise (R-V21) | R-V58; `Rival._pickup` |
| Guard hearts (PT-7 p2, #254, #264.3, #278) | 2 private hearts; a standing hit costs one, turns the guard to the attacker, pushes it one cell away if free, and leaves it invulnerable and idle for 12 frames; the last heart downs it. After a hit a guard walks back to its post, or re-posts where it is if blocked. A knockdown also turns it | R-V16, R-V16b, R-V59 to R-V61; `Guard.take_hit`, `Duel._hit_guard` |

Not in any observation: guard hearts, a guard's recovery state and walk-back flag (`_hearts`, `_stagger`, `_displaced` are
private and not in `Guard.snapshot`). A hit guard gives no hurt cue; only its visible behaviour (turn, push, 12 idle frames) shows.
