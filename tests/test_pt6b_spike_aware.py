"""PT-6b, Option C (decision #268): spike-aware scripted bots in new files, TR-2 and the historical
bots untouched.

The planner (`agents/baseline.py` `RoomView._enter`, shared through `agents/macros.py` `FieldView`)
still predicts a careful step or a climb onto spikes as safe, which is no longer true in a duel
(R-V-PT6a). Those files are locked (#268), so `agents/spike_aware.py` subclasses them. The historical
names (`versus-baseline`, `baseline-disguise`, `baseline-weapon`) and TR-2 keep the historical planner.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from agents import macros, modes
from agents.baseline import DEAD, Pose
from agents.macros import ALL_ACTIONS, FieldView, MacroController, MacroExecutor, plan_path
from pop import arena
from pop.versus import VersusEpisode

ROOT = Path(__file__).resolve().parent.parent
PARK = (3, 2, 7, -1)


def obs_at(room, row, col, facing=+1, seat="A"):
    other = "B" if seat == "A" else "A"
    starts = {seat: (room, row, col, facing), other: PARK if (room, row) != PARK[:2] else (1, 0, 0, 1)}
    return VersusEpisode(arena.situation("A"), starts, 0, guard_posts={}).observe(seat)


def _classes():
    from agents.spike_aware import SpikeAwareFieldView
    return FieldView, SpikeAwareFieldView


def _me(ob):
    me = ob["me"]
    return Pose(me["row"], me["col"], +1 if me["facing"] == "right" else -1)


# ---- the revised planner --------------------------------------------------------------------------

def test_the_spike_aware_view_predicts_a_careful_step_onto_spikes_dead():
    hist, aware = _classes()
    ob = obs_at(2, 2, 1)                      # Gatehouse: the spike cell is the next one to the right
    p = _me(ob)
    assert ob["tiles"][p.row][p.col + 1] == "^"
    assert hist(ob, ()).predict(p, "STEP_RIGHT")[0] == Pose(p.row, p.col + 1, +1)     # historical: "safe"
    assert aware(ob, ()).predict(p, "STEP_RIGHT")[0] == DEAD
    assert aware(ob, ()).predict(p, "RIGHT")[0] == DEAD                                # unchanged: a run


def test_the_spike_aware_view_predicts_a_climb_onto_a_spike_ledge_dead():
    hist, aware = _classes()
    ob = dict(obs_at(2, 2, 1))
    ob["tiles"] = ["__________", "_.^_______", "__________"]     # air above the kid, spikes up and ahead
    p = Pose(2, 1, +1)
    assert isinstance(hist(ob, ()).predict(p, "UP")[0], Pose)
    assert aware(ob, ()).predict(p, "UP")[0] == DEAD


def test_everything_else_is_predicted_as_before():
    """Only a careful step or a climb that ends on spikes differs; run, jump and run-jump already
    predicted death or survival on their own, and no other cell changes."""
    hist, aware = _classes()
    diffs = 0
    for room in arena.ROOMS:
        for col in range(10):
            if arena.ROOMS[room][2][col] not in "_tPr":
                continue
            ob = obs_at(room, 2, col)
            h, a = hist(ob, ()), aware(ob, ())
            for row in range(3):
                for c in range(10):
                    for f in (+1, -1):
                        for act in ALL_ACTIONS:
                            rh, ra = h.predict(Pose(row, c, f), act), a.predict(Pose(row, c, f), act)
                            if rh != ra:
                                diffs += 1
                                assert ra[0] == DEAD and act in ("STEP_LEFT", "STEP_RIGHT", "UP"), \
                                    (room, row, c, f, act, rh, ra)
    assert diffs > 0


def test_the_revised_planner_never_plans_a_careful_step_onto_spikes():
    hist, aware = _classes()
    ob = obs_at(2, 2, 1)                       # window row 1: spike at col 5, floor at col 6
    start = _me(ob)
    spike = (start.row, start.col + 1)
    assert ob["tiles"][spike[0]][spike[1]] == "^"
    goal = lambda r: isinstance(r, Pose) and (r.row, r.col) == (start.row, start.col + 2)   # noqa: E731
    acts = macros.CAREFUL_ACTIONS + ("JUMP_RIGHT", "JUMP_LEFT")

    def visited(view, path):
        pose, out = start, []
        for act in path:
            pose = view.predict(pose, act)[0]
            out.append((pose.row, pose.col))
        return out

    hv, av = hist(ob, ()), aware(ob, ())
    h_path = plan_path(hv, start, goal, acts, 6)
    a_path = plan_path(av, start, goal, acts, 6)
    assert spike in visited(hv, h_path)                      # the historical planner steps onto them
    assert a_path and spike not in visited(av, a_path)       # the revised one flips over instead


# ---- TR-2 and the historical bots: planner identity ----------------------------------------------

# sha256 of every (view, pose, action) prediction over all six arena rooms, both facings, and of the
# cheapest path to each room edge, computed on the unmodified planner files (agents/baseline.py, agents/macros.py) before PT-6b.
HISTORICAL_PLANNER_DIGEST = "3e51dffea6cf4fd38fbe762abfb4f61c4aa1437426e3486ad5639c4cd1f9fa01"


def planner_digest(view_cls=FieldView) -> str:
    h = hashlib.sha256()
    for room in sorted(arena.ROOMS):
        for col in range(10):
            if arena.ROOMS[room][2][col] not in "_tPr":
                continue
            for facing in (+1, -1):
                ob = obs_at(room, 2, col, facing)
                v = view_cls(ob, ())
                for row in range(3):
                    for c in range(10):
                        for f in (+1, -1):
                            for act in ALL_ACTIONS:
                                h.update(repr((room, col, facing, row, c, f, act,
                                               v.predict(Pose(row, c, f), act))).encode())
                for goal_name, goal in (("R", lambda r: r == "leave_right"), ("L", lambda r: r == "leave_left")):
                    path = plan_path(v, Pose(2, col, facing), goal, macros.ALL_ACTIONS, 6)
                    h.update(repr((room, col, facing, goal_name, path)).encode())
    return h.hexdigest()


def test_tr2_planner_outputs_are_identical_to_the_historical_planner():
    """#268: for identical inputs TR-2's FieldView and plan_path give the outputs they gave before
    this task. The digest was measured on the untouched planner; the modules are also unchanged."""
    assert planner_digest() == HISTORICAL_PLANNER_DIGEST


def test_tr2_still_runs_the_stock_executor_and_view(tr2_rival):
    ctrl = modes.make_controller("ai")
    assert type(ctrl.executor) is MacroExecutor
    ex = ctrl.executor
    ex.reset()
    ex.begin("SEARCH", ())
    ob = obs_at(2, 2, 1)
    ctx = ex._context(ob, ("WAIT", "RIGHT", "STEP_RIGHT"))
    assert type(ctx.view) is FieldView


def test_the_historical_scripted_names_keep_the_stock_planner():
    from agents.versus_baseline import make_baseline
    from agents.disguise_baseline import make_disguise_baseline, DisguiseExecutor
    from agents.weapon_baseline import make_weapon_baseline, WeaponExecutor
    assert type(make_baseline().executor) is MacroExecutor
    assert type(make_disguise_baseline().executor) is DisguiseExecutor
    assert type(make_weapon_baseline().executor) is WeaponExecutor
    for mid in ("baseline", "baseline-disguise", "baseline-weapon"):
        assert modes.make_controller(mid).name in ("versus-baseline", "baseline-disguise", "baseline-weapon")


def test_the_locked_files_and_tr2_modules_do_not_import_the_spike_aware_module():
    for rel in ("agents/baseline.py", "agents/macros.py", "agents/versus_baseline.py",
                "agents/disguise_baseline.py", "agents/weapon_baseline.py"):
        assert "spike_aware" not in (ROOT / rel).read_text(), rel
    for p in (ROOT / "agents" / "rl").glob("*.py"):
        assert "spike_aware" not in p.read_text(), p


# ---- the new bots ----------------------------------------------------------------------------------

SPIKE_AWARE = {"baseline-4-spk1": "baseline", "baseline-disguise-spk1": "baseline-disguise",
               "baseline-weapon-spk1": "baseline-weapon"}


@pytest.mark.parametrize("name", sorted(SPIKE_AWARE))
def test_the_new_bots_are_registered_under_their_own_versioned_names(name):
    assert name in modes.RIVAL_IDS and name not in modes.MODE_IDS
    ctrl = modes.make_controller(name)
    assert ctrl.name == name and ctrl.kind == "scripted"
    from agents.spike_aware import SpikeAwareFieldView
    ex = ctrl.executor
    assert isinstance(ex, MacroExecutor) and type(ex) is not MacroExecutor
    ex.reset()
    ex.begin("SEARCH", ())
    ctx = ex._context(obs_at(2, 2, 1), ("WAIT", "RIGHT", "STEP_RIGHT"))
    assert type(ctx.view) is SpikeAwareFieldView
    hist = modes.make_controller(SPIKE_AWARE[name])
    assert type(hist.executor) is not type(ex) and hist.name != name


# Starts, with no guard posts, where the rival waiting across a spike cell draws the scripted seat over it.
SPIKE_ROUTES = [((2, 2, 0, 1), (2, 2, 3, -1)), ((2, 2, 1, 1), (2, 2, 3, -1)),
                ((4, 2, 4, 1), (4, 2, 7, -1)), ((2, 2, 0, 1), (2, 2, 9, -1))]


def _seat_a_terminal(name, a, b):
    from pop.seats import WaitController
    from pop.versus_runner import VersusLimits, VersusRunner
    holder = {}

    def factory():
        holder["ep"] = VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})
        return holder["ep"]
    VersusRunner(factory, {"A": modes.make_controller(name), "B": WaitController()},
                 limits=VersusLimits(max_frames=1200), threaded=False).run(0)
    return holder["ep"]._duel.rivals["A"].terminal


@pytest.mark.parametrize("a,b", SPIKE_ROUTES)
@pytest.mark.parametrize("new,old", sorted(SPIKE_AWARE.items()))
def test_the_new_bots_do_not_walk_onto_spikes_where_the_historical_ones_do(new, old, a, b):
    assert _seat_a_terminal(new, a, b) != "died:spikes"


def test_the_historical_bots_still_step_onto_spikes_and_die_in_the_duel():
    """Kept as history, not as a goal: it is why PT-6b exists (PT-47-INV reported 240 of 480 games)."""
    dead = {old: sum(_seat_a_terminal(old, a, b) == "died:spikes" for a, b in SPIKE_ROUTES)
            for old in SPIKE_AWARE.values()}
    assert all(n >= 1 for n in dead.values()), dead


@pytest.mark.parametrize("new,old", sorted(SPIKE_AWARE.items()))
def test_without_spikes_in_play_the_new_bots_play_exactly_like_the_historical_ones(new, old):
    """The change is limited to the obsolete spike assumption (#268): in the spike-free Undercroft
    the input traces are identical."""
    from pop.seats import WaitController
    from pop.versus_runner import VersusLimits, VersusRunner

    def trace(name):
        res = VersusRunner(lambda: VersusEpisode(arena.situation("A"),
                                                 {"A": (6, 2, 0, +1), "B": (6, 2, 9, -1)}, 0, guard_posts={}),
                           {"A": modes.make_controller(name), "B": WaitController()},
                           limits=VersusLimits(max_frames=600), threaded=False).run(0)
        return [(r["frame"], r["input"]) for r in res["traces"]["A"] if "input" in r]
    t = trace(old)
    assert len(t) >= 10 and t == trace(new)


# ---- the language-model player's instructions (string tests, no network) ---------------------------

def test_the_versus_prompt_no_longer_calls_a_careful_step_spike_safe():
    from agents.model_player import ModelPlayer, build_system_prompt
    old, new = build_system_prompt(), build_system_prompt("versus")
    assert "never triggers death by spikes" in old                 # the midterm text, still pinned
    assert "never triggers death by spikes" not in new
    assert "Stepping onto spikes kills" in new and "by any route" in new
    assert old != new and old.replace(old[old.index("- STEP_LEFT"):], "") == new.replace(new[new.index("- STEP_LEFT"):], "")
    assert ModelPlayer(object(), rules="versus").system == new
    assert ModelPlayer(object()).system == old
    with pytest.raises(ValueError):
        build_system_prompt("other")
