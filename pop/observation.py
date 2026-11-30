"""What a player may see: the current room as a human sees it (GAME_SPEC §8).

Nothing here reads plate links, internal timer counts, other rooms, the
situation id, or whether a situation is held out.
"""

from __future__ import annotations

import hashlib

from . import physics as P
from .engine import Game
from .mechanics import GATE_MAX

OBSERVATION_KEYS = {"room", "tiles", "state", "edges", "kid", "minutes_left",
                    "actions_left", "last_result", "task"}
STATE_KEYS = {"gates", "exits", "spikes_sprung", "loose_shaking", "plates_pressed"}
KID_KEYS = {"row", "col", "facing", "posture", "hp", "max_hp"}
LEVEL1_KID_KEYS = KID_KEYS | {"sword"}
RESULT_KEYS = {"effect", "frames", "fell_rows", "hp_change"}


def room_label(situation_id: str, room: int) -> str:
    """Opaque, stable name for a room (stands in for recognizing it on screen)."""
    digest = hashlib.sha1(f"{situation_id}:{room}".encode()).hexdigest()[:6]
    return f"room-{digest}"


def build(game: Game, actions_left: int | None, last_result: dict | None,
          view=None) -> dict:
    """`view` (pop/window.py `View`, T28): the seat's scrolling window. Without it the
    seat sees its own room, as the single-player game and the midterm suite do. With
    it, `tiles`, the state lists and the kid's row and column are the window's own,
    window-relative; nothing outside it is read."""
    k = game.kid
    room = k.room
    if view is None:
        in_room = lambda cell: cell[0] == room  # noqa: E731
        rel = lambda c: (c[1], c[2])  # noqa: E731
        tiles = game.geom.rows(room)
        left, right, _up, _down = game.geom.links[room]
        left, right = bool(left), bool(right)
        kid_at = (k.row, k.col)
    else:
        in_room = view.contains
        rel = view.local
        tiles = view.tiles(game.geom)
        left, right = view.edges()
        kid_at = view.local(k.cell)
    gates = [{"row": rel(c)[0], "col": rel(c)[1], "open_pct": round(100 * g.pos / GATE_MAX),
              "bars": g.bars}
             for c, g in sorted(game.mech.gates.items()) if in_room(c)]
    exits = [{"row": rel(c)[0], "col": rel(c)[1], "open_pct": round(100 * e.pos / GATE_MAX),
              "open": e.open}
             for c, e in sorted(game.mech.exits.items()) if in_room(c)]
    kid = {"row": kid_at[0], "col": kid_at[1],
           "facing": "right" if k.facing > 0 else "left",
           "posture": k.posture, "hp": k.hp, "max_hp": k.max_hp}
    if game.rule("sword"):
        kid["sword"] = k.sword          # Level 1 only: shown on screen in the original
    return {
        "room": room_label(game.situation.id, room),
        "tiles": tiles,
        "state": {
            "gates": gates,
            "exits": exits,
            "spikes_sprung": [list(rel(c)) for c, t in sorted(game.mech.spikes.items())
                              if in_room(c) and t > 0],
            "loose_shaking": [list(rel(c)) for c in sorted(game.mech.loose) if in_room(c)],
            "plates_pressed": [list(rel(c)) for c, t in sorted(game.mech.plates.items())
                               if in_room(c) and t > 0],
        },
        # Up/down links are not shown: a pit looks the same whether or not a
        # room lies below it. In a window, `edges` says whether it could scroll that way.
        "edges": {"left": left, "right": right},
        "kid": kid,
        "minutes_left": max(0, (P.GAME_FRAMES - game.frames) // (12 * 60)),
        "actions_left": actions_left,
        "last_result": None if last_result is None else
        {key: last_result[key] for key in RESULT_KEYS},
        "task": game.situation.task,
    }
