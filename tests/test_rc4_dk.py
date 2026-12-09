"""RC4-DK (decisions #288, #289): a genuine diagonal dive kick from the flip's position (R-V10).

The kick starts where the flip has got to (no snap back to the take-off cell), drops one cell
diagonally forward (never past the flip's own planned landing), and its hit cell is the one
beyond the landing cell. Display: continuous from the last flip pose, every kick tick shows
its own strip frame. Engine-only unless a test says render. Rivals use Gatehouse room 2.
"""

from __future__ import annotations

import pytest

from pop import arena
from pop import tiles as T
from pop import versus as V
from pop.versus import VersusEpisode
from render import versus_view as VV
from render.anim import stand_point

PARK = (3, 2, 7, -1)                      # out of the way


def solo(a, b=PARK, rng_roll=None) -> VersusEpisode:
    ep = VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})
    if rng_roll is not None:
        class _R:
            def randrange(self, _):
                return rng_roll

            def choice(self, seq):
                return seq[0]
        ep._duel.rng = _R()
    return ep


def rv(ep, seat="A"):
    return ep._duel.rivals[seat]


def flip_until(ep, seat="A", extra=0, action="JUMP_RIGHT"):
    """Flip, tick until KICK is legal, then `extra` more ticks."""
    ep.step(seat, action)
    for _ in range(40):
        ep.tick()
        if "KICK" in ep.legal_actions(seat):
            break
    for _ in range(extra):
        ep.tick()
    assert "KICK" in ep.legal_actions(seat)


def kick_trace(ep, seat="A"):
    """Press KICK now; return [(cell, motion effect, motion frame)] for the kick's ticks."""
    assert ep.step(seat, "KICK")["accepted"]
    out = []
    for _ in range(V.KICK_FRAMES + 1):
        ep.tick()
        m = ep._duel.motion(seat)
        out.append((rv(ep, seat).kid.cell, m["effect"] if m else None, m["frame"] if m else None))
    return out


def settle(ep, n=4):
    for _ in range(n):
        ep.tick()


# --- the start: from the flip, not the take-off cell -------------------------
def test_kick_starts_where_the_flip_has_got_to_not_at_the_take_off_cell():
    ep = solo((2, 0, 2, +1))
    flip_until(ep)
    tr = kick_trace(ep)
    assert tr[0][1] == "dive_kick"
    assert tr[0][0] == (2, 0, 4), tr           # old rule: still the take-off cell (2, 0, 2)
    assert all(c[0][2] >= 4 for c in tr)       # never behind the flip's position


def test_kick_lands_one_cell_ahead_of_where_it_started_no_further_than_the_flip():
    ep = solo((2, 0, 2, +1))
    flip_until(ep)
    kick_trace(ep)
    settle(ep)
    assert rv(ep).kid.cell == (2, 0, 5) and rv(ep).kid.posture == "standing"   # the flip's landing


def test_a_late_kick_lands_where_the_flip_would_have_and_never_beyond():
    ep = solo((2, 0, 1, +1))
    flip_until(ep, extra=3)
    kick_trace(ep)
    settle(ep)
    assert rv(ep).kid.cell[2] <= 4             # take-off 1 + the flip's 3 cells


def test_kick_start_is_monotone_in_how_late_it_is_pressed():
    starts = []
    for extra in range(0, 4):
        ep = solo((2, 0, 1, +1))
        flip_until(ep, extra=extra)
        starts.append(kick_trace(ep)[0][0][2])
    assert starts == sorted(starts) and starts[-1] > starts[0]


def test_running_flip_kick_starts_from_the_flight_position():
    ep = solo((2, 0, 1, +1))
    ep.step("A", "RUN_JUMP_RIGHT")
    for _ in range(60):
        ep.tick()
        if "KICK" in ep.legal_actions("A"):
            break
    take_off = rv(ep).kid.cell
    tr = kick_trace(ep)
    assert tr[0][1] == "dive_kick" and tr[0][0][2] > take_off[2]


# --- the hit cell is the one beyond the landing cell -------------------------
@pytest.mark.parametrize("b_col", [4, 5, 6])
def test_kick_reaches_a_rival_up_to_four_cells_from_take_off(b_col):
    ep = solo((2, 0, 2, +1), (2, 0, b_col, -1), rng_roll=1)
    flip_until(ep)
    kick_trace(ep)
    settle(ep, 2)
    b = rv(ep, "B")
    assert b.knocked_down > 0 and b.kid.hp == 3
    assert rv(ep).kid.cell[2] == b_col - 1       # landed beside the target, never on it


def test_kick_beyond_reach_misses():
    ep = solo((2, 0, 2, +1), (2, 0, 8, -1), rng_roll=1)
    flip_until(ep)
    kick_trace(ep)
    settle(ep)
    assert rv(ep, "B").knocked_down == 0


# --- world interactions ------------------------------------------------------
def test_a_wall_ahead_of_the_start_cell_keeps_the_kick_in_place():
    ep = solo((2, 0, 2, +1))
    ep._duel.geom.set_tile((2, 0, 5), T.WALL)
    flip_until(ep)
    tr = kick_trace(ep)
    assert all(c[0][2] <= 4 for c in tr)


def test_a_gate_barring_the_landing_cuts_the_kick_to_the_start_cell():
    ep = solo((2, 0, 2, +1))
    flip_until(ep)
    ep._duel.mech.gate_bars = lambda cell: cell == (2, 0, 5)
    kick_trace(ep)
    settle(ep)
    assert rv(ep).kid.cell[2] <= 4 and rv(ep).kid.hp == 3


def test_start_cell_over_a_spike_is_not_a_death_mid_air():
    ep = solo((2, 0, 2, +1))
    ep._duel.geom.set_tile((2, 0, 4), T.SPIKES)
    flip_until(ep)
    ep.step("A", "KICK")
    ep.tick()
    assert rv(ep).kid.cell == (2, 0, 4) and rv(ep).terminal is None


def test_landing_on_spikes_kills():
    ep = solo((2, 0, 2, +1))
    ep._duel.geom.set_tile((2, 0, 5), T.SPIKES)
    flip_until(ep)
    kick_trace(ep)
    settle(ep)
    assert rv(ep).terminal is not None and rv(ep).kid.posture == "dead"


def test_a_downed_opponent_is_protected_from_a_second_knockdown():
    ep = solo((2, 0, 2, +1), (2, 0, 5, -1), rng_roll=0)
    rv(ep, "B").knocked_down = 40
    flip_until(ep)
    kick_trace(ep)
    settle(ep, 2)
    assert rv(ep, "B").kid.hp == 3 and rv(ep, "B").sword == "sheathed"
    assert rv(ep, "B").knocked_down < 40       # counting down, never reset to 10 by a second kick


def test_kick_start_inside_the_next_room_is_consistent():
    ctl = solo((2, 0, 8, +1))
    ctl.step("A", "JUMP_RIGHT")
    settle(ctl, 16)                                  # the plain flip's landing, for comparison
    ep = solo((2, 0, 8, +1))
    flip_until(ep)
    tr = kick_trace(ep)
    settle(ep)
    k, c = rv(ep).kid, rv(ctl).kid
    assert tr[0][0][0] == 3 and k.room == c.room == 3          # the kick began in the next room
    assert k.col <= c.col and k.hp == 3 and k.posture == "standing"


def test_no_dive_kick_from_a_vertical_hop():
    ep = solo((2, 0, 2, +1))
    ep.step("A", "UP")
    for _ in range(10):
        ep.tick()
        assert "KICK" not in ep.legal_actions("A")
    assert not ep.step("A", "KICK")["accepted"]


def test_same_seed_same_actions_same_trace():
    def go():
        ep = solo((2, 0, 2, +1), (2, 0, 5, -1))
        flip_until(ep)
        return kick_trace(ep)
    assert go() == go()


# --- display: continuity and every frame -------------------------------------
def _view(row, col, motion, facing="right"):
    return {"row": row, "col": col, "facing": facing, "posture": "standing", "motion": motion,
            "armed": False, "stance": None, "knocked_down_frames": 0}


FLIP7 = {"effect": "flipped", "frame": 7, "frames": 12, "to": [0, 5], "to_posture": "standing",
         "to_facing": "right"}
FROM_FLIP7 = {"from": [0, 2], "to": [0, 5], "frame": 7, "frames": 12}


def _kick_motion(frame, to, flip=FROM_FLIP7):
    m = {"effect": "dive_kick", "frame": frame, "frames": 4, "to": list(to),
         "to_posture": "standing", "to_facing": "right"}
    if flip is not None:
        m["flip"] = flip
    return m


def test_every_kick_tick_shows_its_own_strip_frame_on_the_four_frame_art():
    assert [VV.kick_strip_index(f, 4, 4) for f in range(1, 5)] == [0, 1, 2, 3]


def test_the_placeholder_six_frame_strip_still_shows_four_distinct_frames_in_order():
    idx = [VV.kick_strip_index(f, 4, 6) for f in range(1, 5)]
    assert len(set(idx)) == 4 and idx == sorted(idx)


def test_the_kick_is_drawn_from_the_last_flip_pose_without_a_snap():
    p = VV.pose(_view(0, 2, FLIP7), "room")
    s = VV.sprite(_view(0, 4, _kick_motion(1, (0, 5))), {"dive_kick": 4})
    assert abs(s.x - p.x) <= 16 and abs(s.y - p.y) <= 16, (s, p)     # old rule: 48 px and 14 px
    s4 = VV.sprite(_view(0, 4, _kick_motion(4, (0, 5))), {"dive_kick": 4})
    assert (s4.x, s4.y) == stand_point(0, 5) and s4.spin % 360 == 0


def test_the_kick_path_moves_forward_and_down_every_tick():
    pts = [VV.sprite(_view(0, 4, _kick_motion(f, (0, 5))), {"dive_kick": 4}) for f in range(1, 5)]
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    assert xs == sorted(xs) and ys == sorted(ys) and ys[-1] > ys[0]


def test_a_kick_with_no_flip_behind_it_still_draws_and_lands():
    s = VV.sprite(_view(0, 4, _kick_motion(4, (0, 5), flip=None)), {"dive_kick": 4})
    assert (s.x, s.y) == stand_point(0, 5)


def test_the_display_observation_carries_the_flip_and_observe_does_not():
    from pop.display_view import display_observation
    ep = solo((2, 0, 2, +1))
    flip_until(ep)
    ep.step("A", "KICK")
    ep.tick()
    shown = display_observation(ep._duel, "A")["me"]["motion"]
    assert shown["effect"] == "dive_kick" and shown["flip"]["frame"] == 7
    assert shown["flip"]["from"] is not None
    assert "flip" not in ep.observe("A")["me"]["motion"]       # the AI and wire observation

# --- display through the real draw path: no snap in the seat's world position ------
def _world_track(ep, ticks):
    """World-pixel x and y of seat A's drawn point each tick (me_anchor plus the window origin)."""
    import json
    import pathlib
    from pop.display_view import display_observation
    from render import draw_list as DL
    sprites = json.loads((pathlib.Path(__file__).resolve().parent.parent
                          / "assets/generated/sprites.json").read_text())
    pts = []
    for _ in range(ticks):
        ep.tick()
        obs = display_observation(ep._duel, "A")
        x, y = DL.me_anchor(obs, sprites)
        pts.append((x + obs["view"]["left"] * 32, y + obs["view"]["top"] * 63,
                    (obs["me"]["motion"] or {}).get("effect")))
    return pts


@pytest.mark.parametrize("extra", [0, 2, 4])
def test_the_drawn_body_never_snaps_back_from_flip_to_kick_to_landing(extra):
    ep = solo((2, 0, 2, +1))
    ep.step("A", "JUMP_RIGHT")
    pts = []
    kicked = False
    for t in range(40):
        pts += _world_track(ep, 1)
        if not kicked and "KICK" in ep.legal_actions("A") and len(pts) >= 7 + extra:
            ep.step("A", "KICK")
            kicked = True
    assert kicked and any(p[2] == "dive_kick" for p in pts)
    for a, b in zip(pts, pts[1:]):
        assert -3 <= b[0] - a[0] <= 24, (a, b)       # forward, never back; at most 24 px a tick
        assert abs(b[1] - a[1]) <= 24, (a, b)
