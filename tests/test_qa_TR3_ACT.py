"""Gate 1 (QA) probes for TR3-ACT @ 371df95. Read-only: no training, no weights written outside tmp_path."""
from __future__ import annotations

import copy
import hashlib
import json
import random

import pytest

from agents.modes import make_controller
from agents.rl import encoder as E1
from agents.rl import policy as P1
from agents.rl import tr3
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

PAIRS = [(arena.STARTS["A"], arena.STARTS["B"]), ((1, 2, 3, +1), (3, 2, 6, -1)),
         ((1, 2, 8, -1), (4, 2, 4, +1)), ((2, 2, 6, -1), (5, 2, 4, +1))]
ALLOWED_OBS_KEYS = {"tiles", "edges", "view", "me", "figures", "swords", "suspicion", "room", "state", "kid"}


def random_net(tmp_path, seed, name="w.json", bias=None):
    rng = random.Random(seed)
    n_in, n_out, h = tr3.N_FEATURES_TR3, len(tr3.MACRO_SLOTS_TR3), 8
    data = {"format": "sm-ppo-mlp-1", "sizes": [n_in, h, n_out], "macros": list(tr3.MACRO_SLOTS_TR3),
            "layers": [{"w": [[rng.uniform(-1, 1) for _ in range(h)] for _ in range(n_in)],
                        "b": [rng.uniform(-1, 1) for _ in range(h)]},
                       {"w": [[rng.uniform(-2, 2) for _ in range(n_out)] for _ in range(h)],
                        "b": [rng.uniform(-1, 1) + (bias or {}).get(tr3.MACRO_SLOTS_TR3[i], 0.0)
                              for i in range(n_out)]}]}
    p = tmp_path / name
    p.write_text(json.dumps(data))
    return p, hashlib.sha256(p.read_bytes()).hexdigest()


def duel(ctrl, opp, seat, pair, seed, frames=900):
    other = "B" if seat == "A" else "A"
    a, b = PAIRS[pair]
    place = {"A": a, "B": b}
    log = []
    orig = ctrl.decide

    def spy(o, legal):
        act = orig(o, legal)
        log.append((copy.deepcopy(o), tuple(legal), act))
        return act

    ctrl.decide = spy
    box = {}

    def factory():
        box["ep"] = VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)
        return box["ep"]

    res = VersusRunner(factory, {seat: ctrl, other: opp}, limits=VersusLimits(max_frames=frames),
                       copy_mode="json", threaded=False, clock=lambda: 0.0).run(seed)
    return box["ep"], log, res


def test_mix_is_292_2_and_rounding():
    m = tr3.TR3_MIX
    assert [m[k] for k in ("baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk4",
                           "baseline-lurk-spk1", "baseline-kick-v1", "snapshot")] == [15, 11, 15, 14, 20, 25]
    assert sum(m.values()) == 100
    assert set(m) == set(tr3.D6_SCRIPTED_MIX) | {"baseline-kick-v1", "snapshot"}


@pytest.mark.parametrize("seed", range(6))
@pytest.mark.parametrize("opp", ["baseline-kick-v1", "baseline-weapon-spk4"])
def test_tr3_seat_sends_throw_kick_only_when_legal_and_never_from_a_hop(tmp_path, seed, opp):
    p, h = random_net(tmp_path, seed)
    seat = "AB"[seed % 2]
    ctrl = tr3.make_tr3_rival(p, h)
    ep, log, res = duel(ctrl, make_controller(opp), seat, seed % len(PAIRS), seed)
    assert ctrl.policy_errors() == 0 and ctrl.executor.substituted == 0
    for o, legal, act in log:
        assert act == "WAIT" or act in legal, (act, legal)
        if act == "KICK":
            m = o["me"].get("motion")
            assert m is not None and m["effect"] in ("flipped", "jumped"), m
            assert "KICK" in legal
        if act == "THROW":
            assert o["me"]["armed"] and "THROW" in legal


def test_kicker_only_sends_legal_actions_and_kick_only_in_a_flip(tmp_path):
    n = 0
    for seed in range(8):
        p, h = random_net(tmp_path, seed, f"k{seed}.json")
        kick = make_controller("baseline-kick-v1")
        ep, log, res = duel(kick, tr3.make_tr3_rival(p, h), "AB"[seed % 2], seed % len(PAIRS), seed)
        assert not str(res["status"]).startswith("aborted")
        for o, legal, act in log:
            assert act == "WAIT" or act in legal
            if act == "KICK":
                n += 1
                assert o["me"]["motion"]["effect"] in ("flipped", "jumped") and "KICK" in legal
    assert n > 0                       # the kicker kicks in these duels (test is not vacuous)


def test_determinism_same_seed_same_trace(tmp_path):
    p, h = random_net(tmp_path, 3)
    out = []
    for _ in range(2):
        ep, log, res = duel(tr3.make_tr3_rival(p, h), make_controller("baseline-kick-v1"), "A", 1, 5)
        out.append(([a for _, _, a in log], list(ep.log)))
    assert out[0] == out[1]


def test_encoder_and_kicker_ignore_anything_outside_the_seat_observation(tmp_path):
    p, h = random_net(tmp_path, 1)
    ep, log, res = duel(tr3.make_tr3_rival(p, h), make_controller("baseline-kick-v1"), "A", 0, 1, 600)
    assert log
    enc_a, enc_b = tr3.EncoderTR3(6), tr3.EncoderTR3(6)
    for o, legal, act in log[:60]:
        poisoned = {k: v for k, v in o.items() if k in ALLOWED_OBS_KEYS}
        poisoned.update(seed=123, trap_owner="B", other_room="x", identity="rival-B", state_hash="zz")
        assert enc_a.encode(o, legal, None) == enc_b.encode(poisoned, legal, None)
    k1, k2 = make_controller("baseline-kick-v1"), make_controller("baseline-kick-v1")
    for o, legal, act in log[:60]:
        poisoned = {k: v for k, v in o.items() if k in ALLOWED_OBS_KEYS}
        poisoned.update(seed=123, trap_owner="B", identity="rival-B")
        assert k1.decide(copy.deepcopy(o), legal) == k2.decide(poisoned, legal)


def test_tr2_weights_and_loaders_unchanged_and_mutually_refusing(tmp_path):
    assert P1.RIVAL_SHA256.startswith("254690a8")
    assert hashlib.sha256(P1.RIVAL_WEIGHTS.read_bytes()).hexdigest() == P1.RIVAL_SHA256
    assert P1.load_net(P1.RIVAL_WEIGHTS, P1.RIVAL_SHA256).sizes[0] == E1.N_FEATURES == 251
    p, h = random_net(tmp_path, 0)
    with pytest.raises(P1.WeightsError):
        P1.load_net(p, h)
    with pytest.raises(P1.WeightsError):
        tr3.load_net_tr3(P1.RIVAL_WEIGHTS, P1.RIVAL_SHA256)
    bad = json.loads(p.read_text())
    bad["macros"] = bad["macros"][:-1] + ["XXX"]
    q = tmp_path / "bad.json"
    q.write_text(json.dumps(bad))
    with pytest.raises(P1.WeightsError):
        tr3.load_net_tr3(q, hashlib.sha256(q.read_bytes()).hexdigest())


def test_tr2_vocabulary_has_no_throw_or_kick():
    assert "THROW" not in E1.MACRO_SLOTS and "KICK" not in E1.MACRO_SLOTS and len(E1.MACRO_SLOTS) == 9
    from agents.macros import MACROS
    assert "KICK" not in MACROS and "THROW" not in MACROS


def test_kick_bot_is_selectable_by_name_not_a_menu_mode():
    from agents import modes
    assert "baseline-kick-v1" not in modes.MODE_IDS
    assert "baseline-kick-v1" in modes.RIVAL_IDS


class DrawThenThrow:
    def choose(self, o, legal, status):
        return ("THROW" if o["me"]["armed"] else "STRIKE"), {}


def _check(log):
    k = t = 0
    for o, legal, act in log:
        assert act == "WAIT" or act in legal, (act, legal)
        if act == "KICK":
            k += 1
            assert o["me"]["motion"]["effect"] in ("flipped", "jumped") and "KICK" in legal
        if act == "THROW":
            t += 1
            assert o["me"]["armed"] and "THROW" in legal
    return k, t


@pytest.mark.parametrize("opp", ["baseline-kick-v1", "baseline-weapon-spk4", "ai"])
def test_biased_tr3_seat_really_kicks_and_every_kick_is_legal(tmp_path, opp):
    """Non-vacuous: nets biased to KICK; the kick count must be > 0 over the starts and both seats."""
    kicks = 0
    for seed in range(8):
        p, h = random_net(tmp_path, seed, f"b{seed}.json", bias={"KICK": 6.0})
        ctrl = tr3.make_tr3_rival(p, h)
        ep, log, res = duel(ctrl, make_controller(opp), "AB"[seed % 2], seed % len(PAIRS), seed, 600)
        assert ctrl.policy_errors() == 0
        kicks += _check(log)[0]
    assert kicks > 0


class Idle:
    name, kind = "idle", "scripted"

    def decide(self, o, legal):
        return "WAIT"


@pytest.mark.parametrize("seat", ["A", "B"])
def test_draw_then_throw_seat_really_throws_and_every_throw_is_legal(seat):
    """Non-vacuous, both seats: against an idle rival in the throw band the seat draws then throws."""
    ctrl = tr3.Tr3MacroController(DrawThenThrow(), name="t", kind="policy", decision_every=6, macro_every=1)
    other = "B" if seat == "A" else "A"
    place = {seat: (2, 0, 3, +1), other: (2, 0, 7, -1)}
    log, orig = [], ctrl.decide

    def spy(o, legal):
        act = orig(o, legal)
        log.append((copy.deepcopy(o), tuple(legal), act))
        return act

    ctrl.decide = spy
    VersusRunner(lambda: VersusEpisode(arena.situation("A"), place, 0, 3600, {}), {seat: ctrl, other: Idle()},
                 decision_every=6, copy_mode="json", threaded=False, limits=VersusLimits(max_frames=90),
                 clock=lambda: 0.0).run(0)
    assert ctrl.executor.substituted == 0
    assert _check(log)[1] > 0


@pytest.mark.parametrize("opp", ["baseline-kick-v1", "baseline-weapon-spk4"])
def test_draw_then_throw_seat_never_sends_an_illegal_input_against_active_bots(opp):
    for seed in range(6):
        ctrl = tr3.Tr3MacroController(DrawThenThrow(), name="t", kind="policy", decision_every=6, macro_every=1)
        ep, log, res = duel(ctrl, make_controller(opp), "AB"[seed % 2], seed % len(PAIRS), seed, 600)
        assert ctrl.executor.substituted == 0
        _check(log)
