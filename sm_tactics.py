"""Learned close combat for TR-4. Features and masks use only seat inputs."""

from __future__ import annotations

from functools import lru_cache
import hashlib
import json
import math

from agents.baseline import Pose
from agents.macros import plan_path
from agents.rl.policy import Net, WeightsError
from agents.spike_aware import SpikeAwareFieldView
from sm_tr4 import Pursuit

ACTIONS = ("WAIT", "ADVANCE", "RETREAT", "STANCE_UP", "STANCE_DOWN", "LUNGE", "SWEEP", "THROW")
STANCES = ("low", "mid", "high")
FEATURES = 28


@lru_cache(maxsize=4)
def load_actor(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise WeightsError("combat checkpoint SHA-256 mismatch")
    data = json.loads(raw)
    sizes = data["sizes"]
    if sizes[0] != FEATURES or sizes[-1] != len(ACTIONS) or data["macros"] != list(ACTIONS):
        raise WeightsError("incompatible combat action or feature layout")
    layers = [(layer["w"], layer["b"]) for layer in data["layers"]]
    if len(layers) != len(sizes) - 1:
        raise WeightsError("incomplete combat checkpoint")
    for (weights, bias), inputs, outputs in zip(layers, sizes, sizes[1:]):
        if (len(weights) != inputs or len(bias) != outputs
                or any(len(row) != outputs for row in weights)
                or any(not math.isfinite(value) for row in [*weights, bias] for value in row)):
            raise WeightsError("invalid combat checkpoint layer")
    return Net(sizes, layers)


def combat_options(obs, legal, idle):
    me = obs["me"]
    if not idle or not me["armed"]:
        return None
    row, col = me["row"], me["col"]
    figures = obs["figures"]
    target = next((f for f in figures if f["kind"] == "rival" and f["row"] == row
                   and 1 <= abs(f["col"] - col) <= 4
                   and f["posture"] in ("standing", "knocked_down")), None)
    if target is None:
        return None
    dx = target["col"] - col
    direction = 1 if dx > 0 else -1
    toward, away = ("RIGHT", "LEFT") if direction > 0 else ("LEFT", "RIGHT")
    facing = 1 if me["facing"] == "right" else -1
    if facing != direction:
        return None
    view = SpikeAwareFieldView(obs, shy=False)
    lo, hi = sorted((col, target["col"]))
    if any(view.blocks(row, c) or (row, c) in view.bodies for c in range(lo + 1, hi)):
        return None

    def safe(c):
        return (0 <= c < len(view.tiles[row]) and view.tiles[row][c] not in ("^", "L")
                and view.supported(row, c) and not view.blocks(row, c) and (row, c) not in view.bodies)

    distance = abs(dx)
    behind = target["col"] + direction
    target_faces = target["facing"] != me["facing"]
    blocks_sword = target["armed"] and target_faces and target["stance"] == me["stance"]
    downed = target["posture"] == "knocked_down"
    target_motion = (target["motion"] or {}).get("effect")
    can_recover = safe(behind)
    lethal_push = 0 <= behind < len(view.tiles[row]) and view.tiles[row][behind] == "^"
    own_spike = 0 <= col - direction < len(view.tiles[row]) and view.tiles[row][col - direction] == "^"
    stable_target = view.supported(row, target["col"]) and view.tiles[row][target["col"]] != "L"

    allowed = (
        "WAIT" if "WAIT" in legal else None,
        toward if distance > 1 and safe(col + direction) and toward in legal else None,
        away if safe(col - direction) and away in legal else None,
        "STANCE_UP" if "STANCE_UP" in legal else None,
        "STANCE_DOWN" if "STANCE_DOWN" in legal else None,
        "LUNGE" if distance == 1 and not downed and not blocks_sword and "LUNGE" in legal else None,
        "SWEEP" if distance == 1 and not downed and target["armed"]
        and target["stance"] != "low" and "SWEEP" in legal else None,
        "THROW" if distance >= 2 and not downed and not blocks_sword and "THROW" in legal
        and stable_target and (can_recover or lethal_push) else None,
    )
    features = [
        *(float(distance == n) for n in range(1, 5)),
        *(float(me["stance"] == pose) for pose in STANCES),
        *(float(target["stance"] == pose) for pose in STANCES),
        float(target["armed"]), float(target_faces), float(downed),
        float(target_motion == "lunge"), float(target_motion in ("sweep", "threw")),
        me["hp"] / max(1, me["max_hp"]), float(lethal_push), float(own_spike),
        float(can_recover), float(any(view.tiles[row][c] == "^" for c in range(lo + 1, hi))),
        *(float(action is not None) for action in allowed),
    ]
    return features, allowed


class TacticalPursuit(Pursuit):
    """Use the learned combat policy at a legal engagement and recover a thrown blade."""

    def __init__(self, controller, actor, guarded=False, throw_actor=None):
        self.actor, self.throw_actor = actor, throw_actor
        self.guarded = guarded
        super().__init__(controller)

    def reset_memory(self):
        super().reset_memory()
        self.recover = False

    def reset(self, seed):
        super().reset(seed)
        reset = getattr(self.actor, "reset", None)
        if reset is not None:
            reset(seed)

    def _combat(self, obs, legal, idle):
        me = obs["me"]
        if self.recover:
            if idle and ("DRAW" in legal or me["armed"]):
                self.recover = False
            elif idle:
                action = self._recover_sword(obs, legal)
                if action is not None:
                    return action
        options = combat_options(obs, legal, idle)
        if options is None:
            return super()._combat(obs, legal, idle)
        features, allowed = options
        features, allowed = self._combat_choices(obs, legal, features, allowed)
        if self.throw_actor is not None and allowed[-1] is not None:
            mask = [True] + [False] * (len(ACTIONS) - 2) + [True]
            if self.throw_actor.act(features, mask) == len(ACTIONS) - 1:
                self.recover = True
                return "THROW"
        if self.guarded:
            # In this curriculum the old controller owns the engagement
            # unless the learned policy takes the exposed throw.
            if allowed[-1] is None:
                return super()._combat(obs, legal, idle)
            allowed = ("WAIT",) + (None,) * (len(ACTIONS) - 2) + (allowed[-1],)
        slot = self.actor.act(features, [action is not None for action in allowed])
        action = allowed[slot]
        if action is None:
            raise ValueError("combat policy selected an unavailable input")
        if self.guarded and slot == 0:
            return super()._combat(obs, legal, idle)
        self._note_tactic(slot)
        if action == "THROW":
            self.recover = True
        return action

    def _combat_choices(self, obs, legal, features, allowed):
        return features, allowed

    def _note_tactic(self, slot):
        pass

    def _recover_sword(self, obs, legal):
        me = obs["me"]
        loose = {(s["row"], s["col"]) for s in obs["swords"] if not s["flying"]}
        if not loose:
            return None
        row, col = me["row"], me["col"]
        if (row, col) in loose and "DOWN" in legal:
            return "DOWN"
        view = SpikeAwareFieldView(obs, shy=False)
        origin = Pose(row, col, 1 if me["facing"] == "right" else -1)
        moves = tuple(a for a in ("LEFT", "RIGHT", "UP") if a in legal)
        path = plan_path(view, origin, lambda p: isinstance(p, Pose) and (p.row, p.col) in loose, moves, 6)
        return path[0] if path else None
