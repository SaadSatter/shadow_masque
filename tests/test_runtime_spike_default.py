"""Playable defaults are spike-aware; frozen policy/evaluation recipes stay historical."""

import subprocess
import sys
import zipfile

import pytest

from agents import modes
from agents.macros import MacroExecutor
from agents.spike_aware import BASELINE_4, SpikeAwareExecutor
from web.spike_backed import DEFAULT_NAME
from pop import arena
from pop.versus import VersusEpisode
from web.bridge import make_controller, make_seat_rival
from tests.test_pt6b_spike_aware import SPIKE_ROUTES, _me, obs_at


def test_playable_baseline_uses_the_existing_versioned_spike_aware_executor():
    controller = make_controller("baseline")
    assert controller.name == DEFAULT_NAME == "default" != BASELINE_4   # SPK-DEATH-c1: its own name
    assert isinstance(controller.executor, SpikeAwareExecutor)
    assert controller.kind == "scripted"
    assert type(modes.make_controller("baseline").executor) is MacroExecutor
    assert make_seat_rival("baseline").mode_label == "Baseline (scripted)"


@pytest.mark.parametrize("action", ["RIGHT", "STEP_RIGHT"])
def test_default_planner_refuses_known_spikes_even_with_a_careful_step(action):
    from agents.baseline import DEAD
    ctrl = make_controller("baseline")
    ctrl.executor.reset()
    ob = obs_at(2, 2, 1)
    ctx = ctrl.executor._context(ob, ("WAIT", "RIGHT", "STEP_RIGHT"))
    assert ctx.view.predict(_me(ob), action)[0] == DEAD


@pytest.mark.parametrize("honest", [False, True])
def test_both_browser_default_paths_select_the_safe_controller(honest):
    from web.bridge import make_game
    game = make_game(honest=honest)
    assert game.rival.controller.name == DEFAULT_NAME
    assert isinstance(game.rival.controller.executor, SpikeAwareExecutor)
    if honest:
        assert game.tick()["rival"] == "Baseline (scripted)"


@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("a,b", SPIKE_ROUTES)
def test_default_does_not_walk_to_its_death_on_known_spike_routes(seat, a, b):
    from web.bridge import make_game
    other = "B" if seat == "A" else "A"
    game = make_game(seat=other, honest=True)
    game.episode = VersusEpisode(arena.situation("A"), {seat: a, other: b},
                                0, guard_posts={})
    game.rival.reset(0)
    for _ in range(1200):
        game.tick()
        if game.episode.outcome()["status"] == "terminal":
            break
    assert game.episode._duel.rivals[seat].terminal != "died:spikes"
    assert game.rival.fallbacks == 0


def test_desktop_mode_uses_the_same_runtime_default(monkeypatch):
    import play
    seen = []
    def capture(args, rival=None):
        seen.append(rival)
        return 0
    monkeypatch.setattr(play, "versus_main", capture)
    assert play.main(["--mode", "baseline"]) == 0
    assert seen[0].controller.name == DEFAULT_NAME


def test_server_baseline_room_uses_the_same_runtime_default():
    from server.modes import make_match
    match = make_match("baseline")
    try:
        assert match.game.rival.inner.controller.name == DEFAULT_NAME
    finally:
        match.close()


def test_policy_selection_is_unchanged_and_controllers_are_fresh():
    a, b = make_controller("ai"), modes.make_controller("ai")
    assert a.name == b.name and a.kind == b.kind == "policy"
    first, second = make_seat_rival("baseline"), make_seat_rival("baseline")
    assert first.controller is not second.controller
    assert first.controller.policy is not second.controller.policy


@pytest.mark.parametrize("rival", ["tr2", "tr3"])
def test_bundled_default_is_spike_safe_without_repository_imports(tmp_path, rival):
    from tools.web.build import game_zip, python_files
    archive = tmp_path / "game.zip"
    archive.write_bytes(game_zip(python_files(rival)))
    with zipfile.ZipFile(archive) as packed:
        assert "agents/spike_aware.py" in packed.namelist()
        packed.extractall(tmp_path / "unpacked")
    code = (
        "import sys; sys.path.insert(0, '.'); "
        "from web.bridge import make_game; "
        "from agents.spike_aware import SpikeAwareExecutor; "
        "g=make_game(honest=True); "
        "assert isinstance(g.rival.controller.executor, SpikeAwareExecutor); "
        "assert g.rival.controller.name == 'default'; "
        "[g.tick() for _ in range(30)]; "
        "assert not {'numpy','pygame','anthropic'} & set(sys.modules); print('ok')"
    )
    result = subprocess.run([sys.executable, "-I", "-c", code], cwd=tmp_path / "unpacked",
                            text=True, capture_output=True, timeout=90)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"
