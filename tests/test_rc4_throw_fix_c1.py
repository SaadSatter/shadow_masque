"""RC4-THROW-fix c1: a disconnect in the display-only epilogue never changes a decided result."""

from __future__ import annotations

import pytest

from pop import versus as V
from tests.test_rc4_throw_qa import to_end


def decided_match():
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
    d.rivals["B"].kid.hp = 1
    d.rivals["B"].stance = "low"
    to_end(ep)
    assert ep.outcome()["reason"] == "won:A"
    m.advance(TICK_S * 2)
    assert m.state == "playing"
    return m, TICK_S * 2


@pytest.mark.parametrize("dropping", [("A",), ("B",), ("A", "B")])
def test_decided_result_survives_any_disconnect_in_the_epilogue(dropping):
    from server.match import FORFEIT_GRACE_S
    m, now = decided_match()
    for s in dropping:
        m.connection_lost(s, now)
    assert m.state == "playing" and not m.deadline          # no pause, no forfeit clock
    from server.match import TICK_S
    for i in range(1, 400):                                  # real clock: past the grace period
        m.advance(now + i * TICK_S)
    assert now + 399 * TICK_S > now + FORFEIT_GRACE_S
    assert m.forfeit is None
    assert m.state == "ended"
    assert m.episode.outcome()["reason"] == "won:A"
