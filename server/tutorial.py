"""The tutorial room (TUT-1): a solo guided practice room on the online server.

Saad, 2026-12-15: web only; step by step; a step advances only when the player actually does
the move; one step for every row of `CONTROLS` (web/keys.js); a short rules recap at the end.

How it stays the same game:

* One `TutorialEpisode` (server/tutorial_room.py) is the only `GameState` of the room, held by the
  server. The player's keys go through the same path as a duel's (`Match._tick`, then
  `WebGame.tick`, `web/bridge.py` `KEY_MAP`, `seat_input`), into the same `engine.step`.
  There is no tutorial physics and no tutorial-only move.
* A step is completed on the server only, from two things the engine already reports: the move
  it started for the player's own seat on the last tick (`VersusEpisode.started_move`) and that
  seat's own observation (`observe("A")`: sword, stance, disguise, own traps). A client message
  can never complete, choose or reveal a step; it can only press keys, or ask to skip or go
  back one step (`{"type": "tutorial", "op": "skip" | "back"}`). The page does not send these
  yet: two pinned tests (tests/test_online_web.py, tests/test_t25_online_polish.py) allow the
  page only the message types join, keys and rematch, and amending them needs Saad's approval
  (see reports/TUT-1-tech-lead.md). The page's Exit button is its only way out of a lesson.
* The client gets its own seat's payload and a fixed lesson view (`lesson_view`): step number,
  the control's name (a row of `CONTROLS`, whose keys the page looks up itself), a fixed tip
  and a done flag. No lesson text is built from game state, so it cannot leak any.

A step starts from a stage (server/tutorial_room.py) built again each time, so a lesson never depends
on what the last one left behind (a thrown sword, a spent trap). When a step is done the
player sees "Done" for `CELEBRATE_TICKS` and the next stage is set up with every key released
(a key still held must be pressed again, so one press never completes two lessons).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Callable

from . import tutorial_room as room
from web.bridge import WebGame, to_seat_keys
from render import draw_list

from .match import MAX_MESSAGE_CHARS, Match

CELEBRATE_TICKS = 18            # 1.5 s of "Done" before the next lesson
OPS = ("skip", "back")          # all a client may ask besides pressing keys

Detector = Callable[[str | None, dict], bool]       # (move started this tick, own observation)


def started(*names: str) -> Detector:
    return lambda move, obs: move in names


def own(field: str, want) -> Detector:
    return lambda move, obs: obs["me"][field] == want


def rigged(move, obs) -> bool:
    return bool(obs["my_traps"])


@dataclass(frozen=True)
class Step:
    id: str
    row: str                    # the `name` of a CONTROLS row (web/keys.js), exactly
    tip: str                    # fixed text, never built from game state
    stage: room.Stage
    detect: Detector


# The order teaches in the order a player needs it (a flip before a dive kick, a draw before a
# lunge); every CONTROLS row appears once (tests/test_tut1_tutorial.py).
STEPS: tuple[Step, ...] = (
    Step("run", "Run", "Hold a direction to run. Try either way.",
         room.OPEN, started("LEFT", "RIGHT")),
    Step("careful_step", "Careful step",
         "Hold the careful-step key with a direction. It is slower and never walks off a ledge.",
         room.OPEN, started("STEP_LEFT", "STEP_RIGHT")),
    Step("hop", "Hop (straight up)",
         "With your sword sheathed, press up to hop straight up.",
         room.OPEN, started("UP")),
    Step("flip", "Flip (standing jump)",
         "Hold a direction and up together for a standing flip.",
         room.OPEN, started("JUMP_LEFT", "JUMP_RIGHT", "_HOP_FLIP_LEFT", "_HOP_FLIP_RIGHT")),
    Step("running_flip", "Running flip",
         "Run, then press up, or hold careful-step with a direction and up, for a long flip.",
         room.OPEN, started("RUN_JUMP_LEFT", "RUN_JUMP_RIGHT")),
    Step("dive_kick", "Dive kick",
         "Start a flip, then press attack while you are still in the air.",
         room.OPEN, started("KICK")),
    Step("kneel", "Kneel / crouch",
         "With your sword sheathed, press down to kneel.",
         room.OPEN, started("DOWN")),
    Step("sweep", "Sweep",
         "Hold attack and down together to sweep low.",
         room.OPEN, started("SWEEP")),
    Step("draw", "Draw sword",
         "Draw your sword.",
         room.OPEN, own("armed", True)),
    Step("lunge", "Lunge",
         "Your sword is drawn. Press attack to lunge.",
         room.ARMED, started("LUNGE")),
    Step("block_up", "Block: raise stance (sword drawn)",
         "Your sword is drawn at a middle stance. Press up to raise it to high.",
         room.ARMED, own("stance", "high")),
    Step("block_down", "Block: lower stance (sword drawn)",
         "Your sword is drawn at a middle stance. Press down to lower it to low.",
         room.ARMED, own("stance", "low")),
    Step("throw", "Throw sword",
         "Hold attack and up together to throw your sword. You are unarmed afterwards.",
         room.ARMED, started("THROW")),
    Step("pickup", "Pick up a dropped sword",
         "A sword lies on the floor ahead. Walk onto it, then press down to kneel and pick it up.",
         room.PICKUP, own("armed", True)),
    Step("sheathe", "Sheathe sword",
         "Your sword is drawn. Press the draw key again to put it away.",
         room.ARMED, own("armed", False)),
    Step("take_uniform", "Take a uniform",
         "A guard lies downed in front of you. Press the take key to put on its uniform.",
         room.UNIFORM, own("disguised", True)),
    Step("rig_trap", "Rig a trap",
         "Press the trap key to rig the floor ahead of you. You have four traps, and a trap can hurt you too.",
         room.RIG, rigged),
)
RECAP_TIP = "Free practice. Try anything again, and read the recap, then press Finish."


PRACTICE_TASK = ("Practice: learn the controls, one lesson at a time. "
                 "There is no rival and no clock.")


class TutorialGame(WebGame):
    """`WebGame` whose payload has no second rival: no opponent hearts and no clock."""

    def _seat_payload(self, seat: str) -> dict:
        from pop.display_view import display_observation
        obs = self.episode.observe(seat)
        shown = display_observation(self.episode._duel, seat)
        other = "B" if seat == "A" else "A"
        p = draw_list.seat_payload(obs, draw_list.COLOURS[seat], draw_list.COLOURS[other],
                                   self.display_tick, self.art, self._caches[seat],
                                   self._scrollers[seat], display=shown)
        me = obs["me"]
        sword = f"sword drawn ({me['stance']})" if me["armed"] else "sword not drawn"
        parts = [f"hearts {me['hp']}/{me['max_hp']}", sword]
        if me["disguised"]:
            parts.append("in a guard's uniform")
        p["hud"] = {**p["hud"], "text": " · ".join(parts)}
        p["outcome"] = self._outcome(seat)
        # Practice room: no duel sentence and no duel clock on the wire.
        sv = dict(p["seat_view"])
        sv["task"] = PRACTICE_TASK
        sv.pop("minutes_left", None)
        p["seat_view"] = sv
        return p


class TutorialMatch(Match):
    """One player, one seat, no rival: a `Match` whose lessons ride on its ticks."""

    solo = True                 # a room with nobody to wait for (server/rooms.py)

    def __init__(self, seed: int = 0, **kw):
        kw.pop("rival", None)
        # A practice room is never a recorded duel: no trace, no playtest log.
        kw["on_finish"], kw["telemetry"] = None, None
        self._step = 0
        self._celebrate = 0
        self.completed: list[str] = []
        super().__init__(seed=seed, rival=None, **kw)

    @property
    def human_seats(self) -> tuple[str, ...]:
        return ("A",)

    # --- construction ---------------------------------------------------------
    def _new_game(self) -> WebGame:
        self._step, self._celebrate, self.completed = 0, 0, []
        ep = room.TutorialEpisode(STEPS[0].stage, self.seed)
        # Seat B is the engine's idle second rival; local two-player keeps A on its own key set.
        return TutorialGame(mode="local_two_players", seed=self.seed, episode=ep)

    # --- the lesson ---------------------------------------------------------------
    def _current(self) -> Step | None:
        return STEPS[self._step] if self._step < len(STEPS) else None

    def lesson_view(self) -> dict:
        """What the client may know about the lesson: fixed text and numbers only."""
        step = self._current()
        return {"phase": "practice" if step is not None else "recap",
                "index": self._step + 1, "total": len(STEPS),
                "row": step.row if step is not None else None,
                "tip": step.tip if step is not None else RECAP_TIP,
                "done": self._celebrate > 0}

    def _stage_now(self) -> None:
        """Build the current step's stage again, every key released."""
        step = self._current()
        self.episode.set_stage(step.stage if step is not None else room.RECAP)
        self.game.rematch()
        self.held = {s: set() for s in self.held}

    def _go(self, step: int) -> None:
        self._step = max(0, min(len(STEPS), step))
        self._celebrate = 0
        self._stage_now()
        self._push_state("A")

    def _after_tick(self) -> None:
        if self._celebrate > 0:
            self._celebrate -= 1
            if self._celebrate == 0:
                self._go(self._step + 1)
            return
        step = self._current()
        if step is None:
            return
        move = self.episode.started_move("A")
        if step.detect(None if move is None else str(move), self.episode.observe("A")):
            self.completed.append(step.row)
            self._celebrate = CELEBRATE_TICKS
            self._push_state("A")                 # the page shows "Done" at once

    # --- the clock ------------------------------------------------------------------
    def _tick(self) -> None:
        if self.episode.outcome()["status"] == "terminal":
            self._stage_now()                     # a fall or the length limit: start the step again
            self._push_state("A")
            return
        super()._tick()
        self._after_tick()

    # --- what a client sends ---------------------------------------------------------
    def receive(self, seat: str, raw: object, now: float) -> None:
        if seat in self.tokens and isinstance(raw, str) and len(raw) <= MAX_MESSAGE_CHARS:
            try:
                msg = json.loads(raw)
            except ValueError:
                return
            if isinstance(msg, dict) and msg.get("type") == "tutorial":
                self._now = now
                if msg.get("seat", seat) == seat and msg.get("op") in OPS:
                    self._go(self._step + (1 if msg["op"] == "skip" else -1))
                return
        super().receive(seat, raw, now)

    # --- what a client receives --------------------------------------------------------
    def _state_message(self, seat: str, payload: dict) -> dict:
        msg = super()._state_message(seat, payload)
        msg["tutorial"] = self.lesson_view()
        return msg
