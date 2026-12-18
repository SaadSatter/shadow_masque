# Decisions, 2026-12-17

Recorded by the orchestrator from Saad's words in the orchestrator session.

## #346 Guards have one heart (GH1)

Context: in playtest room GKTY (traces/playtest/final-2026-12-17, duels 011 to 014,
seed 0, rival `ai-easy`) all 10 hearts the player lost went to guards, and no guard
was downed. Four standing hits (at least two of them thrown swords: duel 011 frame 122, duel 012 frame 290; the hits in
duels 013 and 014 not classified) each took a guard from 2 to 1 heart (R-V59, #264.3).
Orchestrator options offered: a thrown sword downs a guard; show guard hurt; return
guards to 1 heart; no change.

Saad, verbatim: "Guards only get 1 heart."

Effect: amends R-V59 / #264.3. Any standing hit on a guard (a rival's lunge or a
thrown sword) downs it for good, as R-V16 did before PT-7 p2. Stance copy (R-V15),
cooldown and other guard rules unchanged (not decided).

## #347 A low stance blocks a sweep only when facing the sweeper (SWEEP-FACE)

Context: R-V11 as coded (`Duel._contacts`, sweep branch) blocks a sweep whenever the
target is armed with a low stance, with no facing check, unlike the lunge block (R-V05).
Orchestrator explained this, including that it applies from behind.

Saad, verbatim: "Okay So direction should matter"

Effect: a low-stance block of a sweep requires the defender to face the sweeper
(same test as the lunge block). Unchanged (orchestrator default, Saad may override):
being airborne avoids a sweep from any direction; knocked-down protection (R-V12);
the same rule applies to guards as defenders.

## #348 GH1 withdrawn: guards keep two hearts

Context: GH1 (task/GH1, code c2d34af, report 5415c37) set GUARD_HEARTS = 1 and broke
41 existing tests outside the edit list, about 22 of them frozen evaluation pins
(TR-3 final, M3, baselines, held-out ledger, T43/T44). Options offered: A re-pin, B
gate to live play, C keep two hearts.

Saad, verbatim: "C. Keep the guard hearts and drop the change, this would require
retraining the models as well"

Effect: #346 is reversed; R-V59 (two hearts, #264.3) stays in force. task/GH1 is not
merged; the branch is kept (deletion needs Saad's approval).

## #349 SWEEP-FACE continues; re-pin the three blocking tests

Asked: continue (re-pin the three text/byte pins on pop/versus.py, then a clean QA
full suite; stop if any frozen-result pin fails) or drop. Saad, verbatim: "continue"

Effect: Tech Lead may update the expected text/bytes in tests/test_eval_pt7_p1_eval.py,
tests/test_t44_qa.py and tests/test_t44c1_qa.py for pop/versus.py only. No other test
edits. Any frozen evaluation-result pin failure is a stop.

## #350 SWEEP-FACE: re-pin the four pop/versus.py checksum pins (option 1)

Context: addendum r1 (d0235a94) stopped on 4 failures, all checksum pins of
pop/versus.py (test_TR3_FINAL manifest, test_TR3_WIRE, test_ai3_difficulty,
test_bl3_baselines); every result pin (M3, baselines, T43/T44 keys) passed. Options:
1 re-pin with a note, 2 drop, 3 re-run TR-3. Saad, verbatim: "Do option 1"

Effect: re-pin those four to the new engine; the TR-3 record gets a note that the
engine changed after the freeze (#347) and the frozen results still reproduce.

## #351 GUARD-DISARM: fix the guard disarm defect after SWEEP-FACE

Asked: send the guard-disarm bug to the Bug Fix agent as its own task, after
SWEEP-FACE, with the same checksum re-pin approved for SWEEP-FACE (#350)?
Saad, verbatim: "yes"
