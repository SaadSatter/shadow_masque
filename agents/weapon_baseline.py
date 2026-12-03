"""`baseline-weapon`: the scripted weapon specialist (task T44, ARCH-2 backlog, #187, #192, #198).

A third scripted opponent beside baseline-4 (`agents/versus_baseline.py`) and baseline-disguise
(`agents/disguise_baseline.py`), both left untouched. Its purpose is diversity of play style for the
opponent pool (#194), not dominance: it need not beat baseline-4. It reuses the same observation,
macros, navigation and executor and adds no engine, observation, macro-vocabulary or action-contract
change. It sees what a seat sees (one observation, the legal list) and is labelled `scripted`.

The macro names are the existing eight. What changes is how this opponent's executor plays three of
them, exactly as `DisguiseExecutor` does for the disguise game; the raw inputs it sends (DRAW, THROW,
DOWN, SWEEP) are inputs a human sends from the keyboard (R-V08, R-V09, R-V11):

  1. Retrieve. A seat whose sword is gone (thrown, or knocked away: `me.armed` is false and DRAW is
     not legal) walks to a loose sword in view and kneels (DOWN) to take it (R-V09). The policy asks
     for this as `FOLLOW` with a `fetch` flag; the executor's FOLLOW treats that parameter as "go
     there and pick it up". Baseline-4 never picks a sword up. Not while an armed figure stands
     within two cells in this row, or when a standing figure is between the seat and the sword.
  2. Throw. Armed, facing a target in the same row three to six cells away with no wall between,
     the executor throws the sword (R-V08) in place of walking up to lunge, when the throw cannot
     be blocked: the target is unarmed, or its stance is not the thrower's, or its back is turned
     (a block needs the same height and a face-to-face stance). Not on the last heart, not at a
     knocked-down target (a lunge always hits, R-V12). A hit is one heart and a push (R-V06). The
     sword lands where it hit: rule 1 then walks to it. T44-c1: only when it can be recovered
     (see `_recoverable`: solid landing cell and a free floor cell behind the target in view).
  3. Fight armed. STRIKE draws at once (`ARM_RANGE` 8; baseline-4: 5, but a rival is seen only
     within four columns, so the two draw at the same moment: no difference in play), and a seat that has
     lost its sword and has a target beside it sweeps (SWEEP needs no sword, R-V11) in place of
     waiting for a sword it cannot draw.

Everything else is baseline-4's rule list (`VersusBaseline.choose`), so this opponent still flees,
strikes lone guards at full hearts, takes uniforms and searches the way baseline-4 does.

Hidden information. Nothing here imports the engine or the duel. A target is chosen from observed
attributes; the `kind` label is used only for a visible "rival", exactly as in `agents/macros.py`.
"""

from __future__ import annotations

from agents.baseline import COLS, Pose
from agents.macros import MacroController, MacroExecutor, _facing
from agents.versus_baseline import VersusBaseline
from pop.seats import WAIT

NAME = "baseline-weapon"
ARM_RANGE = 8              # STRIKE draws this close (baseline-4: 5)
THROW_MIN, THROW_MAX = 3, 6    # cells between thrower and target; closer is a lunge
THROW_HP = 2               # a throw leaves the seat unarmed: not on the last heart
THROWS_PER_MATCH = 4       # a ceiling, so a throw-and-fetch cannot repeat for ever
DANGER = 2                 # an armed figure this close in my row: do not kneel for a sword now
PATIENCE = 8               # decisions (6 frames each) of waiting for the danger to pass; then kneel anyway


def disarmed(me: dict, legal: tuple) -> bool:
    """No sword at all: not drawn, and DRAW (sheathed) is not legal. A seat standing with a sword
    away has SWEEP but neither DRAW, SHEATHE nor THROW. (A knocked-down seat has no legal inputs,
    so it is not read as disarmed.)"""
    return (not me["armed"] and me["posture"] == "standing" and "SWEEP" in legal
            and "DRAW" not in legal and "SHEATHE" not in legal)


class WeaponExecutor(MacroExecutor):
    """The stock executor, with the three weapon rules in the module docstring."""

    def reset(self) -> None:
        super().reset()
        self.throws = 0
        self._kneel_at = -1

    # --- STRIKE: fight armed, throw when it cannot be blocked --------------------------
    def _do_strike(self, ctx):
        t = self._suspected(ctx)
        me = ctx.me
        if t is not None and not ctx.moving:
            dist = abs(t["col"] - me["col"])
            same_row = t["row"] == me["row"]
            if (not me["armed"] and "DRAW" in ctx.legal and same_row and dist <= ARM_RANGE
                    and not me["disguised"]):
                return "DRAW"
            if self._can_throw(ctx, t, dist, same_row):
                self.throws += 1
                return "THROW"
        return super()._do_strike(ctx)

    def _can_throw(self, ctx, t: dict, dist: int, same_row: bool) -> bool:
        me = ctx.me
        if (self.throws >= THROWS_PER_MATCH or not same_row or not me["armed"]
                or "THROW" not in ctx.legal or me["hp"] < THROW_HP or me["disguised"]
                or t["posture"] != "standing" or not THROW_MIN <= dist <= THROW_MAX):
            return False
        want = +1 if t["col"] > me["col"] else -1
        if _facing(me["facing"]) != want:
            return False
        lo, hi = sorted((me["col"], t["col"]))
        if any(ctx.obs["tiles"][me["row"]][c] == "#" for c in range(lo + 1, hi)):
            return False                                    # a wall stops the blade
        # R-V08: the blade is deflected only by an armed target in the thrower's stance that faces it.
        faces_me = _facing(t["facing"]) == -want
        if t["armed"] and t["stance"] == me["stance"] and faces_me:
            return False
        return self._recoverable(ctx, t, want)

    def _recoverable(self, ctx, t: dict, want: int) -> bool:
        """T44-c1 (M1). A blade that hits rests on the target's cell and the target is pushed one cell
        back (R-V06, R-V08), but only into a free supported cell; otherwise the target keeps standing
        on the sword and no walk can reach it (a body stops a walk). So throw only when the landing
        cell is solid floor in view and the cell behind the target is free floor in view."""
        view, row = ctx.view, t["row"]
        behind = t["col"] + want
        if not 0 <= behind < COLS:
            return False
        if not view.supported(row, t["col"]):
            return False                                    # it would fall to a row below, unseen
        if view.blocks(row, behind) or not view.supported(row, behind):
            return False
        return not any(f["row"] == row and f["col"] == behind for f in ctx.figures)

    def _attack(self, ctx, t: dict) -> str:
        me = ctx.me
        if not me["armed"] and "DRAW" not in ctx.legal and "SWEEP" in ctx.legal:
            self._struck = True
            return "SWEEP"                      # no sword to lunge with; a sweep needs none (R-V11)
        return super()._attack(ctx, t)

    # --- FOLLOW with a `fetch` cell: walk to a loose sword and take it -------------------------
    def _do_follow(self, ctx):
        if not self.params.get("fetch"):
            return super()._do_follow(ctx)
        return self._fetch(ctx)

    def _fetch(self, ctx) -> str:
        """The window scrolls with the seat, so a sword's cell is window-relative and is looked up
        afresh at every decision: the nearest loose sword in view."""
        me = ctx.me
        if me["armed"]:
            return self._done(WAIT, "armed")
        if self._took and not ctx.moving and self.decisions - self._kneel_at >= 2:
            return self._fail("no_sword")       # knelt and nothing was taken: the sword is gone
        if self._took:
            return WAIT                         # the pickup is in progress (R-V09)
        loose = nearest_loose(ctx.obs)
        if not loose:
            return self._fail("no_target")
        cell = (loose[0]["row"], loose[0]["col"])
        if (ctx.pose.row, ctx.pose.col) == cell:
            self._holding = True
            if ctx.moving:
                return WAIT                     # arrive first; then kneel
            self._took = True
            self._kneel_at = self.decisions
            return "DOWN"
        self._holding = False
        a = self._go(ctx, lambda p, c=cell: isinstance(p, Pose) and (p.row, p.col) == c)
        return a if a else self._fail("unreachable")


def nearest_loose(obs: dict) -> list[dict]:
    """Loose swords in view (not in flight), nearest first."""
    me = obs["me"]
    loose = [s for s in obs["swords"] if not s["flying"]]
    loose.sort(key=lambda s: (abs(s["row"] - me["row"]) * 4 + abs(s["col"] - me["col"]),
                              s["row"], s["col"]))
    return loose


class WeaponBaseline(VersusBaseline):
    """Macro policy. `choose(obs, legal, status)` -> macro name or (macro, params)."""

    def __init__(self, decision_every: int = 6) -> None:
        super().__init__(decision_every)
        self.waited = 0

    def reset(self, seed: int) -> None:
        super().reset(seed)
        self.waited = 0

    def choose(self, obs: dict, legal: tuple, status: dict):
        base = super().choose(obs, legal, status)       # baseline-4's rules, and its bookkeeping
        me = obs["me"]
        if me["disguised"] or not disarmed(me, legal):
            self.waited = 0
            return base
        loose = nearest_loose(obs)
        if not loose or not self._ok("FOLLOW"):
            self.waited = 0
            return base
        figs = [f for f in obs["figures"] if f["posture"] == "standing"]
        if any(f["row"] == me["row"] and abs(f["col"] - me["col"]) <= DANGER
               and (f["armed"] or f["kind"] == "rival") for f in figs):
            # Kneeling for 6 frames beside it is a loss, but a rival that never comes (M1, V7-5)
            # must not keep the seat unarmed for the whole match: after PATIENCE decisions, go.
            self.waited += 1
            if self.waited <= PATIENCE:
                return base
        s = loose[0]
        lo, hi = sorted((me["col"], s["col"]))
        if any(f["row"] == s["row"] == me["row"] and lo <= f["col"] <= hi for f in figs):
            return base                                  # a standing figure is in the way
        return "FOLLOW", {"fetch": True}


def make_weapon_baseline(name: str = NAME, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(WeaponBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = WeaponExecutor(decision_every)
    return ctrl
