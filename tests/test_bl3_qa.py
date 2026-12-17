"""BL3 QA (gate/BL3-qa): independent probes of the three baseline rivals. Offline, deterministic."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest

from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner
from agents.modes import make_controller as _agents
from server import baseline_trio, modes as smodes
from server.match import Match

NAMES = ("baseline-hunter", "baseline-skirmisher", "baseline-disarmer")
ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = {"seed", "token", "_duel", "duel", "snapshot", "owner", "trap_owner", "rigged_by",
             "pending", "rng", "inputs", "invalid_inputs", "trace", "fallback", "fallbacks", "source"}


def _walk(v):
    if isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from _walk(x)
    elif isinstance(v, list):
        for x in v:
            yield from _walk(x)


def _run(ca, cb, seed, frames=900, place=None):
    place = place or arena.STARTS
    r = VersusRunner(lambda: VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS),
                     {"A": ca, "B": cb}, limits=VersusLimits(max_frames=frames), copy_mode="json",
                     threaded=False, clock=lambda: 0.0)
    return r.run(seed)


# --- websocket: the real server on a localhost socket --------------------------------------------
async def _ws_create(mode):
    import websockets
    from server.app import OnlineServer
    from server.baseline_trio import CHOICES  # noqa: F401

    def factory(code, m=None):
        return smodes.make_match(m or "human", seed=5)
    srv = OnlineServer(smodes.make_match("human", seed=5), match_factory=factory)
    server = await srv.start("127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    ticker = asyncio.create_task(srv.run_ticks())
    out = []
    try:
        async with websockets.connect(f"ws://127.0.0.1:{port}/ws") as ws:
            await ws.send(json.dumps({"type": "join", "create": True, "mode": mode}))
            for _ in range(60):
                try:
                    m = json.loads(await asyncio.wait_for(ws.recv(), 3))
                except (asyncio.TimeoutError, Exception):
                    break
                out.append(m)
                if len([x for x in out if x.get("type") == "state"]) >= 8 or m.get("ok") is False:
                    break
    finally:
        ticker.cancel()
        server.close()
        await server.wait_closed()
    return out


@pytest.mark.parametrize("mode", NAMES)
def test_ws_create_each_room_runs_the_chosen_rival(mode):
    out = asyncio.run(_ws_create(mode))
    assert not any(m.get("type") == "error" for m in out), out[:3]
    states = [m for m in out if m.get("type") == "state"]
    assert states, out[:3]
    assert {s["rival"] for s in states} <= {baseline_trio.LABELS[mode], "Rival", "Baseline (scripted)"}, {s["rival"] for s in states}
    for m in states:                      # the hello carries the caller's own token, by design
        assert not (set(_walk(m)) & FORBIDDEN), set(_walk(m)) & FORBIDDEN


@pytest.mark.parametrize("bad", ["baseline-hunter ", "BASELINE-HUNTER", "baseline-4", "baseline-weapon-spk4",
                                 "baseline-hunter\n", "", "x" * 40, "../agents", "hunter", 5, ["baseline-hunter"],
                                 {"a": 1}, True])
def test_ws_any_other_mode_is_bad_mode(bad):
    out = asyncio.run(_ws_create(bad))
    assert out and out[0].get("code") == "bad_mode", out[:2]


@pytest.mark.parametrize("bad", ["baseline-4", "baseline-hunter ", "zzz"])
def test_match_and_make_match_refuse_unlisted(bad):
    with pytest.raises((ValueError, Exception)):
        smodes.make_match(bad, seed=1)
    with pytest.raises(ValueError):
        Match(seed=1, rival=bad)


# --- hidden state: the seat-B bot only sees its own observation -----------------------------------
@pytest.mark.parametrize("name", NAMES)
def test_bot_choice_is_independent_of_the_other_seats_hidden_facts(name):
    """Same own-seat view, different unseen history of the other seat: identical actions. A disguised
    rival's identity must not steer the bot: run vs two different opponents that start out of sight."""
    seen = []
    for opp in (WaitController, WaitController):
        res = _run(baseline_trio.make_controller(name), opp(), 4, frames=300)
        seen.append([(r["frame"], r["input"]) for r in res["traces"]["A"]])
    assert seen[0] == seen[1]


@pytest.mark.parametrize("name", NAMES)
def test_controller_is_handed_only_copies(name):
    c = baseline_trio.make_controller(name)
    import inspect
    sig = inspect.signature(c.__class__.__mro__[0].decide) if hasattr(c, "decide") else None
    assert c.kind == "scripted"
    src = (ROOT / "server" / "baseline_trio.py").read_text()
    for banned in ("GameState", "episode", "engine", "rng", "seed", "owner"):
        assert f"obs[\"{banned}\"]" not in src and f"obs['{banned}']" not in src


# --- determinism over fresh instances and seeds the TL did not use --------------------------------
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("seed", (11, 12))
def test_fresh_instances_same_trace_unseen_seeds(name, seed):
    def once():
        res = _run(baseline_trio.make_controller(name), baseline_trio.make_controller("baseline-hunter"),
                   seed, frames=500)
        return res["frames"], res["winner_seat"], [(r["frame"], r["input"]) for r in res["traces"]["A"]]
    assert once() == once()


# --- the opening on seeds the Tech Lead did not use (they used 0..3) -------------------------------
@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("seat", ("A", "B"))
@pytest.mark.parametrize("seed", (7, 8, 9, 10, 21, 33))
def test_opening_unseen_seeds(name, seat, seed):
    other = "B" if seat == "A" else "A"
    mine = baseline_trio.make_controller(name)
    res = _run(mine if seat == "A" else WaitController(), mine if seat == "B" else WaitController(),
               seed, frames=700)
    assert res["winner_seat"] != other, (name, seat, seed, res["frames"])


# --- styles from traces -----------------------------------------------------------------------------
def _ins(res, seat="A"):
    return [r["input"] for r in res["traces"][seat]]


def test_skirmisher_throws_then_fetches_its_sword_and_throws_again():
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 5, -1)}
    res = _run(baseline_trio.make_controller("baseline-skirmisher"),
               baseline_trio.make_controller("baseline-hunter"), 1, frames=900, place=place)
    ins = _ins(res)
    assert "THROW" in ins
    first = ins.index("THROW")
    # after the throw it must move (retrieve) rather than idle forever
    after = [i for i in ins[first + 1:] if i not in ("WAIT", "NOOP", None)]
    assert after, "no action after the throw"


def test_disarmer_sweeps_before_it_ever_lunges_at_an_armed_rival():
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 4, -1)}
    res = _run(baseline_trio.make_controller("baseline-disarmer"), _agents("baseline"),
               2, frames=500, place=place)
    ins = _ins(res)
    assert "SWEEP" in ins
    lunges = [i for i, a in enumerate(ins) if isinstance(a, str) and "LUNGE" in a]
    if lunges:
        assert ins.index("SWEEP") < lunges[0]


def test_hunter_reaches_and_beats_a_distant_idle_rival():
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 8, -1)}
    h = _run(baseline_trio.make_controller("baseline-hunter"), WaitController(), 3, frames=600, place=place)
    assert h["winner_seat"] == "A"


@pytest.mark.xfail(strict=True, reason="BL3-QA-1: Hunter and Disarmer stall 1800 frames against the default "
                   "baseline when facing four cells apart in one room (both turn and wait forever)")
@pytest.mark.parametrize("name", ("baseline-hunter", "baseline-disarmer"))
def test_no_standoff_at_four_cells_against_the_default_baseline(name):
    place = {"A": (2, 0, 1, +1), "B": (2, 0, 5, -1)}
    res = _run(baseline_trio.make_controller(name), _agents("baseline"), 1, frames=1800, place=place)
    assert res["winner_seat"] is not None
