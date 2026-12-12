"""INT-I Gate 2 (evaluation specialist): the TR-2 rival in the game equals the evaluated runner path.

Extends the Tech Lead's one-start parity (tests/test_int_i_pin.py) to four starts x both seats.
Rule fixed before running: the first four `TUNING_STARTS` pairs, learner first, seed = pair index,
TR-2 in the seat under test against the scripted baseline in the other, 3600 frames (the duel limit). No H6/H7 start,
no training, no network. Greedy, RIG_TRAP masked.
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.usefixtures("tr2_rival")      # TR3-DEFAULT (#306): these pin TR-2

from agents import modes
from agents.rl import policy
from agents.versus_baseline import make_baseline
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner, snapshot
from tools.rl.env import TRAIN_STARTS, TUNING_STARTS

FRAMES = 3600
PAIRS = (0, 1, 2, 3)


def _other(seat):
    return "B" if seat == "A" else "A"


def _ep(pair, seat, starts=TUNING_STARTS):
    a, b = starts[pair]
    place = {seat: a, _other(seat): b}
    return VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)


def _runner(pair, seat):
    ctrls = {seat: policy.make_rl_rival(policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256),
             _other(seat): make_baseline()}
    return VersusRunner(lambda: _ep(pair, seat), ctrls, limits=VersusLimits(max_frames=FRAMES),
                        threaded=False).run(pair)


def _game(pair, seat, count_empty=False, starts=TUNING_STARTS):
    ep = _ep(pair, seat, starts)
    ep.reset(pair)
    rival = modes.make_seat_rival("ai")
    base = modes._rival_class()(make_baseline(), "baseline")
    rival.reset(pair)
    base.reset(pair)
    inputs, empty = [], 0
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < FRAMES:
        f = ep.outcome()["frames"]
        if f % 6 == 0 and not tuple(ep.legal_actions(seat)):
            empty += 1
        modes.step_ai_seat(ep, base, _other(seat))
        act = modes.step_ai_seat(ep, rival, seat)
        if act is not None:
            inputs.append((f, act))
        ep.tick()
    return ep, inputs, rival, empty


_EMPTY = {}


@pytest.mark.parametrize("seat", ("A", "B"))
@pytest.mark.parametrize("pair", PAIRS)
def test_game_path_equals_runner_path_for_tr2(pair, seat):
    res = _runner(pair, seat)
    ep, game, rival, empty = _game(pair, seat)
    _EMPTY[(pair, seat)] = empty
    run_in = [(r["frame"], r["input"]) for r in res["traces"][seat] if r["input"] not in (None, "WAIT")]
    game_in = [(f, a) for f, a in game if a != "WAIT"]
    assert run_in, "the rival never acted: vacuous"
    assert run_in == game_in
    assert res["final_snapshot"] == snapshot(ep)
    assert rival.policy_errors == 0 and rival.fallback_log == []
    assert not any("TRAP" in a for _, a in game), "RIG_TRAP must stay masked"
    assert rival.controller.policy_macro.sampler is None        # greedy


def test_empty_legal_decision_ticks_occurred_so_the_hunk_was_exercised():
    """Non-vacuity: runs after the matrix (file order); recount if run alone."""
    if len(_EMPTY) < 8:
        for pair in PAIRS:
            for seat in ("A", "B"):
                _EMPTY[(pair, seat)] = _game(pair, seat)[3]
    if sum(_EMPTY.values()) == 0:
        # PT-6-impl (#266 D4): with lethal spikes the eight tuning games end before any mid-attack or
        # knocked-down tick. The parity matrix above is unchanged; only this non-vacuity count looks
        # at a training start pair that still reaches such ticks (TRAIN_STARTS[13]), same bar (> 0).
        for seat in ("A", "B"):
            _EMPTY[(100 + 13, seat)] = _game(13, seat, starts=TRAIN_STARTS)[3]
    print("empty-legal decision ticks per (start, seat):", dict(sorted(_EMPTY.items())))
    assert sum(_EMPTY.values()) > 0


def test_a_failing_controller_is_a_labelled_counted_fallback():
    class Boom:
        def decide(self, obs, legal):
            raise RuntimeError("x")

        def reset(self, seed):
            pass

    r = modes._rival_class()(Boom(), "ai")
    r.reset(0)
    assert r({}, ("LEFT",)) is None
    assert r.fallbacks == 1
    assert r.fallback_log and all(e["source"] == "fallback" for e in r.fallback_log)


# --- E4: the client gets only its own seat's view -------------------------------------------------
BANNED = {"controller", "weights", "sha256", "trap_owner", "owner", "seed", "seed_key", "legal",
          "observation", "other_seat", "rival_obs", "guard_scripts", "path"}


def _keys(x, out):
    if isinstance(x, dict):
        for k, v in x.items():
            out.add(k)
            _keys(v, out)
    elif isinstance(x, list):
        for v in x:
            _keys(v, out)
    return out


@pytest.mark.parametrize("neutral", [False, True])
def test_client_state_messages_have_no_controller_or_other_seat_data(neutral):
    from server import modes as smodes
    from server.match import TICK_S
    m = smodes.make_match("ai", seed=919, neutral=neutral)
    m.join(None, 0.0)
    now = 0.0
    for _ in range(250):
        now += TICK_S
        m.advance(now)
    states = [x for x in m.drain("A") if x["type"] == "state"]
    assert states
    keys = set()
    for s in states:
        _keys(s, keys)
    print("keys the client receives:", sorted(keys))
    assert not (keys & BANNED), keys & BANNED
    assert {s["seat"] for s in states} == {"A"}
    m.close()
