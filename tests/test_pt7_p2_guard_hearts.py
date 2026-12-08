"""PT-7 part 2: guard combat, two hearts (R-V16, #254, #259, #264.1/.3/.5, #278).

Hearts are private (`Guard._hearts`): the tests read the underscore field, the way an
evaluator-only probe would; no seat can. Post (5,5) at room 2 row 0 puts a guard at col 5
facing right with a rival behind it at col 4.
"""

from __future__ import annotations

import json

from pop import arena
from pop import versus as V
from pop import guards as G
from pop.versus import VersusEpisode

AWAY = {"A": (1, 2, 2, +1), "B": (3, 2, 7, -1)}


def episode(a=None, b=None, posts=None, seed=0) -> VersusEpisode:
    starts = dict(AWAY)
    if a:
        starts["A"] = a
    if b:
        starts["B"] = b
    return VersusEpisode(arena.situation("A"), starts, seed,
                         guard_posts=arena.GUARD_POSTS if posts is None else posts)


def run(ep, n):
    for _ in range(n):
        ep.tick()


def draw_sword(ep, seat):
    ep.step(seat, "DRAW")
    run(ep, V.DRAW_FRAMES + 1)


def lunge_from_behind(posts=None, g_name="g"):
    ep = episode(posts=posts or {"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    draw_sword(ep, "A")
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 2)
    return ep, ep._duel.guards[g_name]


def test_default_is_two_hearts():
    assert G.GUARD_HEARTS == 2
    ep = episode()
    assert all(g._hearts == 2 for g in ep._duel.guards.values())


def test_one_standing_hit_costs_a_heart_pushes_and_turns_the_guard():
    ep, g = lunge_from_behind()
    assert not g.downed and g._hearts == 1
    assert g.col == 6                         # pushed one cell away from the attacker
    assert g.facing == -1                     # turned to face the attacker (hit from behind)
    assert g.invulnerable > 0 and g.action is None and g.attack is None


def test_recovery_is_the_twelve_invulnerable_frames():
    ep, g = lunge_from_behind()
    left = g.invulnerable
    cell = g.cell
    for _ in range(left):
        assert g.action is None and g.attack is None
        ep.tick()
    assert g.invulnerable == 0 and g.cell == cell


def test_hit_from_the_front_pushes_away_from_the_attacker():
    ep = episode(posts={"g": (2, 0, (4, 6))})
    g = ep._duel.guards["g"]
    g.col = 5
    ep._duel.rivals["A"].kid.col = 6
    ep._duel._hit_guard(g, -1)
    assert (g.col, g.facing, g._hearts) == (4, +1, 1)


def test_a_second_hit_after_the_window_downs_it_for_good():
    ep, g = lunge_from_behind()
    run(ep, V.INVULNERABLE_FRAMES + 1)
    ep._duel._hit_guard(g, +1)
    assert g.downed and g.uniform
    run(ep, 300)
    assert g.downed
    assert ep.observe("A")["figures"][0]["posture"] == "downed"


def test_a_lunge_inside_the_window_does_nothing_and_is_resolved():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    g.invulnerable = 60
    draw_sword(ep, "A")
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 6)
    assert g._hearts == 2 and g.col == 5 and not g.downed
    assert ep._duel.rivals["A"].attack is None or ep._duel.rivals["A"].attack["resolved"]


def test_a_thrown_sword_costs_one_heart_and_pushes():
    ep = episode(a=(4, 2, 7, -1))
    draw_sword(ep, "A")
    ep._duel.rivals["A"].stance = "low"
    g = ep._duel.guards["barracks"]
    col = g.col
    ep.step("A", "THROW")
    run(ep, V.THROW_RELEASE + 4)
    assert not g.downed and g._hearts == 1
    assert g.invulnerable > 0 and g.col <= col      # pushed with the flight, away from the thrower


def test_a_blocked_push_still_costs_the_heart():
    posts = {"g": (2, 0, (5, 5)), "h": (2, 0, (6, 6))}
    ep, g = lunge_from_behind(posts)
    assert g._hearts == 1 and g.col == 5 and not g.downed


def test_a_standing_rival_blocks_the_push_too():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1), b=(2, 0, 6, -1))
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    assert g._hearts == 1 and g.col == 5


def test_a_knocked_down_guard_takes_no_heart_no_push():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    g.knocked_down = 40
    draw_sword(ep, "A")
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 6)
    assert g._hearts == 2 and g.col == 5
    g.knocked_down = 0
    ep._duel._hit_guard(g, +1)
    assert g._hearts == 1


def test_a_kick_still_knocks_a_standing_guard_down_even_inside_the_window():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    g.invulnerable = 30
    ep.step("A", "KICK")
    run(ep, V.KICK_FRAMES + 3)
    assert g.knocked_down > 0 and g._hearts == 2


def test_a_knockdown_from_behind_also_turns_the_guard():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    g = ep._duel.guards["g"]
    assert g.facing == +1
    ep.step("A", "KICK")
    run(ep, V.KICK_FRAMES + 3)
    assert g.knocked_down > 0 and g.facing == -1


def test_a_guard_is_never_disarmed():
    ep, g = lunge_from_behind()
    g.sword, g.stance = "drawn", "mid"
    run(ep, 30)
    assert g.sword == "drawn"


def test_rig_and_floor_falls_down_a_guard_at_once_with_two_hearts():
    ep = episode(posts={"g": (4, 0, (5, 5))})
    ep._duel.mech.touch_loose((4, 0, 5))
    run(ep, 30)
    g = ep._duel.guards["g"]
    assert g.downed and g._hearts == 2


def test_spikes_never_harm_a_guard():
    ep, g = lunge_from_behind()
    assert g._hearts == 1 and not g.downed
    run(ep, 5)
    assert not g.downed


def test_displaced_guard_walks_back_to_its_post():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, +1)
    assert g.col == 6
    last = g.col
    for _ in range(80):
        ep.tick()
        assert abs(g.col - last) <= 1               # no teleport
        last = g.col
    assert g.col == 5 and (g.c0, g.c1) == (5, 5)


def test_a_stuck_guard_adopts_its_cell_as_its_post():
    ep = episode(posts={"g": (2, 0, (5, 5)), "h": (2, 0, (4, 4))})
    g, h = ep._duel.guards["g"], ep._duel.guards["h"]
    ep._duel._hit_guard(g, +1)
    h.col, h.pause = 5, 100000                      # something now stands in the way back
    run(ep, V.INVULNERABLE_FRAMES + 30)
    assert g.col == 6 and (g.c0, g.c1) == (6, 6)


def test_chase_wander_is_unchanged_without_a_hit():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    g.col = 7                                       # outside the post, never hit
    run(ep, 20)
    assert g.col >= 7 and (g.c0, g.c1) == (5, 5)


def test_a_guard_hit_pushes_a_rival_onto_spikes_and_kills_it():
    # Spikes at (2, 2, 2); the guard at col 4 faces left at the rival on col 3 (#264.1).
    ep = episode(posts={"g": (2, 2, (4, 4), -1)}, a=(2, 2, 3, -1))
    run(ep, 120)
    a = ep._duel.rivals["A"]
    assert a.kid.posture == "dead" and a.kid.cell[2] == 2


def test_a_guard_pushed_onto_spikes_is_unharmed():
    ep = episode(posts={"g": (2, 2, (3, 3))})
    g = ep._duel.guards["g"]
    ep._duel._hit_guard(g, -1)
    assert g.col == 2 and g._hearts == 1
    run(ep, 20)
    assert not g.downed


def test_hearts_never_appear_in_a_snapshot_a_trace_or_an_observation():
    ep, g = lunge_from_behind()
    assert not any("heart" in k for k in g.snapshot())
    for seat in "AB":                      # the rules text says "hearts"; the figures must not
        assert "heart" not in json.dumps(ep.observe(seat)["figures"])
        assert "_hearts" not in json.dumps(ep.observe(seat))
    assert "_hearts" not in json.dumps(g.snapshot())


def test_observation_is_identical_for_one_and_two_hearts():
    ep1 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep2 = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep1._duel.guards["g"]._hearts = 1
    run(ep1, 5)
    run(ep2, 5)
    assert json.dumps(ep1.observe("A"), sort_keys=True) == json.dumps(ep2.observe("A"), sort_keys=True)
    assert json.dumps(ep1.observe("B"), sort_keys=True) == json.dumps(ep2.observe("B"), sort_keys=True)


def test_same_seed_same_actions_same_trace():
    def trace():
        ep, g = lunge_from_behind()
        run(ep, 120)
        return json.dumps([g.snapshot(), ep.observe("A")], sort_keys=True, default=str)
    assert trace() == trace()
