"""PT-DK-qa3 (#255): after a dive kick, an attack still held through landing queues nothing,
through online Match; a fresh press after release behaves as before."""
from __future__ import annotations

import json

import test_pt_dk_qa as Q
from server.match import Match, TICK_S

FLIP = ["d", "w"]


def _play(script, ticks):
    m = Match(episode=Q.episode(2, 5))
    m.join(None, 0.0)
    m.join(None, 0.0)
    now = 0.0
    for t in range(ticks):
        if t in script:
            m.receive("A", json.dumps({"type": "keys", "keys": script[t]}), now)
        now += TICK_S
        m.advance(now)
    return [a for _, s, a in m.episode.log if s == "A"]


def test_online_held_attack_through_kick_and_landing_no_follow_up():
    acts = _play({0: ["g"], 1: [], 14: FLIP, 22: FLIP + ["f"], 45: []}, 50)
    assert "KICK" in acts
    assert not any(a in ("LUNGE", "THROW", "SWEEP") for a in acts[acts.index("KICK"):])


def test_online_fresh_press_after_release_attacks_again():
    acts = _play({0: ["g"], 1: [], 14: FLIP, 22: FLIP + ["f"], 40: [], 46: ["f"]}, 56)
    assert "KICK" in acts
    assert any(a in ("LUNGE", "THROW", "SWEEP") for a in acts[acts.index("KICK"):])
