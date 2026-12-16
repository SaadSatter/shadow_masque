"""Training rival that tries to hold a small gap and fights when cornered."""

from agents.baseline import Pose
from sm_pressure import PursuitView, visible_rival


class EvadingRival:
    kind = "scripted"
    name = "evading-rival"

    def __init__(self, inner, gap=3):
        self.inner, self.gap = inner, gap

    def reset(self, seed):
        self.inner.reset(seed)

    def decide(self, obs, legal):
        me, rival = obs["me"], visible_rival(obs)
        if rival is None or me["posture"] != "standing" or rival["row"] != me["row"]:
            return self.inner.decide(obs, legal)
        motion = me["motion"]
        if motion and motion["effect"] != "waited":
            return self.inner.decide(obs, legal)
        delta = rival["col"] - me["col"]
        if not delta or abs(delta) > self.gap:
            return "WAIT" if "WAIT" in legal else self.inner.decide(obs, legal)
        direction = 1 if delta < 0 else -1
        word = "RIGHT" if direction == 1 else "LEFT"
        away_next = me["col"] + direction
        view = PursuitView(obs, shy=False)
        pose = Pose(me["row"], me["col"], 1 if me["facing"] == "right" else -1)
        if (0 <= away_next < len(view.tiles[pose.row]) and view.supported(pose.row, away_next)
                and view.tile(pose.row, away_next) not in ("^", "L")
                and not view.blocks(pose.row, away_next) and (pose.row, away_next) not in view.bodies
                and word in legal):
            return word
        jump = "JUMP_" + word
        if jump in legal:
            destination, _ = view.predict(pose, jump)
            if isinstance(destination, Pose) and destination.row == pose.row and destination.col != pose.col:
                return jump
        return self.inner.decide(obs, legal)
