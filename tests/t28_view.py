"""T28-QA: helper for tests that used room-relative observation coordinates (#159).

Since T28 an observation is window-relative: rows and columns index the seat's 10 x 3
window. `local(obs, cell)` maps an engine cell `(room, row, col)` into the window the
observation was built for, using only `obs["view"]` and the arena's fixed room placement
(a test may know the layout; a seat may not).
"""

from __future__ import annotations

from pop import arena
from pop.window import build_world

WORLD = build_world(arena.LINKS)


def world(cell):
    return WORLD.to_world(cell)


def local(obs, cell):
    """(row, col) of the engine cell in `obs`'s window, or None if it is outside."""
    gx, gy = WORLD.to_world(cell)
    r, c = gy - obs["view"]["top"], gx - obs["view"]["left"]
    return (r, c) if 0 <= r < 3 and 0 <= c < 10 else None


def room_col(ep, seat="A"):
    """The seat's column within its own room, recovered from its window-relative
    observation (`view.left + me.col`) and the room's placement. Replaces tests that
    compared `obs["me"]["col"]` with a room column before T28 (#159)."""
    obs = ep.observe(seat)
    room = ep._duel.rivals[seat].kid.room
    return obs["view"]["left"] + obs["me"]["col"] - WORLD.origin(room)[0]


def room_row(ep, seat="A"):
    obs = ep.observe(seat)
    room = ep._duel.rivals[seat].kid.room
    return obs["view"]["top"] + obs["me"]["row"] - WORLD.origin(room)[1]


def _frame(ep, seat):
    """Offsets that turn a window cell of `seat`'s observation into a cell of the room the
    seat's own rival stands in (columns may fall outside 0..9 for a neighbouring room)."""
    obs = ep.observe(seat)
    ox, oy = WORLD.origin(ep._duel.rivals[seat].kid.room)
    return obs, obs["view"]["left"] - ox, obs["view"]["top"] - oy


def room_figures(ep, seat="A"):
    """`obs["figures"]` with row, col and motion.to in the observer's own room frame."""
    obs, dx, dy = _frame(ep, seat)
    out = []
    for f in obs["figures"]:
        f = dict(f, row=f["row"] + dy, col=f["col"] + dx)
        if f["motion"] and f["motion"]["to"] is not None:
            f["motion"] = dict(f["motion"], to=[f["motion"]["to"][0] + dy, f["motion"]["to"][1] + dx])
        out.append(f)
    return out


def room_me(ep, seat="A"):
    """`obs["me"]` with `row`, `col` and `motion.to` in the seat's room frame, as every
    observation read before T28 (#159). Everything else in `me` is unchanged."""
    obs, dx, dy = _frame(ep, seat)
    me = dict(obs["me"])
    me["row"], me["col"] = me["row"] + dy, me["col"] + dx
    if me["motion"] and me["motion"]["to"] is not None:
        to = me["motion"]["to"]
        me["motion"] = dict(me["motion"], to=[to[0] + dy, to[1] + dx])
    return me


def room_traps(ep, seat="A"):
    """`obs["my_traps"]` with row and col in the seat's own room frame (pre-T28 reading)."""
    obs, dx, dy = _frame(ep, seat)
    return [dict(t, row=t["row"] + dy, col=t["col"] + dx) for t in obs["my_traps"]]


def room_swords(ep, seat="A"):
    """`obs["swords"]` with row and col in the seat's own room frame."""
    obs, dx, dy = _frame(ep, seat)
    return [dict(s, row=s["row"] + dy, col=s["col"] + dx) for s in obs["swords"]]
