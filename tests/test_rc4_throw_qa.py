"""RC4-THROW-qa (Gate 1): independent probes of the throw release 4 / epilogue change.

Covers what tests/test_rc4_throw_r1.py does not: hidden-information boundary (AI observation,
legal list, online wire during play), epilogue is frozen against inputs, seat swap, time-up
draw, and the online disconnect/forfeit edge during the epilogue.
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
SECRET_KEYS = {"death_age", "epilogue", "impacts", "died_at", "epilogue_done"}


def duel(a=(2, 0, 1, +1), b=(2, 0, 3, -1), b_hp=None, seed=0, thrower_stance="low") -> VersusEpisode:
    starts = dict(arena.STARTS, A=a, B=b)
    ep = VersusEpisode(arena.situation("A"), starts, seed)
    for seat in ("A", "B"):
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    if b_hp is not None:
        ep._duel.rivals["B"].kid.hp = b_hp
    ep._duel.rivals["B"].stance = thrower_stance
    return ep


def keys_of(x, acc=None):
    acc = set() if acc is None else acc
    if isinstance(x, dict):
        for k, v in x.items():
            acc.add(k)
            keys_of(v, acc)
    elif isinstance(x, (list, tuple)):
        for v in x:
            keys_of(v, acc)
    return acc


def to_end(ep, seat="A", limit=40):
    ep.step(seat, "THROW")
    for _ in range(limit):
        if ep.outcome()["status"] == "terminal":
            return
        ep.tick()
    raise AssertionError("no end")


# --- 2. hidden information ------------------------------------------------------------
@pytest.mark.parametrize("hp", [1, 3])
def test_no_display_only_key_in_any_ai_observation_or_legal_list_before_or_after_the_end(hp):
    ep = duel(b_hp=hp)
    ep.step("A", "THROW")
    seen = []
    for _ in range(14):
        for s in "AB":
            seen.append((json.dumps(ep.observe(s), sort_keys=True), json.dumps(ep.legal_actions(s))))
        if ep.outcome()["status"] == "terminal":
            ep.epilogue_tick()
        else:
            ep.tick()
    for obs, legal in seen:
        assert not (SECRET_KEYS & keys_of(json.loads(obs)))
        assert not any(k in legal for k in SECRET_KEYS)


def test_observe_does_not_read_display_state():
    """Blank the display-only fields on a twin run: every observation is identical."""
    def run(blank):
        ep = duel(b_hp=3)
        ep.step("A", "THROW")
        out = []
        for _ in range(12):
            if blank:
                d = ep._duel
                d.impacts.clear(); d.died_at.clear(); d.epilogue = 0
            out.append(tuple(json.dumps(ep.observe(s), sort_keys=True) for s in "AB") + (
                json.dumps(ep.legal_actions("A")), json.dumps(ep.legal_actions("B"))))
            ep.tick()
        return out
    assert run(False) == run(True)


def test_no_display_only_key_on_the_display_record_during_play_on_either_seat():
    ep = duel(b_hp=3)
    ep.step("A", "THROW")
    for _ in range(12):                                     # non-fatal throw: play continues
        for s in "AB":
            assert not (SECRET_KEYS & keys_of(display_observation(ep._duel, s)))
        ep.tick()


def test_online_wire_has_no_display_only_key_while_the_duel_is_live():
    from server.match import Match, TICK_S
    m = Match()
    m.join(None, 0.0); m.join(None, 0.0)
    ep, d = m.episode, m.episode._duel
    for seat in "AB":
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    for seat, col in (("A", 1), ("B", 3)):
        d.rivals[seat].kid.room, d.rivals[seat].kid.row, d.rivals[seat].kid.col = 2, 0, col
    d.rivals["A"].kid.facing, d.rivals["B"].kid.facing = +1, -1
    d.rivals["B"].stance = "low"
    ep.step("A", "THROW")                                   # non-fatal: 3 hearts
    now, msgs = 0.0, []
    for _ in range(12):
        now += TICK_S
        m.advance(now)
        for s in "AB":
            msgs += [json.dumps(x) for x in m.drain(s)]
    assert msgs and m.state == "playing"
    for text in msgs:
        assert not any(k in text for k in SECRET_KEYS), text[:200]


# --- the epilogue is frozen against inputs ---------------------------------------------------
def test_bridge_epilogue_ignores_held_keys_and_never_advances_the_engine():
    from web.bridge import WebGame
    ep = duel(b_hp=1)
    g = WebGame(mode="local_two_players", seed=0, human_seat="A", episode=ep)
    to_end(ep)
    frames, log, snap = ep.outcome()["frames"], list(ep.log), json.dumps(ep._duel.snapshot(), default=str, sort_keys=True)
    for _ in range(V.Duel.EPILOGUE_TICKS + 4):
        g.press({"d": True, "j": True, "k": True, "ArrowRight": True, "Enter": True})
        g.tick()
    assert ep.outcome()["frames"] == frames and list(ep.log) == log
    assert json.dumps(ep._duel.snapshot(), default=str, sort_keys=True) == snap
    assert ep.outcome()["reason"] == "won:A"


def test_same_inputs_same_trace_with_and_without_epilogue_ticks():
    def run(epi):
        ep = duel(b_hp=1)
        to_end(ep)
        if epi:
            while not ep.epilogue_done:
                ep.epilogue_tick()
        return json.dumps(ep._duel.snapshot(), default=str, sort_keys=True), ep.outcome(), list(ep.log)
    assert run(False) == run(True)


# --- seat swap, time-up -----------------------------------------------------------------------
def test_seat_swap_b_throws_at_a_dies_through_the_same_strip():
    starts = dict(arena.STARTS, A=(2, 0, 3, +1), B=(2, 0, 5, -1))
    ep = VersusEpisode(arena.situation("A"), starts, 0)
    for seat in "AB":
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    d = ep._duel
    d.rivals["A"].kid.hp = 1
    d.rivals["A"].stance = "low"
    for s, c in (("A", 3), ("B", 4)):
        d.rivals[s].kid.col = c
    to_end(ep, "B")
    assert ep.outcome()["reason"] == "won:B"
    idx = []
    for _ in range(V.Duel.EPILOGUE_TICKS + 1):
        fig = next(f for f in display_observation(d, "B")["figures"] if f["kind"] == "rival")
        idx.append(versus_view.sprite(fig, COUNTS).index)
        ep.epilogue_tick()
    assert idx[0] == 0 and idx[-1] == 6 and idx == sorted(idx)


def test_time_up_draw_gets_a_quiet_epilogue_with_no_death_keys():
    from web.bridge import WebGame
    ep = duel()
    g = WebGame(mode="local_two_players", seed=0, human_seat="A", episode=ep)
    ep._duel.time_limit = ep._duel.frames + 2
    for _ in range(4):
        if ep.outcome()["status"] == "terminal":
            break
        g.tick()
    assert ep.outcome()["status"] == "terminal" and ep.outcome()["reason"].startswith("draw")
    shown = []
    for _ in range(V.Duel.EPILOGUE_TICKS + 1):
        p = g.tick()
        shown.append(p["outcome"]["status"])
        assert "death_age" not in json.dumps(p)
    assert shown[0] == "ongoing" and shown[-1] == "terminal"


# --- online: a disconnect during the epilogue ----------------------------------------------------
@pytest.mark.xfail(strict=True, reason="QA-THROW-1: a forfeit can overturn an already-decided result during the epilogue")
def test_winner_dropping_during_the_epilogue_does_not_turn_a_won_match_into_a_forfeit():
    from server.match import FORFEIT_GRACE_S, Match, TICK_S
    m = Match()
    m.join(None, 0.0); m.join(None, 0.0)
    ep, d = m.episode, m.episode._duel
    for seat in "AB":
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    for seat, col in (("A", 1), ("B", 3)):
        d.rivals[seat].kid.room, d.rivals[seat].kid.row, d.rivals[seat].kid.col = 2, 0, col
    d.rivals["A"].kid.facing, d.rivals["B"].kid.facing = +1, -1
    d.rivals["B"].kid.hp = 1
    d.rivals["B"].stance = "low"
    to_end(ep)
    assert ep.outcome()["reason"] == "won:A"
    now = TICK_S * 2
    m.advance(now)                                          # inside the epilogue
    assert m.state == "playing"
    m.connection_lost("A", now)                             # the winner's page closes
    m.advance(now + FORFEIT_GRACE_S + 1)
    msg = [x for s in "AB" for x in m.drain(s)]
    assert m.forfeit is None, "the winner lost by forfeit after having won"
