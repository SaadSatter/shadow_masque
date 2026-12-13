"""TR3-ACT (decision #291, CQ-1): THROW and KICK macros, the TR-3 encoder, mask and loader.

TR-2 keeps its 8-macro vocabulary, 251-feature encoder and locked weights: the files below are pinned by
SHA-256, and the new code lives only in `agents/rl/tr3.py`. No training and no optimiser step happens here.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from agents.rl import encoder as E1
from agents.rl import policy as P1
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
PINNED = {   # the TR-2 vocabulary, encoder, loader and macro layer as of d312a56; tools/rl/{env,train,ppo}.py re-pinned
    # at TR3-WIRE to the approved vocabulary-switch wiring (#264.6): TR-2 behaviour proved identical in tests/test_TR3_WIRE.py
    "agents/rl/encoder.py": "635138f621e826e9ad49605b6e19e10072800e425de402e3c41278fe2fc81732",
    "agents/rl/policy.py": "7e66b08e59e69892472561f9039c5ca916a389ff1f46e8c747f3305b236800d9",
    "agents/rl/sampling.py": "3a3ccbdb5c4aced31b53ef30dbced36e99a0f4dbc01b70cc2eaf44360549817c",
    "agents/macros.py": "70a664a12bcfe4d7d6b13bb5b5b4d7f57de5d27c7853c62cba99993c2d78567e",
    "tools/rl/env.py": "31a9bb3e14c90e9f5792a44bfd69e1356bfb17c1dae2f9f741acff327b051f30",
    "tools/rl/train.py": "bb640013141c8daf67872e3bd9cfc3d51dc22196599c969bfbe58c3863b1331a",
    "tools/rl/ppo.py": "f12c658b1865524ff0a8b3a4484ba96d06bc5004d5b35472735f77b44340010c",
}


def tr3():
    from agents.rl import tr3 as module
    return module


# ------------------------------------------------------------------ TR-2 is untouched
@pytest.mark.parametrize("path", sorted(PINNED))
def test_tr2_files_are_byte_identical(path):
    assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == PINNED[path]


def test_tr2_vocabulary_and_locked_weights_still_load(tr2_rival):
    assert E1.MACRO_SLOTS == ("BLEND", "DISGUISE", "WAIT", "FOLLOW", "STRIKE", "FLEE", "CLIMB", "SEARCH",
                              "RIG_TRAP") and E1.N_FEATURES == 251
    net = P1.load_net(P1.RIVAL_WEIGHTS, P1.RIVAL_SHA256)
    assert net.sizes[0] == 251 and net.sizes[-1] == 9 and P1.RIVAL_SHA256.startswith("254690a8")


# ------------------------------------------------------------------ vocabulary
def test_tr3_slots_extend_tr2_without_moving_an_index():
    t = tr3()
    assert t.MACRO_SLOTS_TR3[:9] == E1.MACRO_SLOTS and t.MACRO_SLOTS_TR3[9:] == ("THROW", "KICK")
    assert t.VOCAB_TR2.slots == E1.MACRO_SLOTS and t.VOCAB_TR3.slots == t.MACRO_SLOTS_TR3
    assert t.VOCAB_TR2.n_features == 251 and t.VOCAB_TR3.n_features == len(t.FEATURE_NAMES_TR3)
    assert len(set(t.FEATURE_NAMES_TR3)) == len(t.FEATURE_NAMES_TR3)
    assert t.FEATURE_NAMES_TR3[:len(E1.FEATURE_NAMES)] == E1.FEATURE_NAMES


# ------------------------------------------------------------------ a hand-made observation
def fig(row, col, kind="guard", posture="standing", facing="left", armed=False):
    return {"row": row, "col": col, "kind": kind, "posture": posture, "facing": facing,
            "stance": None, "armed": armed, "motion": None}


def obs(figures=(), me_over=None, tiles=None):
    me = {"row": 1, "col": 3, "facing": "right", "posture": "standing", "hp": 3, "max_hp": 3,
          "stance": None, "armed": False, "disguised": False, "knocked_down_frames": 0, "motion": None}
    me.update(me_over or {})
    t = tiles or ["..........", "..........", "__________"]
    return {"tiles": t, "edges": {"left": False, "right": False}, "view": {"left": 0, "top": 0},
            "me": me, "figures": list(figures), "swords": [], "suspicion": [], "room": "r",
            "state": {"loose_shaking": [], "gates": [], "exits": []}, "kid": {"hp": me["hp"]}}


FLIP = {"effect": "flipped", "frame": 6, "frames": 12, "to": [1, 6], "to_posture": "standing",
        "to_facing": "right"}
HOP = {"effect": "hopped", "frame": 3, "frames": 8, "to": [1, 3], "to_posture": "standing",
       "to_facing": "right"}
STAND_LEGAL = ("WAIT", "JUMP_RIGHT", "JUMP_LEFT", "RIGHT", "LEFT", "STEP_RIGHT", "STEP_LEFT", "UP", "DOWN",
               "SWEEP")
WALL = ["..........", "....#.....", "__________"]


def idx(name):
    return tr3().MACRO_SLOTS_TR3.index(name)


def test_mask_prefix_is_the_tr2_mask_and_rig_trap_stays_masked():
    t = tr3()
    o = obs([fig(1, 6)])
    m = t.macro_mask_tr3(o, STAND_LEGAL)
    assert m[:9] == E1.macro_mask(o, STAND_LEGAL) and m[E1.MACRO_SLOTS.index("RIG_TRAP")] is False
    none = t.macro_mask_tr3(o, ())
    assert none[idx("THROW")] is False and none[idx("KICK")] is False


def test_throw_is_masked_by_the_engine_legal_list_and_a_held_sword():
    t = tr3()
    o = obs([fig(1, 6)], {"armed": True, "stance": "mid"})
    assert t.macro_mask_tr3(o, STAND_LEGAL + ("THROW",))[idx("THROW")] is True
    assert t.macro_mask_tr3(o, STAND_LEGAL)[idx("THROW")] is False                  # not legal: no THROW
    unarmed = obs([fig(1, 6)])
    assert t.macro_mask_tr3(unarmed, STAND_LEGAL + ("THROW",))[idx("THROW")] is False   # no sword held


def test_kick_is_legal_mid_flip_only_by_the_legal_list():
    t = tr3()
    mid = obs([fig(1, 6)], {"motion": FLIP})
    assert t.macro_mask_tr3(mid, ("WAIT", "KICK"))[idx("KICK")] is True
    assert t.macro_mask_tr3(mid, ("WAIT",))[idx("KICK")] is False                   # in the air, no KICK yet


def test_kick_is_launchable_only_from_a_standing_jump_toward_a_target_in_reach():
    t = tr3()
    k = lambda o, legal=STAND_LEGAL: t.macro_mask_tr3(o, legal)[idx("KICK")]
    assert k(obs([fig(1, 6)])) is True
    assert k(obs([fig(1, 0, facing="right")])) is True                  # behind: a jump turns by itself
    assert k(obs([])) is False                                          # nobody
    assert k(obs([fig(0, 6)])) is False                                 # other row
    assert k(obs([fig(1, 9)])) is False                                 # beyond reach
    assert k(obs([fig(1, 6, posture="downed")])) is False
    assert k(obs([fig(1, 6)], tiles=WALL)) is False
    assert k(obs([fig(1, 6)]), tuple(a for a in STAND_LEGAL if not a.startswith("JUMP"))) is False
    # never from a vertical hop: no KICK in the legal list and the seat is not idle
    assert k(obs([fig(1, 6)], {"motion": HOP})) is False
    assert k(obs([fig(1, 6)], {"posture": "hanging"}), ("UP", "DOWN")) is False


# ------------------------------------------------------------------ encoder
def test_encoder_prefix_matches_tr2_and_marks_the_new_last_macros():
    t = tr3()
    o = obs([fig(1, 6)])
    run = {"macro": "STRIKE", "state": "running", "reason": None}
    x1 = E1.Encoder(6).encode(o, STAND_LEGAL, run)
    x3 = t.EncoderTR3(6).encode(o, STAND_LEGAL, run)
    assert len(x3) == len(t.FEATURE_NAMES_TR3) and x3[:len(x1)] == x1
    names = t.FEATURE_NAMES_TR3
    y = t.EncoderTR3(6).encode(o, STAND_LEGAL, {"macro": "KICK", "state": "done", "reason": None})
    assert y[names.index("last_macro_KICK")] == 1.0 and y[names.index("last_macro_THROW")] == 0.0
    assert y[names.index("last_macro_none")] == 0.0       # the old "none" flag must not fire for a new macro
    assert x3[names.index("last_macro_KICK")] == 0.0


def test_encoder_new_features_come_from_own_observation_and_legal_list():
    t = tr3()
    names = t.FEATURE_NAMES_TR3
    f = lambda o, l: dict(zip(names, t.EncoderTR3(6).encode(o, l, None)))
    mid = f(obs([fig(1, 6)], {"motion": FLIP}), ("WAIT", "KICK"))
    assert mid["me_flip_phase"] == pytest.approx(0.5) and mid["me_flipping"] == 1.0
    assert mid["me_kick_legal"] == 1.0 and mid["me_throw_legal"] == 0.0
    idle = f(obs([fig(1, 6)], {"armed": True, "stance": "mid"}), STAND_LEGAL + ("THROW",))
    assert idle["me_flip_phase"] == 0.0 and idle["me_flipping"] == 0.0 and idle["me_throw_legal"] == 1.0
    assert idle["tgt_same_row"] == 1.0 and idle["tgt_ahead_dist"] == pytest.approx(3 / E1.FIG_RANGE)
    assert idle["tgt_in_kick_zone"] == 1.0 and idle["tgt_in_throw_zone"] == 1.0
    far = f(obs([fig(0, 4)]), STAND_LEGAL)
    assert far["tgt_same_row"] == 0.0 and far["tgt_in_kick_zone"] == 0.0 and far["tgt_in_throw_zone"] == 0.0
    walled = f(obs([fig(1, 6)], tiles=WALL), STAND_LEGAL)
    assert walled["tgt_wall_between"] == 1.0 and walled["tgt_in_kick_zone"] == 0.0


def test_encoder_ignores_every_field_a_seat_may_not_see():
    t = tr3()
    base = obs([fig(1, 6)])
    other = copy.deepcopy(base)
    other.update(minutes_left=3, seed=99, task="x", outcome="y")
    assert t.EncoderTR3(6).encode(base, STAND_LEGAL, None) == t.EncoderTR3(6).encode(other, STAND_LEGAL, None)


# ------------------------------------------------------------------ executor, in the real engine
class Hold:
    """Macro policy: always the same macro (re-asked at once when it ends)."""

    def __init__(self, macro):
        self.macro = macro

    def choose(self, o, legal, status):
        return self.macro, {}


class Idle:
    name, kind = "idle", "scripted"

    def decide(self, o, legal):
        return "WAIT"


def run_episode(ctrl, a_start, b_start, frames):
    seen = {}

    def factory():
        ep = VersusEpisode(arena.situation("A"), {"A": a_start, "B": b_start}, 0, 3600, {})
        seen["ep"] = ep
        return ep

    VersusRunner(factory, {"A": ctrl, "B": Idle()}, decision_every=6, copy_mode="json", threaded=False,
                 limits=VersusLimits(max_frames=frames), clock=lambda: 0.0).run(0)
    ep = seen["ep"]
    return ep, [a for _, s, a in ep.log if s == "A"]


def play(macro, a_start, b_start, frames=90):
    ctrl = tr3().Tr3MacroController(Hold(macro), name="t", kind="policy", decision_every=6, macro_every=1)
    legal_log, orig = [], ctrl.decide

    def spy(o, legal):
        act = orig(o, legal)
        legal_log.append((tuple(legal), act))
        return act

    ctrl.decide = spy
    ep, acts = run_episode(ctrl, a_start, b_start, frames)
    return ep, ctrl, legal_log, acts


def test_kick_macro_flips_then_presses_kick_only_when_the_engine_lists_it():
    ep, ctrl, legal_log, acts = play("KICK", (2, 0, 3, +1), (2, 0, 6, -1))
    assert "KICK" in acts and any(a.startswith("JUMP") for a in acts)
    assert acts.index("KICK") > min(i for i, a in enumerate(acts) if a.startswith("JUMP"))
    for legal, act in legal_log:                       # never an input the legal list did not offer
        assert act == "WAIT" or act in legal
        if act == "KICK":
            assert "KICK" in legal
    assert ctrl.executor.substituted == 0


def test_kick_macro_does_not_launch_at_a_target_out_of_reach():
    ep, ctrl, legal_log, acts = play("KICK", (2, 0, 3, +1), (2, 0, 9, -1))
    assert "KICK" not in acts and not any(a.startswith("JUMP") for a in acts)


def test_a_hop_never_lists_kick():
    ep = VersusEpisode(arena.situation("A"), {"A": (2, 0, 3, +1), "B": (2, 0, 9, -1)}, 0, 3600, {})
    ep.step("A", "UP")
    for _ in range(10):
        ep.tick()
        assert "KICK" not in ep.legal_actions("A")


def test_throw_macro_is_never_sent_without_a_sword_and_throws_with_one():
    ep, ctrl, legal_log, acts = play("THROW", (2, 0, 3, +1), (2, 0, 6, -1), frames=60)
    assert "THROW" not in acts                         # unarmed: no THROW in the legal list, never sent
    assert any(e["reason"] == "not_legal" for e in ctrl.events)
    ex = tr3().Tr3Executor(6)
    ex.begin("THROW")
    o = obs([fig(1, 6)], {"armed": True, "stance": "mid"})
    assert ex.step(o, STAND_LEGAL + ("THROW",)) == "THROW" and ex.state == "done"


def test_throw_turns_to_face_a_target_behind_then_throws():
    ex = tr3().Tr3Executor(6)
    ex.begin("THROW")
    me = {"armed": True, "stance": "mid"}
    legal = STAND_LEGAL + ("THROW",)
    assert ex.step(obs([fig(1, 0, facing="right")], me), legal) == "LEFT" and ex.state == "running"
    assert ex.step(obs([fig(1, 0, facing="right")], {**me, "facing": "left"}), legal) == "THROW"
    assert ex.state == "done"


def test_tr2_failure_modes_are_unchanged_in_the_tr3_executor():
    ex = tr3().Tr3Executor(6)
    ex.begin("RIG_TRAP")
    assert ex.state == "failed" and ex.reason == "reserved"
    ex.begin("NOPE")
    assert ex.state == "failed" and ex.reason == "unknown_macro"


# ------------------------------------------------------------------ policy and loader
def write_net(tmp_path, n_in, slots, bias_slot=None):
    n_out = len(slots)
    b2 = [0.0] * n_out
    if bias_slot is not None:
        b2[slots.index(bias_slot)] = 5.0
    data = {"format": "sm-ppo-mlp-1", "sizes": [n_in, 4, n_out], "macros": list(slots),
            "layers": [{"w": [[0.0] * 4 for _ in range(n_in)], "b": [0.0] * 4},
                       {"w": [[0.0] * n_out for _ in range(4)], "b": b2}]}
    p = tmp_path / "w.json"
    p.write_text(json.dumps(data))
    return p, hashlib.sha256(p.read_bytes()).hexdigest()


def test_loader_matches_vocabulary_and_refuses_the_other_one(tmp_path, tr2_rival):
    t = tr3()
    p3, h3 = write_net(tmp_path, len(t.FEATURE_NAMES_TR3), t.MACRO_SLOTS_TR3)
    assert t.load_net_tr3(p3, h3).sizes[-1] == 11
    with pytest.raises(P1.WeightsError):
        P1.load_net(p3, h3)                                 # the TR-2 loader refuses a TR-3 net
    with pytest.raises(P1.WeightsError):
        t.load_net_tr3(P1.RIVAL_WEIGHTS, P1.RIVAL_SHA256)   # and the TR-3 loader refuses TR-2 weights
    with pytest.raises(P1.WeightsError):
        t.load_net_tr3(p3, None)                            # a hash is always required


def test_tr3_rival_plays_with_throw_and_kick_available_and_never_errors(tmp_path):
    t = tr3()
    p, h = write_net(tmp_path, len(t.FEATURE_NAMES_TR3), t.MACRO_SLOTS_TR3, bias_slot="KICK")
    ctrl = t.make_tr3_rival(p, h)
    ep, acts = run_episode(ctrl, (2, 0, 3, +1), (2, 0, 6, -1), 120)
    assert ctrl.policy_errors() == 0 and "KICK" in acts


def test_kick_opponent_hook_is_named_and_fails_loudly_until_the_bot_exists():
    t = tr3()
    assert t.KICK_OPPONENT_KIND == "baseline-kick-v1"
    assert t.KICK_OPPONENT_PROPOSED_SHARE == 20.0 and t.TR3_MIX_PROPOSAL["snapshot"] == 25.0
    assert sum(t.TR3_MIX_PROPOSAL.values()) == pytest.approx(100.0)
    try:
        factory = t.resolve_kick_opponent()
    except t.KickOpponentMissing as e:
        assert "TR3-KICKBOT" in str(e)
    else:
        assert callable(factory)


class DrawThenThrow:
    def choose(self, o, legal, status):
        return ("THROW" if o["me"]["armed"] else "STRIKE"), {}


def test_throw_macro_sends_the_engine_throw_once_a_sword_is_drawn():
    ctrl = tr3().Tr3MacroController(DrawThenThrow(), name="t", kind="policy", decision_every=6, macro_every=1)
    ep, acts = run_episode(ctrl, (2, 0, 3, +1), (2, 0, 7, -1), 80)
    assert "DRAW" in acts and "THROW" in acts and acts.index("DRAW") < acts.index("THROW")
    assert ctrl.executor.substituted == 0


def test_every_kick_macro_ends_done_not_failed():
    ep, ctrl, legal_log, acts = play("KICK", (2, 0, 3, +1), (2, 0, 6, -1), frames=120)
    reasons = [(e["event"], e["reason"]) for e in ctrl.events if e["macro"] == "KICK"]
    assert reasons and all(ev == "macro_done" for ev, _ in reasons)
