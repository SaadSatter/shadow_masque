---
agent: rules-reviewer (Claude, read-only)
task: PT-7-RR
consumed: docs/final/orchestration/tasks/PT-7-RR.md@ba9d970; DECISIONS #248, #250, #251; PT-7-TL-tech-lead.md@b5eb8e2 (scratch copy)
note: committed verbatim by the orchestrator from the reviewer's final answer (2026-12-09). Line numbers are main's pop/versus.py and pop/guards.py, not 4568dbf.
---

PT-7-RR review (rules-reviewer, read-only). Working tree is main ba9d970. Line numbers below are main's `pop/versus.py` and `pop/guards.py`, not 4568dbf. The TL's numbers are about 10 to 80 lines higher, and I did not check them against 4568dbf. I ran no tests and no engine code.

One framing point. Decision #250 supersedes TL proposal P2, P3, P4, P6 and Q1: the roll happens at the knockdown and a lunge does nothing. Decision #251 supersedes TL Q3: guards get the same protection as rivals. Findings are most serious first.

[blocking] docs/final/orchestration/reports/PT-7-TL-tech-lead.md P2-P4, P10, §3 and §4 rows "Two attackers" and "Invulnerable" — The TL design makes a lunge on a downed armed rival the single disarm attempt. It adds `Rival.disarm_tried` and a roll inside the lunge branch. #250 says "Just knocking down causes a 25% chance of disarm, but lunging does nothing". The design must be redone, and the new rule is simpler. The roll moves into the kicked/swept application at `pop/versus.py:1080-1087`. A lunge on a protected body is a no-op, and the `disarm_tried` flag goes away. Because the roll sits at the knockdown, the "two attackers in one frame" and "invulnerable blocks the attempt" (Q6) edge cases disappear. A kick and a sweep both apply at that point and go through one code path.

[blocking] pop/versus.py:1083-1084 (R-V10, R-V11) — The kick currently always drops a drawn sword. Under #251 this guarantee must go, and a drawn rival rolls 25% on every successful knockdown, kick or sweep. Rules to pin:
- One `self.rng.randrange(4) == 0` draw per successful knockdown. On success, call `drop_sword`, whose own `choice((1, 2))` draw comes immediately after (`:935`). Use an integer draw, not a float.
- Roll only when `other.sword == "drawn"` and `other` is a Rival, which is today's gate. "Armed" in #251 means a drawn sword (`Rival.armed`, `:211`). A sheathed rival, including every disguised one, never rolls and never draws from the RNG. A guard never rolls either. This is a rule-map decision to record, because R-V09 uses "unarmed" for "no sword at all".
- No roll on a blocked kick or sweep (`:1058`, `:1062`) or on a refused re-knockdown. Only a knockdown that actually applies rolls.
- Order of effects: `cancel`, roll, `drop_sword`, then set `knocked_down`.
- Draw-order change: every duel with a kick on a drawn rival shifts its RNG stream. `drop_sword` is today the only draw (the TL report records this), and the draw count per kick rises from 1 to 1 or 2. A sweep on a drawn rival gains a draw it never had. Same seed plus same actions still gives the same trace, but old versus traces replay differently.

[blocking] docs/RULE_SOURCE_MAP.md:144 (R-V10) — The row still says "a hit disarms". It must be rewritten to "a hit knocks down 10 frames with a 25% chance to disarm a drawn rival". Add a new row for the shared roll (the TL's proposed R-V49 can be reused, with its text replaced). Add the label (`design`), Saad #248/#250/#251 as source, and "alternatives rejected" per rubric 4a. The alternatives are the TL's lunge-attempt design, a guaranteed kick disarm, and a roll only where no disarm happens today.

[blocking] pop/versus.py:1050-1051 and docs/RULE_SOURCE_MAP.md:146 (R-V12) — R-V12 says a lunge on a knocked-down rival always hits, and the code does the same for rival, guard and thrown sword alike. The replacement must state:
- A lunge's active frame on a knocked-down body (rival or guard) produces no hit, no block pushback on the attacker, no push, no invulnerability and no disguise change.
- The lunge is marked resolved and spent.
- The check stays ahead of block and flip-clear.
- It must cover guard attackers on a downed rival (`died:guard` today) and rival attackers on a downed guard. The R-V16 one-hit knock-out at `:1079` must be gated.
- A thrown sword is harmless to a downed body (`_sword_meets`, `:966-980`), per #250. It stops and rests as a deflection does. For a guard, the `knock_out()` at `:977` must be gated too.

[blocking] pop/versus.py:1080-1087 — #250 "No re-knockdown (Recommended)". Today a kick or sweep on a body already down resets the counter to 10 (the TL's measured stunlock). The rule must say this. A kick or sweep on a body with `knocked_down > 0` does nothing. It does not refresh the counter, drop a sword, cancel anything or roll. It also applies to guards, whose branch is `other.action = other.attack = None`. It is a spent attack, not a "blocked" one. Decide whether the protected rival's `last_result` effect shows `blocked` or a no-op, and check that this reveals nothing the screen does not show.

[blocking] pop/versus.py (guard model; `pop/guards.py:49-83`, `:1079`, `:977`, `:702-705`) and R-V16 (map `:150`) — #251 gives guards 3 hearts and standing sword combat. This changes R-V16 completely, and several parts are undefined:
- `Guard` has no hearts field. A hit-and-downed split is needed: hearts above 0 means standing, and 0 hearts means `downed` (permanent, uniform takeable). Keep `downed` as the 0-heart state, so R-V17, R-V26, R-V30 and `_suspect` keep working.
- A guard hit currently skips `_hit` and `_hurt`. It needs its own path with 1 heart, push, 12 frames of invulnerability (R-V06, since `Guard.invulnerable` exists and is decremented at `:692` but is never set or read) and cancelling the action and attack. Today's `knock_out` also clears target and stance; a plain hit must not. Decide whether a hit mid-lunge cancels the guard's lunge, as it does for rivals (`cancel`).
- Push direction. `_push_back` at `:1089-1095` moves a guard `col - facing`, which is backward relative to its own facing, not away from the attacker. A hit needs a push along the attacker's facing, as rivals get at `:1015`. Specify behaviour when the cell is not free (`cell_free_for_guard`) and what happens when a push leaves the post range c0..c1. `Guard._decide` only turns at `col >= c1` or `col <= c0`, so a guard pushed outside its post could walk off or stick.
- Hearts must never reach `observe`. Figures carry no hp today. No guard-hit signal, push or heart count may appear in any observation field.
- Traps and falls (`:702-705`, `:1034`, R-V30): are they still instant knock-out, or 1 heart as R-V28 charges a rival? #250 and #251 are silent. This is an open design item. State it, or R-V28 and R-V30 become inconsistent.
- R-V08 says a thrown sword hits a guard for 1 heart. Under #251 it should cost 1 heart, not knock out. This is a rule-map edit.

[should fix] docs/RULE_SOURCE_MAP.md:150-151 and tests — Many tests assume one hit downs a guard. `tests/test_guards.py`, `tests/test_disguise.py` and `tests/test_t24_kneel_takes_uniform.py` are likely to be affected, as is anything using `Duel._contacts` to produce a downed guard. The uniform route now needs 3 clean hits against a guard that fights back (R-V15, lunge every 16 frames). That is a large balance change for the disguise plan. #251 only says "approve (a) in principle". The orchestrator should record it as a balance number needing Saad's explicit approval, and ML/Eval should assess how TR-2 and the baseline reach a uniform. The TL's existing-test impact list does not cover guard tests.

[should fix] pop/versus.py:1046-1048 and 716-722 — Counter-disarm. `cancel` (`:834-842`) does not clear `stance_change`, and the stance-timer loop at `:716-722` lands it for a knocked-down rival. The R-V07 disarm test has no `other.knocked_down` check. A downed, armed rival with a queued stance change could therefore disarm its attacker. I read this in the code but did not reproduce it, and the TL also left it unverified. It would let a downed rival act while protected, which contradicts R-V12 "cannot act". Close it by adding `not other.knocked_down` to the disarm test, or by clearing `stance_change` on knockdown. Add a test.

[should fix] docs/RULE_SOURCE_MAP.md:141 (R-V07) — Disarm by stance change must stay the only other disarm. Guards stay non-disarmable (`isinstance(att, Rival)` at `:1046`, already a guard-never-disarmed locator). State that the knockdown roll is the second disarm source and that it never applies to a guard.

[should fix] pop/versus.py:1182 and the disguise rows R-V18 and R-V25 — The disguise tell that the TL left standing is now closed by #251. Today a lunge on a downed "guard" that is really a disguised rival hurts and breaks it, while a real downed guard is knocked out. With both protected against sword damage while down, that tell goes. A leak test must confirm a downed disguised rival and a downed guard are observed identically (same posture `knocked_down`, no `armed`, no sword drop, and the same result after a lunge), even over a kick or sweep (no roll for either).
- Remaining tell, new in form: a standing disguised rival hit by a lunge is pushed, loses a heart and ceases to be disguised (R-V21, `:215`, `kind` becomes `rival`), while a standing guard is pushed and stays `guard`. This already exists today in a different form. Record it as intended ("a disguised rival that is struck is revealed"), not left implicit.
- A disguised rival has no heart tell: the guard shows no heart count.
- The `knocked_down_frames` field is the seat's own (`me`) only.
- Also check that the roll's RNG draw does not depend on whether the target is a guard or a disguised rival. It does not, if the draw is gated on `sword == "drawn"`. The two must also look alike in an observation after a kick on the same cell, with equal figures, posture and sword list.

[should fix] pop/versus.py:1066-1087 and R-V06 — Interaction of invulnerability and knockdown. After #250/#251 the invulnerable window only gates `_hit` damage, and a rival can be both invulnerable and knocked down. Nothing in R-V06 changes, but the map must state that invulnerability does not block a kick, a sweep or the roll. A kick does no heart damage, so it never reached `_hit`. Check the guard's new 12-frame invulnerability does not stop a kick or sweep either.

[should fix] pop/versus.py:702-705, `:1034`, R-V13/R-V14 — Guard behaviour after being hit. A guard hit from behind or outside its 5-cell sight (R-V14) never "sees" its attacker and so does not respond (`Guard.update` uses `guard_sees` only). Decide whether a hit makes it turn or draw, or leaves it passive. #251 says "preserve existing offensive and defensive behaviors wherever possible", which argues for no new reaction. Say so explicitly, and record that a sheathed guard cannot block (R-V05 needs `other.armed`).

[should fix] pop/versus.py:Duel.tick `:693` — Knocked-down guards recover on the same 10-frame counter as rivals, and `Guard.update` skips everything while `knocked_down` is set (`:103`). The TL's measured 9-contact-frame window applies to guards too (counter 10 at end of F, 0 at F+10). State the protected window as defined by `knocked_down > 0` at the contact stage, so rule and tests agree. Edit R-V10/R-V11 to give the effective protected frames (9 contact frames), or change the counter. This is a pre-existing off-by-one-frame the TL measured, not yet decided.

[should fix] docs/RULE_SOURCE_MAP.md:144-146 — Locators are coarse (`Rival macros, Duel._contacts`). The TL already proposed refreshing them. Also record R-V10, R-V11 and R-V12 as `design`, with Saad #248/#250/#251 and the rejected alternatives.

[note] pop/versus.py:735-737 and hazards — Environmental damage is unchanged per #248: spikes, falls, crush, rig falls, `died:trap`, and `_advance` still ticks a downed body. The TL's P8 matches #248. One open item: a kick or sweep victim standing on the cell a trap or loose floor will drop. It is protected from the lunge but not the fall. This is consistent with #248, just state it.

[note] Dive-kick balance — Per #252 and the brief the dive-kick balance is on hold pending PT-DK. #251 (a) removes the guaranteed disarm. After that a kick is a protected 10-frame knockdown plus a 25% roll, equal to a sweep (the TL's Q5 about kick versus sweep strength disappears). Whether kicks need tuning waits on PT-DK. Nothing here depends on it, apart from the roll rule applying to both.

[note] Existing tests — The TL's list (`tests/test_swordplay.py::test_knocked_down_cannot_act_and_a_lunge_always_hits` must change, plus the baseline win-rate tests and the draw-order tests) is correct for rivals. It misses guard-related tests, `test_dive_kick_disarms_and_knocks_down_without_a_heart` (the guaranteed disarm assertion fails under #251), and every test that seeds the RNG around a kick. All are edits to existing tests, which need Saad's approval, and implementation is not yet authorised (#251). The TL's `tests/test_pt7_knockdown_proposal.py` xfail tests encode P2-P4 (lunge attempt) and would have to be rewritten to the #250 rule.

[note] Missing leak tests — Per AGENTS.md, new hidden facts need leak tests: guard hearts, the roll result, `disarm`-related RNG state, guard push position. The roll outcome (sword on the floor, `armed: false`) is visible. A failed roll is silent, and the seat that was knocked down sees nothing extra (as the TL's P10 says).

Files read:
- docs/final/orchestration/tasks/PT-7-RR.md
- /private/tmp/claude-501/s/244113509349/scratchpad/PT-7-TL.md
- docs/final/orchestration/DECISIONS-2026-11-28.md (rows #243 to #252)
- docs/RULE_SOURCE_MAP.md (R-V05 to R-V36)
- pop/guards.py (full)
- pop/versus.py (lines 205-240, 685-745, 925-1130, 1150-1270)
- docs/final/VERSUS_SPEC.md (grep only: hearts and R-V06 lines)

Not checked:
- AGENTS.md was read (injected into context). docs/MIDTERM_GUIDELINES.md, GDD, CONFIGURATION, GAME_SPEC and both REQUIREMENTS_CHECKLISTs were not read: the brief is a rule-consistency review of PT-7, not a full audit, and the full rubric walk (checks 3b/3c, 7, 8, 9) does not apply.
- docs/final/VERSUS_SPEC.md §3-§5 beyond the two grep hits, and the other R-V rows (R-V01 to R-V04, R-V37 onward).
- Whether the TL's line numbers match 4568dbf: no access to that branch, and I used main.
- Nothing was executed, so the counter-disarm and stunlock claims are from reading code (the TL's measurements for the stunlock and the 9-frame window are unverified by me).
- tests/ (not read), agents/ and the baseline, TR-2 weights and training code: ML/Eval scope.
- The original source for `code` locators: not verified by reviewer.
