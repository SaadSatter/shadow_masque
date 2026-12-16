"""Close distance along visible routes when fencing stalls."""

from __future__ import annotations

from collections import Counter
from dataclasses import replace

from agents.baseline import Pose
from agents.macros import plan_path
from agents.spike_aware import SpikeAwareFieldView
from sm_tactics import TacticalPursuit, combat_options


class PursuitView(SpikeAwareFieldView):
    def predict(self, pose, action):
        if action.startswith("JUMP_"):
            pose = replace(pose, facing=-1 if action.endswith("LEFT") else 1)
        return super().predict(pose, action)


def visible_rival(obs):
    return next((f for f in obs["figures"] if f["kind"] == "rival"
                 and f["posture"] in ("standing", "knocked_down")), None)


class PressurePursuit(TacticalPursuit):
    """Use fencing in reach and route around the obstacle during a standoff."""

    def __init__(self, controller, actor, *, throw_actor=None, break_loops=True):
        self.break_loops = break_loops
        super().__init__(controller, actor, throw_actor=throw_actor)

    def reset_memory(self):
        super().reset_memory()
        self.engagement = 0
        self.previous_hp = None
        self.position = None
        self.stationary = 0
        self.attempts_here = Counter()

    def _combat(self, obs, legal, idle):
        me, rival = obs["me"], visible_rival(obs)
        if rival is None or (self.previous_hp is not None and self.previous_hp != me["hp"]):
            self.engagement = 0
        elif idle:
            self.engagement += 1
        window = obs["view"]
        position = (window["top"] + me["row"], window["left"] + me["col"])
        if (position != self.position or rival is None or self.previous_hp != me["hp"]):
            self.stationary = 0
            self.attempts_here.clear()
        elif idle:
            self.stationary += 1
        self.position = position
        self.previous_hp = me["hp"]
        if idle and rival is not None and not self.recover and self.engagement >= 8:
            adjacent = rival["row"] == me["row"] and abs(rival["col"] - me["col"]) <= 1
            options = combat_options(obs, legal, idle)
            if not adjacent:
                route = self._close_gap(obs, legal, rival)
                blocked = options is None or (options[1][1] is None and options[1][-1] is None)
                sprint = route in ("JUMP_LEFT", "JUMP_RIGHT") and (
                    options is None or options[1][-1] is None or not options[0][16]
                )
                if route is not None and (blocked or sprint):
                    return route
        return super()._combat(obs, legal, idle)

    def _combat_choices(self, obs, legal, features, allowed):
        if not self.break_loops or self.stationary < 6:
            return features, allowed
        choices = list(allowed)
        me, rival = obs["me"], visible_rival(obs)
        delta = rival["col"] - me["col"]
        facing = 1 if delta > 0 else -1
        jump = "JUMP_RIGHT" if facing > 0 else "JUMP_LEFT"
        if abs(delta) == 2 and jump in legal:
            view = PursuitView(obs, shy=False)
            destination, _ = view.predict(Pose(me["row"], me["col"], facing), jump)
            if (isinstance(destination, Pose) and destination.row == me["row"]
                    and destination.col == rival["col"] + facing
                    and view.tile(destination.row, destination.col) != "L"):
                choices[1] = jump
                self.attempts_here[1] = min(self.attempts_here[1], 2)

        proactive = [i for i in (1, 3, 4, 5, 6, 7) if choices[i] is not None]
        if proactive:
            # On repeated poses, spend the next decision on the least tried
            # ways to gain a hit or change the spacing.
            floor = min(self.attempts_here[i] for i in proactive)
            for i, action in enumerate(choices):
                if action is not None and (i not in proactive or self.attempts_here[i] > floor + 1):
                    choices[i] = None
        return features[:-len(choices)] + [float(a is not None) for a in choices], tuple(choices)

    def _note_tactic(self, slot):
        self.attempts_here[slot] += 1

    @staticmethod
    def _close_gap(obs, legal, rival):
        me = obs["me"]
        view = PursuitView(obs, shy=False)
        pose = Pose(me["row"], me["col"], 1 if me["facing"] == "right" else -1)
        target_row, target_col = rival["row"], rival["col"]
        moves = ("LEFT", "RIGHT", "JUMP_LEFT", "JUMP_RIGHT", "UP")
        # A drawn sword can be sheathed to follow a route up a ledge.
        if "UP" not in legal and "SHEATHE" not in legal:
            moves = moves[:-1]

        def in_reach(result):
            return (isinstance(result, Pose) and result.row == target_row
                    and result.col + result.facing == target_col)

        path = plan_path(view, pose, in_reach, moves, 6, limit=6)
        if not path:
            return None
        first = "SHEATHE" if path[0] == "UP" and "UP" not in legal else path[0]
        return first if first in legal else None
