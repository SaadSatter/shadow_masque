"""PT-7 part 1 r2 (#276): can a disguised rival hold a drawn sword, and what does the disarm roll do then?

Finding (engine, not changed here): it is reachable. A rival that was disarmed (R-V07 or the PT-7 roll) can
take a downed guard's uniform (R-V17; TAKE only sheathes a sword it holds), walk onto its dropped sword and
pick it up with DOWN (R-V09). `_pickup` sets `sword = "drawn"` and does not clear `disguised`
(`BREAKS_DISGUISE` lists DRAW, LUNGE, THROW, KICK and SWEEP, not the pickup). A kick or sweep on that rival
then makes the PT-7 disarm roll, as on any drawn rival. The brief asked for a test that no roll occurs if the
state is reachable; that would be a rule change (no new disguise mechanics, #276), so it is recorded as a
strict xfail for Saad's decision, not built.
"""

from __future__ import annotations

from pop import versus as V
from tests.test_pt7_p1_protected_body import ScriptedRng, duel, rival, run, sweep


def _disarmed_disguised_on_a_sword(seat="B"):
    ep = duel(armed=False)
    d = ep._duel
    r = d.rivals[seat]
    r.disguised, r.sword = True, "none"
    d.swords.append(r.kid.cell)
    return ep, r


def test_picking_up_a_sword_breaks_the_disguise_decision_277():
    """CHANGED (#277, R-V21): was `(drawn, True)`; a pickup now ends the disguise, so a drawn disguised rival
    is no longer reachable by pickup."""
    ep, r = _disarmed_disguised_on_a_sword("A")
    assert "DOWN" in ep.legal_actions("A")
    ep.step("A", "DOWN")
    run(ep, V.PICKUP_FRAMES + 2)
    assert (r.sword, r.disguised) == ("drawn", False)


def test_pickup_breaks_the_disguise_at_the_same_moment_as_drawing():
    """Same timing as DRAW (R-V21): cleared on the first frame of the action, before the sword is in hand."""
    ep, r = _disarmed_disguised_on_a_sword("A")
    ep.step("A", "DOWN")
    ep.tick()
    assert r.disguised is False and r.sword == "none"
    ep2 = duel(armed=False)
    r2 = ep2._duel.rivals["A"]
    r2.disguised = True
    ep2.step("A", "DRAW")
    ep2.tick()
    assert r2.disguised is False and r2.sword != "drawn"


def test_pickup_disguise_break_is_the_same_for_both_seats_and_hides_nothing_new():
    """The other seat's observation has the same keys before and after; no disguise or owner field is added."""
    for seat in ("A", "B"):
        ep, r = _disarmed_disguised_on_a_sword(seat)
        other = "B" if seat == "A" else "A"
        keys = set(ep.observe(other))
        ep.step(seat, "DOWN")
        run(ep, V.PICKUP_FRAMES + 2)
        assert r.disguised is False
        assert set(ep.observe(other)) == keys


def test_a_pickup_with_no_disguise_is_unchanged():
    ep, r = _disarmed_disguised_on_a_sword("A")
    r.disguised = False
    ep.step("A", "DOWN")
    run(ep, V.PICKUP_FRAMES + 2)
    assert (r.sword, r.disguised) == ("drawn", False)


def test_taking_a_uniform_only_sheathes_a_sword_already_held():
    src = open(V.__file__).read()
    assert 'if self.sword == "drawn":\n                self.sword = "sheathed"' in src


def test_a_sweep_on_a_disguised_drawn_rival_makes_the_disarm_roll():
    """Characterisation of the engine as it is: the roll happens, the rival drops its sword, stays disguised."""
    ep = duel()
    d = ep._duel
    b = rival(ep, "B")
    b.disguised = True
    d.rng = ScriptedRng([0])
    sweep(ep)
    assert ("randrange", 4) in d.rng.log and b.sword == "none" and b.disguised


def test_the_disarm_roll_applies_to_a_disguised_drawn_rival_decision_277():
    """#277 records the roll staying on a drawn rival. Replaces the strict xfail
    test_no_disarm_roll_on_a_disguised_rival (a no-roll rule was not adopted)."""
    ep = duel()
    d = ep._duel
    rival(ep, "B").disguised = True
    d.rng = ScriptedRng([0])
    sweep(ep)
    assert ("randrange", 4) in d.rng.log
