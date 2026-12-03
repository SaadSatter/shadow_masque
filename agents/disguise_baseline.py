"""`baseline-disguise`: the scripted disguise specialist (task T43, ARCH-2 backlog, #187 and #192).

A second scripted opponent beside baseline-4 (`agents/versus_baseline.py`, path margin 1), which is
left untouched. It reuses the same observation, macros, navigation and executor, and adds no engine,
observation or action-contract change. It sees what a seat sees: one observation and the legal list.
It is labelled `scripted`, like every baseline.

It plays the disguise game:
  1. Early uniform. Not disguised: baseline-4's rules, except that a lone guard is worth fighting
     at two hearts (baseline-4 needs three), so the uniform comes sooner. A downed guard in view is
     DISGUISE'd at once.
  2. Keep suspicion low. Disguised: a guard's meter rises with running, leaping and lingering in
     its sight (R-V19, R-V24) and falls while walking (R-V20). The disguise breaks at 100 (R-V21).
     This policy BLENDs (careful steps, a short pause, a turn) once the highest meter it can see
     passes CALM, well under the B2 "low" line of 50 (decision #58), and while a standing guard faces it
     within sight it walks (BLEND) in place of SEARCH, whose route may leap a gap in a guard's sight.
     It does not walk up to guards to look at them (baseline-4's FOLLOW).
  3. Approach and strike from the disguise. A figure the observation labels "rival", a moving
     guard-looking figure with a tell, or a rival last seen nearby is STRIKEn. Under a guard's eye
     the approach is on foot (`DisguiseExecutor`), and the first blow is the draw and lunge from
     beside the target, so the disguise lasts until the strike (R-V21). A guard that merely stands
     still is not struck: a disguised seat that draws on a guard loses its cover for nothing.
  4. Otherwise SEARCH, walking.

Hidden information. Nothing here imports the engine or the duel. A target is chosen from observed
attributes; the `kind` label is used only for a visible "rival", never to tell a disguised rival from
a guard, exactly as in `agents/macros.py`.
"""

from __future__ import annotations

from agents.macros import MacroController, MacroExecutor, note_rival, pursued
from agents.versus_baseline import FOLLOW_HP, VersusBaseline

NAME = "baseline-disguise"
CALM = 35                  # suspicion at which it stops and walks calmly (B2 "low" is below 50, #58)
FOLLOW_CALM = 20           # below this it may still walk up to a suspect guard-looking figure
FAVOUR_HP = 2              # a lone guard is worth fighting at two hearts (baseline-4: three)
BLEND_LEGS = 12            # walking legs under a guard's eye before SEARCH may route past it


class DisguiseExecutor(MacroExecutor):
    """The stock executor, except that a disguised seat under a guard's eye walks to its target
    (careful steps) in place of running or leaping, which would raise that guard's meter (R-V19,
    R-V24). The stock plan is the fallback when walking cannot get there."""

    def _go(self, ctx, goal, careful: bool = False):
        if (not careful and ctx.me["disguised"] and self.macro in ("STRIKE", "FOLLOW")
                and any(VersusBaseline._in_sight(ctx.obs, f) for f in ctx.figures
                        if f["kind"] == "guard" and f["posture"] == "standing")):
            careful = True
        a = super()._go(ctx, goal, careful)
        return a if a or not careful else super()._go(ctx, goal)


class DisguiseBaseline(VersusBaseline):
    """Macro policy. `choose(obs, legal, status)` -> macro name or (macro, params)."""

    def __init__(self, decision_every: int = 6) -> None:
        super().__init__(decision_every)
        self.legs = 0

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.legs = 0

    def choose(self, obs: dict, legal: tuple, status: dict):
        if not obs["me"]["disguised"]:
            self.legs = 0
            return super().choose(obs, legal, status)          # baseline-4's rules (with _favours below)
        return self._disguised(obs, status)

    def _disguised(self, obs: dict, status: dict):
        # The same bookkeeping as `VersusBaseline.choose`, which this branch replaces.
        self.n += 1
        if status["state"] == "failed" and status["macro"]:
            self.avoid[status["macro"]] = self.n
        self.tracker.update(obs)
        self.rival_seen = note_rival(self.rival_seen, obs, self.n)
        me = obs["me"]
        level = max([s["level"] for s in obs.get("suspicion", [])] or [0])
        figs = [f for f in obs["figures"] if f["posture"] not in ("downed", "dead")]
        rivals = [f for f in figs if f["kind"] == "rival"]
        sus = self._moving(obs, self.tracker.suspects())
        if me["hp"] <= 1 and self._ok("BLEND"):
            return "BLEND"                  # a heart from death: keep the disguise, do not pick a fight
        if rivals or sus:
            if self._ok("STRIKE"):
                return "STRIKE", {"suspects": sus}
            off = [f for f in rivals if f["row"] != me["row"]]
            if off and self._ok("CLIMB"):
                return "CLIMB", {"direction": "up" if off[0]["row"] < me["row"] else "down"}
            return "WAIT"
        if level > CALM and self._ok("BLEND"):
            return "BLEND"
        if (pursued(self.rival_seen, obs, self.n) is not None and self._ok("STRIKE")):
            return "STRIKE", {"suspects": []}
        watching = [f for f in figs if f["kind"] == "guard" and f["posture"] == "standing"
                    and self._in_sight(obs, f)]
        if watching:
            if self.legs < BLEND_LEGS and self._ok("BLEND"):
                self.legs += 1
                return "BLEND"              # walk while a guard faces me; a leap now would raise its meter
        else:
            self.legs = 0
        maybes = self.tracker.maybes()
        if maybes and me["hp"] >= FOLLOW_HP and level <= FOLLOW_CALM and self._ok("FOLLOW"):
            return "FOLLOW", {"suspects": maybes}
        return "SEARCH", {"prefer": "down"}

    @staticmethod
    def _moving(obs: dict, suspects: list) -> list:
        """Suspects that are still on the move: a stationary guard is also a guard."""
        return [(r, c) for r, c in suspects
                if any(f["motion"] is not None and abs(f["row"] - r) <= 1 and abs(f["col"] - c) <= 2
                       for f in obs["figures"] if f["kind"] == "guard")]

    @staticmethod
    def _favours(me: dict, g: dict) -> bool:
        """baseline-4's test with the heart requirement relaxed to two."""
        if me["hp"] < FAVOUR_HP or me["disguised"]:
            return False
        if g["posture"] == "knocked_down":
            return True
        if g["posture"] != "standing" or g["armed"]:
            return False
        behind = (g["col"] > me["col"]) == (g["facing"] == "right")
        return g["row"] == me["row"] and g["col"] != me["col"] and behind


def make_disguise_baseline(name: str = NAME, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(DisguiseBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = DisguiseExecutor(decision_every)
    return ctrl
