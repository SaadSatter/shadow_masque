"""TUT-1-c1 QA: drive the real websocket protocol (real sockets, no browser) for skip and back."""
from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

import pytest

websockets = pytest.importorskip("websockets")

from server.app import OnlineServer      # noqa: E402
from server.match import Match, TICK_S   # noqa: E402
from server.tutorial import STEPS        # noqa: E402

WEB = Path(__file__).resolve().parents[1] / "web"


async def _state(ws, now, srv, ticks=2):
    for _ in range(ticks):
        now[0] += TICK_S
        await srv.pump()
    out = []
    while True:
        try:
            out.append(json.loads(await asyncio.wait_for(ws.recv(), 0.1)))
        except asyncio.TimeoutError:
            break
    return [m for m in out if m.get("type") == "state"]


def test_skip_and_back_over_a_real_websocket_and_rejections():
    now = [100.0]
    home = Match(seed=0, rival=None)
    from server import modes as room_modes
    rooms = []

    def factory(code, mode=None):
        m = room_modes.make_match(mode or "human", seed=0, on_finish=None, telemetry=None) \
            if mode == "tutorial" else Match(seed=0, rival=None)
        rooms.append(m)
        return m
    srv = OnlineServer(home, clock=lambda: now[0], match_factory=factory)

    async def go():
        server = await srv.start("127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        ws = await websockets.connect(f"ws://127.0.0.1:{port}/ws")
        await ws.send(json.dumps({"type": "join", "create": True, "mode": "tutorial"}))
        first = json.loads(await asyncio.wait_for(ws.recv(), 2))
        assert first.get("type") != "error", first
        sts = await _state(ws, now, srv)
        assert sts and sts[-1]["tutorial"]["index"] == 1
        sv = sts[-1].get("seat_view", {})
        assert "minutes_left" not in sv and "Practice" in sv["task"]

        async def op(msg):
            await ws.send(json.dumps(msg))
            s = await _state(ws, now, srv)
            return s[-1]["tutorial"] if s else None

        assert (await op({"type": "tutorial", "op": "skip"}))["index"] == 2
        assert (await op({"type": "tutorial", "op": "skip"}))["index"] == 3
        assert (await op({"type": "tutorial", "op": "back"}))["index"] == 2
        # rejections: client-chosen step, completion, other seat, junk op
        for bad in ({"type": "tutorial", "op": "complete"},
                    {"type": "tutorial", "op": "skip", "step": 9},
                    {"type": "tutorial", "step": 5},
                    {"type": "tutorial", "op": "skip", "seat": "B"},
                    {"type": "tutorial", "op": 7},
                    {"type": "tutorial", "op": "goto"}):
            await ws.send(json.dumps(bad))
            s = await _state(ws, now, srv)
            cur = s[-1]["tutorial"]["index"] if s else 2
            assert cur in (2, 3), (bad, cur)       # "skip"+extra step may move one, never jump to 9
        # back clamps at 1
        for _ in range(12):
            t = await op({"type": "tutorial", "op": "back"})
        assert t["index"] == 1
        # skip clamps at the recap
        for _ in range(len(STEPS) + 5):
            t = await op({"type": "tutorial", "op": "skip"})
        assert t["phase"] == "recap"
        await ws.close()
        server.close()
        await server.wait_closed()
    asyncio.run(asyncio.wait_for(go(), 60))
    for m in [*rooms, home]:
        m.close()


def test_page_buttons_send_only_op_and_nothing_else():
    js = (WEB / "online.js").read_text()
    sends = re.findall(r"send\(\{[^}]*type:\s*\"tutorial\"[^}]*\}\)", js)
    assert sorted(sends) == sorted([
        'send({ type: "tutorial", op: "back" })', 'send({ type: "tutorial", op: "skip" })'])
    html = (WEB / "online.html").read_text()
    assert 'id="tut-back"' in html and 'id="tut-skip"' in html
