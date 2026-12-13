---
handoff_id: HO-PT-2-tech-lead
task_id: PT-2
date: 2026-12-05 19:00 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-2.md@c053b39 ; docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@c053b39
source_branch: task/PT-2
source_commit: effab077c02a264ad04761a6ba837b6f6f02e491
reviewed_commit: n/a
verdict: n/a
scope: PT-2 investigation, reproduction and failing tests only; no engine change
next_action: QA checks the findings and that the 15 acceptance tests fail and the 7 controls pass; orchestrator takes the design options to Saad
student_decision_required: yes
---

# PT-2: tech-lead report

Status: done (investigation and failing tests; the fix is out of scope by the brief)

## Work completed
Reproduced Saad's observation deterministically (engine level, both seats, scripted baseline and TR-2) and traced it to one place: `Duel._contacts` resolves a lunge against whoever stands in the cell ahead without asking whether that body is in flight, and a flip keeps its take-off cell for all 12 frames. Wrote `tests/test_pt2_jump_over_opponent.py`: 15 acceptance tests that fail on the base, 7 controls that pass. Classified it as a **design change**, not an implementation defect (the current behaviour is a documented rule that Saad "kept" on 2026-11-23). Nothing under `pop/` changed. Base `experiment/scroll` 0c705c0 (branch `task/PT-2` made from it).

## Paths
- New: `tests/test_pt2_jump_over_opponent.py`
- New: this report.
- No screenshots or other evidence files (headless reproduction; probe scripts lived in the scratchpad and are not kept).

## Root cause (file:line, base 0c705c0)
1. **Engine position is the take-off cell for the whole flip.** `pop/engine.py:_jump` (lines ~331-370) only calls `_enter(target, "jump")` after `_phase(flight, depart)` finishes (12 frames standing, `P.JUMP`, `pop/physics.py:14`). `Duel.claims` (`pop/versus.py:577-590`) documents it: "A jumper keeps its cell until it lands".
2. **The lunge has no airborne check.** `Duel._contacts` (`pop/versus.py:1092-1140`): for the attacker, `target = offset(here, 0, facing)`, `other = _body_at(target)`; in the `lunge`/`active` branch it yields `hit` unless `other.knocked_down` or an armed same-stance block applies. Only `sweep` reads airborne (`other._airborne`, line 1119) and `kick` has its own stance block. R-V11 says a sweep is "avoided by ... being airborne"; no rule says the same for the lunge (R-V06).
3. **The hit cancels the flip.** `Duel._hit` (line ~1064) calls `self.cancel(r.seat)` (line 889: closes the move generator, clears `plan`, `_airborne`), takes 1 heart, then `_push(r, d)` moves the jumper 1 cell away from the attacker's facing. The landing cell never happens.
4. **Why it looks wrong to the player.** The renderer animates the flip across the whole 12 frames (take-off at about 20 percent, landing at about 85 percent, arc lifted 22 px: `render/versus_view.py:flip`, `FLIP_LIFT`), so the sprite is visibly over or past the rival from about frame 5 while the engine still has it standing in front. The hit then snaps it back to the near side. This is exactly "strikes me midway through the jump, and I appear back in front of them".
5. **Engine vs rendered vertical position.** There is no engine vertical coordinate. The only airborne signals are `Rival._airborne` (set at move frame 7, `P.JUMP_DEPART` = 6, `engine._phase` line ~262) and `Duel.airborne_jump` (line 693, the KICK window). The rendered arc starts earlier (about frame 3). The two do not agree on when the jumper is "in the air".
6. **Existing documented behaviour (the reason this is a design change).** `docs/RULE_SOURCE_MAP.md` R-V22 and `docs/final/VERSUS_SPEC.md` R-V22: "The flipper keeps its cell until it lands (as every jump), so a lunge into that cell still hits it: a guard facing the jumper sees it and stabs it mid-flip (kept by Saad, 2026-11-23; flip over a guard that faces away or has not seen you)". Pinned by `tests/test_flip_review.py::test_an_alert_guard_facing_the_jumper_stabs_it_mid_flip` (line 296). That decision was about an alert guard; the engine applies it to the other rival as well, and Saad's playtest now objects to the rival case.

Other mechanics checked: knockback direction (`_push`, away from the attacker's facing, so the jumper lands behind its take-off cell); grace window (R-V35) and hop-flip (R-V22) only change how a jump starts, not this; landing claims (R-V22/R-V23) only stop the other rival stepping into the landing cell; crossing: a jump is allowed over a body (`Rival._can_vault`), so crossing itself works when nobody strikes.

## Classification
**Design change** (a documented, Saad-kept rule must change for rivals), not an implementation defect. The code does what R-V22 says. No source line contradicts a rule.

## Reproduction (before evidence)
Engine, deterministic, adjacent rivals in room 2 row 0 (A at col 2, B at col 3 facing each other; opponent holds high stance, jumper unarmed so it is a clean hit, not a block). Jumper steps `JUMP_RIGHT` (A) or `JUMP_LEFT` (B, mirrored); opponent steps `LUNGE` `delay` ticks later.
- A lunge goes active two ticks after its input (R-V04: windup 2, active 2). For **every** delay 0 to 9 the jumper loses 1 heart and ends pushed back (A: col 1; B: col 4; take-off cols 2 and 3), jump cancelled. Same for both seats (symmetry holds: the defect is symmetric).
- Delays 4 to 7 put both active ticks on jump frames 7 to 11, the frames the engine itself calls airborne. Delay 0 puts them on frames 3 and 4.

Against shipped opponents (`agents.modes.make_seat_rival`, human seat on a scripted jump input, AI seat acting from its own observation; seeds 0 and 1, gaps 1 and 2, jump started at ticks 4, 8 ... 40; 40 jumps per cell): hits that land on a tick whose jump move frame is at least 7 (engine-airborne), counted by `test_scripted_baseline_and_tr2_cannot_cancel_an_airborne_jump`:

| Opponent | Human seat | Jumps | Hit while engine-airborne |
| --- | --- | --- | --- |
| scripted baseline | A | 40 | 14 |
| scripted baseline | B | 40 | 14 |
| TR-2 (scroll-run-3) | A | 40 | 10 |
| TR-2 (scroll-run-3) | B | 40 | 6 |

Wider exploratory sweep (not in the tests; unarmed human, seeds 0 to 3, gaps 1 and 2, jump at every 2nd tick 4 to 68; about 180 jumps per cell): 108 of 180 jumps (baseline, either seat) and 92 to 96 of about 180 (TR-2) were cancelled by a hit, about 60 percent of them while the jump was still in its first 6 frames and about 40 percent after frame 6. An armed human with the AI's default mid stance was never hit: same-stance blocks (R-V05) still apply, and the block does not check airborne either (see "Unsure"). The TR-2/baseline asymmetry between seats in the small test grid is within the noise of a 40-jump grid; I did not investigate it.

Both opponents reach this through the ordinary `STRIKE` macro, which issues `LUNGE`. The defect is in the shared engine, not in either controller. Guards use the same `_contacts` branch (R-V22 text and `test_flip_review.py:296` confirm this for an alert guard).

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Root cause file:line | Yes | "Root cause" above |
| 2 | Reproduction, before evidence | Yes | tables above; the tests below |
| 3 | Failing tests in `tests/test_pt2_*.py` | Yes | 15 failing, 7 controls passing |
| 4 | Seat symmetry A and B | Yes | every test parametrised; `test_seats_are_symmetric_for_a_jump_over_a_lunge` |
| 5 | TR-2 and scripted baseline | Yes | `test_scripted_baseline_and_tr2_cannot_cancel_an_airborne_jump[A/B x baseline/ai]` |
| 6 | Classify defect vs design change | Yes | design change (R-V22, kept 2026-11-23) |
| 7 | Impact on TR-2 policy and evaluation | Yes | below |
| 8 | Fix options with trade-offs | Yes | below |
| 9 | Do not fix | Yes | no `pop/` change |

## Tests run
```
uv run pytest -q tests/test_pt2_jump_over_opponent.py tests/test_flip_review.py tests/test_swordplay.py tests/test_flip.py tests/test_t19_flip.py
15 failed, 87 passed in 1.30s
```
The 15 failures are all in `test_pt2_jump_over_opponent.py` (8 `test_a_lunge_that_goes_active_while_the_jumper_is_airborne_does_not_hit_it`, 2 `..._not_pushed_back...`, 1 symmetry, 4 baseline/TR-2); each fails on the intended assertion (`hit mid-flight`, `jumper ended at col 1, take-off col 2`, `N of 40 jumps hit while airborne`). The 7 controls pass. The full suite was not run (the brief says another worker runs it). The new file adds 15 failing tests to the suite until a fix lands; the orchestrator should know that when it merges this branch (suggest `xfail(strict=True)` on integration if it must merge before the fix; I did not add it, so the tests stay honest).

Controls that must keep passing after any fix: a lunge on the take-off frames (delay 0) still hits; a grounded rival is hit as before; a sweep timed into the flight already misses; engine cell stays at take-off while the plan lands 3 cells away.

## Design of the tests (what they decide and what they do not)
They use the engine's own airborne definition (move frame 7 onward, the existing KICK window and the same notion the sweep uses). They deliberately do **not** decide where the safe window starts. If Saad chooses an earlier start (the sprite is off the floor from about frame 3), the delay-0 control must change with his decision.

## Impact on TR-2 policy and evaluation
- TR-2 (scroll-run-3, sha `254690a8...`) and the scripted baseline were trained and measured on the current dynamics. A fix changes combat outcomes (a lunge into a flip no longer lands), so STRIKE timing, flip use and defensive flips change value. Any win-rate, heart-difference or scenario number from before the fix is not comparable after it.
- Observation schema, legal actions, macro vocabulary and the encoder do not change if the fix stays inside `_contacts` (nothing a seat sees changes shape). That is why I mark Gate 2 as not applying to this task (tests only); it applies to the fix because it alters combat dynamics (#226, ML Agent impact analysis, Evaluation Specialist review).
- H7 scenarios, scoring and sealed evidence are untouched by this task. A fix lands after or against them only through the orchestrator; sealed results remain valid for the dynamics they were produced under and must not be re-labelled.
- ML Agent: the policy may need re-evaluation (probably not retraining first); whether it exploits the flaw (lunging into jumps) is an open question I did not measure.
- Existing test that a fix touches: `tests/test_flip_review.py::test_an_alert_guard_facing_the_jumper_stabs_it_mid_flip`. It only breaks if the fix covers guards. Editing it needs Saad's approval.

## Fix options and trade-offs (not applied; Saad decides)
Each needs a RULE_SOURCE_MAP row (amend R-V22 and R-V06), the failing tests above committed first, ML Agent impact analysis and Evaluation Specialist review.
- **A. Lunge misses an engine-airborne jumper, rivals and guards (frames 7 to 11).** About three lines in `_contacts` (`not other._airborne` guard on the lunge hit, as the sweep already does). Consistent with R-V10/R-V11. Reverses Saad's 2026-11-23 "alert guard stabs mid-flip" and breaks the guard test. Safe window is only the last 5 frames of the flight; the early frames (sprite already over the rival) still hit.
- **B. As A, rivals only; guards keep their stab.** Preserves the kept guard decision and its test. Costs a rival/guard asymmetry that is visible (a guard stabs a flipper, a rival cannot), and makes flipping over a guard riskier than over a rival.
- **C. Choose the window start.** Engine frame 7 (`P.JUMP_DEPART`), or a visual window about frames 3 to 10 (matches the arc) by a new constant. Wider means "meaningful opportunity to evade" but approaches the blanket invulnerability Saad rejected: a lunge started at the right moment would never hit. A narrower window keeps airborne hits possible.
- **D. Geometry-based: the jumper counts as the cell it is over.** Resolve the lunge against the sprite's interpolated position (past the midpoint it is out of reach; near take-off and touchdown it can be hit). Closest to "attack geometry and timing justify" and to what the player sees, but it introduces an in-flight position into the engine, touches claims, observation timing and the renderer, and is the largest change.
- **E. Hit lands but does not cancel the flight.** Keeps risk and crossing, but contradicts R-V06 push-back and "a hit cancels the move" everywhere else; not recommended.
My lean (a recommendation, not a decision): B or A with the window starting at engine frame 7, because it reuses the existing airborne notion and keeps airborne hits possible at take-off.

## Findings
- [major, design] `pop/versus.py:1092-1140` (`_contacts`, lunge/active) and `:1064` (`_hit`): a flip in progress is hit and cancelled at any frame; reproduced, symmetric, both opponents. Expected by Saad: a correctly timed jump crosses; actual: always hit if the lunge is active in the 12 frames.
- [minor, to verify] `_contacts` block branch (`other.armed and facing_me and other.stance == height`) does not check airborne either, so an armed, same-stance jumper blocks mid-flight. Seen indirectly (no armed hits in the sweep); not tested directly.
- [minor, unverified by run] Guards share the branch by code reading and the existing test; I reproduced rival-vs-rival only.

## Known limitations
- Reproduction is headless engine-level; I did not play the pygame or browser build or capture screenshots (none needed for the root cause). The "sprite is past the rival by about frame 5" statement comes from the easing constants in `render/versus_view.py`, not a captured frame.
- TR-2/baseline counts are from small grids with fixed seeds; they show the defect, not a rate TR-2 would face in a real match.

## Unresolved findings
The design question below.

## Requested next action
Commit to review: effab077c02a264ad04761a6ba837b6f6f02e491 on task/PT-2 (the test commit; the report is committed on top)
What changed: added `tests/test_pt2_jump_over_opponent.py` only (plus this report). No engine, render, agent or doc change.
How to check it: `uv run pytest -q tests/test_pt2_jump_over_opponent.py` expects `15 failed, 7 passed`; failures are all assertion failures on mid-flight hits, not errors. Neighbouring suites `tests/test_flip_review.py tests/test_swordplay.py tests/test_flip.py tests/test_t19_flip.py` pass unchanged.
What I am unsure about: where the safe window should start (engine frame 7 versus the visual frame 3); whether guards should also be fixed; the block-while-airborne branch; whether TR-2 learned to exploit the flaw; merge order of 15 deliberately failing tests.
Touches the knowledge boundary or AI seat: no (tests only; the later fix would be Gate 2 because it changes combat dynamics)

QA: confirm the failure/pass counts, that the failure reasons are the intended ones, that no path outside `tests/test_pt2_*.py` and this report changed (`git diff --name-only 0c705c0..HEAD`), and that the root-cause line references hold. Then the orchestrator brings the options to Saad; implementation goes to a Bug Fix or Tech Lead task with ML Agent and Evaluation review (#226).

## Student decision required
Saad decides the rule (not me): (1) should a lunge miss a jumper that is in the air, and from which jump frame; (2) does that apply to guards (this reverses his 2026-11-23 "alert guard still stabs mid-flip") or only to the rival; (3) accept that results from before the fix are not comparable with results after it.
