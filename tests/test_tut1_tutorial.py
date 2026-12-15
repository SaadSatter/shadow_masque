"""TUT-1: the web tutorial (a guided practice room). Written before the code.

Saad, 2026-12-15: web only; a guided practice room, solo and step by step; one lesson step
for every row of `CONTROLS` (web/keys.js), read from that table; a short rules recap at the
end; a "Tutorial" button on the main menu and a link in the Controls panel.

What these tests pin:
* every CONTROLS row has exactly one lesson step, and a new row without one fails;
* the same engine, the same key map: each step is completed with the real keys of the row,
  in both control sets, through `Match.receive` and `Match.advance`;
* completion is detected on the server, from engine reports and the player's own observation,
  and nothing a client sends can complete, move or reveal a step;
* a tutorial seat is sent nothing but its own seat's payload and a fixed lesson view;
* the room is our own layout, deterministic, and the engine stays headless.
"""

from __future__ import annotations

import asyncio
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from server import modes as smodes
from server.match import TICK_S
from web import bridge

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node not installed")

T = TICK_S
STATE_FIELDS = {"type", "seat", "seat_view", "draw", "hud", "outcome", "tutorial"}
LESSON_FIELDS = {"phase", "index", "total", "row", "tip", "done"}
FORBIDDEN = {"seed", "token", "_duel", "duel", "snapshot", "owner", "trap_owner", "rigged_by",
             "pending", "rng", "inputs", "invalid_inputs", "trace", "fallback", "fallbacks",
             "source", "rival", "opponent_hp", "opponent_max_hp", "guards", "rigs", "world"}


# --- helpers --------------------------------------------------------------------------------
def node_json(expr: str):
    code = (f"const K = require({json.dumps(str(WEB / 'keys.js'))});"
            f"process.stdout.write(JSON.stringify({expr}));")
    out = subprocess.run([NODE, "-e", code], capture_output=True, text=True, timeout=30)
    assert out.returncode == 0, out.stderr
    return json.loads(out.stdout)


def control_names_from_source() -> list[str]:
    """The CONTROLS names, read from the source text so this check never skips."""
    text = (WEB / "keys.js").read_text()
    block = text.split("const CONTROLS = Object.freeze([", 1)[1].split("]);", 1)[0]
    return re.findall(r'name:\s*"([^"]+)"', block)


def walk(v):
    if isinstance(v, dict):
        for k, x in v.items():
            yield k
            yield from walk(x)
    elif isinstance(v, list):
        for x in v:
            yield from walk(x)


def new_match(seed: int = 0):
    m = smodes.make_match("tutorial", seed=seed)
    assert m.join(None, 0.0)["seat"] == "A"
    return m


def send(m, now: float, names) -> None:
    m.receive("A", json.dumps({"type": "keys", "keys": list(names)}), now)


def tick(m, now: float, n: int = 1) -> float:
    for _ in range(n):
        now += T
        m.advance(now)
    return now


def op(m, now: float, name: str) -> None:
    m.receive("A", json.dumps({"type": "tutorial", "op": name}), now)


def to_step(m, now: float, index: int) -> float:
    """Skip forward to the 1-based lesson `index`, with no input and no completion."""
    while m.lesson_view()["index"] < index:
        op(m, now, "skip")
        now = tick(m, now)
    return now


def physical(row: dict, scheme: str, swap: bool = False) -> list[str]:
    s = bridge.KEY_MAP[scheme] | {"rig": bridge.RIG_KEYS[scheme]}
    flip = {"left": "right", "right": "left"}
    names = [s[flip.get(k, k) if swap else k] for k in row["held"]]
    if row.get("shift"):
        names.append(s["shift"])
    return names


def latest_state(m):
    states = [x for x in m.drain("A") if x["type"] == "state"]
    return states[-1] if states else None


# --- one step for every control -----------------------------------------------------------------
def test_every_controls_row_has_exactly_one_lesson_step():
    from server.tutorial import STEPS
    rows = control_names_from_source()
    assert len(rows) >= 14
    assert sorted(s.row for s in STEPS) == sorted(rows)       # a new row without a step fails
    assert len({s.id for s in STEPS}) == len(STEPS)
    assert all(s.tip and s.id for s in STEPS)


@needs_node
def test_the_steps_are_read_from_the_same_table_the_help_panel_uses():
    from server.tutorial import STEPS
    names = [r["name"] for r in node_json("K.HELP.controls")]
    assert sorted(s.row for s in STEPS) == sorted(names)


@needs_node
def test_lesson_prompts_come_from_controls_and_show_both_key_sets():
    for row in node_json("K.HELP.controls"):
        p = node_json(f"K.lessonPrompt({json.dumps(row['name'])})")
        assert p["name"] == row["name"] and p["wasd"] and p["arrows"]
    assert node_json('K.lessonPrompt("not a control")') is None
    p = node_json('K.lessonPrompt("Hop (straight up)")')
    assert "W" in p["wasd"] and "↑" in p["arrows"]


@needs_node
def test_recap_text_is_built_from_the_rules_table():
    html = node_json("K.recapHtml()")
    rules = {r["id"]: r["text"] for r in node_json("K.HELP.rules")}
    for rid in ("hearts", "disguise"):
        assert rules[rid][:60] in html.replace("&amp;", "&")
    assert "0 hearts" in html


# --- each step is completed with the real keys --------------------------------------------------
def script_for(row: dict, scheme: str, swap: bool):
    keys = physical(row, scheme, swap)
    if row.get("diveKick"):
        s = bridge.KEY_MAP[scheme]
        flip = [s["right" if swap else "left"], s["up"]]
        return [(flip, 3), (flip + [s["attack"]], 6)]
    return [(keys, 30)]


def walk_onto_the_sword(m, now: float, scheme: str) -> float:
    """Careful steps right until the rival stands on the sword's cell, then release."""
    s = bridge.KEY_MAP[scheme]
    cell = m.episode._duel.swords[0]
    for _ in range(8):
        if m.episode._duel.rivals["A"].kid.cell == cell:
            break
        send(m, now, [s["right"], s["shift"]])       # one tap: one careful step
        now = tick(m, now)
        send(m, now, [])
        now = tick(m, now, 12)
    assert m.episode._duel.rivals["A"].kid.cell == cell
    return now


@needs_node
@pytest.mark.parametrize("scheme", ["A", "B"])
@pytest.mark.parametrize("swap", [False, True])
def test_each_step_is_completed_by_the_keys_of_its_controls_row(scheme, swap):
    from server.tutorial import STEPS
    controls = {r["name"]: r for r in node_json("K.HELP.controls")}
    for number, step in enumerate(STEPS, start=1):
        row = controls[step.row]
        if swap and not (row.get("mirror") or row.get("diveKick")):
            continue
        m = new_match()
        now = to_step(m, 0.0, number)
        assert m.lesson_view()["row"] == step.row and not m.lesson_view()["done"]
        if step.row == "Pick up a dropped sword":
            now = walk_onto_the_sword(m, now, scheme)
        for names, ticks in script_for(row, scheme, swap):
            send(m, now, names)
            now = tick(m, now, ticks)
            if m.lesson_view()["done"] or m.lesson_view()["index"] > number:
                break
        assert step.row in m.completed, (step.row, scheme, swap, m.lesson_view())


def test_a_step_is_not_completed_by_doing_nothing():
    from server.tutorial import STEPS
    for number, step in enumerate(STEPS, start=1):
        m = new_match()
        now = to_step(m, 0.0, number)
        now = tick(m, now, 60)
        assert m.completed == [], step.row
        assert m.lesson_view()["index"] == number


def test_a_step_is_not_completed_by_a_different_control():
    m = new_match()
    send(m, 0.0, ["g"])                  # draw the sword while step 1 asks for a run
    now = tick(m, 0.0, 30)
    assert m.completed == [] and m.lesson_view()["index"] == 1
    m2 = new_match()
    now = to_step(m2, 0.0, 3)            # hop
    send(m2, now, ["a"])                 # a run is not a hop
    tick(m2, now, 30)
    assert m2.completed == [] and m2.lesson_view()["row"] == "Hop (straight up)"


def test_a_finished_step_shows_done_then_moves_to_the_next():
    m = new_match()
    send(m, 0.0, ["d"])
    now = tick(m, 0.0, 12)
    assert m.completed == ["Run"]
    assert m.lesson_view()["done"] is True and m.lesson_view()["index"] == 1
    send(m, now, [])
    now = tick(m, now, 40)
    v = m.lesson_view()
    assert v["index"] == 2 and v["done"] is False and v["row"] == "Careful step"


def test_the_last_step_leads_to_the_recap_and_stays_there():
    from server.tutorial import STEPS
    m = new_match()
    now = to_step(m, 0.0, len(STEPS))
    op(m, now, "skip")
    now = tick(m, now)
    v = m.lesson_view()
    assert v["phase"] == "recap" and v["row"] is None and v["total"] == len(STEPS)
    op(m, now, "skip")
    tick(m, now, 5)
    assert m.lesson_view()["phase"] == "recap"
    assert m.state == "playing"          # the tutorial never ends a duel


# --- the server decides, never the client ---------------------------------------------------------
@pytest.mark.parametrize("msg", [
    {"type": "tutorial", "op": "complete"}, {"type": "tutorial", "op": "done", "row": "Run"},
    {"type": "tutorial", "step": 5}, {"type": "tutorial", "op": ["skip"]},
    {"type": "tutorial", "op": "skip", "seat": "B"}, {"type": "tutorial"},
    {"type": "complete", "row": "Run"}, {"type": "step", "index": 9},
    {"type": "keys", "keys": ["d"], "completed": ["Run"]},
])
def test_a_client_cannot_complete_or_choose_a_step(msg):
    m = new_match()
    before = (m.lesson_view()["index"], list(m.completed))
    if msg.get("type") == "keys":
        m.receive("A", json.dumps({**msg, "keys": []}), 0.0)
    else:
        m.receive("A", json.dumps(msg), 0.0)
    tick(m, 0.0, 6)
    assert (m.lesson_view()["index"], m.completed) == before


def test_skip_and_back_are_the_only_ways_to_change_step_without_playing():
    m = new_match()
    op(m, 0.0, "skip")
    now = tick(m, 0.0)
    assert m.lesson_view()["index"] == 2 and m.completed == []
    op(m, now, "back")
    now = tick(m, now)
    assert m.lesson_view()["index"] == 1
    op(m, now, "back")
    tick(m, now)
    assert m.lesson_view()["index"] == 1          # no step before the first


def test_a_dead_or_timed_out_step_is_restarted_not_ended():
    m = new_match()
    now = to_step(m, 0.0, 4)
    m.episode._duel.terminal = "draw:time_up"      # what the engine would report
    now = tick(m, now, 3)
    assert m.state == "playing" and m.lesson_view()["index"] == 4
    assert m.episode.outcome()["status"] == "ongoing"


# --- messages: a seat gets its own payload and a fixed lesson view only ----------------------------
def test_state_messages_carry_only_the_seat_payload_and_a_fixed_lesson_view():
    from server.tutorial import STEPS
    controls = set(control_names_from_source())
    m = new_match()
    send(m, 0.0, ["d", "lshift"])
    tick(m, 0.0, 40)
    msgs = m.drain("A")
    states = [x for x in msgs if x["type"] == "state"]
    assert states
    for msg in states:
        assert set(msg) <= STATE_FIELDS and msg["seat"] == "A"
        assert set(msg["tutorial"]) == LESSON_FIELDS
        assert msg["tutorial"]["row"] in controls | {None}
        assert not (set(walk({k: v for k, v in msg.items() if k != "seat_view"})) & FORBIDDEN)
        assert not (set(walk(msg["seat_view"])) & {"seed", "token", "guards", "rigs", "world"})
    for msg in msgs:
        if msg["type"] == "status":
            assert set(msg) == {"type", "state", "text", "rematch"}
    assert m.drain("B") == []


def test_no_rival_is_shown_or_sent():
    m = new_match()
    send(m, 0.0, ["d"])
    tick(m, 0.0, 60)
    last = latest_state(m)
    assert last["seat_view"]["figures"] == []
    assert "opponent_hp" not in last["hud"] and "rival hearts" not in last["hud"]["text"]
    assert "min left" not in last["hud"]["text"]
    from render.draw_list import OPP_COLOURS
    text = json.dumps(last["draw"])
    assert not any(c in text for c in OPP_COLOURS)


def test_lesson_text_is_fixed_and_never_built_from_game_state():
    from server.tutorial import STEPS
    m = new_match()
    seen = set()
    for number in range(1, len(STEPS) + 2):
        v = m.lesson_view()
        seen.add(v["tip"])
        text = json.dumps(v)
        for banned in ("seed", "token", "guard 0", "owner", "B:"):
            assert banned not in text
        op(m, 0.0, "skip")
        tick(m, 0.0)
    assert {s.tip for s in STEPS} <= seen


def test_an_unfinished_tutorial_is_never_recorded_as_a_duel():
    seen = []
    m = smodes.make_match("tutorial", seed=0, on_finish=seen.append, telemetry=object())
    m.join(None, 0.0)
    send(m, 0.0, ["d"])
    tick(m, 0.0, 30)
    m.connection_lost("A", 1.0)
    m.advance(1000.0)                  # past the forfeit grace
    assert seen == [] and m.telemetry is None


# --- determinism and the engine ---------------------------------------------------------------------
def test_the_same_seed_and_keys_give_the_same_state():
    def run():
        m = new_match(seed=4)
        send(m, 0.0, ["d"])
        now = tick(m, 0.0, 30)
        send(m, now, ["a", "lshift"])
        tick(m, now, 30)
        return m.trace()["state_hash"], m.completed
    assert run() == run()


def test_the_practice_room_is_our_own_layout_and_the_engine_stays_headless():
    from pop import tiles
    from server import tutorial_room as tutorial
    for room, rows in tutorial.ROOMS.items():
        assert len(rows) == 3 and all(len(r) == 10 for r in rows), room
        assert set("".join(rows)) <= tiles.ALL
        assert tiles.SWORD not in "".join(rows) and tiles.BONES not in "".join(rows)
    assert not (ROOT / "pop" / "tutorial.py").exists()      # the frozen TR-3 protocol pins pop/
    text = (ROOT / "server" / "tutorial_room.py").read_text()
    assert "import pygame" not in text and "from pygame" not in text and "import time" not in text and "import random" not in text
    assert tutorial.TUTORIAL_FRAMES > 5 * 60 * 12   # its own length; the 5-minute duel limit is unchanged
    from pop.versus import DUEL_FRAMES
    assert DUEL_FRAMES == 3600


def test_the_practice_room_has_no_hazard_and_the_other_rival_is_far_away():
    from pop import tiles
    from server import tutorial_room as tutorial
    joined = "".join("".join(tutorial.ROOMS[r]) for r in (1, 2))
    for bad in (tiles.SPIKES, tiles.GATE, tiles.LOOSE, tiles.DROP_PLATE, tiles.RAISE_PLATE):
        assert bad not in joined
    m = new_match()
    assert m.episode.observe("A")["figures"] == []
    assert m.episode.outcome()["status"] == "ongoing"


# --- the server mode --------------------------------------------------------------------------------
def test_tutorial_is_a_room_mode_but_not_one_of_the_three_menu_modes():
    from agents import modes
    assert smodes.MODE_IDS == modes.MODE_IDS == ("ai", "baseline", "human")
    assert smodes.TUTORIAL == "tutorial" and smodes.TUTORIAL in smodes.ROOM_MODE_IDS
    assert [m["id"] for m in modes.manifest_modes()] == ["ai", "baseline", "human"]
    m = smodes.make_match("tutorial", seed=0)
    assert m.rival is None and m.human_seats == ("A",) and m.solo
    assert m.join(None, 0.0)["seat"] == "A" and m.state == "playing"
    assert m.join(None, 0.0) == {"ok": False, "code": "full"}


websockets = pytest.importorskip("websockets")
from server.app import OnlineServer           # noqa: E402


class Rig:
    def __init__(self):
        self.now = [100.0]
        self.made = {}
        codes = iter(["AAAA", "BBBB"])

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
            self.now[0] += T
            await self.srv.pump()
        await asyncio.sleep(0.06)


async def recv_all(ws):
    out = []
    while True:
        try:
            out.append(json.loads(await asyncio.wait_for(ws.recv(), 0.1)))
        except asyncio.TimeoutError:
            return out


def go(coro):
    return asyncio.run(asyncio.wait_for(coro, 60))


def test_a_tutorial_room_starts_on_one_join_and_a_run_completes_step_one_over_the_socket():
    async def body():
        async with Rig() as r:
            ws = await websockets.connect(f"ws://127.0.0.1:{r.port}/ws")
            await ws.send(json.dumps({"type": "join", "create": True, "mode": "tutorial"}))
            hello = json.loads(await asyncio.wait_for(ws.recv(), 2))
            assert hello["type"] == "hello" and hello["seat"] == "A" and hello["rival"] is None
            assert r.made["AAAA"].state == "playing"
            await ws.send(json.dumps({"type": "keys", "keys": ["d"]}))
            await asyncio.sleep(0.05)
            await r.ticks(14)
            states = [m for m in await recv_all(ws) if m["type"] == "state"]
            assert states and states[-1]["tutorial"]["done"] is True
            assert r.made["AAAA"].completed == ["Run"]
            # a second client can never join a private tutorial
            w2 = await websockets.connect(f"ws://127.0.0.1:{r.port}/ws")
            await w2.send(json.dumps({"type": "join", "code": "AAAA"}))
            err = json.loads(await asyncio.wait_for(w2.recv(), 2))
            assert err["type"] == "error" and err["code"] in ("full", "bad_token")
            await ws.close()
            await w2.close()
    go(body())


def test_a_tutorial_room_does_not_expire_while_waiting_for_a_second_player():
    async def body():
        async with Rig() as r:
            ws = await websockets.connect(f"ws://127.0.0.1:{r.port}/ws")
            await ws.send(json.dumps({"type": "join", "create": True, "mode": "tutorial"}))
            await asyncio.wait_for(ws.recv(), 2)
            assert r.srv.rooms["AAAA"].second_joined is True
            r.now[0] += 3600
            await r.srv.pump()
            assert "AAAA" in r.srv.rooms
            await ws.close()
    go(body())


def test_unknown_modes_are_still_refused():
    async def body():
        async with Rig() as r:
            ws = await websockets.connect(f"ws://127.0.0.1:{r.port}/ws")
            for bad in ("Tutorial", "tutorial ", "tutorials", ["tutorial"]):
                await ws.send(json.dumps({"type": "join", "create": True, "mode": bad}))
                msg = json.loads(await asyncio.wait_for(ws.recv(), 2))
                assert msg["type"] == "error" and msg["code"] == "bad_mode", bad
            assert r.made == {}
            await ws.close()
    go(body())


# --- the page ------------------------------------------------------------------------------------------
def test_the_page_has_a_tutorial_button_and_a_controls_panel_link():
    html = (WEB / "online.html").read_text()
    assert 'id="tutorial-button"' in html            # main menu
    assert 'id="controls-tutorial"' in html          # inside the Controls dialog
    dialog = html.split('<dialog id="controls-panel"', 1)[1].split("</dialog>", 1)[0]
    assert 'id="controls-tutorial"' in dialog and 'id="tutorial-button"' not in dialog
    assert 'id="tutorial-panel"' in html
    js = (WEB / "online.js").read_text()
    assert '"tutorial"' in js and "lessonPrompt" in js


@needs_node
def test_the_lobby_starts_a_tutorial_at_once_without_a_room_code():
    v = node_json('K.lobbyView("tutorial")')
    assert v == {"startsAtOnce": True, "showCreateJoin": False, "showCode": False}
    assert node_json('K.lobbyView("human")')["showCode"] is True
    assert node_json('K.lobbyView("ai")')["startsAtOnce"] is True


def test_the_hosted_static_page_and_play_py_are_untouched_by_the_tutorial():
    assert "tutorial" not in (WEB / "index.html").read_text().lower()
    assert "tutorial" not in (WEB / "main.js").read_text().lower()
    assert "tutorial" not in (ROOT / "play.py").read_text().lower()


def test_seat_view_has_practice_wording_and_no_duel_clock():
    m = new_match()
    send(m, 0.0, ["d"])
    tick(m, 0.0, 30)
    sv = latest_state(m)["seat_view"]
    assert "duel" not in sv["task"].lower()
    assert "practice" in sv["task"].lower()
    assert "minutes_left" not in sv
