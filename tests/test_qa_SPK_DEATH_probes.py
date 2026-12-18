"""QA probes for SPK-DEATH (Gate 1). Seeds the Bug Fix Agent did not use; idle and active seat A."""
import random
import pytest
from pop.versus import arena_episode
from web.bridge import SeatControllerRival, make_controller

FRAMES = 700


def _rival(kind):
    if kind == "idle":
        return None
    if kind == "baseline":
        from agents.versus_baseline import make_baseline
        return SeatControllerRival(make_baseline())
    if kind == "spk1":
        from agents.modes import make_controller as mk
        return SeatControllerRival(mk("baseline-4-spk1"))
    raise ValueError(kind)


def _duel(seed, a_kind):
    ep = arena_episode(seed)
    b = SeatControllerRival(make_controller("baseline"))
    b.reset(seed)
    a = _rival(a_kind)
    if a:
        a.reset(seed)
    rng = random.Random(seed)
    for n in range(FRAMES):
        for seat, r in (("A", a), ("B", b)):
            if r is None:
                continue
            act = r(ep.observe(seat), ep.legal_actions(seat))
            if act is not None:
                ep.step(seat, act)
        ep.tick()
        if ep.outcome()["status"] == "terminal":
            break
    return n + 1, ep


@pytest.mark.parametrize("a_kind", ["idle", "baseline", "spk1"])
@pytest.mark.parametrize("seed", [6, 7, 11, 13, 17, 23, 31, 42, 99, 123])
def test_b_does_not_die_on_spikes_in_the_opening(seed, a_kind):
    n, ep = _duel(seed, a_kind)
    t = ep._duel.rivals["B"].terminal
    assert t != "died:spikes", f"B died on spikes at frame {n} (A={a_kind})"


@pytest.mark.xfail(reason="QA-1 (note): an active seat A with a sword can kill an unarmed B around frame 147; "
                          "ordinary duel loss, not spikes or a guard, and the same on the stock bot", strict=False)
@pytest.mark.parametrize("a_kind", ["baseline", "spk1"])
@pytest.mark.parametrize("seed", [6, 7, 11, 13, 17, 23, 31, 42, 99, 123])
def test_b_lasts_past_frame_150_against_an_active_a(seed, a_kind):
    n, ep = _duel(seed, a_kind)
    assert n > 150, f"B ended at frame {n}: {ep._duel.rivals['B'].terminal}"
