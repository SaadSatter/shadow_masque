"""T28: leak tests at the edge of the view window (decisions #108 to #110).

Disguise identity, trap ownership and the other seat's observation must not show
through the window, at its edge or across a room boundary inside it.
"""

from __future__ import annotations

import json

from tests.test_t28_window import episode, figs


def test_a_disguised_rival_on_the_window_edge_looks_exactly_like_a_guard_there():
    # T28-QA (#157, #159): A at col 6 (was 5): the figure at world 10 is 4 away, not 5.
    guard = episode(a=(1, 0, 6, +1), posts={"watch": (2, 0, (0, 0), +1)})
    disguised = episode(a=(1, 0, 6, +1), b=(2, 0, 0, +1))
    r = disguised._duel.rivals["B"]
    r.disguised, r.sword, r.stance = True, "sheathed", None
    assert figs(disguised) == figs(guard) and len(figs(guard)) == 1
    assert disguised.legal_actions("A") == guard.legal_actions("A")


def test_the_other_seats_trap_inside_my_window_changes_nothing_i_observe():
    trapped, control = episode(), episode()
    trapped._duel.rigs[(1, 1, 7)] = {"B": "loose"}            # inside A's window
    assert trapped.observe("A") == control.observe("A")
    assert trapped.legal_actions("A") == control.legal_actions("A")
    assert trapped.observe("A")["my_traps"] == []
    assert '"kind": "loose"' not in json.dumps(trapped.observe("A"), sort_keys=True)


def test_the_other_seats_observation_is_untouched_by_my_window():
    a, b = episode(), episode(a=(1, 1, 6, +1))
    assert a.observe("B") == b.observe("B")              # A's own cell is outside B's window
    assert a.legal_actions("B") == b.legal_actions("B")


def test_a_move_ending_outside_the_window_is_never_shown_as_a_cell():
    ep = episode(a=(1, 0, 6, +1), b=(2, 0, 0, +1))       # T28-QA (#157): 4 away, steps to 5 away
    ep.step("B", "STEP_RIGHT")
    ep.tick()
    f = figs(ep)[0]
    assert f["motion"] is not None and f["motion"]["to"] is None
    assert "world" not in json.dumps(ep.observe("A"))
