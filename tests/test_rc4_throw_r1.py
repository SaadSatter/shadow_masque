"""RC4-THROW-r1 (Saad #289, #290.4): throw release on frame 4, the throw strip drawn at the
engine frame, and a display-only post-terminal epilogue so a killing throw plays out.

Rule (R-V08 amendment): THROW_RELEASE 3 -> 4. Display (R-V-RC4-EP, design): after `terminal`
the duel keeps producing display frames, `Duel.EPILOGUE_TICKS`, without changing the outcome,
frames, hearts, snapshot or anything a seat observes or may do.
"""

from __future__ import annotations

import json

import pytest

from pop import arena
from pop import versus as V
from pop.display_view import display_observation
from pop.versus import VersusEpisode
from render import versus_view
from render.genart import sprites as _sprites

COUNTS = {k: v["n"] for k, v in _sprites()["rival"].items()}


def duel(a=(2, 0, 3, +1), b=(2, 0, 7, -1), b_hp=None, armed=True, seed=0) -> VersusEpisode:
    starts = dict(arena.STARTS, A=a, B=b)
    ep = VersusEpisode(arena.situation("A"), starts, seed)
    if armed:
        for seat in ("A", "B"):
            ep.step(seat, "DRAW")
        for _ in range(V.DRAW_FRAMES + 1):
            ep.tick()
    if b_hp is not None:
        ep._duel.rivals["B"].kid.hp = b_hp
    ep._duel.rivals["B"].stance = "low"     # a defender in the thrower's stance would deflect
    return ep


def throw_trace(ep, n=20):
    """One row per tick after the THROW input: engine and display facts."""
    d = ep._duel
    hp0 = d.rivals["B"].kid.hp
    assert ep.step("A", "THROW")["accepted"]
    rows = []
    for t in range(1, n + 1):
        ep.tick()
        disp = display_observation(d, "A")
        rows.append({
            "tick": t, "motion": d.motion("A"), "flying": [s["cell"] for s in d.flying],
            "swords": [(s["row"], s["col"], s["flying"]) for s in disp["swords"]],
            "hp_b": d.rivals["B"].kid.hp, "hp0": hp0, "terminal": d.terminal, "view": disp,
        })
        if d.terminal:
            break
    return rows


def impact_row(rows):
    return next(r for r in rows if r["hp_b"] < r["hp0"])


# --- 1. rule: release on frame 4 ------------------------------------------------
def test_throw_release_is_frame_4_and_recovery_follows():
    assert V.THROW_FRAMES == 8 and V.THROW_RELEASE == 4
    assert V.THROW_RECOVERY == V.THROW_FRAMES - V.THROW_RELEASE


def test_sword_leaves_the_hand_on_the_fourth_tick_not_the_third():
    rows = throw_trace(duel(a=(2, 0, 1, +1), b=(2, 0, 9, -1)), n=6)
    assert [r["flying"] for r in rows[:3]] == [[], [], []]       # wind-up: the sword is in hand
    assert rows[3]["flying"] == [(2, 0, 4)]                       # released at +1, then +2 in the tick
    assert rows[3]["motion"]["frame"] == V.THROW_RELEASE


# --- 2. drawing fix: strip index = engine frame ----------------------------------
@pytest.mark.parametrize("frame, index", [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7), (8, 7)])
def test_throw_strip_index_is_the_engine_frame(frame, index):
    view = {"row": 0, "col": 2, "facing": "right", "posture": "standing", "stance": "mid",
            "armed": True, "knocked_down_frames": 0,
            "motion": {"effect": "throw", "frame": frame, "frames": 8, "to": None,
                       "to_posture": "standing", "to_facing": "right"}}
    spr = versus_view.sprite(view, COUNTS)
    assert (spr.strip, spr.index) == ("throw", index)


def test_the_blade_leaves_on_the_forward_swing_index_4():
    """Evidence: per tick, the engine's throw frame, the drawn strip index and whether the
    sword exists. The first tick with a sword is drawn at index 4 (arm swinging forward)."""
    rows = throw_trace(duel(a=(2, 0, 1, +1), b=(2, 0, 9, -1)), n=8)
    drawn = []
    for r in rows:
        spr = versus_view.sprite(r["view"]["me"], COUNTS)
        drawn.append((r["tick"], r["motion"]["frame"], spr.index, bool(r["flying"])))
    first = next(x for x in drawn if x[3])
    assert first[2] == 4 and first[1] == V.THROW_RELEASE
    assert [x[2] for x in drawn] == [1, 2, 3, 4, 5, 6, 7, 7]


# --- 3. epilogue: engine side ------------------------------------------------------
def fatal(a=(2, 0, 1, +1), b=(2, 0, 3, -1)):
    ep = duel(a=a, b=b, b_hp=1)
    rows = throw_trace(ep)
    assert rows[-1]["terminal"] == "won:A"
    return ep, rows


def test_epilogue_constant_covers_the_throw_recovery_and_the_death_strip():
    assert V.Duel.EPILOGUE_TICKS >= 8
    assert V.Duel.EPILOGUE_TICKS >= V.THROW_RECOVERY + 1
    assert V.Duel.EPILOGUE_TICKS >= versus_view.DEATH_FRAMES + 1


def test_epilogue_changes_nothing_a_seat_or_the_trace_can_see():
    ep, _ = fatal()
    d = ep._duel
    snap = json.dumps(d.snapshot(), sort_keys=True, default=str)
    obs = {s: json.dumps(ep.observe(s), sort_keys=True) for s in "AB"}
    legal = {s: ep.legal_actions(s) for s in "AB"}
    out, log, inputs = ep.outcome(), list(ep.log), dict(ep.inputs)
    n = 0
    while not ep.epilogue_done:
        ep.epilogue_tick()
        n += 1
        assert n <= V.Duel.EPILOGUE_TICKS
    assert n == V.Duel.EPILOGUE_TICKS
    ep.epilogue_tick()                                              # past the end: still a no-op
    assert json.dumps(d.snapshot(), sort_keys=True, default=str) == snap
    assert {s: json.dumps(ep.observe(s), sort_keys=True) for s in "AB"} == obs
    assert {s: ep.legal_actions(s) for s in "AB"} == legal == {"A": [], "B": []}
    assert ep.outcome() == out and list(ep.log) == log and dict(ep.inputs) == inputs
    assert ep.step("A", "WAIT")["accepted"] is False                # still no input after the end


def test_epilogue_does_nothing_before_the_end():
    ep = duel()
    ep.epilogue_tick()
    assert not ep.epilogue_done and ep._duel.epilogue == 0


def test_epilogue_is_not_part_of_the_snapshot():
    ep = duel()
    assert "epilogue" not in json.dumps(ep._duel.snapshot(), default=str)


# --- 4. display: impact, heart loss, death pose ------------------------------------------
@pytest.mark.parametrize("a, b", [((2, 0, 1, +1), (2, 0, 3, -1)),      # short: hit in the release tick
                                  ((2, 0, 1, +1), (2, 0, 6, -1)),      # mid: hit after a flight
                                  ((2, 0, 9, +1), (3, 0, 3, -1))])     # cross-room
@pytest.mark.parametrize("hp", [1, 3])
def test_the_drawn_sword_is_at_the_rival_on_the_tick_the_heart_is_lost(a, b, hp):
    ep = duel(a=a, b=b, b_hp=hp)
    d = ep._duel
    victim = d.rivals["B"].kid.cell                  # a non-fatal hit pushes B back one cell
    rows = throw_trace(ep)
    r = impact_row(rows)
    assert r["hp_b"] == hp - 1
    left, top = r["view"]["view"]["left"], r["view"]["view"]["top"]
    gx, gy = d.world.to_world(victim)
    assert (gy - top, gx - left, True) in r["swords"], (r["swords"], victim)


def test_a_sword_in_flight_is_drawn_every_tick_up_to_the_impact():
    ep = duel(a=(2, 0, 1, +1), b=(2, 0, 8, -1), b_hp=1)
    rows = throw_trace(ep)
    t = impact_row(rows)["tick"]
    assert t > V.THROW_RELEASE                                  # a real flight
    for r in rows[V.THROW_RELEASE - 1:t - 1]:
        assert any(f for (_, _, f) in r["swords"]), r["tick"]


def test_nonfatal_throw_loses_a_heart_on_impact_and_keeps_playing():
    ep = duel(a=(2, 0, 1, +1), b=(2, 0, 3, -1))
    rows = throw_trace(ep, n=12)
    assert rows[-1]["terminal"] is None and rows[-1]["hp_b"] == 2
    assert ep.outcome()["status"] == "ongoing" and not ep.epilogue_done


def test_the_loser_dies_through_the_strip_and_the_thrower_finishes_the_throw():
    ep, _ = fatal(b=(2, 0, 3, -1))
    d = ep._duel
    death, throw = [], []
    for k in range(V.Duel.EPILOGUE_TICKS + 1):
        obs = display_observation(d, "A")
        fig = next(f for f in obs["figures"] if f["kind"] == "rival")
        assert fig["posture"] == "dead"
        death.append(versus_view.sprite(fig, COUNTS).index)
        m = obs["me"]["motion"]
        throw.append(None if m is None else m["frame"])
        if k < V.Duel.EPILOGUE_TICKS:
            ep.epilogue_tick()
    assert death[0] == 0                                        # the death starts at the impact
    assert death == sorted(death) and death[-1] == 6 and set(death) == set(range(7))
    assert throw[0] == V.THROW_RELEASE                          # the thrower is on frame 4 at the hit
    assert throw[-1] == V.THROW_FRAMES                          # and ends on the last frame


# --- 5. the victory overlay waits for the animation ----------------------------------------
def web_game(ep):
    from web.bridge import WebGame
    return WebGame(mode="local_two_players", seed=0, human_seat="A", episode=ep)


def kill_with_a_throw(ep):
    """Drive the engine itself to the terminal tick (the front ends' held-key release would
    drop a queued input, so the throw is queued on the episode directly)."""
    ep.step("A", "THROW")
    while ep.outcome()["status"] != "terminal":
        ep.tick()


def test_payload_outcome_is_ongoing_until_the_epilogue_ends():
    ep = duel(a=(2, 0, 1, +1), b=(2, 0, 3, -1), b_hp=1)
    g = web_game(ep)
    kill_with_a_throw(ep)
    shown = []
    for _ in range(V.Duel.EPILOGUE_TICKS + 3):
        shown.append(g.tick()["outcome"]["status"])
    assert shown[:V.Duel.EPILOGUE_TICKS - 1] == ["ongoing"] * (V.Duel.EPILOGUE_TICKS - 1)
    assert shown[V.Duel.EPILOGUE_TICKS - 1:] == ["terminal"] * 4
    assert ep.epilogue_done and ep.outcome()["reason"] == "won:A"


def test_match_finishes_only_after_the_epilogue():
    from server.match import Match, TICK_S
    m = Match()
    m.join(None, 0.0)
    m.join(None, 0.0)
    ep = m.episode
    d = ep._duel
    for seat in "AB":
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    for seat, col in (("A", 1), ("B", 3)):
        k = d.rivals[seat].kid
        k.room, k.row, k.col = 2, 0, col
    d.rivals["A"].kid.facing, d.rivals["B"].kid.facing = +1, -1
    d.rivals["B"].kid.hp = 1
    d.rivals["B"].stance = "low"
    kill_with_a_throw(ep)
    now = 0.0
    sent = []
    for i in range(V.Duel.EPILOGUE_TICKS + 3):
        now += TICK_S
        m.advance(now)
        if m.state == "ended":
            break
        sent.append(i)
    assert m.state == "ended"
    assert len(sent) == V.Duel.EPILOGUE_TICKS - 1       # the last epilogue tick finishes the match


# --- 6. the other things a throw meets (#289: spikes, gates, walls, guards, downed bodies) ----
def run_throw(ep, n=14):
    return throw_trace(ep, n=n)


def drawn_swords(rows):
    return [r["swords"] for r in rows]


def test_a_throw_into_a_wall_costs_no_heart_and_draws_no_impact():
    ep = duel(a=(2, 0, 9, +1), b=(1, 2, 2, +1), b_hp=3)
    d = ep._duel
    rows = run_throw(ep, n=14)
    assert all(r["hp_b"] == 3 and r["terminal"] is None for r in rows)
    assert d.impacts == [] and d.epilogue == 0


def test_a_throw_into_a_closed_gate_costs_no_heart_and_draws_no_impact():
    ep = duel(a=(2, 1, 2, +1), b=(1, 2, 2, +1), b_hp=3)
    d = ep._duel
    d.mech.gates[(2, 1, 5)].pos = 0
    rows = run_throw(ep, n=10)
    assert all(r["hp_b"] == 3 for r in rows) and d.impacts == []
    assert [(2, 1, 4)] == d.swords


def test_a_throw_at_a_downed_rival_is_drawn_reaching_the_body_and_costs_nothing():
    ep = duel(a=(2, 0, 1, +1), b=(2, 0, 5, -1), b_hp=3)
    d = ep._duel
    d.rivals["B"].knocked_down = 40
    rows = run_throw(ep, n=8)
    assert rows[-1]["hp_b"] == 3 and rows[-1]["terminal"] is None
    assert len(d.impacts) == 1 and d.impacts[0]["cell"] == d.rivals["B"].kid.cell
    assert d.epilogue == 0


def test_a_throw_that_hits_a_guard_draws_the_impact_and_leaves_the_duel_running():
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=(6, 2, 9, +1), B=(1, 2, 2, +1)),
                       0, guard_posts=arena.GUARD_POSTS)
    for seat in ("A", "B"):
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    d = ep._duel
    g = d.guards["pit_hall"]
    ep.step("A", "THROW")
    for _ in range(14):
        ep.tick()
    assert g._hearts == 1 and d.terminal is None
    assert len(d.impacts) == 1 and d.impacts[0]["cell"][0] == 5   # where it met the guard, before the push-back
    assert d.epilogue == 0


def test_a_death_on_spikes_gets_the_same_epilogue_without_touching_the_rules():
    ep = duel()
    d = ep._duel
    d.rivals["B"]._die("died:spikes")
    ep.tick()
    assert ep.outcome()["status"] == "terminal"
    snap = json.dumps(d.snapshot(), sort_keys=True, default=str)
    frames = d.frames
    while not ep.epilogue_done:
        ep.epilogue_tick()
    assert json.dumps(d.snapshot(), sort_keys=True, default=str) == snap and d.frames == frames
    fig = next(f for f in display_observation(d, "A")["figures"] if f["kind"] == "rival")
    assert fig["posture"] == "dead" and versus_view.sprite(fig, COUNTS).index == 6


def test_both_die_in_the_same_frame_is_a_draw_after_the_epilogue_too():
    ep = duel()
    d = ep._duel
    for seat in "AB":
        d.rivals[seat]._die("died:spikes")
    ep.tick()
    assert ep.outcome()["reason"] == "draw:both_died"
    while not ep.epilogue_done:
        ep.epilogue_tick()
    assert ep.outcome()["reason"] == "draw:both_died"


def test_a_throw_is_deterministic_with_the_epilogue():
    def run():
        ep = duel(a=(2, 0, 1, +1), b=(2, 0, 6, -1), b_hp=1, seed=3)
        rows = throw_trace(ep)
        while not ep.epilogue_done:
            ep.epilogue_tick()
        return json.dumps(ep._duel.snapshot(), sort_keys=True, default=str), [r["swords"] for r in rows]
    assert run() == run()
