"""The human screen's view: 11 x 3 cells, 5 columns either side of the own rival (PT-1R,
decisions #240 to #242). DISPLAY ONLY.

`observe()` (pop/versus.py) keeps its 10 x 3 window and the R-V43 figure-sight rule: that is
what the AI seat, the encoder and the wire's `seat_view` read, and it is byte-pinned. This
module builds the observation-shaped dict the three front ends DRAW from, after `observe()`
and beside it. It never edits `observe()`, mutates the duel, or reads the other seat's
observation. It reads the viewing seat's own rival cell for the viewport, and then asks
"is this cell on my screen?", the same question a player answers by looking.

Rules (design, R-V48):
* The viewport is `display_view_around`: columns gx-5 .. gx+5, rows as `view_around`, clamped
  at the world edges. It depends on the own rival's cell alone.
* A figure (other rival, guard) is drawn if its cell, or the cell its move in progress ends
  in, is in the viewport, so a flight entering or leaving the screen is drawn along its arc
  and is clipped by the screen edge. A disguised rival is observed exactly as a guard
  (R-V18, R-V25 mask), using the same `GUARD_MOTIONS` and `suspicious_rise` as `observe()`.
* Swords, this seat's own rigs and its guard meters follow the same viewport. The other
  seat's rigs and disguise flag are never read.
* Display coordinates may fall just outside 0..10 for a move that ends off screen; the
  renderer clips them. They stay inside this in-process dict and are never serialised.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from . import observation
from .physics import Cell, Geometry
from .versus import GUARD_MOTIONS, TASK, TICKS_PER_SECOND, Duel
from .window import VIEW_ROWS, View, World

DISPLAY_COLS = 11                   # decision #242
DISPLAY_LEFT = DISPLAY_COLS // 2    # 5 columns to the left (and 5 to the right)


@dataclass(frozen=True)
class DisplayView(View):
    """`window.View` with the display width: same methods, 11 columns."""

    def contains(self, cell: object) -> bool:
        if not isinstance(cell, tuple):
            return False
        g = self.world.to_world(cell)
        return (g is not None and self.left <= g[0] < self.left + DISPLAY_COLS
                and self.top <= g[1] < self.top + VIEW_ROWS)

    def tiles(self, geom: Geometry) -> list[str]:
        rows = []
        for r in range(VIEW_ROWS):
            line = []
            for c in range(DISPLAY_COLS):
                cell = self.world.cell_at(self.left + c, self.top + r)
                line.append("#" if cell is None else geom.grid[cell[0]][cell[1]][cell[2]])
            rows.append("".join(line))
        return rows

    def edges(self) -> tuple[bool, bool]:
        return (self.left > 0, self.left + DISPLAY_COLS < self.world.width)

    def at(self, cell: object) -> tuple[int, int] | None:
        """(row, col) relative to the viewport for any real cell, even one just outside it
        (a move's end); None for a non-cell. Drawing only."""
        g = self.world.to_world(cell) if isinstance(cell, tuple) else None
        return None if g is None else (g[1] - self.top, g[0] - self.left)


def display_view_around(world: World, cell: Cell) -> DisplayView:
    gx, gy = world.to_world(cell) or (0, 0)
    left = max(0, min(gx - DISPLAY_LEFT, world.width - DISPLAY_COLS))
    top = max(0, min(gy - VIEW_ROWS // 2, world.height - VIEW_ROWS))
    return DisplayView(world, left, top)


def _local(view: DisplayView, cell: object) -> list[int] | None:
    at = view.at(cell)
    return None if at is None else list(at)


def _on_screen(view: DisplayView, *cells: object) -> bool:
    return any(view.contains(c) for c in cells)


def _motion(m: dict | None, view: DisplayView, ahead: int = 0) -> dict | None:
    """`ahead`: post-terminal display ticks (RC4-THROW-r1): a move in progress keeps playing
    to its last frame; the rule engine is frozen and never runs these frames."""
    if m is None:
        return None
    out = {"effect": m["effect"], "frame": min(m["frames"], m["frame"] + ahead),
           "frames": m["frames"],
           "to": _local(view, m["to"]), "to_posture": m["posture"],
           "to_facing": "right" if m["facing"] > 0 else "left"}
    if m.get("flip"):
        # RC4-DK: a dive kick is drawn from where the flip it replaced had got to. The same
        # cells a viewer saw the flip cross; display only, never in observe().
        f = m["flip"]
        out["flip"] = {"from": _local(view, f["take_off"]), "to": _local(view, f["to"]),
                       "frame": f["frame"], "frames": f["frames"]}
    return out


IMPACT_TICKS = 2                    # a sword that met a body stays drawn there this long


def _death_age(duel: Duel, seat: str) -> int | None:
    """Display ticks since this rival died (frozen engine time plus the epilogue)."""
    at = duel.died_at.get(seat)
    if at is None or duel.epilogue == 0:        # play-time records keep their old keys (PT-1R gate)
        return None
    return duel.frames + duel.epilogue - at


def display_observation(duel: Duel, seat: str) -> dict:
    me = duel.rivals[seat]
    view = display_view_around(duel.world, me.kid.cell)
    obs = observation.build(me, None, duel.last_result[seat], view)
    obs["task"] = TASK
    obs["view"] = view.origin()
    obs["minutes_left"] = max(0, (duel.time_limit - duel.frames) // (TICKS_PER_SECOND * 60))
    obs["me"] = {**obs["kid"], "stance": me.stance, "armed": me.armed,
                 "disguised": me.disguised, "knocked_down_frames": me.knocked_down,
                 "motion": _motion(duel.motion(seat), view, duel.epilogue),
                 "traps_left": duel.traps_left[seat]}
    if (age := _death_age(duel, seat)) is not None:
        obs["me"]["death_age"] = age
    figures = []
    for other, r in duel.rivals.items():
        if other == seat:
            continue
        m = duel.motion(other)
        if not _on_screen(view, r.kid.cell, None if m is None else m["to"]):
            continue
        at = view.at(r.kid.cell)
        motion = _motion(m, view, duel.epilogue)
        # R-V18/R-V25: a disguised rival's moves outside a guard's repertoire are masked.
        if (r.disguised and motion is not None
                and (motion["effect"], motion["frames"]) not in GUARD_MOTIONS
                and not duel.suspicious_rise(other)):
            motion = None
        figures.append({"kind": "guard" if r.disguised else "rival",
                        "row": at[0], "col": at[1],
                        "facing": "right" if r.kid.facing > 0 else "left",
                        "posture": "knocked_down" if r.knocked_down else r.kid.posture,
                        "stance": r.stance, "armed": r.armed, "motion": motion,
                        **({"death_age": a} if (a := _death_age(duel, other)) is not None else {})})
    for g in duel.guards.values():
        gm = g.motion()
        if not _on_screen(view, g.cell, None if gm is None else gm["to"]):
            continue
        at = view.at(g.cell)
        figures.append({"kind": "guard", "row": at[0], "col": at[1],
                        "facing": "right" if g.facing > 0 else "left",
                        "posture": "downed" if g.downed else
                        "knocked_down" if g.knocked_down else "standing",
                        "stance": g.stance, "armed": g.armed, "motion": _motion(gm, view)})
    # Every field in the key, so a tie never falls back to insertion order (as observe()).
    obs["figures"] = sorted(figures, key=lambda f: (f["row"], f["col"], f["kind"],
                                                    json.dumps(f, sort_keys=True)))
    obs["swords"] = sorted(
        [{"row": at[0], "col": at[1], "flying": False}
         for c in duel.swords if view.contains(c) and (at := view.at(c)) is not None]
        + [{"row": at[0], "col": at[1], "flying": True}
           for f in duel.flying if view.contains(f["cell"]) and (at := view.at(f["cell"]))]
        # RC4-THROW-r1: the sword is seen reaching the body it hit (the engine consumed it on
        # that tick), so the heart loss and the death pose coincide with a drawn impact.
        + [{"row": at[0], "col": at[1], "flying": True}
           for i in duel.impacts
           if 0 <= duel.frames + duel.epilogue - i["frame"] < IMPACT_TICKS
           and view.contains(i["cell"]) and (at := view.at(i["cell"])) is not None],
        key=lambda s: (s["row"], s["col"], s["flying"]))
    obs["my_traps"] = sorted(
        ({"row": at[0], "col": at[1], "kind": kinds[seat]}
         for c, kinds in duel.rigs.items()
         if seat in kinds and view.contains(c) and (at := view.at(c)) is not None),
        key=lambda t: (t["row"], t["col"]))
    obs["suspicion"] = [{"row": at[0], "col": at[1], "level": lvl}
                        for (name, s), lvl in sorted(duel.suspicion.items())
                        if s == seat and lvl > 0 and not (g := duel.guards[name]).downed
                        and view.contains(g.cell) and (at := view.at(g.cell)) is not None]
    return obs
