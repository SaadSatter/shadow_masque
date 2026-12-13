"""PT-DK-qa5 (#260): design is flips-only. A vertical hop (Up alone, no direction) must never
produce a dive kick: engine legality, then real key execution in the play.py loop, the web
bridge and the online Match. Tests assert 'no kick'; they do not change anything."""
from __future__ import annotations

import json

import pytest

import test_pt_dk_qa as Q
from server.match import Match, TICK_S

HOP_SCRIPTS = {
    "up_only": {0: {"w"}},
    "up_then_release": {0: {"w"}, 1: set()},
    "up_then_f_during": {0: {"w"}, 1: set(), 4: {"f"}},
    "up_held_f_held": {0: {"w"}, 3: {"w", "f"}},
    "f_held_before_up": {0: {"f"}, 2: {"f", "w"}},
    "up_f_same_tick": {0: {"w", "f"}},
    "up_f_then_release_up": {0: {"w", "f"}, 4: {"f"}},
    "up_down_f": {0: {"w", "s", "f"}},
}


def _eps():
    return Q.episode(3, 5)


def test_engine_hop_never_makes_kick_legal_and_kick_is_refused():
    ep = Q.episode(2, 4)
    ep.step("A", "UP")
    for _ in range(30):
        assert "KICK" not in ep.legal_actions("A")
        ep.tick()
    assert not any(s == "A" and a == "KICK" for _, s, a in ep.log)
    ep2 = Q.episode(2, 4)
    ep2.step("A", "UP")
    ep2.tick()
    ep2.step("A", "KICK")
    for _ in range(20):
        ep2.tick()
    assert not any(s == "A" and a == "KICK" for _, s, a in ep2.log)


@pytest.mark.parametrize("name", sorted(HOP_SCRIPTS))
def test_bridge_hop_never_kicks(name):
    t = Q.play_web(HOP_SCRIPTS[name], _eps())
    assert not Q.kicked(t) and t.legal_kick == []


@pytest.mark.parametrize("name", sorted(HOP_SCRIPTS))
def test_online_match_hop_never_kicks(name):
    script = {t: sorted(k) for t, k in HOP_SCRIPTS[name].items()}
    m = Match(episode=_eps())
    m.join(None, 0.0)
    m.join(None, 0.0)
    now = 0.0
    for t in range(40):
        if t in script:
            m.receive("A", json.dumps({"type": "keys", "keys": script[t]}), now)
        assert "KICK" not in m.episode.legal_actions("A")
        now += TICK_S
        m.advance(now)
    assert not [a for _, s, a in m.episode.log if s == "A" and a == "KICK"]


@pytest.mark.parametrize("name", sorted(HOP_SCRIPTS))
def test_desktop_play_loop_hop_never_kicks(name):
    pytest.importorskip("pygame")
    ep = Q.drive_play(HOP_SCRIPTS[name], _eps)
    assert not Q._kick_in_log(ep)


@pytest.mark.parametrize("col", range(1, 9))
def test_bridge_hop_every_column_never_kicks(col):
    t = Q.play_web({0: {"w"}, 1: {"w", "f"}}, Q.episode(col, 9))
    assert not Q.kicked(t) and t.legal_kick == []
    if col != 2:                       # col 2 is a ledge climb, not a hop
        assert "none" in t.effects     # the hop ran, so the check is not vacuous
