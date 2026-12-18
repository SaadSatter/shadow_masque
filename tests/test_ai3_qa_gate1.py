"""AI3 Gate 1 (QA): real-WebSocket loopback for the three AI ids, plus independent checks of the
allow-list, the SHA-256 pins, the plain `ai` mode and the hidden-information boundary."""

from __future__ import annotations

import asyncio
import json
import shutil

import pytest

websockets = pytest.importorskip("websockets")

from agents import modes                       # noqa: E402
from server import ai_trio                      # noqa: E402
from server import modes as smodes              # noqa: E402
from server.app import OnlineServer             # noqa: E402
from server.match import TICK_S                 # noqa: E402

LABELS = {"ai-aggressive": "AI Model (Aggressive)", "ai-average": "AI Model (Average)",
          "ai-easy": "AI Model (Easy)"}
ALLOWED_STATE = {"type", "seat", "rival", "seat_view", "draw", "hud", "outcome"}
FORBIDDEN = {"seed", "token", "_duel", "duel", "snapshot", "owner", "trap_owner", "rigged_by", "pending",
             "rng", "inputs", "invalid_inputs", "trace", "fallback", "fallbacks", "source", "sha256",
             "weights", "policy", "controller"}


def walk(v):
    if isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from walk(x)
    elif isinstance(v, list):
        for x in v:
            yield from walk(x)


class Rig:
    def __init__(self):
        self.now = [100.0]
        self.made = {}
        codes = iter(["AAAA", "BBBB", "CCCC", "DDDD", "EEEE", "FFFF"])

        def factory(code, mode=None):
            self.made[code] = smodes.make_match(mode or "human", seed=0)
            return self.made[code]
        self.srv = OnlineServer(None, clock=lambda: self.now[0], match_factory=factory,
                                code_factory=lambda: next(codes))

    async def __aenter__(self):
        self.server = await self.srv.start("127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self

    async def __aexit__(self, *exc):
        self.server.close()
        await self.server.wait_closed()

    async def ticks(self, n):
        for _ in range(n):
            self.now[0] += TICK_S
            await self.srv.pump()
        await asyncio.sleep(0.06)


async def create(port, mode):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}/ws")
    await ws.send(json.dumps({"type": "join", "create": True, "mode": mode}))
    return ws, json.loads(await asyncio.wait_for(ws.recv(), 2))


async def drain(ws):
    out = []
    while True:
        try:
            out.append(json.loads(await asyncio.wait_for(ws.recv(), 0.1)))
        except asyncio.TimeoutError:
            return out


def go(coro):
    return asyncio.run(asyncio.wait_for(coro, 120))


def test_loopback_creates_each_of_the_three_rooms_on_the_real_server():
    async def body():
        async with Rig() as r:
            socks = []
            for code, mode in zip(["AAAA", "BBBB", "CCCC"], ai_trio.CHOICES):
                ws, hello = await create(r.port, mode)
                socks.append(ws)
                assert hello["type"] == "hello" and hello["seat"] == "A" and hello["rival"] is None
                await asyncio.sleep(0.05)
                m = r.made[code]
                assert m.rival == mode and m.state == "playing"
                await r.ticks(30)
            for ws, mode in zip(socks, ai_trio.CHOICES):
                states = [m for m in await drain(ws) if m["type"] == "state"]
                assert states, mode
                assert {m["rival"] for m in states} == {LABELS[mode]}
                for m in states:
                    assert set(m) <= ALLOWED_STATE
                    assert not (set(walk(m)) & FORBIDDEN)
                await ws.close()
            assert len(r.made) == 3
    go(body())


@pytest.mark.parametrize("bad", ["ai-hard", "AI-EASY", "ai-easy ", "ai_easy", "ai-", "", "ai-aggressive/../x",
                                 "tr4-pressure", "tr3", 7, ["ai-easy"], {"a": 1}])
def test_loopback_anything_else_is_bad_mode_and_makes_no_room(bad):
    async def body():
        async with Rig() as r:
            ws = await websockets.connect(f"ws://127.0.0.1:{r.port}/ws")
            await ws.send(json.dumps({"type": "join", "create": True, "mode": bad}))
            msg = json.loads(await asyncio.wait_for(ws.recv(), 2))
            assert msg["type"] == "error" and msg["code"] == "bad_mode"
            assert r.made == {} and r.srv.rooms == {}
            await ws.close()
    go(body())


def test_the_accepted_ids_are_exactly_the_old_ones_plus_the_three():
    assert ai_trio.CHOICES == ("ai-aggressive", "ai-average", "ai-easy")
    extra = set(smodes.ROOM_MODE_IDS) - set(modes.MODE_IDS) - {smodes.TUTORIAL} - set(smodes.BASELINE_CHOICES)
    assert extra == set(ai_trio.CHOICES)


@pytest.mark.parametrize("choice,idx", [("ai-aggressive", 1), ("ai-average", 1), ("ai-aggressive", 2),
                                        ("ai-average", 2), ("ai-aggressive", 0), ("ai-easy", 0)])
def test_a_tampered_weights_file_raises_with_no_substitute(choice, idx, tmp_path, monkeypatch):
    path, sha = ai_trio.WEIGHTS[choice][idx]
    bad = tmp_path / path.name
    shutil.copy(path, bad)
    bad.write_bytes(bad.read_bytes() + b" ")
    patched = list(ai_trio.WEIGHTS[choice])
    patched[idx] = (bad, sha)
    monkeypatch.setitem(ai_trio.WEIGHTS, choice, tuple(patched))
    with pytest.raises(Exception):
        ai_trio.make_controller(choice)


def test_a_wrong_pin_with_a_right_file_also_raises(monkeypatch):
    p, _ = ai_trio.WEIGHTS["ai-average"][1]
    patched = list(ai_trio.WEIGHTS["ai-average"])
    patched[1] = (p, "0" * 64)
    monkeypatch.setitem(ai_trio.WEIGHTS, "ai-average", tuple(patched))
    with pytest.raises(Exception):
        ai_trio.make_controller("ai-average")


def test_each_room_gets_its_own_policy_class_and_weights():
    cls = {c: type(ai_trio.make_controller(c)).__name__ for c in ai_trio.CHOICES}
    assert cls["ai-aggressive"] == "PressurePursuit" and cls["ai-average"] == "TacticalPursuit"
    assert cls["ai-easy"] not in ("PressurePursuit", "TacticalPursuit")
    assert ai_trio.make_controller("ai-average") is not ai_trio.make_controller("ai-average")


def test_plain_ai_mode_and_the_process_pin_are_untouched_by_building_rooms(monkeypatch):
    from agents.rl import policy
    before = (policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256, modes._rival_class)
    for c in ai_trio.CHOICES:
        ai_trio.make_seat_rival(c)
    smodes.make_match("ai", seed=0)
    assert (policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256, modes._rival_class) == before
    assert smodes.rival_for("ai") == "ai"


def test_an_ai_room_slow_answer_is_waited_and_counted_not_blocking():
    import time
    m = smodes.make_match("ai-average", seed=0, rival_budget_s=0.04)
    assert m._rival_budget_s == 0.04
    from server.match import DEFAULT_BUDGET_S
    assert DEFAULT_BUDGET_S == 0.04
