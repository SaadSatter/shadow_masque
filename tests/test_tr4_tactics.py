"""Tactical policy options and projectile recovery on the real arena."""

import pytest

from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from sm_tactics import FEATURES, TacticalPursuit, combat_options


def test_tactical_throw_and_recovery_use_the_real_duel():
    starts = {"A": (4, 2, 5, 1), "B": (4, 2, 8, -1)}
    episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, {})

    class ThrowActor:
        def act(self, features, mask):
            assert len(features) == FEATURES
            assert mask[-1]
            return len(mask) - 1

    controller = TacticalPursuit(WaitController("idle-policy"), ThrowActor(), guarded=True)
    assert combat_options(episode.observe("A"), episode.legal_actions("A"), True) is None
    assert episode.step("A", "DRAW")["accepted"]
    for _ in range(6):
        episode.tick()
    obs, legal = episode.observe("A"), episode.legal_actions("A")
    assert controller.decide(obs, legal) == "THROW"
    assert episode.step("A", "THROW")["accepted"]
    for _ in range(12):
        episode.tick()
    assert episode.observe("B")["me"]["hp"] == 2
    assert controller.recover

    # Drawing the opponent's sword at the same height would deflect the shot.
    obs["figures"][0].update(armed=True, stance=obs["me"]["stance"])
    _, actions = combat_options(obs, legal, True)
    assert actions[-1] is None


@pytest.mark.parametrize("rival", ("tr4-tactics", "tr4-pressure"))
def test_tactical_web_archive_has_both_learned_policies(tmp_path, rival):
    import os
    import subprocess
    import sys
    import zipfile

    from sm_playtest import TR4_MELEE_SHA256, TR4_PRESSURE_SHA256, TR4_THROW_SHA256
    from tools.web.build import build

    site = tmp_path / "site"
    manifest = build(site, rival)
    expected = TR4_PRESSURE_SHA256 if rival == "tr4-pressure" else TR4_MELEE_SHA256
    assert manifest["melee_weights_sha256"] == expected
    assert manifest["throw_weights_sha256"] == TR4_THROW_SHA256

    extracted = tmp_path / "game"
    with zipfile.ZipFile(site / "game.zip") as archive:
        archive.extractall(extracted)
    env = dict(os.environ)
    env.pop("SM_RIVAL", None)
    env.pop("PYTHONPATH", None)
    subprocess.run(
        [sys.executable, "-c",
         "import web; from web.bridge import make_controller; "
         f"assert make_controller('ai').name.startswith('ppo-{rival}-')"],
        cwd=extracted, env=env, check=True,
    )


def test_tactical_rival_closes_on_and_recovers_its_blade():
    starts = {"A": (2, 0, 2, 1), "B": (2, 0, 5, -1)}
    episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, {})

    class ThrowActor:
        def act(self, features, mask):
            return len(mask) - 1 if mask[-1] else 0

    controller = TacticalPursuit(WaitController("idle-policy"), ThrowActor(), guarded=True)
    assert episode.step("A", "DRAW")["accepted"]
    for _ in range(6):
        episode.tick()
    decisions = []
    for _ in range(8):
        legal = tuple(episode.legal_actions("A"))
        action = controller.decide(episode.observe("A"), legal)
        decisions.append(action)
        assert episode.step("A", action)["accepted"]
        for _ in range(6):
            episode.tick()
        if "DOWN" in decisions and episode.observe("A")["me"]["armed"]:
            break
    assert decisions[:1] == ["THROW"]
    assert "DOWN" in decisions
    assert episode.observe("B")["me"]["hp"] == 2
    assert episode.observe("A")["me"]["armed"]
