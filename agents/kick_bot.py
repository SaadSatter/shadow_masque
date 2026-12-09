"""Kicking scripted opponent, version 1 (TR3-KICKBOT, decision #291 with #290-RC4).

Why this file exists. TR-3 adds KICK and THROW to the learner's vocabulary (#291). A learner cannot
learn to meet a dive kick, or to use one, against opponents that never throw one, so the training pool
needs a scripted rival that flips and dive-kicks. This bot is for the TR-3 training pool only (never H7,
never a menu mode); it is selected by name (`agents/modes.py` EXTRA_RIVALS, `baseline-kick-v1`).

It is `baseline-weapon-spk4` (agents/lunge_aware.py, unchanged) plus two things in its executor:

  1. Flip at a rival in reach. In STRIKE, with a standing, kickable rival 2 to 4 cells ahead in my row
     and a clear landing, it flips (JUMP_x; RUN_JUMP_x for a rival 4 away) instead of walking up to
     lunge. R-V10 (RC4-DK, #289): the kick starts where the flip has got to, drops one cell ahead of
     that, never past the flip's landing, and hits the cell BEYOND its landing. So the cell it hits is
     start + 2 for an early press and landing + 1 for a late one.
  2. Press KICK in the air. The runner asks every 6 frames, so a 12-frame standing flip gives one
     chance (middle of the flip) and an 8-frame running flip two (early and late). At each chance it
     predicts which cell a kick pressed now would hit, from its own motion record (frame, frames, take-off
     cell, planned landing), and presses when that is the rival's cell (or, on the last chance, within
     one cell of it). `kick_log` records every press with its phase (early, mid, late third of the flip).

The prediction restates the published rule (VERSUS_SPEC R-V10: ease airborne from 20% to 85% of the
move, a running flip counts a quarter-length run-up). It is the bot's model, not an engine call. It
never presses at a body it can see is protected (knocked down: the kick is spent, R-V12) or at an armed
rival facing it in a high stance (blocked, R-V10). Everything else, including a throw when it holds a
sword and nothing to kick (WeaponExecutor), is spk4.

Hidden information. Nothing here imports the engine, the duel or the runner. It reads its own
observation and legal list only; a target is chosen by observed position, posture, stance and the
labelled `rival` kind, as in agents/macros.py. spk4 and the locked files never import this file.

    baseline-weapon-spk4 (agents/lunge_aware.py)  ->  baseline-kick-v1 (this file)
"""

from __future__ import annotations

from agents.baseline import COLS, SPIKES, Pose
from agents.lunge_aware import LungeAwareWeaponBaseline, LungeAwareWeaponExecutor
from agents.macros import MacroController, _facing
from pop.seats import WAIT

VERSION = "v1"
NAME = "baseline-kick-v1"
NAMES = (NAME,)
FLIPS = ("flipped", "jumped")
REACH_MIN, REACH_MAX = 2, 4          # cells ahead a flip is started at (a rival is seen within 4)
RUN_FLIGHT = 8                       # frames of a running flip (R-V22); a standing one is 12
EASE_FROM, EASE_SPAN = 0.2, 0.65     # R-V10: the drawn body is airborne from 20% of the move to 85%
# What each flip offers a bot that is asked every 6 frames (R-V22, R-V10): (action prefix, flight
# frames, flight cells, cells the take-off is ahead of where the input is queued, first and last move
# frame at which KICK is legal). A standing flip is airborne for its second half; a running flip runs
# 4 frames first (one cell) and is airborne throughout.
FLIP_KINDS = (("RUN_JUMP_", 8, 4, 1, 1, 8), ("JUMP_", 12, 3, 0, 7, 12))
PHASES = ("early", "mid", "late")


def phase_of(frame: int, frames: int) -> str:
    third = frame / max(1, frames)
    return "early" if third <= 1 / 3 else ("mid" if third <= 2 / 3 else "late")


def progress(frame: int, frames: int) -> float:
    """How far along its line the flip's body is after `frame` of `frames` (R-V10 ease)."""
    lead = frames // 4 if frames == RUN_FLIGHT else 0
    t = (frame + lead) / (frames + lead)
    return min(1.0, max(0.0, (t - EASE_FROM) / EASE_SPAN))


def hit_offset(frame: int, frames: int, span: int, body: int) -> int:
    """The cell (cells ahead of take-off) a KICK pressed at move frame `frame` would hit when the
    rival stands `body` cells ahead (R-V10, RC4-DK). The kick starts at the cell the flip's body has
    reached, passing over the rival's cell (a body is never a start cell), drops one cell on, never
    past the flip's landing, and stays at the start if that cell holds the rival; it hits the cell
    beyond. Checked against the engine in tests/test_tr3_kickbot.py."""
    reached = int(progress(frame, frames) * span + 0.5)
    start = 0
    for i in range(1, reached + 1):
        if i != body:
            start = i
    land = start + 1 if span - start >= 1 else start
    if land == body:
        land = start
    return land + 1


def plan_flips(dist: int, left: int, every: int = 6) -> list[tuple[str, str]]:
    """Flips that would hit a rival `dist` cells ahead of the cell the current move ends on, when
    `left` frames of that move remain: (action prefix, phase of the first press that hits). The
    k-th decision from now falls at flip frame k * every - left (less the 4-frame run of a running
    flip), and only decisions inside the window where KICK is legal can press. Pure: no observation."""
    out = []
    if not REACH_MIN <= dist <= REACH_MAX:
        return out
    for prefix, frames, span, ahead, first, last in FLIP_KINDS:
        body = dist - ahead
        if body < 1:
            continue
        lead = 4 if prefix == "RUN_JUMP_" else 0
        for k in (1, 2):
            f = k * every - left - lead
            if first <= f <= last and hit_offset(f, frames, span, body) == body:
                out.append((prefix, phase_of(f, frames)))
                break
    return out


class KickBaseline(LungeAwareWeaponBaseline):
    """The spk4 policy, unchanged: the flip and the kick are the executor's."""


class KickExecutor(LungeAwareWeaponExecutor):
    """spk4 executor that flips at a rival in reach and presses KICK in the air."""

    def reset(self) -> None:
        super().reset()
        self.kick_log: list[dict] = []       # one row per KICK pressed: phase, frame, distance
        self.flips = 0                       # flips started

    # --- in the air: press KICK when it would hit ---------------------------------------
    def step(self, obs: dict, legal: tuple) -> str:
        legal = tuple(legal)
        a = self._air(obs, legal)
        if a is not None:
            self.decisions += 1
            return a
        return super().step(obs, legal)

    def _air(self, obs: dict, legal: tuple) -> str | None:
        me = obs["me"]
        m = me.get("motion")
        if "KICK" not in legal or m is None or m["effect"] not in FLIPS or m.get("to") is None:
            return None
        want = _facing(me["facing"])
        span = (m["to"][1] - me["col"]) * want
        t = self._kickable(obs, me, want)
        if span < 1 or t is None:
            return WAIT                              # nothing to kick: ride the flip out
        d = (t["col"] - me["col"]) * want
        frame, frames = m["frame"], m["frames"]      # the engine reads the same frame count
        hit = hit_offset(frame, frames, span, d)
        last = frame + self.every >= frames          # no later decision falls inside this flip
        if hit == d or (last and abs(d - hit) <= 1 and d >= REACH_MIN):
            self.kick_log.append({"phase": phase_of(frame, frames), "frame": frame,
                                  "frames": frames, "dist": d, "hit": hit})
            return "KICK"
        return WAIT

    def _kickable(self, obs: dict, me: dict, want: int) -> dict | None:
        """The nearest standing rival (or suspect) ahead in my row that a kick can hurt."""
        best = None
        for f in obs["figures"]:
            ahead = (f["col"] - me["col"]) * want
            if f["row"] != me["row"] or ahead < 1 or not self._is_target(f):
                continue
            if f["posture"] != "standing" or self._blocks(f, me, want):
                continue
            if best is None or ahead < (best["col"] - me["col"]) * want:
                best = f
        return best

    def _is_target(self, f: dict) -> bool:
        if f["kind"] == "rival":
            return True
        return any(abs(f["row"] - r) <= 1 and abs(f["col"] - c) <= 2 for r, c in self.suspects)

    @staticmethod
    def _blocks(f: dict, me: dict, want: int) -> bool:
        """R-V10: an armed rival facing the kicker in a high stance blocks the kick."""
        return bool(f["armed"] and f["stance"] == "high" and _facing(f["facing"]) == -want)

    # --- on the ground: start a flip at a rival in reach ---------------------------------
    def _do_strike(self, ctx):
        t = self._suspected(ctx)
        if t is not None:
            a = self._flip_at(ctx, t)
            if a is not None:
                self.flips += 1
                self._struck = True
                return a
        return super()._do_strike(ctx)

    def _flip_at(self, ctx, t: dict) -> str | None:
        """Start a flip from where the current move ends (the input queued now begins then), at a
        rival that will be 2 to 4 cells ahead of that cell, if a kick pressed at one of the decisions
        that fall in the flight would hit it. Among the flips that would, take the one whose first such
        press is in the phase it is this flip's turn for (early, mid, late in turn)."""
        me, pose = ctx.me, ctx.pose
        want = pose.facing
        dist = (t["col"] - pose.col) * want
        if (me["disguised"] or me["posture"] != "standing" or t["row"] != pose.row
                or not REACH_MIN <= dist <= REACH_MAX
                or t["posture"] != "standing" or self._blocks(t, me, want)):
            return None
        lo, hi = sorted((pose.col, t["col"]))
        if any(ctx.obs["tiles"][pose.row][c] == "#" for c in range(lo + 1, hi)):
            return None
        m = me.get("motion")
        left = m["frames"] - m["frame"] if ctx.moving and m is not None else 0
        side = "RIGHT" if want > 0 else "LEFT"
        options = []
        for prefix, phase in plan_flips(dist, left, self.every):
            action = prefix + side
            if action not in ctx.legal:
                continue
            if self._lands_safely(ctx, pose, action, dist, want):
                options.append((phase, action))
        if not options:
            return None
        want_phase = PHASES[self.flips % len(PHASES)]
        for phase, action in options:
            if phase == want_phase:
                return action
        return options[0][1]


    @staticmethod
    def _lands_safely(ctx, pose: Pose, action: str, dist: int, want: int) -> bool:
        """The flip's own landing is on solid floor in my row. The room model counts the rival as a
        wall, so when the rival stands on the landing cell itself the floor is checked directly (the
        engine starts the kick before a body, R-V10)."""
        prefix, frames, span, ahead, _, _ = next(k for k in FLIP_KINDS if action.startswith(k[0]))
        if dist - ahead == span:
            col = pose.col + want * (ahead + span)
            return (0 <= col < COLS and ctx.view.supported(pose.row, col)
                    and ctx.view.tile(pose.row, col) != SPIKES)
        landing, _ = ctx.view.predict(pose, action)
        return isinstance(landing, Pose) and landing.row == pose.row


def make_kick_bot(name: str = NAME, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(KickBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = KickExecutor(decision_every)
    return ctrl


FACTORIES = {NAME: make_kick_bot}
