"""Observation-based navigation and combat for the experimental PPO rival."""

from __future__ import annotations

import heapq
from dataclasses import replace
from collections import Counter

from agents.baseline import DEAD, Pose
from agents.macros import LEAVE_DOWN, LEAVE_UP
from agents.spike_aware import SpikeAwareFieldView
from pop.seats import WAIT

MOVES = ("LEFT", "RIGHT", "UP", "JUMP_LEFT", "JUMP_RIGHT", "RUN_JUMP_LEFT", "RUN_JUMP_RIGHT")
MOVE_COST = dict(zip(MOVES, (6, 6, 12, 18, 18, 18, 18)))


class Pursuit:
    """Wrap the PPO actor with close-range tactics and a search of observed cells."""

    def __init__(self, controller):
        self.controller = controller
        self.name, self.kind = controller.name, controller.kind
        self.reset_memory()

    def reset_memory(self):
        self.visits = Counter()
        self.attempts = Counter()
        self.no_contact = 0
        self.edge_attempt = None
        self.tiles = {}

    def reset(self, seed):
        self.reset_memory()
        self.controller.reset(seed)

    def policy_errors(self):
        return self.controller.policy_errors()

    def decide(self, obs, legal):
        me, window = obs["me"], obs["view"]
        top, left = window["top"], window["left"]
        row, col = top + me["row"], left + me["col"]
        position = row, col
        for r, tiles in enumerate(obs["tiles"], top):
            for c, tile in enumerate(tiles, left):
                self.tiles[r, c] = tile
        rivals = [f for f in obs["figures"] if f["kind"] == "rival"]
        close = any(f["row"] == me["row"] and abs(f["col"] - me["col"]) <= 3 for f in rivals)
        self.no_contact = 0 if close else self.no_contact + 1
        motion = me["motion"]
        idle = me["posture"] == "standing" and (not motion or motion["effect"] == "waited")
        if idle:
            self.visits[position] += 1
            if self.edge_attempt is not None:
                start, action = self.edge_attempt
                if position == start:
                    self.attempts[start, me["facing"], action] += 1
                self.edge_attempt = None

        policy_action = self.controller.decide(obs, legal)
        combat = self._combat(obs, legal, idle)
        if combat is not None:
            return combat
        if me["posture"] == "hanging" and self.no_contact >= 10 and "UP" in legal:
            return "UP"
        if close and self.no_contact < 10 and (me["armed"] or "DRAW" in legal or not idle):
            return policy_action
        if self.no_contact < 5:
            return WAIT if not idle else policy_action
        if not idle:
            return WAIT
        target = None
        loose = [s for s in obs["swords"] if not s["flying"]]
        if not me["armed"] and "DRAW" not in legal and loose:
            sword = min(loose, key=lambda s: abs(s["row"] - me["row"]) * 4 + abs(s["col"] - me["col"]))
            target = top + sword["row"], left + sword["col"]
        elif rivals:
            f = min(rivals, key=lambda f: abs(f["row"] - me["row"]) * 4 + abs(f["col"] - me["col"]))
            target = top + f["row"], left + f["col"]
        action = self._explore(obs, legal, target)
        if action:
            if action.startswith("JUMP") or action == "UP":
                self.edge_attempt = position, action
            return action
        return policy_action

    def _combat(self, obs, legal, idle):
        me = obs["me"]
        gates = {(g["row"], g["col"]) for g in obs["state"]["gates"] if g["bars"]}
        row, col = me["row"], me["col"]
        pick_up = any(not s["flying"] and (s["row"], s["col"]) == (row, col) for s in obs["swords"])
        if idle and pick_up and "DOWN" in legal and "DRAW" not in legal:
            return "DOWN"
        if idle and "TAKE" in legal:
            return "TAKE"
        candidates = []
        for f in obs["figures"]:
            if f["row"] != row or f["posture"] not in ("standing", "knocked_down") or f["col"] == col:
                continue
            lo, hi = sorted((col, f["col"]))
            if any(obs["tiles"][row][c] == "#" or (row, c) in gates for c in range(lo + 1, hi)):
                continue
            if f["kind"] == "rival" or f["armed"] or me["disguised"] is False:
                candidates.append(f)
        if not candidates:
            return None
        f = min(candidates, key=lambda item: (item["kind"] != "rival", abs(item["col"] - col)))
        dx = f["col"] - col
        ahead = "right" if dx > 0 else "left"
        faces_me = f["facing"] != ahead
        if f["kind"] == "guard" and not faces_me and abs(dx) > 2:
            return None
        if not f["armed"] and f["kind"] == "guard" and not faces_me and abs(dx) > 1:
            return None
        if not idle or me["posture"] != "standing":
            return WAIT
        if me["facing"] != ahead:
            return ahead.upper() if ahead.upper() in legal else None
        if "DRAW" in legal:
            return "DRAW"
        if not me["armed"]:
            loose = any(not s["flying"] for s in obs["swords"])
            if f["posture"] == "knocked_down" or loose:
                return None
            if abs(dx) == 1 and "SWEEP" in legal and f["stance"] != "low":
                return "SWEEP"
            return None
        if abs(dx) == 1 and "LUNGE" in legal:
            if f["posture"] == "knocked_down":
                if f["armed"] and f["stance"] == me["stance"]:
                    return "STANCE_DOWN" if "STANCE_DOWN" in legal else "STANCE_UP"
                return WAIT
            if not f["armed"] or not faces_me or f["stance"] != me["stance"]:
                return "LUNGE"
            if f["kind"] == "guard":
                # Its six-frame stance reaction gives a predictable opening
                # if it has already spent its lunge or is rising from a sweep.
                if (f["motion"] and f["motion"]["effect"] == "lunge" or f["stance"] == "low"):
                    return "STANCE_UP" if "STANCE_UP" in legal else "STANCE_DOWN"
                if "SWEEP" in legal:
                    return "SWEEP"
            if f["stance"] != "low" and "SWEEP" in legal:
                return "SWEEP"
            if "STANCE_UP" in legal:
                return "STANCE_UP"
            if "STANCE_DOWN" in legal:
                return "STANCE_DOWN"
        if abs(dx) >= 2 and (not f["armed"] or not faces_me or f["stance"] != me["stance"]):
            behind = f["col"] + (1 if dx > 0 else -1)
            tiles = obs["tiles"][row]
            if "THROW" in legal and f["posture"] == "standing" and 0 <= behind < len(tiles):
                lo, hi = sorted((col, f["col"]))
                spike_between = "^" in tiles[lo + 1:hi]
                if tiles[behind] == "^":
                    return "THROW"
                # Cross spikes with the blade while the rival stands on
                # solid ground and has room to be pushed off the sword.
                if f["kind"] == "rival" and spike_between:
                    view = SpikeAwareFieldView(obs, shy=False)
                    if (view.supported(row, f["col"]) and view.supported(row, behind)
                            and not view.blocks(row, behind) and (row, behind) not in view.bodies):
                        return "THROW"
        if abs(dx) >= 2 and f["armed"] and me["stance"] == f["stance"] == "mid" and "STANCE_DOWN" in legal:
            return "STANCE_DOWN"
        if f["kind"] == "guard" and abs(dx) >= 2 and faces_me:
            return None
        if abs(dx) >= 2 and obs["tiles"][row][col + (1 if dx > 0 else -1)] not in ".^L":
            return ahead.upper() if ahead.upper() in legal else None
        return None

    def _explore(self, obs, legal, target):
        me, window = obs["me"], obs["view"]
        top, left = window["top"], window["left"]
        face = 1 if me["facing"] == "right" else -1
        origin = Pose(me["row"], me["col"], face, 0 if obs["tiles"][me["row"]][me["col"]] == "L" else -1)
        view = SpikeAwareFieldView(obs, shy=False)
        # The state graph is bounded to this observation. Room transfers are
        # explored by walking off the visible frontier, then replanning.
        queue = [(0, 0, origin, None)]
        distance = {origin: 0}
        best = None
        serial = 0
        while queue:
            cost, _, pose, first = heapq.heappop(queue)
            if cost != distance[pose]:
                continue
            if best is not None and cost > best[0]:
                break
            r, c = top + pose.row, left + pose.col
            if first and (r, c) != (top + origin.row, left + origin.col):
                visits = self.visits[r, c]
                near = 0 if target is None else 8 * (abs(r - target[0]) * 3 + abs(c - target[1]))
                score = cost + min(visits, 24) * 8 + near
                if target is None and r > 2:
                    score += (r - 2) * 9
                if best is None or score < best[0]:
                    best = score, first
            for move in MOVES:
                action = move
                if first is None and action not in legal:
                    if move != "UP" or "SHEATHE" not in legal:
                        continue
                    action = "SHEATHE"
                jump_pose = replace(pose, facing=-1 if move.endswith("LEFT") else 1) if move.startswith("JUMP_") else pose
                if move.startswith(("JUMP_", "RUN_JUMP_")) and any(
                    f["row"] == pose.row and f["posture"] not in ("downed", "dead")
                    and 0 < (f["col"] - pose.col) * jump_pose.facing <= 5 for f in obs["figures"]
                ):
                    continue
                expected, risk = view.predict(jump_pose, move)
                if expected is None or expected == DEAD or expected in (LEAVE_UP, LEAVE_DOWN, "win"):
                    continue
                face_name = "right" if pose.facing == 1 else "left"
                spent = self.attempts[(r, c), face_name, move]
                new_cost = cost + MOVE_COST[move] + 12 * risk + 18 * spent
                if isinstance(expected, Pose) and view.tile(expected.row, expected.col) == "L":
                    new_cost += 12
                if isinstance(expected, Pose):
                    if new_cost < distance.get(expected, float("inf")):
                        distance[expected] = new_cost
                        serial += 1
                        heapq.heappush(queue, (new_cost, serial, expected, first or action))
                    continue
                sign = -1 if expected == "leave_left" else 1
                if self.tiles.get((r, c + sign)) in ("#", "^"):
                    continue
                score = new_cost + 8 * min(self.visits[r, c + sign], 24)
                if target is not None:
                    score += 8 * (abs(r - target[0]) * 3 + abs(c + sign - target[1]))
                if best is None or score < best[0]:
                    best = score, first or action
        return best[1] if best is not None else None
