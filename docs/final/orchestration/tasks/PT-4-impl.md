# PT-4-impl — thrown sword crosses into the next room (Tech Lead)

Decisions: #249 PT-4 (b) "cross into next room"; #266 D3 "Fly into next room" (last-column throw too, no drop at feet); #264.6; #266 D4; #267.
QA input: gate/PT-4-qa @ 5e40037 (tests/test_pt4_throw_qa.py).
Plan: reports/PT-47-INV-tech-lead.md on task/PT-47-INV-r2 @ fe0a1d9 (PT-4 rows; §5.3 for pins to change).
Base: e9eb09c. Branch: task/PT-4-impl. Runs in parallel with PT-5 (they touch `_fly_swords` vs `_enter`; stay out of `_enter`).

Do:
- Step 0: bring tests/test_pt4_throw_qa.py from 5e40037. Failing tests first.
- Engine change in pop/versus.py only. RULE_SOURCE_MAP row placeholder `R-V-PT4` (id at merge).
- Tests allowed to change (each documented old→new): A `test_swordplay::test_thrown_sword_stops_at_the_room_edge` (direct contradiction); the four edge-stop pins in test_pt4_throw_qa.py; un-xfail the crossing test; B8 fixture-only edits to `test_swordplay::test_unarmed_cannot_lunge_throw_or_block_but_picks_a_sword_up` and `test_t19_kneel::test_picking_up_a_sword_kneels_for_all_6_frames` (#266 D4); B1 byte pin re-pin with history kept. Nothing else.
- Hidden info: a sword in another room must not leak into the thrower's or rival's observation beyond what that room shows.
- Full suite, one pytest at a time; real result lines.
No retraining, no H7. Commit reports/PT-4-impl-tech-lead.md (consumed line), push.
