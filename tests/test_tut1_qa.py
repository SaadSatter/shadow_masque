"""TUT-1 QA probes (Gate 1). Independent of the Tech Lead's tests: in-process rooms, no network."""
from __future__ import annotations

import json
import random
import re

from server import modes
from server.match import TICK_S
from server.tutorial import STEPS

ALLOWED_ROOMS = {"room-"}      # seat_view room id is an opaque label, never a number list


def _walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield path + "/" + str(k), k, v
            yield from _walk(v, path + "/" + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, path + f"[{i}]")


def _room(seed=3):
    fin, tele = [], []
    m = modes.make_match("tutorial", seed=seed, on_finish=fin.append, telemetry=object())
    r = m.join(None, 0.0)
    return m, r["token"], fin


def _drive(m, n, rng, now0=0.0):
    msgs, now = [], now0
    pool = ["left", "right", "up", "down", "attack", "step", "a", "d", "w", "s", "e", "q", "f", "space", "t"]
    for i in range(n):
        now += TICK_S
        if i % 5 == 0:
            m.receive("A", json.dumps({"type": "keys", "keys": rng.sample(pool, rng.randint(0, 3))}), now)
        m.advance(now)
        msgs += m.drain("A")
    return msgs, now


def test_tutorial_room_is_never_recorded():
    m, _, fin = _room()
    assert m.telemetry is None and m._on_finish is None
    _drive(m, 3000, random.Random(1))
    m.connection_lost("A", 999.0)
    m.advance(999.0 + 60)                         # forfeit after the grace
    assert fin == [] and m.telemetry is None


def test_no_hidden_information_in_any_message():
    m, _, _ = _room()
    msgs, _ = _drive(m, 2500, random.Random(7))
    assert msgs
    banned = {"seed", "token", "rng", "owner", "trap_owner", "rigged_by", "rigs", "guards", "rival",
              "opponent_hp", "opponent_max_hp", "trace", "fallback", "source", "world", "snapshot"}
    msgs = [x for x in msgs if x.get("type") == "state"]
    assert msgs
    for msg in msgs:
        assert set(msg) <= {"type", "seat", "seat_view", "draw", "hud", "outcome", "tutorial",
                            "text", "rematch", "state"}, set(msg)
        for _, k, _v in _walk(msg):
            assert k not in banned, k
        view = msg["seat_view"]
        assert view["figures"] == [] or all(f.get("room") is None for f in view["figures"])
        assert "Far room" not in json.dumps(msg)
        assert set(msg["tutorial"]) == {"phase", "index", "total", "row", "tip", "done"}
        assert "idle" not in json.dumps(msg["tutorial"]).lower()
        # the idle second rival (seat B) never appears among the figures or the hud
        assert not [f for f in view["figures"] if f.get("seat") == "B"]
        assert "opponent" not in msg["hud"].get("text", "").lower()


def test_client_cannot_complete_choose_or_read_a_step():
    m, _, _ = _room()
    now = TICK_S
    hostile = [
        {"type": "tutorial", "op": "complete"}, {"type": "tutorial", "op": "done", "step": 5},
        {"type": "tutorial", "op": "skip", "seat": "B"}, {"type": "tutorial", "step": 9},
        {"type": "tutorial", "completed": ["Run"]}, {"type": "keys", "keys": ["x"], "step": 3},
        {"type": "state", "tutorial": {"index": 9}}, {"type": "rematch"}, [], "x",
    ]
    for h in hostile:
        m.receive("A", json.dumps(h), now)
        m.advance(now)
        now += TICK_S
    assert m.lesson_view()["index"] == 1 and m.completed == []
    m.receive("B", json.dumps({"type": "tutorial", "op": "skip"}), now)   # not a seated client
    assert m.lesson_view()["index"] == 1


def test_idle_time_never_completes_a_step_and_run_does():
    m, _, _ = _room()
    _, now = _drive(m, 1, random.Random(0))
    for _ in range(600):
        now += TICK_S
        m.advance(now)
    assert m.completed == []
    m.receive("A", json.dumps({"type": "keys", "keys": ["right"]}), now)
    for _ in range(40):
        now += TICK_S
        m.advance(now)
    assert m.completed[:1] == [STEPS[0].row]


def test_rooms_are_known_halls_only():
    m, _, _ = _room()
    msgs, _ = _drive(m, 1500, random.Random(11))
    msgs = [x for x in msgs if x.get("type") == "state"]
    for msg in msgs:
        assert not re.search(r'"room":\s*[0-9]', json.dumps(msg["seat_view"]).replace('"room": "room-', ''))


def test_same_seed_same_keys_same_messages():
    a, _, _ = _room(5); b, _, _ = _room(5)
    ma, _ = _drive(a, 800, random.Random(2)); mb, _ = _drive(b, 800, random.Random(2))
    assert ma == mb


def test_tutorial_is_not_a_menu_mode():
    from agents import modes as shared
    assert "tutorial" not in shared.MODE_IDS
