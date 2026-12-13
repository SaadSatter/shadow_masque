"""TR3-WIRE QA (Gate 1): independent checks of the TR-3 wiring. No training, no checkpoint written."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pytest

from agents.rl import encoder as E1
from agents.rl import tr3 as T3
from evaluation import tr3_criteria as C
from tools.rl import env, ppo, snapshot_gate, train, train_tr3

ROOT = Path(__file__).resolve().parent.parent
TR3_SIZES = (T3.N_FEATURES_TR3, 32, 32, len(T3.MACRO_SLOTS_TR3))
TR2_SIZES = (E1.N_FEATURES, 32, 32, len(E1.MACRO_SLOTS))
MIX = tuple(T3.TR3_MIX.items())


def _ep(params, opp, seat="A", first=True, seed=5, frames=500, start=0):
    return env.play_episode(params, opp, env.TRAIN_STARTS[start], seed, seat, 9, max_frames=frames,
                            learner_first=first, diagnostics=False)


def test_vocab_is_chosen_by_input_width_only():
    assert env.vocab_for(TR3_SIZES) is T3.VOCAB_TR3
    assert env.vocab_for({"sizes": TR3_SIZES}) is T3.VOCAB_TR3
    assert env.vocab_for(TR2_SIZES) is T3.VOCAB_TR2
    assert env.vocab_for((E1.N_FEATURES, 8, 9)) is T3.VOCAB_TR2


@pytest.mark.parametrize("kind", list(env.SPK_KINDS) + list(env.KICK_KINDS))
@pytest.mark.parametrize("seat,first", [("A", True), ("B", False)])
def test_tr3_episode_is_263_by_11_deterministic_and_never_rigs(kind, seat, first):
    p = ppo.init_params(TR3_SIZES, 3)
    a = _ep(p, env.specialist_opponent(kind), seat, first)
    b = _ep(p, env.specialist_opponent(kind), seat, first)
    assert a["policy_errors"] == 0 and a["fallbacks"] == b["fallbacks"]
    assert a["features"].shape[1:] == (263,) and a["masks"].shape[1:] == (11,)
    assert a["trace_sha256"] == b["trace_sha256"] and a["actions"] == b["actions"]
    assert a["logps"] == b["logps"]
    rig = T3.MACRO_SLOTS_TR3.index("RIG_TRAP")
    assert not a["masks"][:, rig].any() and rig not in a["actions"]
    # every sampled action was legal under its own stored mask
    assert all(a["masks"][i, x] for i, x in enumerate(a["actions"]))


def test_tr2_net_keeps_251_by_9():
    ep = _ep(ppo.init_params(TR2_SIZES, 3), env.baseline_opponent(), frames=300)
    assert ep["features"].shape[1:] == (251,) and ep["masks"].shape[1:] == (9,)


def test_tr3_snapshot_opponent_is_built_from_a_263_actor_and_plays():
    learner = ppo.init_params(TR3_SIZES, 1)
    snap = ppo.actor_dict(ppo.init_params(TR3_SIZES, 2), T3.MACRO_SLOTS_TR3)
    assert snapshot_gate.check_snapshot(snap, TR3_SIZES) == (True, "ok")
    ep = _ep(learner, env.snapshot_opponent(snap), frames=400)
    assert ep["policy_errors"] == 0 and ep["features"].shape[1] == 263
    # a 251-wide snapshot is not a valid snapshot for a TR-3 run
    old = ppo.actor_dict(ppo.init_params(TR2_SIZES, 2))
    assert not snapshot_gate.check_snapshot(old, TR3_SIZES)[0]


def test_kicker_refused_under_tr2_and_accepted_under_tr3():
    with pytest.raises(ValueError):
        train.validate_sampling(train.TrainConfig(opponent_mix=MIX))
    with pytest.raises(ValueError):
        train.validate_sampling(train_tr3.TR3Config(opponent_mix=MIX, vocab="tr2"))
    train.validate_sampling(train_tr3.TR3Config(opponent_mix=MIX, vocab="tr3", redistribute_no_snapshot=True))
    train.validate_sampling(train_tr3.TR3Config(opponent_mix=(("baseline", 1.0), ("baseline-kick-v1", 0.0)), vocab="tr2"))
    with pytest.raises(ValueError):
        train.validate_sampling(train_tr3.TR3Config(opponent_mix=(("baseline-kick-v2", 1.0),), vocab="tr3"))
    with pytest.raises(ValueError):
        train.validate_sampling(train_tr3.TR3Config(opponent_mix=MIX, vocab="tr9"))


def test_the_approved_mix_is_15_11_15_14_20_25_and_realised_in_plan():
    assert dict(T3.TR3_MIX) == {"baseline-4-spk1": 15, "baseline-disguise-spk1": 11, "baseline-weapon-spk4": 15,
                                "baseline-lurk-spk1": 14, "baseline-kick-v1": 20, "snapshot": 25}
    cfg = train_tr3.TR3Config(opponent_mix=MIX, vocab="tr3", redistribute_no_snapshot=True, episodes_per_iter=1000)
    rng2 = np.random.default_rng(1234)
    rng = np.random.default_rng(0)
    pool_snap = [ppo.actor_dict(ppo.init_params(TR3_SIZES, 2), T3.MACRO_SLOTS_TR3)]
    _, mix_full, sub = train._plan(cfg, pool_snap, rng, 0, rng2)
    assert sub == {} and sum(mix_full.values()) == 1000
    for k, w in T3.TR3_MIX.items():
        assert abs(mix_full[k] - 10 * w) <= 4 * (1000 * w / 100 * (1 - w / 100)) ** 0.5, (k, mix_full[k])
    _, mix_empty, sub0 = train._plan(cfg, [], rng, 1000, rng2)
    assert sub0 == {} and mix_empty.get("snapshot", 0) == 0 and sum(mix_empty.values()) == 1000
    exp = T3.mix_before_first_snapshot()
    assert abs(exp["baseline-kick-v1"] - 26.67) < 0.01
    assert abs(mix_empty["baseline-kick-v1"] - 10 * exp["baseline-kick-v1"]) <= 4 * (1000 * .27 * .73) ** 0.5


def test_plain_trainconfig_is_untouched_by_the_tr3_fields():
    from dataclasses import asdict
    d = asdict(train.TrainConfig())
    assert "vocab" not in d and "redistribute_no_snapshot" not in d and "snapshot_integrity" not in d


def test_control_refuses_the_stale_file_by_any_spelling():
    stale = ROOT / "evaluation" / "results" / "TR3-CRITERIA" / "tr2_control.jsonl"
    before = stale.read_bytes()
    for spelling in (str(stale), str(stale.parent / ".." / "TR3-CRITERIA" / "tr2_control.jsonl"),
                     str(Path("evaluation/results/TR3-CRITERIA/tr2_control.jsonl"))):
        assert C.main(["control", "--out", spelling, "--max-games", "0"]) == 2
    assert stale.read_bytes() == before


def test_the_d6_output_dir_does_not_exist_and_no_code_guards_it():
    """The report says the dir 'never exists'. It is a convention checked by a test only: train() would reuse it."""
    assert not (ROOT / "tools" / "rl" / "logs" / "tr3-run-1").exists()
    src = (ROOT / "tools" / "rl" / "train.py").read_text()
    assert "exist_ok=True" in src          # documents the absence of a guard (see QA finding F2)


def test_reward_and_trainer_never_read_the_kick_meter():
    for f in ("env.py", "train.py", "ppo.py", "snapshot_gate.py"):
        t = (ROOT / "tools" / "rl" / f).read_text()
        assert not re.search(r"KickMeter|kick_knockdowns|hearts_lost_|metered_episode", t), f
    assert env.RewardConfig().shape.__qualname__  # reward object exists
    assert env.terminal_reward("draw:time_up", "A") == 0.0


def test_tr3_feature_names_carry_no_hidden_identity_terms():
    bad = re.compile(r"seed|owner|trap_owner|rng|true_identity|opponent_id|disguise_of_other", re.I)
    assert not [n for n in T3.FEATURE_NAMES_TR3 if bad.search(n)]
