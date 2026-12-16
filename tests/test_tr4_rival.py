"""The experimental model loads through the desktop and server's AI factory."""

from agents import modes
from agents.rl import policy
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner
from pop.seats import WaitController
import sm_playtest
from sm_tr4 import Pursuit


def test_tr4_benchmarks_the_playable_roster_and_lurk():
    from agents.lurk_spike_aware import NAME, make_lurk_spike_aware
    from server.baseline_trio import CHOICES, make_controller
    from tools.train_tr4 import EXTENDED_OPPONENTS, PLAYABLE_OPPONENTS, _opponent
    from web.bridge import make_controller as make_runtime_controller

    assert PLAYABLE_OPPONENTS == ("default", *CHOICES, "tr3")
    assert EXTENDED_OPPONENTS == ("default", *CHOICES, NAME, "tr3")
    assert _opponent("default", False).name == make_runtime_controller("baseline").name == "default"
    lurk = _opponent(NAME, False)
    reference = make_lurk_spike_aware()
    assert lurk.name == reference.name == NAME
    assert type(lurk.policy) is type(reference.policy)
    assert type(lurk.executor) is type(reference.executor)
    for name in CHOICES:
        benchmark = _opponent(name, False)
        runtime = make_controller(name)
        assert benchmark.name == runtime.name == name
        assert type(benchmark.policy) is type(runtime.policy)
        assert type(benchmark.executor) is type(runtime.executor)


def test_tr4_opt_in_and_deterministic_legal_seat(monkeypatch):
    # Restore the process-wide selector after this test.
    monkeypatch.setattr(policy, "RIVAL_WEIGHTS", policy.RIVAL_WEIGHTS)
    monkeypatch.setattr(policy, "RIVAL_SHA256", policy.RIVAL_SHA256)
    monkeypatch.setattr(modes, "_rl_rival", modes._rl_rival)
    monkeypatch.setattr(sm_playtest, "_ORIG_RL_RIVAL", sm_playtest._ORIG_RL_RIVAL)
    monkeypatch.setenv("SM_RIVAL", "tr4")
    assert sm_playtest.install() == "tr4"
    assert modes.verify_rival() == sm_playtest.TR4_SHA256
    first = modes.make_controller("ai")
    second = modes.make_controller("ai")
    assert isinstance(first, Pursuit)
    assert first.name == f"ppo-tr4-{sm_playtest.TR4_SHA256[:8]}"
    assert first.visits is not second.visits

    def play(controller):
        return VersusRunner(
            lambda: VersusEpisode(arena.situation("A"), arena.STARTS, 0, 3600, arena.GUARD_POSTS),
            {"A": controller, "B": WaitController("wait")},
            limits=VersusLimits(max_frames=180), threaded=False, clock=lambda: 0.0,
        ).run(700)

    a, b = play(first), play(second)
    assert a["traces"] == b["traces"]
    assert a["final_snapshot_sha256"] == b["final_snapshot_sha256"]
    assert a["seats"]["A"]["fallbacks"] == first.policy_errors() == 0

    monkeypatch.setenv("SM_RIVAL", "tr2")
    assert sm_playtest.install() == "tr2"
    assert modes.verify_rival() == sm_playtest.TR2_SHA256


def test_tr4_throws_at_exposed_rival_across_spikes():
    from pop.seats import WAIT

    controller = Pursuit(WaitController("idle-policy"))
    rival = {"kind": "rival", "row": 1, "col": 6, "posture": "standing",
             "armed": False, "stance": None, "facing": "left", "motion": None}
    obs = {"me": {"row": 1, "col": 2, "facing": "right", "posture": "standing",
                  "disguised": False, "armed": True, "stance": "mid", "motion": None},
           "view": {"top": 0, "left": 0}, "tiles": ["__________", "___^______", "__________"],
           "state": {"gates": [], "loose_shaking": [], "exits": []},
           "edges": {"left": True, "right": True}, "kid": {"hp": 3},
           "swords": [], "figures": [rival]}
    assert controller.decide(obs, (WAIT, "THROW", "RIGHT")) == "THROW"

    rival.update(armed=True, stance="mid")
    assert controller.decide(obs, (WAIT, "THROW", "RIGHT", "STANCE_DOWN")) == "STANCE_DOWN"
    rival["stance"] = "high"
    obs["state"]["gates"] = [{"row": 1, "col": 4, "bars": True}]
    assert controller.decide(obs, (WAIT, "THROW", "RIGHT")) != "THROW"


def test_tr4_throw_hits_across_spikes_in_the_arena():
    starts = {"A": (4, 2, 5, 1), "B": (4, 2, 8, -1)}
    episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, {})
    controller = Pursuit(WaitController("idle-policy"))
    for _ in range(2):
        legal = tuple(episode.legal_actions("A"))
        chosen = controller.decide(episode.observe("A"), legal)
        assert episode.step("A", chosen)["accepted"]
        for _ in range(6):
            episode.tick()
    assert chosen == "THROW"
    assert episode.observe("B")["me"]["hp"] == 2
