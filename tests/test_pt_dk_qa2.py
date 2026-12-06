"""PT-DK-qa2 (#254): humans can reliably dive kick through the real front ends.

Held Up/Down variations, standing and running flips, sword drawn/sheathed/absent, ground
controls unchanged, through WebGame (page), server.match.Match (online) and play.py's loop.
"""
from __future__ import annotations

import json
import pathlib

import pytest

import test_pt_dk_qa as Q
from web.bridge import WebGame, air_attack

FLIP = Q.FLIP


@pytest.mark.parametrize("hold", [{"d", "w", "f"}, {"d", "w", "s", "f"}, {"d", "w", "f", "shift"}])
@pytest.mark.parametrize("start", [2, 7, 9, 12])
def test_standing_flip_jump_keys_never_released_attack_kicks(hold, start):
    assert Q.kicked(Q.play_web({0: FLIP, start: hold}))


def test_attack_with_down_held_in_the_air_kicks_not_sweeps():
    t = Q.play_web({0: FLIP, 1: set(), 8: {"d", "s", "f"}})
    assert Q.kicked(t)


@pytest.mark.parametrize("keys", [{"right", "up", "."}, {"right", "up", "down", "."}])
def test_second_key_set_held_up_kicks(keys):
    assert Q.kicked(Q.play_web({0: {"right", "up"}, 7: keys}))


def test_running_flip_with_all_keys_held_kicks():
    assert Q.kicked(Q.play_web({0: {"d"}, 5: {"d", "w"}, 14: {"d", "w", "f"}}, Q.episode(1, 7)))


@pytest.mark.parametrize("prep, jump_at", [
    ({0: {"g"}, 1: set()}, 14),                                   # sword drawn
    ({0: {"g"}, 1: set(), 14: {"f", "w"}, 15: set()}, 40),        # sword thrown: absent
])
def test_armed_and_unarmed_held_up_kicks_without_a_throw(prep, jump_at):
    script = dict(prep)
    script[jump_at] = FLIP
    script[jump_at + 8] = FLIP | {"f"}
    ep = Q.episode(2, 5)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    keys: set = set()
    for t in range(80):
        keys = set(script.get(t, keys))
        g.press({k: True for k in keys})
        g.tick()
    acts = [(t, a) for t, s, a in ep.log if s == "A"]
    assert any(a == "KICK" for _, a in acts)
    kick_t = min(t for t, a in acts if a == "KICK")
    assert not any(a == "THROW" for t, a in acts if jump_at < t <= kick_t)   # none before/at the kick


@pytest.mark.xfail(strict=True, reason="DK-4: armed, Up+attack still held after the kick starts queues "
                   "a THROW that fires after the kick (sword lost)")
def test_dk4_armed_held_up_attack_through_the_kick_does_not_throw_the_sword_afterwards():
    script = {0: {"g"}, 1: set(), 14: FLIP, 22: FLIP | {"f"}, 30: set()}
    ep = Q.episode(2, 5)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    keys: set = set()
    for t in range(45):
        keys = set(script.get(t, keys))
        g.press({k: True for k in keys})
        g.tick()
    acts = [a for _, s, a in ep.log if s == "A"]
    assert "KICK" in acts and "THROW" not in acts


def test_online_held_up_and_down_variants():
    for keys in ({"d", "w", "f"}, {"d", "w", "s", "f"}, {"right", "up", "."}):
        assert "dive_kick" in Q._online({0: keys - {"f", "."}, 7: keys})


def test_online_no_kick_when_attack_is_after_window():
    assert "dive_kick" not in Q._online({0: {"d", "w"}, 1: set(), 14: {"f"}})


def test_online_refusals_mirror_does_not_log_a_kick_as_refused():
    from server.match import Match, TICK_S
    m = Match(episode=Q.episode(2, 4))
    m.join(None, 0.0)
    m.join(None, 0.0)
    refused = []

    class Rec:
        def refused(self, seat, act):
            refused.append(act)

        def __getattr__(self, name):
            return lambda *a, **k: None

    m._rec = Rec()
    now = 0.0
    for t in range(14):
        ks = {0: ["d", "w"], 7: ["d", "w", "f"]}
        if t in ks:
            m.receive("A", json.dumps({"type": "keys", "keys": ks[t]}), now)
        now += TICK_S
        m.advance(now)
    assert "KICK" in [a for _, s, a in m.episode.log if s == "A"]
    assert "KICK" not in refused


@pytest.mark.parametrize("keys, expect", [({"w", "f"}, "THROW"), ({"f"}, "LUNGE")])
def test_ground_armed_attacks_unchanged(keys, expect):
    ep = Q.episode(2, 5)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    for t in range(30):
        if t == 0:
            g.press({"g": True})
        elif t == 1:
            g.press({})
        elif t == 14:
            g.press({k: True for k in keys})
        g.tick()
    acts = [a for _, s, a in ep.log if s == "A"]
    assert "KICK" not in acts and expect in acts


def test_ground_unarmed_attack_keys_never_kick():
    ep = Q.episode(2, 5)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    for t in range(20):
        g.press({"f": True, "s": t % 2 == 0})
        g.tick()
    assert "KICK" not in [a for _, s, a in ep.log if s == "A"]


def test_air_attack_unit():
    assert air_attack("SWEEP", ["KICK"]) == "KICK"
    assert air_attack("THROW", ["THROW"]) == "THROW"
    assert air_attack(None, ["KICK"]) is None


def test_desktop_window_held_up_and_down_kick():
    pytest.importorskip("pygame")
    for keys in ({"d", "w", "f"}, {"d", "w", "s", "f"}):
        ep = Q.drive_play({0: {"d", "w"}, 8: keys, 12: set()}, lambda: Q.episode(2, 4))
        assert Q._kick_in_log(ep), keys


def test_hint_text_says_attack_kicks_in_the_air():
    js = (pathlib.Path(__file__).resolve().parent.parent / "web" / "keys.js").read_text()
    assert "During a flip, press F to dive kick." in js and "During a flip, press . to dive kick." in js


@pytest.mark.xfail(strict=True, reason="DK-4b: attack held through landing after a kick triggers a follow-up attack (#255)")
@pytest.mark.parametrize("hold", [{"d", "f"}, FLIP | {"f"}])
def test_dk4b_armed_attack_held_through_landing_has_no_follow_up_attack(hold):
    script = {0: {"g"}, 1: set(), 14: FLIP, 22: hold, 45: set()}
    ep = Q.episode(2, 5)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    keys: set = set()
    for t in range(50):
        keys = set(script.get(t, keys))
        g.press({k: True for k in keys})
        g.tick()
    acts = [a for _, s, a in ep.log if s == "A"]
    assert "KICK" in acts
    assert not any(a in ("LUNGE", "THROW", "SWEEP") for a in acts[acts.index("KICK"):])
