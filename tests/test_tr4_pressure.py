"""A blocked pursuit and the evasive training rival share ordinary duel inputs."""

from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from sm_pressure import PressurePursuit, visible_rival
from tools.evading_rival import EvadingRival


def test_pressure_routes_over_a_spike_to_reach_the_rival():
    starts = {"A": (4, 2, 5, 1), "B": (4, 2, 9, -1)}
    episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, {})
    observation = episode.observe("A")
    rival = visible_rival(observation)
    assert rival is not None
    action = PressurePursuit._close_gap(observation, episode.legal_actions("A"), rival)
    assert action == "JUMP_RIGHT"
    assert episode.step("A", action)["accepted"]
    for _ in range(13):
        episode.tick()
    final = episode.observe("A")
    assert final["me"]["hp"] == 3
    assert visible_rival(final)["col"] - final["me"]["col"] == 1


def test_evader_takes_a_safe_step_away_instead_of_charging():
    starts = {"A": (2, 0, 2, 1), "B": (2, 0, 4, 1)}
    episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, {})
    sparrer = EvadingRival(WaitController("still"))
    observe = episode.observe("B")
    legal = episode.legal_actions("B")
    assert sparrer.decide(observe, legal) == "RIGHT"
    assert sparrer.decide(observe, ("WAIT",)) == "WAIT"


def test_repeated_collision_offers_a_flank_instead_of_another_run():
    starts = {"A": (2, 0, 2, 1), "B": (2, 0, 4, -1)}
    episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, {})
    assert episode.step("A", "DRAW")["accepted"]
    for _ in range(6):
        episode.tick()

    class Advance:
        def act(self, features, mask):
            assert mask[1]
            return 1

    fighter = PressurePursuit(WaitController("idle-policy"), Advance())
    obs = episode.observe("A")
    fighter.position = (obs["view"]["top"] + obs["me"]["row"], obs["view"]["left"] + obs["me"]["col"])
    fighter.previous_hp = obs["me"]["hp"]
    fighter.stationary = 8
    action = fighter.decide(obs, episode.legal_actions("A"))
    assert action == "JUMP_RIGHT"
    assert episode.step("A", action)["accepted"]
    for _ in range(13):
        episode.tick()
    result = episode.observe("A")
    assert result["me"]["col"] > visible_rival(result)["col"]
    assert result["me"]["hp"] == 3
