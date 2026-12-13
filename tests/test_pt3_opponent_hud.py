"""PT-3 (#226, #227): the opponent's hearts, a display-only HUD field.

`hud.opponent_hp` and `hud.opponent_max_hp` reach each seat's page and nothing else
about the other rival does. They are never in `seat_view`, never seen by the AI
encoder, and read the same whether the rival is near, far, disguised or hidden.
"""

from __future__ import annotations

import json

import pytest

from agents.rl.encoder import Encoder
from pop.versus import arena_episode
from render import draw_list
from server.match import TICK_S, Match
from web import bridge

NEW_KEYS = {"opponent_hp", "opponent_max_hp"}


def make(mode="human_vs_ai", seed=3, ep=None):
    return bridge.WebGame(mode=mode, seed=seed, human_seat="A", art=bridge.load_art(),
                          rival=bridge.IdleRival() if mode == "human_vs_ai" else None,
                          episode=ep)


def roundtrip(x):
    return json.loads(json.dumps(x))


def test_display_layer_reads_hearts_without_changing_anything():
    ep = arena_episode(1)
    assert draw_list.episode_hearts(ep, "B") == {"hp": ep._duel.rivals["B"].kid.hp,
                              "max_hp": ep._duel.rivals["B"].kid.max_hp}
    before = json.dumps(ep.observe("A"), sort_keys=True)
    draw_list.episode_hearts(ep, "A")
    assert json.dumps(ep.observe("A"), sort_keys=True) == before


def test_hud_carries_the_other_seats_hearts_and_updates_at_once():
    g = make()
    p = roundtrip(g.tick())
    assert NEW_KEYS <= set(p["hud"])
    assert (p["hud"]["opponent_hp"], p["hud"]["opponent_max_hp"]) == (3, 3)
    g.episode._duel.rivals["B"].kid.hp = 1
    p = roundtrip(g.tick())
    assert p["hud"]["opponent_hp"] == 1
    assert p["hud"]["hp"] == 3                    # the own hearts are untouched


def test_never_in_seat_view_and_ai_observation_is_unchanged():
    g = make()
    p = roundtrip(g.tick())
    assert "opponent" not in json.dumps(p["seat_view"])
    obs = g.episode.observe("A")
    assert roundtrip(obs) == p["seat_view"]
    legal = tuple(g.episode.legal_actions("A"))
    ep2 = arena_episode(3)                       # same seed, no HUD ever built
    ep2.tick()
    assert ep2.observe("A") == obs
    assert Encoder().encode(obs, legal) == Encoder().encode(ep2.observe("A"), legal)
    # The AI seat is shown the same observation whether or not the human's page exists.
    assert "opponent" not in json.dumps(g.episode.observe("B"))


def test_value_depends_on_hearts_only_not_on_place_disguise_or_sight():
    ep1, ep2 = arena_episode(5), arena_episode(5)
    d = ep2._duel
    d.rivals["B"].disguised = True
    d.rivals["B"].kid.room, d.rivals["B"].kid.col = d.rivals["A"].kid.room, 2
    h1 = make(ep=ep1).tick()["hud"]
    h2 = make(ep=ep2).tick()["hud"]
    for k in NEW_KEYS:
        assert h1[k] == h2[k]
    # the draw-list rectangles of the opponent hearts are identical too
    def opp(draws):
        return [x for x in draws if x["layer"] == draw_list.L["hud"] and x.get("color") in draw_list.OPP_COLOURS]
    a = make(ep=arena_episode(5)).tick()["draw"]
    b = make(ep=ep2).tick()["draw"]
    assert opp(a) and opp(a) == opp(b)


def test_hearts_are_fixed_at_the_bottom_and_distinct_from_the_players():
    g = make()
    g.episode._duel.rivals["B"].kid.hp = 2
    draws = g.tick()["draw"]
    own = [x for x in draws if x["layer"] == draw_list.L["hud"] and x.get("color") == draw_list.HEART_HEX]
    opp = [x for x in draws if x.get("color") == draw_list.OPP_HEART_HEX]
    opp_dark = [x for x in draws if x.get("color") == draw_list.OPP_HEART_DK_HEX]
    assert own and opp and opp_dark                   # 2 full + 1 empty heart
    assert all(x["layer"] == draw_list.L["hud"] for x in opp + opp_dark)
    assert all(x["rect"][1] >= draw_list.ROOM_H for x in opp + opp_dark)     # in the HUD strip
    assert min(x["rect"][0] for x in opp + opp_dark) > draw_list.SCREEN_W // 2   # right side
    assert max(x["rect"][0] + x["rect"][2] for x in opp + opp_dark) <= draw_list.SCREEN_W
    assert draw_list.OPP_HEART_HEX != draw_list.HEART_HEX
    assert "rival hearts" in g.tick()["hud"]["text"]
    # follow-camera shifting never moves them: FIXED_LAYERS holds the hud layer
    assert "hud" in draw_list.FIXED_LAYERS


def test_local_two_players_each_seat_sees_the_other():
    g = make("local_two_players")
    g.episode._duel.rivals["A"].kid.hp = 1
    p = roundtrip(g.tick())
    assert p["seats"]["A"]["hud"]["opponent_hp"] == 3
    assert p["seats"]["B"]["hud"]["opponent_hp"] == 1


def test_rematch_restores_full_hearts():
    g = make()
    g.episode._duel.rivals["B"].kid.hp = 0
    assert g.tick()["hud"]["opponent_hp"] == 0
    g.rematch()
    assert g.tick()["hud"]["opponent_hp"] == 3


def test_scripted_baseline_mode_shows_it_too():
    g = bridge.make_game("human_vs_ai", "A", 2, "baseline")
    assert g.tick()["hud"]["opponent_max_hp"] == 3


def test_server_message_gives_each_seat_only_the_other_seats_hearts():
    m = Match(seed=7)
    m.join(None, 0.0)
    m.join(None, 0.0)
    m.episode._duel.rivals["A"].kid.hp = 2
    m.episode._duel.rivals["B"].kid.hp = 1
    now = 0.0
    for _ in range(3):
        now += TICK_S
        m.advance(now)
    got = {}
    for seat in ("A", "B"):
        states = [x for x in m.drain(seat) if x["type"] == "state"]
        assert states
        got[seat] = states[-1]
        assert set(states[-1]) <= {"type", "seat", "rival", "seat_view", "draw", "hud", "outcome"}
    assert got["A"]["hud"]["opponent_hp"] == 1 and got["B"]["hud"]["opponent_hp"] == 2
    assert "opponent" not in json.dumps(got["A"]["seat_view"])


def test_desktop_renderer_draws_the_opponent_hearts():
    import os
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pytest.importorskip("pygame")
    import pygame
    from render import draw
    pygame.init()
    s = pygame.Surface((draw.SCREEN_W, draw.SCREEN_H))
    r = draw.Renderer(original=False)
    assert r is not None and hasattr(r, "draw_opponent_hearts")
    r.draw_opponent_hearts(s, 2, 3)
    ys = range(draw.ROOM_H, draw.SCREEN_H)
    xs = range(draw.SCREEN_W // 2, draw.SCREEN_W)
    assert any(s.get_at((x, y))[:3] != (0, 0, 0) for x in xs for y in ys)


def test_play_py_versus_panel_draws_them():
    from pathlib import Path
    src = (Path(__file__).resolve().parents[1] / "play.py").read_text()
    assert "draw_opponent_hearts" in src and "episode_hearts(" in src
