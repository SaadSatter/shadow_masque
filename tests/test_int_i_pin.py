"""INT-I (decisions #213 to #216): the TR-2 weights are the pinned rival of every front end.

New file; no existing test is touched. The pair `RIVAL_*` is the playable AI rival (TR-2,
scroll-run-3, last weights, greedy). The `SHIPPED_*` pair stays ppo-run-1 for history and
the legacy tests. Nothing here trains, calls a model, or reads a held-out file.
"""

from __future__ import annotations

import hashlib
import json
import warnings
from pathlib import Path

import pytest

from agents import modes
from agents.rl import policy

ROOT = Path(__file__).resolve().parent.parent
TR2_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"
TR2_BYTES = 428_208
RUN1_SHA = "80e4a1100fddbdbbb8a4504fc8f7a2aa1b6d8a28bb4b053519634d742b5aba4c"


def _sha(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# --- the pin ---------------------------------------------------------------------------------
def test_the_tr2_file_is_a_byte_copy_with_the_recorded_hash():
    p = ROOT / "agents" / "rl" / "weights" / "ppo-scroll-run-3.json"
    assert p.stat().st_size == TR2_BYTES
    assert _sha(p) == TR2_SHA


def test_the_rival_pair_is_tr2_and_the_shipped_pair_is_untouched(tr2_rival):
    assert policy.RIVAL_SHA256 == TR2_SHA
    assert Path(policy.RIVAL_WEIGHTS) == ROOT / "agents" / "rl" / "weights" / "ppo-scroll-run-3.json"
    assert policy.SHIPPED_SHA256 == RUN1_SHA
    assert Path(policy.SHIPPED_WEIGHTS) == ROOT / "agents" / "rl" / "weights" / "ppo-run-1.json"
    assert _sha(policy.SHIPPED_WEIGHTS) == RUN1_SHA            # ppo-run-1 file unchanged


def test_tr2_loads_without_a_warning_and_is_encoder_valid(tr2_rival):
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        net = policy.load_net(policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)
    assert net.encoder_valid is True
    assert policy.RIVAL_SHA256 not in policy.INVALID_FOR_ENCODER
    assert policy.SHIPPED_SHA256 in policy.INVALID_FOR_ENCODER  # run-1 stays flagged on this line


def test_encoder_and_macro_executor_are_the_evaluated_bytes():
    assert _sha(ROOT / "agents" / "rl" / "encoder.py").startswith("635138f621e826e9")
    assert _sha(ROOT / "agents" / "macros.py").startswith("70a664a12bcfe4d7")


# --- the mode layer --------------------------------------------------------------------------
def test_the_ai_mode_defaults_to_tr2_greedy_with_rig_trap_masked(tr2_rival):
    c = modes.make_controller("ai")
    assert c.kind == "policy" and c.name == f"ppo-{TR2_SHA[:8]}"
    assert c.policy_macro.sampler is None                        # greedy only (#191)
    assert c.policy_macro.net.encoder_valid is True
    assert modes.verify_shipped() == TR2_SHA == modes.verify_rival()
    from agents.rl.encoder import MACRO_SLOTS, macro_mask
    from pop.versus import arena_episode
    ep = arena_episode(0)
    ep.reset(0)
    mask = macro_mask(ep.observe("B"), tuple(ep.legal_actions("B")))
    assert not mask[MACRO_SLOTS.index("RIG_TRAP")]               # masked: the rival never sets traps


def test_a_wrong_hash_is_refused_by_the_mode_layer(monkeypatch):
    monkeypatch.setattr(policy, "RIVAL_SHA256", "0" * 64)
    with pytest.raises(policy.WeightsError):
        modes.verify_shipped()
    with pytest.raises(policy.WeightsError):
        modes.make_controller("ai")


def test_a_tampered_file_is_refused_by_the_mode_layer(monkeypatch, tmp_path):
    bad = tmp_path / "w.json"
    bad.write_bytes(Path(policy.RIVAL_WEIGHTS).read_bytes() + b"\n")
    monkeypatch.setattr(policy, "RIVAL_WEIGHTS", bad)
    with pytest.raises(policy.WeightsError):
        modes.verify_shipped()
    with pytest.raises(policy.WeightsError):
        modes.make_controller("ai")


# --- the three front ends --------------------------------------------------------------------
def test_pygame_refuses_a_wrong_hash(rival_pins, monkeypatch, capsys, tmp_path):
    pytest.importorskip("pygame")
    import play
    import sm_playtest
    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "0" * 64)
    rc = play.main(["--mode", "ai", "--scale", "1", "--screenshot", str(tmp_path / "x.png")])
    assert rc == 2 and "hash" in capsys.readouterr().err
    assert not (tmp_path / "x.png").exists()


def test_the_server_refuses_a_wrong_hash_before_it_starts(rival_pins, monkeypatch):
    import sm_playtest
    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "1" * 64)
    from server.__main__ import main
    with pytest.raises(SystemExit) as e:
        main(["--rival", "ai", "--port", "0"])
    assert e.value.code == 2


def test_the_web_build_ships_tr2_only_and_refuses_a_wrong_hash(monkeypatch, tmp_path, tr2_rival):
    from tools.web import build
    assert "weights/ppo-scroll-run-3.json" in build.RL_FILES
    assert "weights/ppo-run-1.json" not in build.RL_FILES
    names = {n for n, _ in build.python_files("tr2")}
    assert "agents/rl/weights/ppo-scroll-run-3.json" in names
    assert "agents/rl/weights/ppo-run-1.json" not in names
    monkeypatch.setattr(policy, "RIVAL_SHA256", "2" * 64)
    with pytest.raises(policy.WeightsError):
        build.build(tmp_path / "dist", rival="tr2")


def test_the_web_build_manifest_names_the_tr2_hash(tmp_path, tr2_rival):
    import zipfile
    from tools.web import build
    m = build.build(tmp_path / "dist", rival="tr2")
    assert m["weights_sha256"] == TR2_SHA
    z = zipfile.ZipFile(tmp_path / "dist" / "game.zip")
    assert hashlib.sha256(z.read("agents/rl/weights/ppo-scroll-run-3.json")).hexdigest() == TR2_SHA


# --- E3: game path equals runner path (start chosen by a rule fixed before running) ------------
# Rule: the first tuning start (`tools.rl.env.TUNING_STARTS[0]` = `arena.STARTS`), seed 0, the
# scripted baseline in seat A and the TR-2 rival in seat B, 720 frames. Not an H6/H7 start and not
# chosen for how the rival plays on it.
FRAMES, SEED = 720, 0


def _runner():
    from agents.versus_baseline import make_baseline
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner
    runner = VersusRunner(
        lambda: arena_episode(SEED),
        {"A": make_baseline(), "B": policy.make_rl_rival(policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)},
        limits=VersusLimits(max_frames=FRAMES), threaded=False)
    return runner.run(SEED)


def _game():
    from agents.versus_baseline import make_baseline
    from pop.versus import arena_episode
    ep = arena_episode(SEED)
    ep.reset(SEED)
    a = modes._rival_class()(make_baseline(), "baseline")
    b = modes.make_seat_rival("ai")
    a.reset(SEED)
    b.reset(SEED)
    inputs = []
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < FRAMES:
        frame = ep.outcome()["frames"]
        modes.step_ai_seat(ep, a, "A")
        act = modes.step_ai_seat(ep, b, "B")
        if act is not None:
            inputs.append((frame, act))
        ep.tick()
    return ep, inputs, b


def test_game_path_matches_runner_path_for_the_tr2_rival(tr2_rival):
    from pop.versus_runner import snapshot
    res = _runner()
    ep, game_b, b = _game()
    runner_b = [(r["frame"], r["input"]) for r in res["traces"]["B"] if r["input"] not in (None, "WAIT")]
    game_acts = [(f, a) for f, a in game_b if a != "WAIT"]
    assert runner_b, "the rival never acted: the comparison would be vacuous"
    assert runner_b == game_acts
    assert res["final_snapshot"] == snapshot(ep)
    assert b.policy_errors == 0 and b.fallback_log == []


# --- E4: nothing about the controller reaches a client ---------------------------------------
LEAK_WORDS = ("ppo-", "ppo_", TR2_SHA[:8], TR2_SHA, "scroll-run", "weights", "sm-ppo", "policy",
              ".json", "agents/rl", "RIVAL_")


@pytest.mark.parametrize("neutral", [False, True])
def test_no_client_message_carries_the_controller_weights_path_or_hash(neutral):
    from server import modes as smodes
    from server.match import TICK_S
    m = smodes.make_match("ai", seed=918, neutral=neutral)
    m.join(None, 0.0)
    m.receive("A", json.dumps({"type": "keys", "keys": ["d", "g"]}), 0.0)
    now = 0.0
    for _ in range(300):
        now += TICK_S
        m.advance(now)
    msgs = m.drain("A")
    assert msgs
    states = [x for x in msgs if x["type"] == "state"]
    assert states
    expected = "Rival" if neutral else "AI Model (trained)"
    assert {s["rival"] for s in states} == {expected}
    blob = json.dumps(msgs)
    for w in LEAK_WORDS:
        assert w not in blob, w
    m.close()


def test_the_game_seat_does_not_call_the_controller_when_it_has_no_legal_input():
    """The runner's `asking` rule: a seat with an empty legal list is not asked (E3 divergence)."""
    class Boom:
        def decide(self, obs, legal):
            raise AssertionError("asked with no legal input")

        def reset(self, seed):
            pass

    r = modes._rival_class()(Boom(), "baseline")
    r.reset(0)
    assert r({}, ()) is None and r.fallbacks == 0 and r.fallback_log == []
