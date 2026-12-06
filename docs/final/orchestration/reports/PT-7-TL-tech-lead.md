---
handoff_id: HO-PT-7-TL-tech-lead
task_id: PT-7-TL
date: 2026-12-06 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-7-TL.md@bc520fa; docs/final/orchestration/reports/PT-RR-rules-reviewer.md@bc520fa; PLAYTEST-FINDINGS-2026-12-05.md §4@bc520fa
source_branch: task/PT-7-TL
source_commit: 6f3bd3a71c608dae2ebe1d6011a985fe5c9f0c65
reviewed_commit: n/a
verdict: n/a
scope: PROPOSAL ONLY. Today's knockdown mechanics with code refs at experiment/scroll 4568dbf, an exact rule proposal, and a characterisation test file. No engine change.
next_action: QA checks the facts below against 4568dbf; orchestrator takes the open questions to Saad before any implementation task.
student_decision_required: yes (open questions Q1 to Q7; nothing here answers them)
---

# PT-7-TL: tech-lead report (knockdown combat proposal)

Status: done (proposal)

## Work completed
Re-located the Rules Reviewer's `pop/versus.py` claims at 4568dbf (they were main's line numbers; corrections inline). Measured the knockdown window and the stunlock by running the engine. Wrote `tests/test_pt7_knockdown_proposal.py`: 6 `test_today_*` tests that pass and pin current behaviour, and 7 strict-xfail `test_proposed_*` cases (6 functions) that state the proposed rule. The engine is untouched.

## Paths
- `tests/test_pt7_knockdown_proposal.py` (new)
- this report

## 1. Current mechanics (pop/versus.py at 4568dbf)

| Item | Where | Behaviour |
| --- | --- | --- |
| Constant | `:77` `KNOCKDOWN_FRAMES = 10` | R-V10, R-V11. |
| Who gets knocked down | `_contacts` `:1151-1158` | A `kicked` (dive kick) or `swept` effect sets `other.knocked_down = KNOCKDOWN_FRAMES` for a rival or a guard. Rival: `cancel(seat)` first; a kick on a drawn sword also `drop_sword` (`:1153-1155`). Guard: action and attack cleared. No heart lost. |
| Decrement | `Duel.tick` `:747` | Every body: `knocked_down = max(0, knocked_down - 1)` at the START of the frame, before anything else. |
| What a downed rival can do | `legal_actions` `:701` returns `()`; `_advance` `:789` only runs `r._tick()` (the world still acts on it: gates, floors, traps, falls). |
| Observation | `:1256` posture `"knocked_down"`; `me.knocked_down_frames` (`:1235`). A disguised downed rival is shown as a downed guard. |
| The hit | `_contacts` `:1119-1120`: on a lunge's active phase, `if other.knocked_down:` -> `("hit", att, other)`, tested BEFORE block (R-V05) and the flip-clear (R-V22). Applied `:1139-1145`: rival -> `_hit(other, facing, "died:stabbed" or "died:guard")`; guard -> `knock_out()` (R-V16). |
| `_hit` | `:1064-1072` | Returns early if `invulnerable` (12 frames, R-V06); else `cancel`, `_hurt(1)`, `invulnerable = 12`, push 1 cell. |
| Disarm (R-V07) | `:1114-1117` | Only in the lunge WINDUP, only if the attacker is a Rival, and the defender is armed, facing, stance equal, and `stance_landed == frames`. A downed defender cannot change stance, so a downed rival can never be disarmed today (confirms PT-RR). |
| Thrown sword | `_sword_meets` `:1020-1038` | No `knocked_down` check. An armed, facing, same-height downed rival deflects (no hit); otherwise `_hit(..., "died:thrown_sword")`. Guard: `knock_out()`. |
| RNG | `drop_sword` `:992` `self.rng.choice((1, 2))` | The ONLY draw from `Duel.rng` (`:426`; `Game.rng` in `pop/engine.py:60` is unused; `pop/guards.py` has none; `pop/seats.py` has its own). Called for R-V07 disarm and dive-kick disarm only. |
| Rule rows | `docs/RULE_SOURCE_MAP.md` | R-V07 (`:141`), R-V10 (`:144`), R-V11 (`:145`), R-V12 (`:146`), R-V16 (`:150`). Next free id R-V49. |

Measured facts (run on 4568dbf, `tests/test_pt7_knockdown_proposal.py`):
1. **The window is 9 contact frames, not 10.** A knock lands at the end of frame F (counter 10). The counter reads 9..1 at the contact stage of F+1..F+9 and 0 at F+10. A lunge hits a downed rival whose counter is >= 1 at its first active contact (counter 4 hits, counter 3 is normal combat).
2. **Stunlock exists.** A sweep or kick on an already-downed rival sets the counter back to 10 (`:1158` has no `if other.knocked_down` guard). Verified: counter 9, sweep, 4 ticks later counter 9 instead of 5.
3. **A downed, armed rival is never disarmed and always takes the hit**; a swept rival keeps its sword (only a kick disarms).
4. **A lunge on a downed target draws nothing from the rng** today.
5. Corrections to the Rules Reviewer, for main's line numbers: `_contacts` knocked-down branch is `:1119` here (it said `:1050-1051`); `_sword_meets` `:1020` (said `:963-981`); `_hit` `:1064` (said `:1009`); `_push` `:975`.
6. Guards stab through the same `_contacts`, so a guard's stab on a knocked-down rival also always hits today (instrumented run: `died:guard` hits on downed rivals occur in `test_gate_t05_qa_probes.py::test_qa_baseline_never_needs_a_fallback_over_randomised_duels_in_every_room`).

## 2. Proposed rule (exact)

Terms. "Knocked down at contact" means `body.knocked_down > 0` when `_contacts` runs in frame f. Frame F is the frame a knock was applied (the decision for F was already made on pre-knock state). Recovery frame = F+10, the first frame with counter 0; normal combat applies to that frame's contacts.

P1. **No direct sword damage while knocked down.** In `_contacts`, a lunge whose active phase finds a knocked-down Rival (any attacker: rival or guard) produces no `_hit`: no heart, no push, no invulnerability, no disguise loss. The check stays where it is (before block and flip-clear). A lunge on a knocked-down GUARD is unchanged (Q3).
P2. **Disarm attempt.** The same lunge, if attacker is a Rival and the target is an armed Rival, is the single disarm attempt for that knockdown (P3). It resolves (marks `a["resolved"]`) either way, so one lunge makes at most one roll.
P3. **One attempt per knockdown.** `Rival.disarm_tried: bool`, set False when a knockdown starts and True when the first attempt is made, by any attacker. An attempt is defined as: an attacker's lunge reaches its first active contact on a knocked-down, armed Rival. A lunge on an unarmed downed rival is not an attempt (no roll, no flag change, no effect). The flag is not reset by a refresh (P6).
P4. **Roll.** `self.rng.randrange(4) == 0` on `Duel.rng` (integer, no float, exactly 25%), drawn in the effects loop in the existing effect order (attackers: rivals A then B, then guards). On success: `cancel(other)` is already done by the knock; call `drop_sword(other, behind=True)` (the same placement as the kick disarm, `:1153-1155`), which draws its 1-or-2 immediately AFTER the roll. On failure: nothing visible; the lunge is spent and goes to its normal recovery.
P5. **Recovery.** At F+10 (`knocked_down == 0`) the rival is a normal body: blocks (R-V05), is hit (R-V06) and disarmable (R-V07). Nothing is added to the window.
P6. **No re-knockdown while down** (needed so P3 means something). In `kicked`/`swept` application (`:1151-1158`): if `other.knocked_down` is already > 0, the kick or sweep has no effect (counter not refreshed, no sword drop on a kick, no cancel). Alternative if Saad wants kicks to keep working on downed rivals: allow a refresh but never reset `disarm_tried`; this leaves a stunlock, which Saad's text suggests he does not want.
P7. **Thrown sword (Q2 default).** A thrown sword is direct sword damage: `_sword_meets` on a knocked-down Rival gives no hit and no disarm; the sword stops and rests (`_settle`), exactly as a deflection does today. A knocked-down armed rival does not "deflect" (no defence while down); the outcome is the same either way.
P8. **Hazards unchanged.** Nothing outside `_contacts` and `_sword_meets` changes: spikes, falls, crush, rig falls, `died:trap` and the world acting on a downed body (`_advance` `:789`) are untouched. The invulnerability window (R-V06) is untouched and does not block an attempt, because an attempt is not damage (Q6).
P9. **Equal for everyone.** Humans, TR-2 and the scripted baselines all use the same `Duel` path; no controller test is added in the engine.
P10. **No interface change (CQ-1).** No new observation field, no new action. The seat already sees `knocked_down_frames` (own) and posture `knocked_down` (other); a successful disarm is visible as `armed: False` and a loose sword in `swords`; a failed attempt is silent. If Saad wants a failed-attempt cue it is a CQ-1 change and is not proposed.

## 3. Determinism and traces

- Draw order today: the only draw is `drop_sword`'s `choice((1, 2))`.
- Proposed: one extra `randrange(4)` per first attempt on an armed downed rival, immediately before any `drop_sword` draw it causes. Every duel that never has a lunge reach an armed downed rival keeps its draws identical. A duel that does has all later draws shifted by one (and a changed `hp` path, since the hit no longer lands), so later `drop_sword` placements and everything after a changed outcome differ. Same seed plus same actions still reproduces the same trace under the new rule.
- Golden/trace tests: `tests/test_trace_replay.py` and `tests/data/trace_states.json` cover the midterm single-player traces (`traces/*/*.jsonl`); none has a knockdown (no `knocked_down_frames > 0`). They are unaffected.
- Recorded evidence that would no longer replay the same: `evaluation/results/T09/**` and any committed versus traces or playtest telemetry containing a downed rival that was then stabbed. Not rerun, not edited.

## 4. Edge cases

| Case | Proposed outcome |
| --- | --- |
| Knockdown on spikes | Unchanged. The knock does not move the body. Spikes that spring under a downed rival still do whatever they do today (PT-RR: nothing, standing positions are not impaled; that is PT-6's question, not decided here). P1 stops a lunge hitting it, not the spikes. |
| Knockdown on a ledge | Unchanged. Nothing pushes a downed rival (P1 removes the lunge push). A rig or loose floor under it still drops it (world still acts, `:789`); fall damage unchanged. |
| Pushed off a ledge while down | A lunge push no longer happens (no hit). A blocked attacker's pushback (`_push_back`, the attacker) unchanged. |
| Simultaneous lunge and knock | Decisions use the frame's pre-effect state: a lunge decided in frame F against a target not yet down still hits in F, and the knock applies after. Protection starts at F+1. This keeps "no seat-order advantage" (`_contacts` docstring). |
| Two attackers, same frame, downed target | One roll only: `disarm_tried` is checked and set while applying effects in order, so the second lunge in the same frame is spent without a roll. |
| Invulnerable (12 frames after a hit) and knocked down | Invulnerability stops damage only; an attempt still rolls (Q6). Today's `_hit` early return means a lunge on a target that is both is already harmless. |
| Guards | A guard stab on a downed rival: no damage, and never an attempt (guards cannot disarm, R-V07). A rival's lunge on a downed GUARD: unchanged, `knock_out()` (R-V16), because a guard has no disarm and R-V16 is how the disguise route opens (Q3). |
| Disguise | A downed disguised rival is observed as a downed guard (`:1253`). Under P1 a lunge on it does not break the disguise (no `_hurt`, R-V21 not triggered). A disguised rival is sheathed (drawing drops disguise, `:290`), so it is not an attempt target. Today a lunge on a downed "guard" that is a rival hurts and pushes it while a real guard is downed: that tell already exists and P1 keeps it (nothing vs downed). Protecting guards identically (Q3 alternative) would remove it. |
| PT-2 flip-clear window | The knocked-down check comes first at `:1119` and a knock calls `cancel`, which clears `_airborne`, so a downed rival is never "in the flip window". No interaction. |
| Dive kick | Disarms and downs; the rival is unarmed afterwards, so no attempt target and no damage while down: a kicked rival is fully safe until F+10. Note this makes a kick weaker than a sweep followed by an attempt (Q5). |
| Possible counter-disarm | A stance change queued before a knock can still land while down (`stance_change` is not cleared by `cancel`); the R-V07 check at `:1115` has no `knocked_down` test, so a downed defender could in principle disarm the lunging attacker. NOT reproduced here; unverified. Cheap to close by adding `not other.knocked_down` there. |

## 5. Open questions (for Saad; nothing here decides them)
- **Q1.** Is a lunge at an armed, knocked-down rival the disarm attempt (P2)? Any other input would be a new action and a CQ-1 interface change.
- **Q2.** Does "direct sword damage" include a thrown sword (P7 says yes)?
- **Q3.** Do the rules protect knocked-down guards too (P1 says no, to leave R-V16 and the disguise route alone)? "Scripted opponents" could mean only scripted rival controllers.
- **Q4.** Is "one attempt per knockdown" per knockdown regardless of attacker (P3), or per attacker?
- **Q5.** Because a kick disarms, the kicked rival can never be hurt or disarmed while down (strictly safer than a swept one). Intended? Changing it is a balance number.
- **Q6.** Should the R-V06 invulnerability window block an attempt?
- **Q7.** Stunlock rule P6 (no re-knockdown while down) versus allowing a refresh that does not reset the attempt.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Current mechanics with code refs | yes | Section 1, re-located at 4568dbf |
| 2 | Exact rule proposal incl. 25% via seeded `random.Random`, one attempt, "attempt" defined, recovery boundary frame | yes | Section 2 (P1-P6), measured boundary in section 1 |
| 3 | Which RNG draws shift; effect on seeded traces and goldens | yes | Section 3 |
| 4 | Equal for humans, TR-2, scripted; hazards unchanged | yes | P8, P9 |
| 5 | Edge cases | yes | Section 4 |
| 6 | Existing-test impact list and rule-map rows | yes | below |
| 7 | Deterministic repro of today; strict xfail for the proposal | yes | `tests/test_pt7_knockdown_proposal.py` |

## Existing-test impact (file::test), if P1-P10 are implemented
Found by instrumenting `Duel._hit` for hits on a downed body and `drop_sword` for rng draws, over the 50 test files that mention KICK, SWEEP, knocked, drop_sword, THROW, LUNGE or STRIKE (the probe was a pytest plugin in the scratchpad, not committed). A hit on a downed rival occurs in:
- Must change: `tests/test_swordplay.py::test_knocked_down_cannot_act_and_a_lunge_always_hits` (asserts hp 2 after a lunge on a downed rival; this is R-V12 as written). Existing test: needs Saad's approval to edit.
- Behavioural: `tests/test_gate_t05_fix1_qa_probes.py::test_qa_fix1_independent_random_start_sweep_beats_the_opponent`, `tests/test_gate_t05_qa_probes.py::test_qa_baseline_never_needs_a_fallback_over_randomised_duels_in_every_room`, `tests/test_t44_baseline_weapon.py::{test_decision_depends_on_own_observation_only_across_other_seat_inputs, test_it_does_not_throw_into_a_block, test_on_validation_starts_the_play_differs_and_includes_throws}`, `tests/test_t44c1_qa.py::{test_junk_keys_change_nothing_on_the_throw_start, test_no_start_has_a_new_sustained_sweep_loop, test_only_published_observation_keys_are_read_over_stuck_runs, test_stuck_runs_full_duration_no_endless_sweep}`, `tests/test_versus_baseline.py::test_baseline_beats_wait_and_random_in_most_duels_on_{held_out,tuning}_starts` and `..._on_lower_held_out_starts`. These run duels with the scripted baseline, which finishes downed targets (`agents/versus_baseline.py:139-145`, `agents/weapon_baseline.py` sweep-then-lunge). They may keep passing (win-rate thresholds) or shift; unknown until implemented.
- Draw-order only (kick or R-V07 disarm, no downed lunge): `tests/test_swordplay.py::{test_disarm_knocks_the_sword_one_or_two_cells_behind_the_attacker, test_dive_kick_disarms_and_knocks_down_without_a_heart}`, `tests/test_t20_telemetry.py::test_sword_drop_and_pickup_but_not_draw_or_sheathe`, `tests/test_gate_t05_qa_probes.py::test_qa_baseline_beats_random_in_most_duels_from_both_seats_and_swapped_starts`, `tests/test_versus_baseline.py::test_decisions_per_second_with_the_fast_path`.
- New file flips: the 6 `test_today_*` tests in `tests/test_pt7_knockdown_proposal.py` (lunge hits downed, last-down frame, sweep restart, thrown sword hits) must be rewritten and the `PROPOSED` markers removed.
- `tests/test_versus_baseline.py` (guard-down STRIKE decisions, `:349-373`) and `tests/test_t44*`: decision-level tests read observation only and are not expected to break, but the baseline's "finish the downed target" logic becomes pointless; that is a baseline change, not mine to make (agents/ baseline strategy and TR-2 retraining are ML/Eval scope, and a trained TR-2 may have learned this exploit).

## RULE_SOURCE_MAP rows (proposed; not edited, proposal only)
- Amend R-V12 (`design`): "Knocked down: cannot act; a lunge on a knocked-down rival deals no damage; it is the one disarm attempt for that knockdown (25%)." Locator `pop/versus.py:Duel._contacts`, `Rival.disarm_tried`.
- New R-V49 (`design`, Saad #248 / PLAYTEST-FINDINGS §4): disarm roll `Duel.rng.randrange(4) == 0`, one attempt per knockdown, no re-knockdown while down (P6), thrown sword harmless to a downed rival (P7). Locator `Duel._contacts`, `Duel._sword_meets`.
- Amend R-V10 and R-V11: "a kick or sweep on an already knocked-down rival has no effect".
- Refresh the coarse locators (`Rival macros, Duel._contacts`) for R-V07, R-V10, R-V11, R-V12 to function names.
- Per AGENTS.md the failing tests come first: they are `test_proposed_*` in `tests/test_pt7_knockdown_proposal.py`.

## Tests run
```
uv run pytest -q tests/test_pt7_knockdown_proposal.py tests/test_swordplay.py
29 passed, 7 xfailed in 0.16s
uv run pytest -q tests/test_pt7_knockdown_proposal.py --runxfail      (strict xfails fail for the stated reasons)
7 failed, 6 passed in 0.08s
PYTHONPATH=<scratchpad>/plug uv run pytest -q -p hitprobe -s --continue-on-collection-errors <50 related files>
2 failed, 1027 passed, 13 skipped, 2 xfailed, 1 error in 107.32s
```
The last run is the instrumented probe, not a clean result: its 2 failures and 1 error are `ModuleNotFoundError: No module named 'numpy'` (`tests/test_gate_w3_eval_T07_probes.py` x2, `tests/test_qa_T08fix1_probes.py` collection), an environment limit of this worktree's venv, unrelated to the change. The FULL suite was not run: the dispatch said proposal only, targeted tests only.

## Findings
Reproduced against 4568dbf: stunlock via repeated sweep (fact 2); the 9-frame effective window (fact 1); downed armed rival is hit and never disarmed (fact 3). Unverified: the counter-disarm by a downed rival (section 4, last row).

## Known limitations
- No engine change, so the xfails document intent only.
- The scripted-baseline and TR-2 effect is unmeasured.
- Guard-on-rival behaviour reproduced only through the instrumented run, not a dedicated test.

## Unresolved findings
Q1 to Q7 above.

## Requested next action
Commit to review: 6f3bd3a71c608dae2ebe1d6011a985fe5c9f0c65 on task/PT-7-TL (tests; this report is committed after it)
What changed: adds only a test file characterising today's knockdown combat and stating the proposed rule as strict xfail, plus this proposal.
How to check it: `uv run pytest -q tests/test_pt7_knockdown_proposal.py` (6 pass, 7 xfail); add `--runxfail` to see the 7 failures; spot-check section 1 line refs at 4568dbf.
What I am unsure about: Q1 to Q7; whether the baseline and TR-2 still win after the change; the possible counter-disarm.
Touches the knowledge boundary or AI seat: no for this commit (tests only). Yes if implemented: it changes outcomes the AI seat sees and the baseline's best play, so Gate 2 applies to the implementation task.

Orchestrator: take Q1 to Q7 to Saad; then dispatch the implementation (engine owner) with the RULE_SOURCE_MAP rows above, and hand the baseline and TR-2 consequences to the ML Agent and Evaluation Specialist.

## Student decision required
Q1 to Q7 above. Never answered here.
