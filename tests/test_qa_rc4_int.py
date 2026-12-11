"""RC4-INT QA (independent): interactions between RC4-DK (dive kick from the flip) and
RC4-THROW (release frame 4, display-only epilogue) on the integrated build."""

from __future__ import annotations

import json

from pop import tiles as T
from pop import versus as V
from pop.display_view import display_observation
from tests.test_rc4_dk import flip_until, kick_trace, rv, settle, solo


def _fingerprint(ep):
    return json.dumps({"o": ep.outcome(), "s": ep._duel.snapshot(),
                       "obs": {s: ep.observe(s) for s in "AB"},
                       "leg": {s: ep.legal_actions(s) for s in "AB"}}, sort_keys=True, default=str)


def _kill_by_kick():
    """The kicker lands on spikes (R-V51): a kill that is neither a throw nor a sword blow."""
    ep = solo((2, 0, 2, +1))
    ep._duel.geom.set_tile((2, 0, 5), T.SPIKES)
    flip_until(ep)
    kick_trace(ep)
    settle(ep, 3)
    return ep


def _armed(a, b):
    ep = solo(a, b)
    for s in "AB":
        ep.step(s, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    return ep


def test_a_kick_kill_plays_an_epilogue_that_changes_nothing_a_seat_sees():
    ep = _kill_by_kick()
    d = ep._duel
    assert d.terminal is not None and rv(ep, "A").kid.posture == "dead"
    before = _fingerprint(ep)
    ages = []
    while not ep.epilogue_done:
        ep.epilogue_tick()
        v = display_observation(d, "A")
        ages.append(v["me"].get("death_age"))
    assert _fingerprint(ep) == before
    assert len(ages) == V.Duel.EPILOGUE_TICKS
    flat = [a for a in ages if a is not None]
    assert flat == sorted(flat) and flat[-1] > flat[0]      # the fall advances one tick each


def test_display_keys_never_reach_observe_after_a_kick_kill():
    ep = _kill_by_kick()
    while not ep.epilogue_done:
        ep.epilogue_tick()
    for seat in "AB":
        text = json.dumps(ep.observe(seat), default=str)
        for k in ("death_age", '"flip"', "impact", "epilogue"):
            assert k not in text, (seat, k)


def test_throw_right_after_a_dive_kick_is_legal_deterministic_and_never_crashes():
    def run():
        ep = _armed((2, 0, 2, +1), (2, 0, 8, -1))
        flip_until(ep)
        kick_trace(ep)
        trace = []
        for _ in range(40):
            if "THROW" in ep.legal_actions("A"):
                trace.append(ep.step("A", "THROW")["accepted"])
                break
            ep.tick()
        for _ in range(30):
            ep.tick()
            trace.append((rv(ep, "B").kid.hp, tuple(sorted(map(str, ep._duel.flying)))))
            if ep._duel.terminal:
                break
        return trace, ep.outcome()

    assert run() == run()


def test_epilogue_after_a_throw_kill_following_a_kick_matches_a_run_without_it():
    def go(epi):
        ep = _armed((2, 0, 2, +1), (2, 0, 9, -1))
        rv(ep, "B").kid.hp = 1
        rv(ep, "B").stance = "low"
        flip_until(ep)
        kick_trace(ep)
        for _ in range(60):
            if "THROW" in ep.legal_actions("A"):
                ep.step("A", "THROW")
                break
            ep.tick()
        for _ in range(30):
            ep.tick()
            if ep._duel.terminal:
                break
        assert ep._duel.terminal is not None, "the throw after the kick should kill a 1-heart rival"
        if epi:
            for _ in range(V.Duel.EPILOGUE_TICKS + 2):
                ep.epilogue_tick()
            assert ep.epilogue_done
        return ep.outcome(), ep._duel.frames, ep.observe("A")

    assert go(True) == go(False)


def test_a_downed_rival_is_not_knocked_again_by_a_kick():
    ep = solo((2, 0, 2, +1), (2, 0, 5, -1), rng_roll=0)
    rv(ep, "B").knocked_down = 40
    flip_until(ep)
    kick_trace(ep)
    settle(ep, 2)
    assert rv(ep, "B").knocked_down < 40
