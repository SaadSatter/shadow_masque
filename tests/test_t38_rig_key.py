"""T38 (decisions #170, #171): a human key for the existing RIG action.

Seat A: E.  Seat B: `;` (Semicolon).  Both sets work for the player's own seat in the
AI and online modes, as every other key does (#55).  The key is only a front-end name
for `RIG`; legality, the 4-trap limit and masking are the engine's (R-V27 to R-V34).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import play
from pop import versus as V
from server.match import TICK_S, Match
from tests.test_traps import episode, run
from tests.t28_view import room_traps as mine
from web import bridge

KEYS_JS = Path(bridge.__file__).with_name("keys.js")


def art():
    return bridge.load_art()


def blocked():
    """A at col 2 facing a torch ahead: RIG is illegal."""
    return episode(a=(2, 0, 2, +1))


def dump(ep, seat):
    return json.dumps(ep.observe(seat), sort_keys=True)


def rig_acts(ep, seat="A"):
    return [a for _, s, a in ep.log if s == seat and a == "RIG"]


# --- the choice of keys ------------------------------------------------------------
def test_rig_keys_are_e_and_semicolon_and_clash_with_nothing():
    assert play.RIG_KEYS == bridge.RIG_KEYS == {"A": "e", "B": ";"}
    used = [v for m in play.VERSUS_KEYS.values() for v in m.values()] + ["r"]
    assert not set(play.RIG_KEYS.values()) & set(used)


# --- pygame (play.py) ----------------------------------------------------------------
def test_play_py_rig_key_asks_for_rig():
    assert play.versus_input({"rig"}, False) == "RIG"
    assert play.versus_input({"rig", "left"}, False) == "RIG"


def test_play_py_and_bridge_agree_on_rig_for_every_combination():
    for held in ({"rig"}, {"rig", "up"}, {"rig", "attack"}, {"rig", "down"}, {"rig", "take"}):
        for armed in (False, True):
            assert (bridge.seat_input(set(held), False, armed=armed)
                    == play.versus_input(set(held), False, armed=armed)), held


class Pressed:
    def __init__(self, *codes):
        self.codes = codes

    def __getitem__(self, code):
        return code in self.codes


@pytest.mark.parametrize("key", ["e", ";"])
def test_pygame_local_versus_reads_each_seats_rig_key(monkeypatch, tmp_path, key):
    import pygame
    pygame.init()
    seen = []
    real = play.versus_input

    def spy(held, shift, armed=False, running=None):
        act = real(held, shift, armed=armed, running=running)
        seen.append((set(held), act))
        return act

    monkeypatch.setattr(play, "versus_input", spy)
    code = pygame.key.key_code(key)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: Pressed(code))
    assert play.main(["ARENA", "--versus", "--scale", "1",
                      "--screenshot", str(tmp_path / "x.png")]) == 0
    assert ({"rig"}, "RIG") in seen


def test_pygame_against_an_ai_reads_both_rig_keys(monkeypatch, tmp_path):
    import pygame
    pygame.init()
    names = play.ai_key_names()
    both = {**names, **play.rig_key_names(ai=True)}
    assert {pygame.key.key_code("e"), pygame.key.key_code(";")} <= set(both)
    assert all(seat == "A" and k == "rig" for c, (seat, k) in both.items()
               if c in (pygame.key.key_code("e"), pygame.key.key_code(";")))
    seen = []
    real = play.versus_input

    def spy(held, shift, armed=False, running=None):
        act = real(held, shift, armed=armed, running=running)
        seen.append(act)
        return act

    monkeypatch.setattr(play, "versus_input", spy)
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: Pressed(pygame.key.key_code(";")))
    assert play.main(["--mode", "baseline", "--scale", "1",
                      "--screenshot", str(tmp_path / "y.png")]) == 0
    assert "RIG" in seen


# --- local web (web/bridge.py, web/keys.js) -----------------------------------------------
@pytest.mark.parametrize("seat, name", [("A", "e"), ("B", ";")])
def test_bridge_maps_the_key_to_rig_and_rigs(seat, name):
    start = dict(a=(2, 0, 1, +1)) if seat == "A" else dict(b=(2, 0, 1, +1), a=(3, 2, 7, -1))
    g = bridge.WebGame(mode="local_two_players", seed=1, human_seat=seat, art=art(),
                       episode=episode(**start))
    assert g.press({name: True})[seat]["held"] == ["rig"]
    other = "B" if seat == "A" else "A"
    assert g.press({bridge.RIG_KEYS[other]: True})[seat]["held"] == []   # the other seat's key
    g.press({name: True})
    for _ in range(V.RIG_FRAMES + 2):
        g.tick()
    assert rig_acts(g.episode, seat)
    assert len(mine(g.episode, seat)) == 1


@pytest.mark.parametrize("name", ["e", ";"])
def test_human_vs_ai_either_rig_key_rigs_the_players_seat(name):
    g = bridge.WebGame(mode="human_vs_ai", seed=1, human_seat="A", art=art(),
                       episode=episode())
    assert g.press({name: True}) == {"A": {"held": ["rig"], "shift": False}}
    for _ in range(V.RIG_FRAMES + 2):
        g.tick()
    assert len(mine(g.episode, "A")) == 1


def test_to_seat_keys_renames_the_rig_key_into_the_seats_own():
    assert bridge.to_seat_keys("A", [";"]) == {"e"}
    assert bridge.to_seat_keys("B", ["e"]) == {";"}
    assert {"e", ";"} <= bridge.ALL_KEY_NAMES


def _js(expr: str):
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    code = f"const K=require({json.dumps(str(KEYS_JS))});process.stdout.write(JSON.stringify({expr}))"
    r = subprocess.run([node, "-e", code], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_keys_js_knows_the_rig_keys_and_hints_name_them():
    assert _js("[K.keyName('KeyE'), K.keyName('Semicolon')]") == ["e", ";"]
    assert _js("K.shouldPrevent('Semicolon')") is True       # Firefox quick find
    assert _js("K.gameKeys({e:true,';':true,x:true})") == [";", "e"]
    a = _js("K.keyHints('human_vs_ai','A')")
    b = _js("K.keyHints('human_vs_ai','B')")
    assert "E rig a trap" in a and "; rig a trap" in b
    both = _js("K.keyHints('local_two_players','A')")
    assert "E rig a trap" in both and "; rig a trap" in both


# --- online (server/match.py) -------------------------------------------------------------
def online(ep):
    m = Match(episode=ep)
    m.join(None, 0.0)
    m.join(None, 0.0)
    return m


def keys_for(m, seat, names, now=0.0):
    m.receive(seat, json.dumps({"type": "keys", "keys": names}), now)


def advance(m, ticks, now=0.0):
    out = []
    for _ in range(ticks):
        now += TICK_S
        m.advance(now)
        out.append(now)
    return now


@pytest.mark.parametrize("name", ["e", ";"])
def test_online_either_rig_key_rigs_the_senders_own_seat(name):
    m = online(episode())
    keys_for(m, "A", [name])
    advance(m, V.RIG_FRAMES + 4)
    assert len(mine(m.episode, "A")) == 1
    assert rig_acts(m.episode, "A") and not rig_acts(m.episode, "B")


def test_online_seat_b_rigs_with_its_own_key_not_through_a():
    m = online(episode(a=(3, 2, 7, -1), b=(2, 0, 1, +1)))
    keys_for(m, "B", [";"])
    advance(m, V.RIG_FRAMES + 4)
    assert len(mine(m.episode, "B")) == 1 and not rig_acts(m.episode, "A")


# --- illegal RIG: refused identically to an AI seat --------------------------------------
def test_illegal_rig_is_refused_the_same_for_key_and_ai_seat_and_changes_nothing():
    ai, base = blocked(), blocked()
    assert "RIG" not in ai.legal_actions("A")
    assert not ai.step("A", "RIG")["accepted"]             # what an AI seat gets
    g = bridge.WebGame(mode="local_two_players", seed=1, human_seat="A", art=art(),
                       episode=blocked())
    g.press({"e": True})
    for _ in range(20):
        g.tick()
        run(base, 1)
        run(ai, 1)
    assert not rig_acts(g.episode)
    for seat in ("A", "B"):
        assert dump(g.episode, seat) == dump(base, seat) == dump(ai, seat)


def test_rig_beyond_the_trap_limit_is_refused_for_the_key_too():
    ep = episode()
    ep._duel.traps_left["A"] = 0
    assert "RIG" not in ep.legal_actions("A")
    g = bridge.WebGame(mode="local_two_players", seed=1, human_seat="A", art=art(), episode=ep)
    g.press({"e": True})
    for _ in range(20):
        g.tick()
    assert not rig_acts(g.episode)


# --- the other seat sees nothing of a rig ---------------------------------------------------
def test_other_seats_observation_is_byte_equal_for_key_and_direct_rig():
    key_ep, ai_ep = episode(), episode()
    g = bridge.WebGame(mode="local_two_players", seed=1, human_seat="A", art=art(), episode=key_ep)
    g.press({"e": True})
    g.tick()
    assert ai_ep.step("A", "RIG")["accepted"]
    ai_ep.tick()
    for _ in range(V.RIG_FRAMES + 3):
        assert dump(key_ep, "B") == dump(ai_ep, "B")
        g.tick()
        ai_ep.tick()
    assert mine(key_ep, "A") and mine(ai_ep, "A")


def test_other_seat_observation_and_payload_are_byte_equal_with_the_rig_removed():
    with_rig, without = episode(b=(2, 0, 6, -1)), episode(b=(2, 0, 6, -1))
    for ep in (with_rig, without):
        assert ep.step("A", "RIG")["accepted"]
        run(ep, V.RIG_FRAMES + 1)
    assert mine(with_rig, "A")
    del without._duel.rigs[next(iter(without._duel.rigs))]     # same game minus the hidden trap
    assert not mine(without, "A")
    assert dump(with_rig, "B") == dump(without, "B")
    assert mine(with_rig, "B") == []

    def b_payload(ep):
        g = bridge.WebGame(mode="local_two_players", seed=1, human_seat="B", art=art(), episode=ep)
        return json.dumps(g._seat_payload("B"), sort_keys=True)
    assert b_payload(with_rig) == b_payload(without)


def test_online_other_seats_messages_are_the_same_with_and_without_the_hidden_trap():
    def b_messages(drop_trap: bool):
        m = online(episode(b=(2, 0, 6, -1)))
        m.episode.step("A", "RIG")
        out, now = [], 0.0
        for _ in range(V.RIG_FRAMES + 4):
            now += TICK_S
            m.advance(now)
            if drop_trap and m.episode._duel.rigs:
                m.episode._duel.rigs.clear()
            out += m.drain("B")
        return json.dumps(out, sort_keys=True)
    assert b_messages(False) == b_messages(True)
