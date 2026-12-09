"""Poses for a versus seat's view (pure Python, no pygame).

Reads only one seat's observation (pop/versus.py `observe`): its own rival
(`me`) and the figures in its room, each with an optional `motion` (the move
in progress: effect, frames done, length, planned end if in this room). A
move is shown with the same clips as single-player play (render/anim.py
`clip`), built once for the whole move and indexed by its progress, so the
picture keeps up with the duel's real-time ticks.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from pop import physics as P

from .anim import COL_W, ROW_H, AnimState, Pose, Step, clip, idle_pose, stand_point


@dataclass(frozen=True)
class Sprite:
    """A swordplay frame drawn straight from one of our strips (no original frame
    number exists for it): strip name, frame index, feet point, facing."""
    strip: str
    index: int
    x: float
    y: float
    facing: int
    spin: float = 0.0              # degrees, as Pose.spin (a kick unwinding the flip's turn)


# T19 (Saad, 2026-11-24, item 3): rigging a trap, picking up a dropped sword and taking
# a uniform are all the same kneel (the rival's `crouch` strip). Before T19 `kneeled`
# had no picture of its own and the other two used the `take` strip.
KNEEL = "crouch"
COMBAT_STRIPS = {"lunge": None, "throw": "throw", "dive_kick": "dive_kick",
                 "sweep": "sweep", "took_sword": KNEEL, "took_uniform": KNEEL,
                 "kneeled": KNEEL, "drew": "stance_mid"}


def _dir(facing: str) -> str:
    return "RIGHT" if facing == "right" else "LEFT"


def action_for(motion: dict, posture: str, facing: str) -> str:
    """The input that produces this move (anim.clip branches on action and effect)."""
    e, n = motion["effect"], motion["frames"]
    d = _dir(facing)
    if e == "turned":
        return _dir(motion["to_facing"])
    if e == "moved":
        return "STEP_" + d if n == P.STEP else d
    if e in ("jumped", "flipped"):
        return "JUMP_" + d
    if e in ("bumped", "edge"):
        return "JUMP_" + d if n == P.JUMP_IN_PLACE else d
    if e in ("climbed", "won"):
        return "UP"
    if e in ("hanging", "drank", "took_sword", "dropped"):
        return "DOWN"
    if e == "none":
        return "DOWN" if n == P.CROUCH else "UP"
    return "WAIT"


def _kid(view: dict) -> dict:
    return {"row": view["row"], "col": view["col"], "facing": view["facing"],
            "posture": view["posture"]}


def _strip_index(frame: int, frames: int, n: int) -> int:
    return max(0, min(n - 1, (max(1, frame) - 1) * n // max(1, frames)))


# RC4-DK (#288, #289): the dive kick's art slot. The strip is `assets/generated/rival/dive_kick.png`;
# the new PixelLab strip is 4 frames, one per kick tick (docs/final/RC4_DK_ART_SPEC.md), so it
# drops in with no code change. Until it lands the old 6-frame strip is in the slot and four of its
# frames are shown, in order, none repeated (the tuck, the two leg-out frames, the recoil).
DIVE_KICK_STRIP = "dive_kick"
OLD_DIVE_KICK_FRAMES = (1, 2, 3, 4)


def kick_strip_index(frame: int, frames: int, n: int) -> int:
    """Strip frame for kick tick `frame` of `frames`: one art frame per tick when the strip has
    exactly one per tick; otherwise (the placeholder strip) the first `frames` frames of
    OLD_DIVE_KICK_FRAMES, never skipping or repeating one."""
    k = max(1, min(frames, frame)) - 1
    if n == frames:
        return k
    if frames == len(OLD_DIVE_KICK_FRAMES) and n > max(OLD_DIVE_KICK_FRAMES):
        return OLD_DIVE_KICK_FRAMES[k]
    return max(0, min(n - 1, k * n // max(1, frames)))


def _origin(cache: dict | None) -> tuple[int, int]:
    """The seat's window origin (cells) the caller last drew with; (0, 0) if unknown."""
    return (cache or {}).get("origin") or (0, 0)


def set_origin(cache: dict | None, obs: dict) -> None:
    """Tell the pose memo which window the figures are about to be drawn in (obs["view"]), so a
    pose remembered in one window can be placed in the next (RC4-DK: the seat's window
    recentres when a dive kick starts from further along the flip)."""
    if cache is not None and obs.get("view"):
        cache["origin"] = (obs["view"]["left"], obs["view"]["top"])


def _world(cache: dict | None, x: float, y: float) -> tuple[float, float]:
    ox, oy = _origin(cache)
    return x + ox * COL_W, y + oy * ROW_H


def _local(cache: dict | None, x: float, y: float) -> tuple[float, float]:
    ox, oy = _origin(cache)
    return x - ox * COL_W, y - oy * ROW_H


def _kick_start(view: dict, m: dict, cache: dict | None, key: object,
                land: tuple[float, float]) -> tuple[float, float, float]:
    """Where the kick's drawn body starts and how far the flip had turned: the last flip pose
    this figure was drawn at (RC4-DK, no snap), kept in the pose cache in world pixels because
    the seat's window recentres on the kick's start cell. Falls back to the engine's start cell
    a little above the floor when there is no flip behind it (a figure first seen kicking)."""
    mem = cache.setdefault("mem", {}) if cache is not None else {}
    sx, sy = stand_point(view["row"], view["col"])
    if m["frame"] <= 1 or ("kick0", key) not in mem:
        flip = mem.get(("flip", key))
        if flip is not None:
            fx, fy = _local(cache, flip[0], flip[1])
            if abs(fx - sx) <= 2.2 * COL_W and abs(fy - sy) <= 60:
                start = (*_world(cache, fx, fy), flip[2])
                if cache is not None:
                    mem[("kick0", key)] = (tuple(m["to"] or ()), *start)
                return fx, fy, flip[2]
        return sx, sy - 14, 0.0
    to, wx, wy, spin = mem[("kick0", key)]
    x, y = _local(cache, wx, wy)
    return x, y, spin


def _dive(view: dict, m: dict, cache: dict | None, key: object,
          here: tuple[float, float]) -> tuple[float, float, float]:
    """The dive kick's point and spin on tick `m["frame"]`: a straight diagonal from where the
    flip was drawn to the landing cell's feet, arriving on the last tick, with the flip's turn
    finishing by the second (RC4-DK, R-V10)."""
    lx, ly = stand_point(*m["to"])
    x0, y0, spin0 = _kick_start(view, m, cache, key, here)
    t = min(1.0, m["frame"] / max(1, m["frames"]))
    spin0 %= 360.0
    spin = spin0 + (360.0 - spin0) * min(1.0, 2 * t)
    return x0 + (lx - x0) * t, y0 + (ly - y0) * t, spin


def sprite(view: dict, counts: dict[str, int], cache: dict | None = None,
           key: object = None) -> Sprite | None:
    """A swordplay picture for `view`, or None when an ordinary pose applies.
    counts: frames per rival strip (sprites.json)."""
    f = 1 if view["facing"] == "right" else -1
    x, y = stand_point(view["row"], view["col"])
    if view["posture"] == "knocked_down" or view.get("knocked_down_frames"):
        return Sprite("death", 6, x, y, f)                       # lying on the floor
    m = view.get("motion")
    if m and m["effect"] in COMBAT_STRIPS:
        strip = COMBAT_STRIPS[m["effect"]] or f"lunge_{view.get('stance') or 'mid'}"
        i = _strip_index(m["frame"], m["frames"], counts[strip])
        if m["effect"] == "dive_kick":
            i = kick_strip_index(m["frame"], m["frames"], counts[strip])
            if m["to"] is not None:
                x, y, spin = _dive(view, m, cache, key, (x, y))
                return Sprite(strip, i, x, y, f, spin)
        return Sprite(strip, i, x, y, f)
    if not m and view.get("armed") and view["posture"] == "standing" and view.get("stance"):
        return Sprite(f"stance_{view['stance']}", 0, x, y, f)
    return None


def pose(view: dict, room: str, cache: dict | None = None, key: object = None) -> Pose:
    """This frame's pose for `view` (obs["me"] or one of obs["figures"]).
    cache/key: optional memo so a move's clip is built once. PT-1R: a move that ends off
    screen has its `to` in the display observation, so it is drawn along its whole arc and
    the picture's own edge clips it (no extrapolation, no sight cut-off)."""
    m = view.get("motion")
    if not m or m["frames"] <= 0 or m["effect"] in COMBAT_STRIPS or m["effect"] == "sheathed":
        return idle_pose(_kid(view))
    before = _kid(view)
    after = dict(before)
    if m["to"] is not None:
        after["row"], after["col"] = m["to"]
    elif m["effect"] == "moved":                       # leaving the room: run off the edge
        after["col"] = view["col"] + (1 if view["facing"] == "right" else -1)
    after["posture"] = m["to_posture"] if m["to_posture"] != "won" else "standing"
    after["facing"] = m["to_facing"]
    action = action_for(m, view["posture"], view["facing"])
    sig = (key, view["row"], view["col"], view["facing"], view["posture"],
           m["effect"], m["frames"], tuple(m["to"] or ()), m["to_facing"])
    poses = cache.get(sig) if cache is not None else None
    if poses is None:
        # A running jump's flight leaves the floor at once (pop/engine.py: depart 0),
        # but the clip is the standing jump's, which stays down for its first 20%:
        # build it that much longer and drop the grounded lead-in (review 2026-11-18).
        running = m["effect"] == "flipped" and m["frames"] == P.RUN_JUMP_FLIGHT
        lead = m["frames"] // 4 if running else 0
        step = Step(action=action, before=before, after=after, before_room=room,
                    after_room=room, effect=m["effect"], frames=m["frames"] + lead)
        poses = clip(step, AnimState())
        if m["effect"] == "flipped":
            poses = flip(poses)
        poses = poses[lead:]
        if cache is not None:
            if len(cache) > 64:                      # keep the origin and the flip memory
                for k in [k for k in cache if k not in ("origin", "mem")]:
                    del cache[k]
            cache[sig] = poses
    p = poses[max(0, min(len(poses), m["frame"]) - 1)]
    if cache is not None and m["effect"] == "flipped":
        # RC4-DK: where the flip was last drawn, for a dive kick to start from.
        cache.setdefault("mem", {})[("flip", key)] = (*_world(cache, p.x, p.y), p.spin)
    return p


FLIP_LIFT = 22          # px the flip's arc rises above an ordinary jump: over a head


def flip(poses: list[Pose]) -> list[Pose]:
    """A jump turned into one forward somersault over someone (R-V22): the same
    clip and ends, a higher arc, and one full turn while airborne. The airborne
    part follows the standing jump's ease in render/anim.py (take-off at 20%,
    landing at 85%)."""
    out = []
    k = len(poses)
    for i, p in enumerate(poses):
        u = min(1.0, max(0.0, ((i + 1) / k - 0.2) / 0.65))
        lift = 0.0 if u in (0.0, 1.0) else FLIP_LIFT * math.sin(math.pi * u)
        out.append(replace(p, y=p.y - lift, spin=360.0 * u))
    return out


GUARD_LOOK = ("lunge", "drew", "sheathed", "turned")       # guard-only clips


def guard_sprite(view: dict, counts: dict[str, int]) -> Sprite | None:
    """A guard figure (or anything observed as one) drawn from the guard strips:
    patrol walking (a careful step's pace), turning, drawing, the three stances,
    lunges at the stance's height, knocked down and downed. Returns None for
    any other move (running, jumping, climbing, hanging, falling): the caller
    draws those with `pose` and the guard's movement strips, as for a rival."""
    f = 1 if view["facing"] == "right" else -1
    x, y = stand_point(view["row"], view["col"])
    if view["posture"] == "downed":
        return Sprite("downed", counts["downed"] - 1, x, y, f)
    if view["posture"] == "knocked_down":
        return Sprite("downed", min(3, counts["downed"] - 1), x, y, f)
    if view["posture"] in ("hanging", "falling"):
        return None
    m = view.get("motion")
    if m:
        if m["effect"] == "lunge":
            strip = f"lunge_{view.get('stance') or 'mid'}"
            return Sprite(strip, _strip_index(m["frame"], m["frames"], counts[strip]), x, y, f)
        if m["effect"] == "moved" and m["frames"] == P.STEP:
            if m["to"] is not None:
                tx, ty = stand_point(*m["to"])
                t = min(1.0, m["frame"] / max(1, m["frames"]))
                x, y = x + (tx - x) * t, y + (ty - y) * t
            return Sprite("walk", _strip_index(m["frame"], m["frames"], counts["walk"]), x, y, f)
        if m["effect"] == "drew":
            return Sprite("stance_mid", 0, x, y, f)
        if m["effect"] not in GUARD_LOOK:
            return None                                   # run, jump, climb...: like a rival
    if view.get("armed") and view.get("stance"):
        return Sprite(f"stance_{view['stance']}", 0, x, y, f)
    return Sprite("stand", 0, x, y, f)
