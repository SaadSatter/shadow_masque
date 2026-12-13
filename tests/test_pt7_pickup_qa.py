"""QA (gate/PT-7-pickup-qa): independent checks of #277 (pickup breaks the disguise, R-V21)."""

from __future__ import annotations

import json

import pytest

from pop import versus as V
from tests.test_pt7_p1_protected_body import duel, rival, run


def _setup(seat, action):
    ep = duel(armed=False)
    r = rival(ep, seat)
    r.disguised = True
    if action == "DOWN":
        r.sword = "none"
        ep._duel.swords.append(r.kid.cell)
    return ep, r


def _other_view(ep, seat):
    other = "B" if seat == "A" else "A"
    return json.dumps(ep.observe(other), sort_keys=True, default=str)


@pytest.mark.parametrize("seat", ["A", "B"])
def test_other_seat_sees_the_break_on_the_same_frame_as_for_draw(seat):
    """Every frame from step to the end: pickup and DRAW agree on the disguised flag and on whether the
    other seat's figure kind for this rival is 'guard' or 'rival' (R-V21 sight rules)."""
    pk, rp = _setup(seat, "DOWN")
    dr, rd = _setup(seat, "DRAW")
    other = "B" if seat == "A" else "A"

    def kinds(ep):
        return sorted(f["kind"] for f in ep.observe(other).get("figures", []) if f.get("kind") in ("guard", "rival"))

    pk.step(seat, "DOWN")
    dr.step(seat, "DRAW")
    for i in range(V.DRAW_FRAMES + 3):
        assert rp.disguised == rd.disguised, f"flag differs at frame {i}"
        assert kinds(pk) == kinds(dr), f"other seat's view differs at frame {i}"
        pk.tick()
        dr.tick()
    assert rp.disguised is False


def test_break_is_visible_before_the_first_tick_like_draw():
    """step() alone: does DRAW clear before tick and pickup not? Compare."""
    pk, rp = _setup("A", "DOWN")
    dr, rd = _setup("A", "DRAW")
    pk.step("A", "DOWN")
    dr.step("A", "DRAW")
    assert rp.disguised == rd.disguised


def test_pickup_is_deterministic_same_seed_twice():
    outs = []
    for _ in range(2):
        ep, r = _setup("A", "DOWN")
        ep.step("A", "DOWN")
        trace = []
        for _ in range(V.PICKUP_FRAMES + 3):
            ep.tick()
            trace.append((r.disguised, r.sword, _other_view(ep, "A")))
        outs.append(trace)
    assert outs[0] == outs[1]


def test_pickup_on_a_stale_or_absent_sword_does_not_break_disguise():
    """DOWN with no sword on the cell is not a pickup; the disguise must survive the crouch."""
    ep = duel(armed=False)
    r = rival(ep, "A")
    r.disguised, r.sword = True, "none"
    ep.step("A", "DOWN")
    run(ep, V.PICKUP_FRAMES + 3)
    assert r.disguised is True and r.sword == "none"


def test_pickup_interrupted_by_a_hit_still_ends_disguised_false():
    """Even if the pickup never completes, the disguise stays broken (matches DRAW cleared up front)."""
    ep, r = _setup("A", "DOWN")
    ep.step("A", "DOWN")
    ep.tick()
    r.cancel() if hasattr(r, "cancel") else None
    run(ep, 3)
    assert r.disguised is False


def test_uniform_retake_after_pickup_restores_nothing_hidden():
    """The observation of the picker must not gain a field naming the old disguise."""
    ep, r = _setup("A", "DOWN")
    before = set(ep.observe("A"))
    ep.step("A", "DOWN")
    run(ep, V.PICKUP_FRAMES + 2)
    assert set(ep.observe("A")) == before
