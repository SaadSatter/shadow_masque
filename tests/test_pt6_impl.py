"""PT-6-impl: lethal spikes in the duel (decisions #258, #259, #264.1, #267), R-V-PT6a to R-V-PT6c.

Rule (duel only; single-player R-C13 is untouched): a grounded rival on a spike cell dies
(`died:spikes`) by any route, sprung or not, at any hearts. Airborne passage survives. Guards
are immune and spring spikes. A downed (protected) body is not pushed. Both seats alike.
"""

from __future__ import annotations

import pytest

from pop import arena
from pop import tiles as T
from pop.versus import VersusEpisode

PARKED = {"A": (3, 2, 7, -1), "B": (3, 2, 7, -1)}


def episode(seat, start, other=None, guard_posts=None):
    other_seat = "B" if seat == "A" else "A"
    starts = {seat: start, other_seat: other or PARKED[other_seat]}
    return VersusEpisode(arena.situation("A"), starts, 0, guard_posts=guard_posts or {})


def body(ep, seat):
    return ep._duel.rivals[seat]


def run(ep, frames):
    for _ in range(frames):
        ep.tick()


def go(ep, seat, action, frames=16):
    assert ep.step(seat, action)["accepted"], action
    run(ep, frames)


def foe(seat):
    return "B" if seat == "A" else "A"


# ---- grounded arrival, every route, any spike timer ---------------------------------------------

@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("timer", [0, 7, 15])
@pytest.mark.parametrize("action", ["RIGHT", "STEP_RIGHT"])
def test_walk_run_and_careful_step_onto_spikes_kill_at_any_spike_timer(seat, timer, action):
    ep = episode(seat, (2, 2, 1, +1))
    ep._duel.mech.spikes[(2, 2, 2)] = timer
    go(ep, seat, action, 12)
    assert body(ep, seat).kid.posture == "dead" and body(ep, seat).terminal == "died:spikes"
    assert ep._duel.terminal == "won:" + foe(seat)


def test_a_climb_onto_a_spike_ledge_kills():
    ep = episode("A", (2, 2, 1, +1))
    ep._duel.geom.set_tile((2, 1, 2), T.SPIKES)           # the ledge the hop-climb reaches
    go(ep, "A", "UP", 24)
    assert body(ep, "A").kid.posture == "dead" and body(ep, "A").terminal == "died:spikes"


def test_a_disguised_rival_dies_on_spikes_like_any_other():
    ep = episode("A", (2, 2, 1, +1))
    body(ep, "A").disguised = True
    go(ep, "A", "STEP_RIGHT", 12)
    assert body(ep, "A").kid.posture == "dead"


def test_both_rivals_on_spikes_the_same_frame_is_a_draw():
    ep = VersusEpisode(arena.situation("A"), {"A": (2, 2, 2, +1), "B": (2, 2, 7, -1)}, 0, guard_posts={})
    ep.tick()
    assert ep._duel.terminal == "draw:both_died"


# ---- standing when they spring: the per-frame check, not only the arrival hooks --------------------

def test_a_rival_standing_on_a_cell_that_turns_into_spikes_dies_that_frame():
    ep = episode("A", (2, 2, 3, +1))
    ep.tick()
    assert body(ep, "A").kid.posture == "standing"
    ep._duel.geom.set_tile((2, 2, 3), T.SPIKES)           # the world changes under a standing rival
    ep.tick()
    assert body(ep, "A").kid.posture == "dead"


# ---- airborne passage survives; the routes stay traversable (#260) -------------------------------

@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("room,start,action,end", [
    (2, 0, "JUMP_RIGHT", 3), (2, 3, "JUMP_LEFT", 0),         # Gatehouse spikes at col 2
    (4, 7, "JUMP_LEFT", 4), (4, 4, "JUMP_RIGHT", 7),         # Barracks spikes at col 6
    (5, 2, "JUMP_RIGHT", 5), (5, 5, "JUMP_LEFT", 2),         # Pit Hall spikes at col 3
])
def test_a_flip_over_each_spike_cell_survives_in_both_directions(seat, room, start, action, end):
    facing = +1 if action.endswith("RIGHT") else -1
    ep = episode(seat, (room, 2, start, facing))
    go(ep, seat, action, 16)
    assert body(ep, seat).kid.cell == (room, 2, end) and body(ep, seat).kid.posture == "standing"
    assert ep._duel.terminal is None


# ---- pushes (#264.1, #259) ---------------------------------------------------------------------

def test_a_block_recoil_onto_spikes_kills_the_pushed_attacker_at_full_hearts():
    ep = VersusEpisode(arena.situation("A"), {"A": (2, 2, 3, +1), "B": (2, 2, 4, -1)}, 0, guard_posts={})
    for seat in "AB":
        assert ep.step(seat, "DRAW")["accepted"]
    run(ep, 14)
    assert ep.step("A", "LUNGE")["accepted"]
    run(ep, 14)
    assert body(ep, "A").kid.cell == (2, 2, 2)
    assert body(ep, "A").kid.posture == "dead" and body(ep, "A").terminal == "died:spikes"
    assert ep._duel.terminal == "won:B"


def test_a_knocked_down_body_is_not_pushed_onto_spikes():
    ep = VersusEpisode(arena.situation("A"), {"A": (2, 2, 0, +1), "B": (2, 2, 1, -1)}, 0, guard_posts={})
    go(ep, "A", "DRAW", 8)
    body(ep, "B").knocked_down = 40                       # protected body (#259)
    assert ep.step("A", "LUNGE")["accepted"]
    run(ep, 12)
    assert body(ep, "B").kid.cell == (2, 2, 1) and body(ep, "B").kid.posture != "dead"


# ---- guards: immune, and they spring spikes (#258, #259, #262) ------------------------------------

def test_a_guard_springs_the_spikes_beside_it_and_walks_over_them_unharmed():
    ep = episode("A", (3, 2, 7, -1), other=(3, 2, 2, +1),
                 guard_posts={"barracks": arena.GUARD_POSTS["barracks"]})
    d = ep._duel
    spike = (4, 2, 6)
    g = d.guards["barracks"]
    sprung_by_guard, stood_on = False, False
    for _ in range(400):
        before = g.cell
        ep.tick()
        if abs(before[2] - spike[2]) <= 1 and before[0] == 4:
            sprung_by_guard = sprung_by_guard or d.mech.spikes[spike] > 0
        stood_on = stood_on or g.cell == spike
        assert not g.downed
    assert sprung_by_guard and stood_on


# ---- spawn legality ---------------------------------------------------------------------------

def test_no_start_may_place_a_rival_on_a_spike_cell():
    """rules_ok rejects a spike start itself (a hand-built Start skips parse_start's own check);
    scenario files are also refused at parse time."""
    import dataclasses
    from evaluation import e1_variants as V, spec
    ok = spec.parse_start({"id": "x", "rivals": {"A": [1, 2, 2, 1], "B": [3, 2, 7, -1]}})
    assert V.rules_ok(ok)
    for cell in ((2, 2, 2), (4, 2, 6), (5, 2, 3)):
        for seat in "AB":
            rivals = dict(ok.rivals)
            rivals[seat] = (*cell, 1)
            assert not V.rules_ok(dataclasses.replace(ok, rivals=rivals)), (seat, cell)
        with pytest.raises(spec.SpecError):
            spec.parse_start({"id": "x", "rivals": {"A": [1, 2, 2, 1], "B": [*cell, -1]}})


def test_every_committed_scenario_start_is_off_the_spikes():
    import glob, json
    for path in glob.glob("evaluation/scenarios/*.json"):
        doc = json.load(open(path))
        for sc in doc.get("scenarios", []):
            for st in sc.get("starts", []):
                for seat, (room, row, col, _f) in st["rivals"].items():
                    assert arena.ROOMS[room][row][col] != T.SPIKES, (path, st["id"], seat)


# ---- observation contract unchanged, determinism ------------------------------------------------

def test_the_observation_has_no_new_key():
    ep = episode("A", (2, 2, 1, +1), guard_posts=arena.GUARD_POSTS)
    keys = ['actions_left', 'edges', 'figures', 'kid', 'last_result', 'me', 'minutes_left',
            'my_traps', 'room', 'state', 'suspicion', 'swords', 'task', 'tiles', 'view']
    assert sorted(ep.observe("A")) == keys == sorted(ep.observe("B"))


def test_a_spike_death_replays_identically():
    def play():
        ep = episode("A", (2, 2, 1, +1))
        go(ep, "A", "STEP_RIGHT", 12)
        return ep._duel.snapshot()
    assert play() == play()
