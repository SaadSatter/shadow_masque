---
agent: rules-reviewer (Claude, read-only)
task: PT-RR
consumed: docs/final/orchestration/tasks/PT-RR.md@1258acf; PLAYTEST-FINDINGS-2026-12-05.md §4
note: committed verbatim by the orchestrator from the reviewer's final answer (2026-12-09). The reviewer read the main working tree (1258acf plus uncommitted edits), not experiment/scroll 4568dbf; pop/ locators are "not verified at 4568dbf". Reference source not opened.
---

# PT-RR: rules-reviewer report, intended behaviour for PT-4..PT-7

**Basis and limits.** I could not run git, so I could not `git show 4568dbf`. I read the **working tree, which is `main` at 1258acf plus uncommitted edits**, not experiment/scroll at 4568dbf. Every `pop/` locator below is "not verified at 4568dbf". Check the line numbers against that commit before the orchestrator commits this.

I did not read the reference source `historicalsource/princeofpersia`, so `code` rows are "not verified by reviewer". The original has no sword throw, no disarm and no knockdown. Those are `design` rules and have no source locator.

Docs read: `PT-RR.md`, `PLAYTEST-FINDINGS` §4 (as cited), `RULE_SOURCE_MAP.md`, and `VERSUS_SPEC.md` §3 (R-V01..R-V12, R-V22, R-V23) and its implementation-choice table. I did not read the GDD, TRAPS_SPEC, or the tests. Code read: `pop/versus.py` (`_throw`, `release_sword`, `_sword_meets`, `_fly_swords`, `_contacts`, `_push`, `_settles_in`, `Rival.blocks`, `_can_vault`), `pop/engine.py` (`blocks`, `_jump`, `_enter`, `_land`) and `pop/mechanics.py` (`gate_bars`, spikes).

**Applies to all.** Humans, TR-2 and scripted controllers act through the same `Duel` macros, so the rules below apply to all of them alike. One exception: guards. They never throw, flip, or get disarmed, and they stab by the same `_contacts` code.

## PT-4: sword throw "drops directly in front"

**Intended behaviour: R-V08** (`design`, VERSUS_SPEC §3).
- The thrower must be armed (R-V09).
- The throw takes 8 frames. The blade leaves on frame 3 (`THROW_RELEASE`) and starts in the cell ahead.
- It then flies 2 cells per frame along the row. It stops at the first rival or standing guard, a wall, a closed gate or a room edge, and drops where it stopped (`_settle`, falling to the first floor below).
- A target holding the thrower's stance, armed and facing it, deflects the blade, so there is no hit.
- The thrower is unarmed from frame 3.

Where each case is in the code:
- Release and start cell: `pop/versus.py:951-961` (`release_sword`).
- Body contact and deflection: `:963-981`.
- Flight and stop conditions: `:983-1005`.

**Cases where the sword legitimately lands in the cell ahead** (all consistent with R-V08):
1. The cell ahead is a wall, a barring gate, or in another room. `release_sword` then rests the sword at the thrower's own cell, which is not "in front" (`:954-958`). This also covers a throw from an edge cell.
2. The flight stops at the first step because the next cell is a wall, a barring gate or a room edge. The sword rests in the cell ahead.
3. A body stands in the cell ahead. The sword meets it at once and rests there.
4. The target is deflecting.
5. The target is invulnerable. `_hit` returns early (`:1009-1010`), so the throw does nothing and the sword drops. The R-V06 12-frame window therefore makes a throw harmless.
6. The thrower is hit or knocked down during frames 1-2, before release. The throw is cancelled and nothing is dropped.

**Gaps and ambiguities**
- Cases 1, 2 and 5 are not stated in the spec, and the page gives the player no feedback that distinguishes them. Playtest note #247 does not say which case Saad saw.
- "Stops at room edges" means a throw cannot enter the next room, but the row-ahead rule for flight across rooms is not written anywhere.
- Gate partial-open height (R-C28, R-A04): `gate_bars` is evaluated for the sword as for the kid (kid height 40, assumed). A gate that looks mostly open can still stop the blade.
- QA should reproduce this against cases 1-6 before any change. If Saad's case is 5 or case 2, the engine is "working as the spec reads". Whether that is intended is then a design question for Saad, not a bug.

## PT-5: flip through a closed gate

**Intended behaviour: R-V22 and R-C28.**
- Every directional jump is a flip. "Walls and closed gates still stop it" (VERSUS_SPEC R-V22). A body in the jumper's own room is flown over; a body in another room is ignored (R-V23).
- A gate bars while `pos/4 + 6 < 40`, so `pos < 136`, about 72% open (`GATE_BARS_BELOW`, R-C28 `code`, `Source/COLL.S:1371-1381`; R-A04 height is `assumed`).
- `_jump` (`pop/engine.py:346-363`) tests `blocks(cell)` for each span cell **once, when the move is planned**. Landing is placed at the end of the flight (`_phase`/`_enter`), with no second gate check on landing. The gate state is not rechecked during the 8-12 flight frames.

**Hypotheses for "appears to flip through a closed gate"** (observations only, not confirmed causes):
1. The gate was open or above the 136 threshold when the flip was planned, then slammed or lowered during the flight. The flip looks as if it crossed a closed gate. The planning-time decision is a `design` result of R-D33, which is not written down for gates.
2. The gate was drawn closed at 72% or more open (rendering versus `gate_bars`), so a passage that is legal looks like a closed gate.
3. R-D33 interruption or `_settle_arrivals`: a settled mover never lands on a barring gate, but the visual trail may pass over one.
4. The renderer draws the flip arc over the gate cell, with the logical position on the far side. This is a display-only issue (R-D26).

**Gap.** Rules say "closed gates stop it" but never say whether a gate that closes mid-flight (a drop plate, R-C08 `GATE_FAST` 3 frames) must stop or kill a flier, or whether it is checked only at planning. Neither the spec nor the map row decides this. Needs Saad.

**Equal application.** Same for all controllers. Guards do not flip.

## PT-6: spikes

**Intended behaviour: R-C13 (`code`, `Source/CTRL.S:2016-2052`, `167-182`), R-C15, R-D19.**
- A character who runs onto spikes, or lands from a jump or fall on them, dies (`died:spikes`). A careful STEP onto spikes, standing on them and climbing onto them are not fatal.
- Spikes spring when the kid is on the same row within one block and retract 15 frames after he leaves that range (`Mechanics.tick`, `mechanics.py:156-160`).
- A flip may clear spikes mid-span but dies on landing (`_enter` how `"jump"`).
- Pushback from a hit (`_push`, `versus.py:918-921`) uses `_free`, which allows spikes, and sets the position directly with no `_enter` call. A rival pushed onto a spike cell is not impaled.

**Findings.**
1. **Code is stricter than the map row.** R-C13 says "while sprung/lethal". `_enter` (`engine.py:227`) kills on any run or jump arrival at a spike tile whether or not the spikes are sprung. R-C13 and the code disagree. Either the row, the code or R-D19 should say which.
2. **Gap: standing on spikes.** After a STEP onto spikes, or a pushback onto them, a rival stands there when the spikes spring, and nothing in the engine harms it. This is faithful to R-C13's "standing positions are not impaled". It matches the playtest ("stand or walk over spikes without expected consequences") but not R-V01's "sprung trap ... costs 1 heart", which may mean the spikes should cost hearts rather than kill. This is the likeliest explanation for PT-6 and needs Saad's reading of what the "expected consequence" is.
3. **Gap: hearts versus instant death.** Spikes kill outright with 3 hearts, because `_die` ignores hearts. R-V01 does not list spikes. Whether spikes should cost 1 heart under the 3-heart rule is undecided.
4. The pushback case is a rule gap, not a rule in the map. It needs a decision.

**Equal application.** Same engine path for all seats, with no seat distinction. Guards: R-C11 and R-V16 say a guard is downed by a trap, but I found no locator for guards stepping on spikes. Not verified.

## PT-7: knockdown, stabbing and disarming a downed character

**Intended behaviour today.**
- R-V12: a knocked-down character cannot act, and **a lunge on a knocked-down rival always hits** (`_contacts`, `versus.py:1050-1051`).
- Knockdown comes from a dive kick (R-V10) or a sweep (R-V11) and lasts 10 frames (`KNOCKDOWN_FRAMES`). No heart is lost.
- A knocked-down guard hit by a lunge is downed for good (R-V16).
- A dive-kick hit also disarms a drawn sword (`:1083-1084`).
- Disarm by R-V07 needs the **attacker's** lunge windup and a stance change by an armed, standing defender. A knocked-down defender cannot change stance. So "disarming a knocked-down character" does not exist today.

Saad's design (verbatim in §4) therefore changes R-V12 and adds a new action.

**What the engine must do** (each row below gets a new `RULE_SOURCE_MAP` row and a failing test first, as AGENTS.md requires):
1. Direct sword damage (the lunge `hit`) does not apply to a knocked-down character until recovery. Normal combat resumes at recovery.
2. Disarming a knocked-down character is a new action with a 25% chance. It is limited to one attempt per knockdown. Hazard damage is unchanged.

**Ambiguities Saad or the Tech Lead must decide.**
- **Which input is a disarm attempt?** The natural reading is that a lunge at a knocked-down, armed target becomes the attempt. A lunge on an unarmed target would then do nothing.
- **Thrown swords:** does "direct sword damage" include a thrown sword? `_sword_meets` (`:963-981`) has no `knocked_down` check. A knocked-down but armed rival with a matching stance can even deflect a thrown blade. State what should happen.
- **Guards:** do these rules apply to downed guards? A guard is knocked down for 10 frames by kick or sweep, and a lunge then downs it permanently (R-V16). The spec says guards cannot be disarmed, so the 25% rule has nothing to act on. Saad said "apply equally to scripted opponents". Clarify whether guards are protected like rivals.
- **Stunlock:** can a kick or sweep land on a knocked-down character and restart the 10-frame knockdown (`other.knocked_down = KNOCKDOWN_FRAMES`, `:1087`)? If so, a character is stuck without defence indefinitely, with no stabbing.
- **Attempts:** is "one attempt per knockdown" counted per knockdown, or per attacker?
- **Result reporting:** the outcome of an attempt must appear in `last_result` or another existing field, without a leak. This is the same R-V12 area R-V34-style tests cover.
- **Invulnerability:** R-V06 gives 12 frames after a hit, longer than the 10-frame knockdown. Interaction with knockdown timing is unstated.
- **RNG:** the 25% roll must use `Duel.rng` (the engine-owned `random.Random`), in a fixed order. Per AGENTS.md determinism this will change traces that include knockdown contact. `drop_sword` already draws from the same RNG.
- **Knockdown length of 10 frames:** a lunge is 2 windup + 2 active frames, so the old rule left a short window. Whether this stays balanced is for ML/Eval.

**Equal application.** Humans, TR-2, scripted opponents and guards all go through `_contacts`, so one change applies to all. The disarm roll and guard exceptions need explicit tests for each.

## Rule-map housekeeping
- R-V08, R-V12 and R-C13 locators in the map point at general `pop/versus.py` or `engine.py` places ("Rival macros, Duel._contacts"). They are coarse and should be refreshed with the actual function names when rows change.
- R-V12's `Impl/test` cell is `tests/test_swordplay.py`, not a named test.

Files read: `docs/final/orchestration/tasks/PT-RR.md`; `PLAYTEST-FINDINGS-2026-12-05.md` lines 34-44; `docs/RULE_SOURCE_MAP.md` lines 36-170; `docs/final/VERSUS_SPEC.md` lines 98-116 and 212-231 (grep of rest); `pop/versus.py` lines 145-255, 335-365, 895-1095 (grep elsewhere); `pop/engine.py` lines 95-114, 200-240, 328-388; `pop/mechanics.py` lines 1-20, 105-115 (grep elsewhere).

Not checked: the reference source at 2b4ddb5 (I did not open it); the code at experiment/scroll 4568dbf (no git access); GDD, CONFIGURATION, TRAPS_SPEC, the tests, TR-2 and the scripted controllers, and the renderer. The PT-5 and PT-4 causes are therefore inferences from reading code, not reproduced behaviour.
