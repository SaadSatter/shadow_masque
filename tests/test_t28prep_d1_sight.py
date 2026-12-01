"""T28-prep Step B (decision #168): D1 "on screen" is the figure-sight predicate.

Saad: "Define 'on screen' using actual player-facing visibility within 4 columns and 1 row,
not merely presence inside the 10 x 3 camera window." The predicate must be the engine's own
`Duel.sees_figure` distance rule on world cells, not a copy that can drift.

The legacy room reading (#59) stays the default of the bare monitor class, because existing
tests build D1 states by hand under that reading and may not be edited. The evaluator's
`make_monitor` applies the figure-sight reading to every D1 start, so every real D1 run uses it.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from evaluation import monitors as M
from evaluation import spec
from pop import arena
from pop.versus import Duel
from pop.window import build_world


def rival(room=1, col=2, hp=3, posture="standing", disguised=False, row=2):
    return {"room": room, "row": row, "col": col, "hp": hp, "posture": posture,
            "disguised": disguised}


def guard(room=1, col=5, downed=False, uniform=True, knocked=0, target=None):
    return {"room": room, "row": 2, "col": col, "downed": downed, "uniform": uniform,
            "knocked_down": knocked, "target": target}


def state(a, b, guards):
    return {"frames": 0, "terminal": None, "rivals": {"A": a, "B": b},
            "guards": guards, "suspicion": {}}


def take_states(other):
    return [state(rival(1), other, {"g": guard()}),
            state(rival(1, disguised=True), other, {"g": guard(downed=True, uniform=False)})]


def feed(mon, states):
    for i, s in enumerate(states, 1):
        mon.observe(i, s)
    return mon.result()


def test_figure_visible_matches_the_engine_rule_on_every_pair_of_floor_cells():
    """Parity with `Duel.sees_figure` (the rule the seat's own observation uses)."""
    world = build_world(arena.LINKS)
    cells = [(r, row, c) for r in arena.ROOMS for row in range(3) for c in range(10)]
    duel = Duel.__new__(Duel)
    duel.world = world
    # every ordered pair of cells in two neighbouring rooms plus the rooms below, 4-column edges
    sample = [c for c in cells if c[0] in (1, 2, 4, 6)]
    for a in sample:
        duel.rivals = {"A": SimpleNamespace(kid=SimpleNamespace(cell=a))}
        for b in sample:
            assert M.figure_visible(a, b) == duel.sees_figure("A", b), (a, b)


def test_figure_visible_is_symmetric_and_is_four_columns_one_row():
    a, b = (1, 2, 2), (1, 2, 6)
    assert M.figure_visible(a, b) and M.figure_visible(b, a)
    assert not M.figure_visible((1, 2, 2), (1, 2, 7))           # five columns: not seen
    assert M.figure_visible((1, 2, 2), (1, 1, 6))               # one row up, four columns
    assert not M.figure_visible((1, 2, 2), (1, 0, 2))           # two rows up: not seen


def test_d1_sight_reading_does_not_void_success_for_a_rival_in_the_room_but_out_of_sight():
    other = rival(1, col=8)                                     # same room, 6 columns away
    res = feed(M.DisguiseMonitor(on_screen="sight"), take_states(other))
    assert res["success"] is True, res
    assert res["metrics"]["copresence_scope"] == "figure_sight"
    assert res["metrics"]["sight_frames"] == 0


def test_d1_sight_reading_voids_success_for_a_rival_within_four_columns_and_one_row():
    other = rival(1, col=5, row=1)
    res = feed(M.DisguiseMonitor(on_screen="sight"), take_states(other))
    assert res["success"] is False and res["reason"] == "other_rival_on_screen"
    assert res["metrics"]["sight_frames"] == 2


def test_d1_sight_reading_counts_a_visit_after_the_take():
    states = take_states(rival(3))
    states.append(state(rival(1, disguised=True), rival(1, col=4),
                        {"g": guard(downed=True, uniform=False)}))
    res = feed(M.DisguiseMonitor(on_screen="sight"), states)
    assert res["success"] is False and res["reason"] == "other_rival_on_screen"


def test_d1_sight_reading_across_a_room_boundary_counts():
    """Room 1 col 9 and room 2 col 0 are neighbours on the world grid (rooms 1 and 2)."""
    a, b = (1, 2, 9), (2, 2, 1)
    assert M.figure_visible(a, b)
    other = rival(2, col=1)
    mon = M.DisguiseMonitor(on_screen="sight")
    states = [state(rival(1, col=9), other, {"g": guard(col=8)}),
              state(rival(1, col=9, disguised=True), other, {"g": guard(col=8, downed=True,
                                                                         uniform=False)})]
    assert feed(mon, states)["success"] is False


def test_the_legacy_room_reading_is_still_the_class_default():
    other = rival(1, col=8)
    res = feed(M.DisguiseMonitor(), take_states(other))
    assert res["success"] is False and res["reason"] == "other_rival_in_room"


def test_an_unknown_on_screen_reading_is_refused():
    with pytest.raises(ValueError):
        M.DisguiseMonitor(on_screen="window")


def test_the_evaluator_builds_every_d1_monitor_with_the_sight_reading():
    from evaluation import manifest
    sc = manifest.load_tuning()["D1"]
    mon = spec.make_monitor(sc, sc.starts[0])
    assert mon.on_screen == "sight"
    # a scenario file may still say "room" explicitly (the 5-column-era history rows)
    assert spec.make_monitor(sc, sc.starts[0], on_screen="room").on_screen == "room"


def test_other_monitor_kinds_are_not_given_the_d1_parameter():
    from evaluation import manifest
    sc = manifest.load_tuning()["B2"]
    spec.make_monitor(sc, sc.starts[0])          # would raise on an unexpected keyword
