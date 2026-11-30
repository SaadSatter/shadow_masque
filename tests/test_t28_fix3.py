"""T28-fix3: flying swords follow the figure rule (#160), guards see 4 columns (#161)."""

from __future__ import annotations

import pytest

from pop import arena
from pop.guards import SIGHT_CELLS
from pop.versus import VersusEpisode


def ep_at(a, b, a_dir=+1, b_dir=-1, posts=None):
    return VersusEpisode(arena.situation("A"),
                         dict(arena.STARTS, A=(*a, a_dir), B=(*b, b_dir)), 0, guard_posts=posts)


def flying(ep, seat):
    return [s for s in ep.observe(seat)["swords"] if s["flying"]]


# --- #160 ------------------------------------------------------------------------------
@pytest.mark.parametrize("gap", [5, 6, 7, 8])
def test_a_sword_thrown_from_beyond_figure_sight_shows_no_flying_sword(gap):
    ep = ep_at((1, 1, gap), (1, 1, 0), a_dir=-1, b_dir=+1)
    ep.step("A", "DRAW")
    for _ in range(40):
        ep.tick()
    ep.step("A", "THROW")
    for _ in range(30):
        ep.tick()
        d = ep._duel
        for s in flying(ep, "B"):            # anything listed must be inside figure sight
            assert any(d.sees_figure("B", f["cell"]) for f in d.flying)
        if not d.flying:
            break
    # the sword started 5+ columns off, so no frame may list it before it is within 4
    ep2 = ep_at((1, 1, gap), (1, 1, 0), a_dir=-1, b_dir=+1)
    ep2._duel.flying.append({"cell": (1, 1, gap - 1), "dir": -1, "height": "high", "owner": "A"})
    assert flying(ep2, "B") == []


def test_a_flying_sword_is_listed_only_within_4_columns():
    ep = ep_at((1, 1, 8), (1, 1, 0), a_dir=-1, b_dir=+1)
    d = ep._duel
    d.flying[:] = [{"cell": (1, 1, 5), "dir": -1, "height": "high", "owner": "A"}]
    assert flying(ep, "B") == []
    d.flying[:] = [{"cell": (1, 1, 4), "dir": -1, "height": "high", "owner": "A"}]
    assert len(flying(ep, "B")) == 1


def test_a_landed_sword_stays_on_the_window():
    ep = ep_at((1, 1, 8), (1, 1, 0), a_dir=-1, b_dir=+1)
    ep._duel.swords.append((1, 1, 5))
    assert [s for s in ep.observe("B")["swords"] if not s["flying"]] != []


# --- #161 ------------------------------------------------------------------------------
@pytest.mark.parametrize("col,seen", [(5, True), (6, False)])
def test_guard_sight_is_4_cells(col, seen):
    ep = ep_at((1, 2, 2), (4, 2, col), a_dir=+1, b_dir=-1, posts=arena.GUARD_POSTS)
    ep.tick()
    g = ep._duel.guards["barracks"]
    assert g.col == 1 and (g.target == "B") is seen
    assert SIGHT_CELLS == 4
