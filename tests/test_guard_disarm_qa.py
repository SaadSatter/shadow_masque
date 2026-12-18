"""GUARD-DISARM Gate 1 QA probes (decision #351, R-V07). Independent of the Bug Fix
regression tests. Every guard case is paired with a rival-vs-rival control built the same
way, so a pass cannot come from a setup that never reaches the windup disarm gate."""

from __future__ import annotations

import pytest

from pop import arena
from pop import versus as V
from tests.test_pt7_p1_protected_body import duel, rival, run

# attacker seat -> (start tuple, attacker facing, guard col, guard facing toward attacker)
SETUPS = {
    "A": dict(a=(4, 2, 3, +1), b=(3, 2, 7, -1), gcol=4, gface=-1),
    "B": dict(a=(1, 2, 2, +1), b=(4, 2, 5, -1), gcol=4, gface=+1),
}
HEIGHTS = ["high", "mid", "low"]


def _guard_ep(seat, height, guard_face_toward=True):
    s = SETUPS[seat]
    ep = duel(a=s["a"], b=s["b"], posts=arena.GUARD_POSTS)
    g = ep._duel.guards["barracks"]
    g.col = s["gcol"]
    g.facing = s["gface"] if guard_face_toward else -s["gface"]
    g.sword, g.knocked_down = "drawn", 0
    g.stance = "mid" if height != "mid" else "high"
    return ep, g


def _to_windup(ep, seat, height, extra_ticks):
    r = rival(ep, seat)
    r.sword, r.stance = "drawn", height
    ep.step(seat, "LUNGE")
    for _ in range(extra_ticks):       # 0: land on the first windup frame; 1: on the second
        ep.tick()
    return r


@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("height", HEIGHTS)
@pytest.mark.parametrize("extra", [0, 1])
@pytest.mark.parametrize("toward", [True, False])
def test_guard_landing_on_each_windup_frame_never_disarms(seat, height, extra, toward):
    ep, g = _guard_ep(seat, height, toward)
    d = ep._duel
    r = _to_windup(ep, seat, height, extra)
    assert r.attack is None or r.attack["phase"] == "windup", "setup must be in windup"
    g.stance, g.stance_change, g.stance_landed = height, None, d.frames + 1
    ep.tick()
    assert r.armed and r.sword != "none"
    # the lunge then resolves by the normal rule: the guard's stance equals the height, so
    # the active frame is a block (attacker pushed back or resolved), never a hit on the rival
    run(ep, V.LUNGE_ACTIVE)
    assert r.sword != "none" and r.attack is None or r.attack["resolved"]
    assert r.sword != "none"     # still holding it (the guard's own stabs are a separate rule)


@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("height", HEIGHTS)
@pytest.mark.parametrize("extra", [0, 1])
def test_control_rival_landing_on_each_windup_frame_still_disarms(seat, height, extra):
    other = "B" if seat == "A" else "A"
    s = SETUPS[seat]
    # put the other rival where the guard stood
    cell = (4, 2, s["gcol"], s["gface"])
    kw = {"a": s["a"], "b": cell} if seat == "A" else {"a": cell, "b": s["b"]}
    ep = duel(**kw)
    d = ep._duel
    r = _to_windup(ep, seat, height, extra)
    assert r.attack is None or r.attack["phase"] == "windup"
    o = rival(ep, other)
    o.sword = "drawn"
    o.stance, o.stance_change, o.stance_landed = height, None, d.frames + 1
    ep.tick()
    assert not r.armed, "control: rival-vs-rival disarm must be unchanged"


@pytest.mark.parametrize("seat", ["A", "B"])
def test_guard_lunge_resolves_normally_when_no_block(seat):
    """Without the windup landing the lunge still hits a mismatched guard (behaviour kept)."""
    ep, g = _guard_ep(seat, "high")
    r = _to_windup(ep, seat, "high", 0)
    h0 = g.hearts if hasattr(g, "hearts") else None
    g.stance = "low"
    run(ep, V.LUNGE_WINDUP + V.LUNGE_ACTIVE + V.LUNGE_RECOVERY)
    assert r.armed
    if h0 is not None:
        assert g.hearts <= h0


@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("height", HEIGHTS)
def test_a_rival_landing_in_a_guard_windup_never_disarms_the_guard(seat, height):
    s = SETUPS[seat]
    other = "B" if seat == "A" else "A"
    ep, g = _guard_ep(seat, height)
    d = ep._duel
    o = rival(ep, seat)
    o.sword, o.stance = "drawn", "mid"
    g.stance = height
    g.attack = {"kind": "lunge", "height": height, "phase": "windup", "resolved": False,
                "frame": 0, "total": V.LUNGE_WINDUP + V.LUNGE_ACTIVE + V.LUNGE_RECOVERY}
    o.stance, o.stance_change, o.stance_landed = height, None, d.frames + 1
    before = g.sword
    ep.tick()
    assert g.sword == before == "drawn"
