"""SPK-DEATH: the playable baseline fought a guard with spikes right behind it and died.

A clean hit pushes the victim one cell away from the attacker (R-V06), and a grounded rival on a
spike cell dies (R-V-PT6a). Saad's trace (docs/final/orchestration/evidence/SPK-DEATH) shows the
playable baseline-4-spk1 landing in the Pit Hall at (row 2, col 2) with the guard at col 1 and
spikes at col 3, drawing, and being pushed onto them at frame 86. The controller must not stand
and fight with spikes at its back. Controller-side only: no rule is touched.
"""

import json
from pathlib import Path

import pytest

from agents.baseline import Pose
from agents.spike_aware import BASELINE_4, SpikeAwareExecutor
from pop import arena
from pop.versus import VersusEpisode, arena_episode
from web.bridge import SeatControllerRival, make_controller

ROOT = Path(__file__).resolve().parent.parent
TRACE = ROOT / "docs/final/orchestration/evidence/SPK-DEATH/duel-VEPF-001-seed0.json"


def _play_baseline(seed: int, frames: int = 700):
    ep = arena_episode(seed)
    rival = SeatControllerRival(make_controller("baseline"))
    rival.reset(seed)
    for n in range(frames):
        act = rival(ep.observe("B"), ep.legal_actions("B"))
        if act is not None:
            ep.step("B", act)
        ep.tick()
        if ep.outcome()["status"] == "terminal":
            break
    ep.played = n + 1
    return ep


@pytest.mark.skipif(not TRACE.exists(), reason="evidence trace not on this branch")
def test_the_recorded_trace_still_replays_to_the_spike_death():
    """The engine side is unchanged: the recorded inputs still end in B on the spike cell."""
    from server.trace import replay
    trace = json.loads(TRACE.read_text())
    outcome, _ = replay(trace)
    assert outcome["reason"] == "won:A"


@pytest.mark.parametrize("seed", range(6))
def test_baseline_is_not_killed_by_spikes_when_it_meets_the_pit_hall_guard(seed):
    ep = _play_baseline(seed)
    b = ep._duel.rivals["B"]
    assert b.terminal != "died:spikes"
    assert ep.played > 150, f"seat B was dead at frame {ep.played} ({b.terminal})"


def _pit_hall_obs(me_col=5):
    """Pit Hall (room 5), bottom row: spikes at col 3, the guard standing on col 1."""
    ep = VersusEpisode(arena.situation("A"), {"A": (1, 2, 2, 1), "B": (5, 2, me_col, -1)}, 0,
                       guard_posts={"pit_hall": (5, 2, (1, 1), +1)})
    return ep.observe("B")


def test_the_stock_planner_lands_beside_a_guard_with_spikes_behind_but_the_playable_one_refuses():
    from agents.baseline import DEAD
    ctrl = make_controller("baseline")
    ctrl.executor.reset()
    ob = _pit_hall_obs()
    assert [f["col"] for f in ob["figures"] if f["kind"] == "guard"]
    ctx = ctrl.executor._context(ob, ("WAIT", "JUMP_LEFT"))
    me = Pose(ob["me"]["row"], ob["me"]["col"], -1)
    assert ctx.view.predict(me, "JUMP_LEFT")[0] == DEAD, "lands on col 2, guard on col 1, spikes on col 3"
    stock = SpikeAwareExecutor(6)._context(ob, ("WAIT", "JUMP_LEFT"))
    assert isinstance(stock.view.predict(me, "JUMP_LEFT")[0], Pose)


def test_a_guard_with_open_floor_behind_the_landing_is_still_fought():
    """No guard-shyness without spikes: the same jump with the spike cell absent is allowed."""
    ctrl = make_controller("baseline")
    ctrl.executor.reset()
    ob = _pit_hall_obs()
    ob["tiles"] = [row.replace("^", "_") for row in ob["tiles"]]
    ctx = ctrl.executor._context(ob, ("WAIT", "JUMP_LEFT"))
    me = Pose(ob["me"]["row"], ob["me"]["col"], -1)
    assert isinstance(ctx.view.predict(me, "JUMP_LEFT")[0], Pose)


def test_the_playable_baseline_is_named_default_and_the_tr3_opponent_keeps_its_name():
    from agents import spike_aware
    ctrl = make_controller("baseline")
    assert ctrl.name == "default" and ctrl.name != BASELINE_4 and ctrl.kind == "scripted"
    assert isinstance(ctrl.executor, SpikeAwareExecutor)
    assert spike_aware.make_spike_aware_baseline().name == BASELINE_4      # evaluation/TR-3 opponent unchanged
