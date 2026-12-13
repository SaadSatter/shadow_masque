---
agent: rules-reviewer (Claude, read-only)
task: PT-6R-RR
consumed: tasks/PT-6R-RR.md@d6615a1; DECISIONS #249 #254 #258; PROPOSAL-PT-4-7.md
note: committed verbatim by the orchestrator from the reviewer's final answer (extracted from the session transcript), 2026-12-09.
---

PT-6R-RR review (rules-reviewer). Read-only. I read main d6615a1 (pop/engine.py, pop/mechanics.py, pop/versus.py), RULE_SOURCE_MAP rows R-C13, R-C15, R-D19, R-V01, R-V30 and tests/test_rules.py:133-172. Decisions #249, #254 and #258 are quoted from DECISIONS-2026-11-28.md. I did not re-open the PT-6-qa report. I did not check R-V28 beyond its first mention, and I did not read the original source, so the CHECKIMPALE locators are not verified by reviewer.

## 0. Findings about the current code (these decide the rule text)

1. [should fix] pop/engine.py:208 and :227 — Spikes kill on arrival whenever the move is a run, jump or fall landing. The code never reads `mech.spikes[cell]`, so a retracted spike kills too. R-C13 says "while sprung", which the code does not implement. The rule text and the code already disagree before PT-6.
2. pop/engine.py:229 and :329 — A careful step (`how="step"`) is the only entry that skips the check. A climb (`engine.py:394`, `:411`; `versus.py:367` is the jump-kick landing) also skips it. Nothing kills a body that is already standing on a spike cell. The first `mech.tick` after arrival does spring the spike, because `_near_cells` includes the occupant's own cell and each neighbour.
3. pop/versus.py:686-701 — Per-frame order is `mech.tick` first, using positions from the start of the frame, then `_advance` moves the bodies. A rival arriving this frame was not yet "near". If it came from 2 or more cells away (running jump, fall, climb), `spikes[cell]` can be 0 at the arrival frame. Its own presence springs the spikes on the next tick.
4. pop/versus.py:697-699 — Only rivals spring spikes (`near` is built from `alive` rivals). A guard standing beside spikes does not spring them.
5. pop/versus.py:918-921 — `Duel._push` moves a rival by direct assignment. `_free` allows spike cells. It calls neither `_enter` nor `_land`, so a push onto spikes does nothing today. `_push_back` (block recoil, `versus.py:1089`) uses the same path.
6. pop/versus.py:515-521 — `cell_free_for_guard` does not exclude spike cells, so guards can stand and be displaced onto spikes. No code path kills a guard on spikes. Guards never use the Game `_enter` and `_land` path, so "guards immune" already holds in code. It only needs to be stated and tested.
7. pop/versus.py:898 — `_settles_in` excludes SPIKES. Settling a rival who arrived on another body never places it on spikes. This is fine and stays.

## 1. Replacement rule text (Duel only; the single-player midterm rules stay as they are)

**Design. Do not edit R-C13 or R-C15 behaviour.** `test_careful_steps_across_spikes_are_safe` and the rest of tests/test_rules.py are the frozen midterm suite. Add the new rules as Duel overrides on `Rival`: `_enter`, `_land`, the push helper and a per-frame occupancy check. Record them as new `design` rows. Mark R-C13 "single-player only; Shadow Masque duels use R-V-new-1".

**R-V-new-1 (rival spike lethality, `design`, #258).** A rival that occupies a spike cell is impaled at once and dies with reason `died:spikes`. Hearts, invulnerability and knockdown protection do not matter. Entry route and posture do not matter either. The rival may be:
- (a) running or walking onto the cell;
- (b) taking a careful step onto it;
- (c) landing from a running jump, standing jump, flip or dive kick;
- (d) landing from a fall or a hang-drop, including a rig-trap fall (R-V28; the spike death is checked first, as `_land` does today);
- (e) arriving by a climb to the ledge cell (the cell it stands on after the climb);
- (f) being pushed or recoiled there by a hit, a block or any other displacement;
- (g) already standing, kneeling or knocked down on the cell when the spikes activate.

Not lethal: airborne over the cell, falling through it, and hanging on a ledge edge. Only a body that is on the cell at the end of its move, or that is on it at the per-frame check, counts.

**Timing against the 15-frame retract (R-C15, `SPIKE_HOLD`).** Lethality is occupancy-based and does not depend on the retract timer. Arrival on a spike cell is lethal on the arrival frame, even if `spikes[cell]==0` that frame. The reason is item 3 above: a rival on the cell is within the R-D19 trigger range, so it would spring the spikes on the next tick. Add an end-of-`Duel.tick` check (after the moves and contacts, before `_check_end`) that kills any alive rival on a spike cell. This covers case (g) and any route missed by the arrival hooks. The 15-frame hold keeps its R-C15 meaning (what is drawn, `spikes_sprung`, and how long the cell stays sprung once everyone has left). It no longer grants safety.
- Rejected alternative: lethal only when `spikes[cell] > 0`. It gives a retracted cell one frame of grace, which is not usable. A rival that arrived from 2 or more cells away springs the spikes on the next tick and dies anyway. It also keeps the "while sprung" ambiguity. This is the alternative the design row has to name.
- Consequence to disclose: a spike cell can only be crossed by going over it (running jump, standing jump, flip). Walking, careful steps and climbing onto it all kill. Careful step is otherwise unchanged (#258 keeps it for precision movement).

**R-V-new-2 (guards immune, `design`, #258).** Guards are never harmed by spikes. A guard may stand, walk, be pushed onto, or lie downed on a spike cell. Nothing changes in guard movement or patrol code. Do not add SPIKES to `cell_free_for_guard`, so PT-7 pushes, "may leave post" and "walk back" can cross spike cells (#254 item 2).

**R-V-new-3 (who springs spikes, `design`, recommended, needs Saad's yes or no).** Today only rivals spring spikes (item 4). A disguised rival springs spikes and a real guard does not. Sprung spikes beside a "guard" figure with no rival nearby therefore identify it as the disguised rival. This tell exists already. It matters more now that spikes kill. Recommendation: any standing or walking guard, plus every rival (disguised or not), counts toward `near`. This removes the tell. The cost is that guards near spikes keep them sprung, which is a hazard for rivals. If Saad refuses, record the tell in the disguise docs and add a leak test marked as expected.

## 2. Reconciling #258 with #254 item 1 ("instant-death behaviour for guards from lethal traps and falls")

#258 explicitly supersedes the careful-step decision and gives guards spike immunity. #254 item 1 therefore applies to every other lethal trap and fall. Rule text:
- Spikes: guards immune (R-V-new-2). This is the only guard-lethal hazard removed.
- Rig fall and loose-floor fall (R-V30, `versus.py:702-705`, `knock_out()`): unchanged. A guard on the cell when it falls is downed. That is the current "instant" outcome, and PT-7c must keep it. Do not turn it into a heart loss. PT-7 hearts apply to swords only.
- Falls: guards cannot step off support (`cell_free_for_guard` requires `supported`). I found no path that makes a guard fall. Bottomless or 3-row falls are unreachable for guards, so the behaviour is unchanged.
- Gate slams: I found no guard-kill code. Not verified further.
- The PT-7c summary line "instant death from lethal traps/falls" in PROPOSAL-PT-4-7.md must be reworded. Suggested text: "guards are downed or removed by rig and loose-floor falls; immune to spikes".

## 3. Disguised rival and disguise tells

- A disguised rival is a rival. It dies on spikes by R-V-new-1. Spike death is a terminal event, so the other seat sees no tell before the game ends. The disguise ends on a heart loss (R-V21, `versus.py:215`), but spikes are instant death and not a heart loss, so no R-V21 interaction is needed.
- One-way tell: a "guard" figure alive on a sprung spike cell is a real guard. The converse tell is the spring trigger in R-V-new-3 and is closed by that rule.
- A disguised rival will not step on spikes, whereas a guard patrol may. That is behavioural only. Document it, and do not try to hide it.
- Spikes never reach guards, so guard-heart state stays out of observations (#254 item 7). `spikes_sprung` is existing observed state (`observation.py:51`) and needs no new field. Add no per-body spike field.
- Downed guard on a spike cell: a rival can TAKE the uniform from the cell ahead (`downed_guard_ahead`), because T needs no entry. Standing over it (own cell, `versus.py:260`) is lethal. A downed guard in a spike cell is a legitimate uniform source that is hard to reach, and not a bug.

## 4. Knockdown, push and PT-7 interactions

- Knockdown protection (9 frames, PT-7a/e) and the 12-frame invulnerability (`_hit`) do not protect against spikes. Spikes are an environmental hazard (#248: "environmental hazard damage unchanged"). A knocked-down rival that ends up on spikes dies.
- Kick and sweep do not displace the target, so they cannot move a rival onto spikes. They leave the target where it stood.
- Hit push (`_hit` then `_push`): if the hit kills, no push (existing). If the hit leaves the rival alive and the destination is a spike cell, the rival dies with `died:spikes`. This applies in any facing, since `_push` goes by attacker direction.
- Block recoil (`_push_back`): the blocked attacker is the one displaced. If that is onto spikes, the attacker dies.
- Protected hits (PT-7a, a lunge or thrown sword on a downed body): state that a protected hit does no damage and also causes no push. That keeps a downed body from being slid onto spikes by a hit that "does nothing". This is a PT-7 decision to confirm with Saad.
- Simultaneous deaths (a push death and a stab on the same frame, or both rivals dead on the same frame) resolve through `_check_end` to `draw:both_died`. No seat-order advantage is added.
- Guards pushed onto spikes (PT-7c): immune, may remain there, and may walk back (R-V-new-2). The PT-7 "stuck guard" open question (proposal "Still to decide" item 3) is unaffected by spikes, because spikes never block a guard.
- Arrival settling (`_settles_in`) still excludes SPIKES, so a rival never gets settled onto a spike cell. An arrival that would otherwise settle there picks another cell.

## 5. Rule rows that change (`docs/RULE_SOURCE_MAP.md`)

- R-C13: add "single-player only; Duel uses R-V-new-1". Fix the wording "while sprung" to match the code (lethal on run, jump and landing regardless of timer). Keep the `code` label and locators. Mark the claim about original CHECKIMPALE as "not verified by reviewer".
- R-C15: no behaviour change. Add a note that in duels the timer no longer gives a rival safety.
- R-D19: unchanged, unless Saad approves R-V-new-3. Then add "and any standing or walking guard".
- R-V01: reword "sprung trap" to separate rigs (cost 1) from spikes (instant death). R-V28 is unchanged except that its fall can end in spike death.
- R-V30: add "guards immune to spikes; rig falls still down them".
- New rows (next free R-V ids; the map on main ends near R-V36 and PT-7 names R-V49 on the branch, so the Tech Lead must renumber): R-V-new-1 (rival spike lethality, `design`, #258, locator `Rival._enter`/`_land`/push/per-frame check), R-V-new-2 (guards immune, `design`), R-V-new-3 (guards spring spikes, `design`, pending). Each needs a rationale and the rejected alternative: sprung-only lethality, as above.
- Docs outside the map: VERSUS_SPEC (hazards), the PT-9 instructions panel (spikes: every entry kills; jump over them), PROPOSAL-PT-4-7.md PT-6 row ("careful step stays safe" is wrong) and the "PT-6 push impales" description (#249) reworded to the full rule.

## 6. Tests (failing first)

Existing single-player tests stay unchanged (`test_careful_steps_across_spikes_are_safe` is midterm-frozen). The duel gets new tests on a spike row. Each needs the standard setup: a seeded `Duel` with both seats, spikes on a floor row, opponent far away and sheathed.
1. Careful step onto spikes: `STEP_RIGHT` from adjacent, `died:spikes` (this encodes that careful-step immunity is gone; it fails today).
2. Walk or run onto spikes, retracted (from 2 or more cells away), sprung, and mid-retract (`spikes[cell]` between 1 and 14): all die. Parametrize the timer including 0.
3. Standing jump, running jump and flip landing on the cell: die. Fall and hang-drop landing: die. Rig-trap fall onto spikes: dies of spikes.
4. Climb onto a spike ledge: dies.
5. Standing or kneeling on a spike cell when the spikes activate (set up by placing a rival and ticking): dies at the per-frame check. Include one rival who arrived by teleport or settle in setup, to prove the per-frame check, not only the arrival hooks.
6. Hit push onto spikes dies; block recoil onto spikes dies (the attacker). A hit that kills pushes nobody. Push onto spikes also kills a knocked-down rival, an invulnerable one, and a rival with full hearts.
7. Jumping or flipping over a spike cell without landing on it survives; so does a fall that passes through the cell column without landing. Hanging on a ledge beside spikes survives.
8. Guards immune: a guard walking, pushed (PT-7c) and downed on spikes stays alive and observable; a guard standing on sprung spikes is not removed.
9. Disguised rival dies on spikes (a rival, not a guard). Leak test: the observation of the other seat for a disguised rival and for a guard standing in the same position is identical, including `spikes_sprung`, once R-V-new-3 is in.
10. Both rivals on spikes the same frame gives `draw:both_died`. Determinism: same seed and same actions give an identical trace.
11. Regression: loose-floor and rig falls still down guards. Trap-fall hearts (R-V28) unchanged.
12. Interface: observation schema and `legal_actions` keys unchanged (no new field); `spikes_sprung` content only.

## 7. Impact and decisions needed

- AI-visible dynamics change. TR-2 and baselines walked or stepped over spikes safely, and now die. Gate 2 (Evaluation Specialist) is required. Any recorded trace that steps on spikes will not replay, which extends #232. The arena rooms with spikes (`pop/arena.py:31`, `:37`, `:40`) need a manual check that no route is forced over spikes, which would make rooms impassable.
- Saad decides: R-V-new-3 (should guards spring spikes?); whether protected hits push (section 4); that "retracted spikes grant no safety" is intended (it follows from "standing when spikes activate should be lethal", but he should confirm it).
- Not run: no tests were executed in this review. Test-name expectations above are proposals, not results.

Files read: docs/final/orchestration/tasks/PT-6R-RR.md; docs/final/orchestration/DECISIONS-2026-11-28.md (rows #247-#258); docs/final/orchestration/PROPOSAL-PT-4-7.md; docs/RULE_SOURCE_MAP.md (R-C13, R-C15, R-D19, R-V01, R-V30 rows, via grep); pop/engine.py (lines 125-250 and grep hits); pop/mechanics.py (130-175); pop/versus.py (200-270, 515-521, 660-720, 885-1130, grep hits); tests/test_rules.py (130-175); grep of pop/ and tests/ for spike.
Not checked: docs/final/VERSUS_SPEC.md, docs/final/PLAYTEST-FINDINGS (path absent at the location I tried), the PT-6-qa report, the original assembly (CHECKIMPALE locators), pop/guards.py patrol code beyond a spike grep, whether gate slams harm guards, experiment/scroll 4568dbf versus.py differences, and R-V28 in full.
