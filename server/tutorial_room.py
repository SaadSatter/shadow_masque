"""The tutorial's practice room (TUT-1): our own layout and the stages the lessons start from.

It lives in `server/`, not `pop/`: it is scenario data and a `VersusEpisode` subclass, and the
frozen TR-3 evaluation protocol pins the last commit that touched `pop/` (tests/test_TR3_WIRE.py).

Layout data and scenario set-up only; it adds no rule. The room is played by the one
engine (`pop/versus.py`) through the same `step` and `tick` as a duel, so every move,
every key and every number is the duel's own. A stage places the player's rival, gives it a
sword drawn or none, lays a sword on the floor or downs a guard, exactly as an authored
situation would. Nothing here reads a clock or a random source (the engine owns its seeded
`random.Random`), and nothing here imports pygame.

    [1 Practice hall west] - [2 Practice hall east]        [9 far room: the idle second rival]

The two halls are a plain two-storey corridor: a ceiling, the floor the rival walks on (row 1)
and a second floor under it (row 2), so a rigged floor tile has a floor to fall to (R-V27).
No spikes, gates, loose tiles or pits: nothing in the room hurts the player. The second rival
the engine always holds waits in room 9, which no link reaches; it never acts and is never in
the player's view (the window and figure sight, R-V38 and R-V43).
"""

from __future__ import annotations

from dataclasses import dataclass

from pop.guards import Guard
from pop.situations import Cell, Situation
from pop.versus import TICKS_PER_SECOND, VersusEpisode

ROOMS: dict[int, tuple[str, str, str]] = {
    1: ("##########",
        "_t______t_",
        "__________"),
    2: ("##########",
        "_t______t_",
        "__________"),
    9: ("##########",           # the idle second rival's own room, never linked
        "__________",
        "__________"),
}
LINKS: dict[int, tuple[int, int, int, int]] = {
    1: (0, 2, 0, 0), 2: (1, 0, 0, 0), 9: (0, 0, 0, 0),
}
NAMES = {1: "Practice hall west", 2: "Practice hall east", 9: "Far room"}
IDLE_START = (9, 1, 5, -1)                 # room, row, col, facing
# A practice step may take as long as the player likes, so it has its own length (30 minutes),
# not the duel's 5 minutes (decision #5 is untouched: this episode is never a duel).
TUTORIAL_FRAMES = 30 * 60 * TICKS_PER_SECOND


@dataclass(frozen=True)
class Stage:
    """Where one lesson starts. `sword`: "sheathed", "drawn" (stance mid) or "none"."""
    start: tuple[int, int, int, int]
    sword: str = "sheathed"
    floor_swords: tuple[Cell, ...] = ()       # a dropped sword to pick up
    downed_guards: tuple[Cell, ...] = ()      # a guard already downed, its uniform on it


OPEN = Stage((1, 1, 4, +1))
ARMED = Stage((1, 1, 4, +1), sword="drawn")
PICKUP = Stage((1, 1, 3, +1), sword="none", floor_swords=((1, 1, 6),))
UNIFORM = Stage((1, 1, 4, +1), downed_guards=((1, 1, 5),))
RIG = Stage((2, 1, 3, +1))                    # the floor ahead is plain floor with floor below
RECAP = OPEN


def situation() -> Situation:
    return Situation(id="TUTORIAL", rooms=ROOMS, links=LINKS, start=OPEN.start,
                     max_actions=400, max_calls=400)


def _apply(duel, stage: Stage) -> None:
    """Set the stage up on a freshly made duel (before its first tick)."""
    r = duel.rivals["A"]
    if stage.sword == "drawn":
        r.sword, r.stance = "drawn", "mid"                # as `Rival._draw` leaves it (R-V02)
    elif stage.sword == "none":
        r.sword, r.stance = "none", None                  # unarmed, as after a throw or a disarm
    duel.swords.extend(stage.floor_swords)                # R-V07: a dropped sword lies on a cell
    for i, (room, row, col) in enumerate(stage.downed_guards):
        g = Guard.at_post(f"trainer{i}", (room, row, (col, col), -1))
        g.knock_out()                                     # downed for good, its uniform on it (R-V16)
        duel.guards[g.name] = g


class TutorialEpisode(VersusEpisode):
    """A `VersusEpisode` on the practice room. `set_stage` picks where the next `reset`
    starts; `reset` (which the page's rematch path calls) builds the stage again."""

    def __init__(self, stage: Stage = OPEN, seed: int = 0):
        self.stage = stage
        super().__init__(situation(), {"A": stage.start, "B": IDLE_START}, seed, TUTORIAL_FRAMES)

    def set_stage(self, stage: Stage) -> None:
        self.stage = stage
        self._starts = {"A": stage.start, "B": IDLE_START}

    def reset(self, seed: int) -> None:
        super().reset(seed)
        _apply(self._duel, self.stage)
