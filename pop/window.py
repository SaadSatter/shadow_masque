"""The scrolling view window over the joined arena (T28, Saad #108 to #110).

The six rooms of pop/arena.py keep their own (room, row, col) addressing, their
layouts and their links. This module only places them on one world grid (a room is
10 columns x 3 rows, placed by following its left/right/up/down links) and defines
the one predicate every "can this seat see that cell" question uses:

    a cell is visible to a seat iff it lies inside the 10 x 3 window centred on that
    seat's own rival, clamped at the world edges (#110).

The window depends only on the seat's own rival's position, never on the other
rival, a guard, a rig or a disguise, so asking "is it in my window" reveals nothing
a seat could not see on screen. Nothing here reads hidden state, and the world's
size and layout never leave this module: callers get only the window's own tiles
and window-relative coordinates (pop/observation.py).
"""

from __future__ import annotations

from dataclasses import dataclass

from . import physics as P
from .physics import Cell, Geometry

VIEW_COLS, VIEW_ROWS = P.COLS, P.ROWS      # decision #110: one room's size


@dataclass(frozen=True)
class World:
    """Where each room sits on the world grid (decision #109: the 3x2 loop and the
    shaft keep their links, so both axes scroll)."""
    origins: tuple[tuple[int, tuple[int, int]], ...]     # room -> (world col, world row)
    width: int
    height: int

    def origin(self, room: int) -> tuple[int, int] | None:
        for r, o in self.origins:
            if r == room:
                return o
        return None

    def cell_at(self, gx: int, gy: int) -> Cell | None:
        for room, (ox, oy) in self.origins:
            if 0 <= gx - ox < P.COLS and 0 <= gy - oy < P.ROWS:
                return (room, gy - oy, gx - ox)
        return None

    def to_world(self, cell: Cell) -> tuple[int, int] | None:
        o = self.origin(cell[0])
        return None if o is None else (o[0] + cell[2], o[1] + cell[1])


def build_world(links: dict[int, tuple[int, int, int, int]]) -> World:
    """Place rooms by following links from the lowest room number. A link that
    would put two rooms on one spot is ignored; a room no link reaches is placed
    far to the right, so it is never inside another room's window."""
    placed: dict[int, tuple[int, int]] = {}
    for start in sorted(links):
        if start in placed:
            continue
        if placed:
            placed[start] = (max(x for x, _ in placed.values()) + 10 * P.COLS, 0)
        else:
            placed[start] = (0, 0)
        queue = [start]
        while queue:
            room = queue.pop(0)
            x, y = placed[room]
            left, right, up, down = links[room]
            for nxt, dx, dy in ((left, -P.COLS, 0), (right, P.COLS, 0),
                                (up, 0, -P.ROWS), (down, 0, P.ROWS)):
                if nxt and nxt in links and nxt not in placed \
                        and (x + dx, y + dy) not in placed.values():
                    placed[nxt] = (x + dx, y + dy)
                    queue.append(nxt)
    min_x = min(x for x, _ in placed.values())
    min_y = min(y for _, y in placed.values())
    origins = tuple(sorted((r, (x - min_x, y - min_y)) for r, (x, y) in placed.items()))
    return World(origins,
                 max(o[0] for _, o in origins) + P.COLS,
                 max(o[1] for _, o in origins) + P.ROWS)


@dataclass(frozen=True)
class View:
    """One seat's window: its top-left corner on the world grid."""
    world: World
    left: int
    top: int

    def contains(self, cell: object) -> bool:
        """Is `cell` (a (room, row, col)) inside this window? Anything that is not a
        real cell (a wall of the world, the void below) is not."""
        if not isinstance(cell, tuple):
            return False
        g = self.world.to_world(cell)
        return (g is not None and self.left <= g[0] < self.left + VIEW_COLS
                and self.top <= g[1] < self.top + VIEW_ROWS)

    def local(self, cell: Cell) -> tuple[int, int] | None:
        """(row, col) of `cell` inside the window, or None if it is outside."""
        if not self.contains(cell):
            return None
        gx, gy = self.world.to_world(cell)
        return (gy - self.top, gx - self.left)

    def tiles(self, geom: Geometry) -> list[str]:
        """The window's own tiles as 3 strings of 10. A spot with no room reads as wall."""
        rows = []
        for r in range(VIEW_ROWS):
            line = []
            for c in range(VIEW_COLS):
                cell = self.world.cell_at(self.left + c, self.top + r)
                line.append("#" if cell is None else geom.grid[cell[0]][cell[1]][cell[2]])
            rows.append("".join(line))
        return rows

    def edges(self) -> tuple[bool, bool]:
        """Whether the window could scroll further left or right: what a player
        sees as the screen's edge stopping."""
        return (self.left > 0, self.left + VIEW_COLS < self.world.width)

    def origin(self) -> dict:
        return {"left": self.left, "top": self.top}


def view_around(world: World, cell: Cell) -> View:
    """The window centred on `cell`, clamped at the world edges (decision #110).
    Even width: 4 columns to the left of the rival's column, 5 to its right."""
    gx, gy = world.to_world(cell) or (0, 0)
    left = max(0, min(gx - VIEW_COLS // 2 + 1, world.width - VIEW_COLS))
    top = max(0, min(gy - VIEW_ROWS // 2, world.height - VIEW_ROWS))
    return View(world, left, top)
