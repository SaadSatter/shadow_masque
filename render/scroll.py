"""Smooth scrolling for the view window (T28, decision #110). Display only.

A seat's observation carries the window as it is now (`obs["view"]`: its left and top
on the world grid, in cells). When the window moves by a cell the picture would jump a
whole cell; `Scroller` instead keeps what was drawn near its old spot and eases it to
its new one over a few frames. It reads nothing but the one seat's own `view` and
draws nothing but that window's own content, moved by less than one cell: the strip
the move uncovers stays the black background. It never sees the world.
"""

from __future__ import annotations

from .anim import COL_W, ROW_H

EASE = 0.5                  # share of the remaining distance kept each frame
SNAP = 0.5                  # px: below this the picture has arrived
LIMIT_X, LIMIT_Y = COL_W, ROW_H   # never more than one cell behind (a jump shows no ghost)
FIXED_LAYERS = ("back", "hud")    # the black background and the hearts do not scroll


class Scroller:
    """Per seat: remembers the last window origin and the pixels still to catch up."""

    def __init__(self) -> None:
        self._last: tuple[int, int] | None = None
        self._dx = 0.0
        self._dy = 0.0
        self._tick: int | None = None

    def reset(self) -> None:
        self._last, self._dx, self._dy, self._tick = None, 0.0, 0.0, None

    def offset(self, view: dict, tick: int | None = None) -> tuple[float, float]:
        """Pixels to shift this frame's picture by. `tick` names the displayed frame, so
        asking twice for the same frame (a payload built twice) gives the same answer."""
        if tick is not None and tick == self._tick:
            return (self._dx, self._dy)
        self._tick = tick
        now = (view["left"], view["top"])
        if self._last is not None:
            # The window moved right/down, so its content moved left/up on screen:
            # push it back the other way, then ease it home.
            self._dx += (now[0] - self._last[0]) * COL_W
            self._dy += (now[1] - self._last[1]) * ROW_H
        self._last = now
        self._dx = max(-LIMIT_X, min(LIMIT_X, self._dx)) * EASE
        self._dy = max(-LIMIT_Y, min(LIMIT_Y, self._dy)) * EASE
        if abs(self._dx) < SNAP:
            self._dx = 0.0
        if abs(self._dy) < SNAP:
            self._dy = 0.0
        return (self._dx, self._dy)


def shift_draws(draws: list[dict], dx: float, dy: float) -> list[dict]:
    """The draw list (render/draw_list.py) moved by (dx, dy) px, except the black
    background and the hud. Returns new dicts; the input is not changed. The page's
    canvas clips what moves past its edge."""
    from .draw_list import L
    fixed = {L[name] for name in FIXED_LAYERS}
    mx, my = round(dx), round(dy)
    if not (mx or my):
        return draws
    out = []
    for d in draws:
        if d["layer"] in fixed:
            out.append(d)
            continue
        d = dict(d)
        if "rect" in d:
            x, y, w, h = d["rect"]
            d["rect"] = [x + mx, y + my, w, h]
        elif "line" in d:
            x1, y1, x2, y2 = d["line"]
            d["line"] = [x1 + mx, y1 + my, x2 + mx, y2 + my]
        else:
            d["x"], d["y"] = d["x"] + mx, d["y"] + my
        out.append(d)
    return out
