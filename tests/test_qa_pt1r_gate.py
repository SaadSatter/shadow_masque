"""QA gate for PT-1R (decisions #240 to #242, emphasis #244). Independent of the Tech Lead's file.

Probes: the AI path is untouched by building the human view; nothing beyond the 11 x 3
viewport reaches the wire (WebGame payload, both seats); a disguised rival is drawn exactly
as a guard, with no identity or ownership; the PT-1 band is gone; auto-fit scale; the
human-vs-human clamping asymmetry is measured (reported, not asserted as a defect).
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from pop.display_view import display_observation, display_view_around
from pop.versus import arena_episode
from render import draw_list as D
from render.layout import fit_scale
from web import bridge

ART = bridge.load_art()


def place(ep, seat, gx, gy):
    k = ep._duel.rivals[seat].kid
    k.room, k.row, k.col = ep._duel.world.cell_at(gx, gy)


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


def seats_payload(g):
    p = json.loads(g.tick_json())
    return p["seats"] if "seats" in p else p


@pytest.mark.parametrize("seed", [1, 2, 5])
@pytest.mark.parametrize("seat", ["A", "B"])
def test_building_the_human_view_never_changes_the_ai_observation_or_the_duel(seed, seat):
    a, b = arena_episode(seed), arena_episode(seed)
    for _ in range(80):
        for ep in (a, b):
            for s, k in (("A", "RIGHT"), ("B", "LEFT")):
                if k in ep.legal_actions(s):
                    ep.step(s, k)
                else:
                    ep.release(s)
            ep.tick()
        display_observation(a._duel, "A")          # only `a` builds the display view
        display_observation(a._duel, "B")
        assert digest(a.observe(seat)) == digest(b.observe(seat))
        assert a.legal_actions(seat) == b.legal_actions(seat)
    assert a._duel.frames == b._duel.frames


@pytest.mark.parametrize("seat,other", [("A", "B"), ("B", "A")])
def test_wire_is_blind_to_the_other_rival_beyond_five_columns(seat, other):
    def payload(dist):
        g = bridge.WebGame(mode="local_two_players", seed=3, art=ART)
        place(g.episode, seat, 14, 2)
        place(g.episode, other, 14 + dist, 2)
        return seats_payload(g)[seat]
    p6, p9 = payload(6), payload(9)
    assert json.dumps(p6["draw"], sort_keys=True) == json.dumps(p9["draw"], sort_keys=True)
    assert json.dumps(p6["seat_view"], sort_keys=True) == json.dumps(p9["seat_view"], sort_keys=True)


def test_a_rival_at_five_columns_is_drawn_and_at_six_is_not():
    def n(dist):
        g = bridge.WebGame(mode="local_two_players", seed=3, art=ART)
        place(g.episode, "A", 14, 2)
        place(g.episode, "B", 14 + dist, 2)
        return len([d for d in seats_payload(g)["A"]["draw"] if d.get("layer") == D.L["figures"]])
    assert n(5) == n(6) + 1


def test_disguised_rival_is_a_guard_with_no_flag_at_every_distance():
    for dist in range(1, 6):
        ep = arena_episode(3)
        d = ep._duel
        place(ep, "A", 14, 2)
        place(ep, "B", 14 + dist, 2)
        d.rivals["B"].disguised = True
        o = display_observation(d, "A")
        text = json.dumps(o["figures"])
        assert o["figures"] and all(f["kind"] == "guard" for f in o["figures"])
        assert "disguised" not in text and "rival" not in text
        assert len({tuple(sorted(f)) for f in o["figures"]}) == 1


def test_other_seats_traps_never_reach_the_human_view():
    ep = arena_episode(3)
    d = ep._duel
    place(ep, "A", 14, 2)
    place(ep, "B", 16, 2)
    d.rigs[d.world.cell_at(15, 2)] = {"B": "spikes"}
    assert display_observation(d, "A")["my_traps"] == []


def test_pt1_band_and_extrapolation_are_gone_from_render_and_play():
    src = "".join(pathlib.Path(p).read_text() for p in
                  ("play.py", "render/anim.py", "render/draw_list.py", "render/versus_view.py"))
    for name in ("unseen_columns", "unseen_draws", "UNSEEN_ALPHA", "SIGHT_COLS", "sight_edges", "_exit_target"):
        assert name not in src, name


def test_hud_still_on_the_wire_for_both_seats():
    p = seats_payload(bridge.WebGame(mode="local_two_players", seed=1, art=ART))
    for s in ("A", "B"):
        assert any(d["layer"] == D.L["hud"] for d in p[s]["draw"])


@pytest.mark.parametrize("w,expect", [(1366, 1), (1920, 2), (2560, 3), (3840, 3), (700, 1)])
def test_fit_scale_for_two_panels(w, expect):
    assert fit_scale(2, w) == expect


def test_clamping_asymmetry_is_bounded_and_counted(capsys):
    """#244(2): at the world edges A may see B while B does not see A (viewports differ in
    offset when clamped). Measured, printed, and asserted only to be a function of the two
    cells (symmetric ones stay symmetric away from the edges)."""
    ep = arena_episode(1)
    w = ep._duel.world
    one_way = both = 0
    interior_asym = 0
    for ax in range(w.width):
        for bx in range(w.width):
            if ax == bx:
                continue
            cell_a, cell_b = w.cell_at(ax, 2), w.cell_at(bx, 2)
            if cell_a is None or cell_b is None:
                continue
            a_sees = display_view_around(w, cell_a).contains(cell_b)
            b_sees = display_view_around(w, cell_b).contains(cell_a)
            both += a_sees and b_sees
            one_way += a_sees != b_sees
            if a_sees != b_sees and 5 <= ax <= w.width - 6 and 5 <= bx <= w.width - 6:
                interior_asym += 1
    print(f"row2 width={w.width}: mutual={both} one_way_ordered={one_way}")
    assert interior_asym == 0
