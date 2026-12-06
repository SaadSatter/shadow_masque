"""T39 Gate 2 (evaluation specialist): the follow camera adds nothing a seat may not see.
Display path only. Reads the payload a client gets (WebGame) and the observation it carries."""
from __future__ import annotations

import inspect
import json
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop.display_view import display_observation
from render import draw_list as D
from render.anim import ROOM_W
from web import bridge

FORBIDDEN = ("seed", "camera", "origin", "world", "gamestate", "trap_owner", "owner")
OTHER = {"A": "B", "B": "A"}


def make(seed=3, keys=None):
    g = bridge.WebGame(mode="local_two_players", seed=seed)
    g.press(dict(keys or {"d": True}))
    return g


def test_payload_is_a_function_of_the_seats_own_observation_and_art_only():
    """Rebuild each seat's payload from its observation with a fresh camera: identical to what
    the game sent. So nothing else (other seat, state, seed) feeds the picture."""
    g = make()
    for _ in range(90):
        p = g.tick()
        for seat in ("A", "B"):
            pay = p["seats"][seat]
            cache = g._caches[seat]
            rebuilt = D.seat_payload(pay["seat_view"], D.COLOURS[seat], D.COLOURS[OTHER[seat]],
                                     g.display_tick, g.art, cache, D.FollowCamera(),
                                     display=display_observation(g.episode._duel, seat))   # PT-1R (#242)
            rebuilt = D.with_opponent_hearts(rebuilt, D.episode_hearts(g.episode, OTHER[seat]))   # PT-3 (#227)
            assert rebuilt["draw"] == pay["draw"]


def test_follow_shift_reads_only_documented_observation_fields():
    seen = set()

    class Spy(dict):
        def __getitem__(self, k):
            seen.add(k)
            return super().__getitem__(k)

    g = make()
    for _ in range(5):
        p = g.tick()
    obs = p["seats"]["A"]["seat_view"]
    D.follow_shift(Spy(obs), (100.0, 60.0))
    assert seen <= {"edges", "view", "me"}, seen


def test_camera_block_imports_no_engine_or_state():
    src = inspect.getsource(D)
    block = src[src.index("# --- the follow camera"):src.index("# --- one seat's payload")]
    for bad in ("import ", "pop.", "GameState", "random", "episode", "seed"):
        assert bad not in block, bad


def test_message_has_no_new_field_and_no_hidden_names():
    g = make()
    for _ in range(80):
        p = g.tick()
        for seat in ("A", "B"):
            pay = p["seats"][seat]
            assert set(pay) == {"seat_view", "draw", "hud", "outcome"}
            text = json.dumps({k: v for k, v in pay.items() if k != "seat_view"}).lower()
            for bad in FORBIDDEN:
                assert f'"{bad}"' not in text


def test_every_drawn_image_is_a_translated_window_draw(capsys):
    """Un-shift every image the page receives: its box must lie inside a draw that the unshifted
    window draws (observation only) already had, same layer and sheet. So the strip can hold only
    the overhang of art for observed tiles and figures (N1), never an extra item."""
    g = make(keys={"d": True, "right": True})
    overhang = {}
    for _ in range(200):
        p = g.tick()
        for seat in ("A", "B"):
            pay = p["seats"][seat]
            obs = display_observation(g.episode._duel, seat)     # PT-1R (#242): what is drawn
            raw = D.seat_draws(obs, D.COLOURS[seat], D.COLOURS[OTHER[seat]], g.display_tick, g.art, {})
            dx, dy = (round(v) for v in D.FollowCamera().shift(obs, g.art["sprites"], {}))
            boxes = [(r["layer"], r.get("img"), r["x"], r["y"], r["x"] + r["w"], r["y"] + r["h"])
                     for r in raw if "img" in r]
            for d in pay["draw"]:
                if D.fixed_draw(d) or "img" not in d:
                    continue
                x0, y0, x1, y1 = d["x"] - dx, d["y"] - dy, d["x"] + d["w"] - dx, d["y"] + d["h"] - dy
                ok = any(l == d["layer"] and i == d["img"] and bx0 - 1 <= x0 and x1 <= bx1 + 1
                         and by0 - 1 <= y0 and y1 <= by1 + 1 for l, i, bx0, by0, bx1, by1 in boxes)
                assert ok, (seat, d)
                if (x0 < 0 or x1 > ROOM_W) or (d["x"] < max(dx, 0) and d["x"] + d["w"] > 0 and dx > 0):
                    overhang[d["layer"]] = overhang.get(d["layer"], 0) + 1
    with capsys.disabled():
        print("overhang draws by layer (4 floor, 7 figures, 8 me):", overhang)


def test_figure_draw_branches_on_observed_kind_only():
    src = inspect.getsource(D.seat_draws)
    loop = src.split('for j, fig in enumerate(obs["figures"])')[1].split('if me["disguised"]')[0]
    assert 'fig["kind"] == "rival"' in loop
    assert "disguis" not in loop


def test_deterministic_same_seed_same_json():
    def run():
        g = make(seed=5)
        return [json.dumps(g.tick(), sort_keys=True) for _ in range(100)]
    assert run() == run()
