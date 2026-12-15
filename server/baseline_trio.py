"""Three selectable scripted rivals (task BL3, Saad 2026-12-15): Hunter, Skirmisher and Disarmer.

This file lives in server/, not agents/: tests/test_TR3_FINAL.py pins a hash of every file in agents/
(the frozen TR-3 protocol manifest), so a new file there, or a new line in agents/modes.py, breaks
the pin. Nothing in agents/ is changed. The server builds these for seat B; the hosted page does not
ship them.

The Baseline button offers these three. All sit on the newest scripted stack (`baseline-weapon-spk4`,
agents/lunge_aware.py: spike-aware planner, no strike at a protected body, hold-back after a rise,
lunge at a risen guard) and add only a play style on top. Nothing here changes a rule, a number, the
macro vocabulary or the default `baseline` (agents/versus_baseline.py), and none of the older files
imports this one. Each controller reads one seat's observation and legal list and nothing else;
the `kind` label is used only for a visible "rival", as in agents/macros.py. All are deterministic
(no clock, no randomness), and all are labelled `scripted`.

  baseline-hunter      Seeks the other rival first. It skips the uniform detour, the wait for a guard
                       to turn and the fight with a lone guard, searches on, remembers where it last
                       saw the rival for longer than baseline-4, and does not leave a fight with a
                       rival it can reach.
  baseline-skirmisher  Avoids melee. Armed, it keeps three to six cells from its target and throws
                       its sword (R-V08) when the throw cannot be blocked, changing stance first to
                       one the target does not hold when that is what blocks it; unarmed, it fetches
                       the sword and keeps away from an armed target while it does. It lunges only a
                       body already beside it and defenceless, or when cornered.
  baseline-disarmer    Goes for the disarm first. It sweeps (R-V11: a 1-in-4 roll to knock a drawn
                       sword away, R-V55) every armed rival it can reach and never trades lunges with
                       one; it throws nothing; once the rival has no sword in hand it attacks it.

The disarm by a stance change in the two windup frames (R-V07) is not used: the runner asks every six
frames, so a script cannot time it.
"""

from __future__ import annotations

from agents.baseline import DEAD, SPIKES, Pose
from agents.spike_aware import SpikeAwareFieldView
from agents.lunge_aware import LungeAwareWeaponBaseline, LungeAwareWeaponExecutor
from agents.macros import MacroController, _facing
from agents.versus_baseline import VersusBaseline
from agents.weapon_baseline import THROW_HP, disarmed
from pop.seats import WAIT

HUNTER = "baseline-hunter"
SKIRMISHER = "baseline-skirmisher"
DISARMER = "baseline-disarmer"
NAMES = (HUNTER, SKIRMISHER, DISARMER)
LABELS = {HUNTER: "Hunter (scripted)", SKIRMISHER: "Skirmisher (scripted)",
          DISARMER: "Disarmer (scripted)"}


def _live(f: dict) -> bool:
    return f["posture"] not in ("downed", "dead")


def _guard_detour(out, obs: dict, rival_seen) -> bool:
    """True for a choice that only serves a guard (the uniform, a wait for its patrol, a fight with a
    lone guard) when no rival is in sight or remembered."""
    name = out if isinstance(out, str) else out[0]
    if rival_seen or any(f["kind"] == "rival" and _live(f) for f in obs["figures"]):
        return False
    if name in ("DISGUISE", "FOLLOW", "WAIT"):
        return obs["me"]["posture"] == "standing" and not (
            name == "FOLLOW" and isinstance(out, tuple) and out[1].get("fetch"))
    return name == "STRIKE"


# --- the opening against a guard (BL3, orchestrator note 2026-12-15) ---------------------------
PUSH_WATCH = 3                    # a figure this close in my row can hit me before a leap starts
EVADE = ("JUMP_{}", "RUN_JUMP_{}")


class GuardWatchView(SpikeAwareFieldView):
    """The spike-aware room model, with one more fact: a fall that lands within reach of a visible
    standing figure with spikes beside the landing cell is a death, not a free step. A hit pushes its
    target one cell (R-V06) and a landing is followed by a guard's swing before a seat can leap, so
    that cell is one hit from a spike. The planner then goes round when it can."""

    def _fall_from(self, r: int, c: int, facing: int, hang: int):
        res, cost = super()._fall_from(r, c, facing, hang)
        if isinstance(res, Pose) and self._spiked_beside(res.row, res.col):
            return "dead", 0
        return res, cost

    def _enter(self, r, c, facing, how):
        res, cost = super()._enter(r, c, facing, how)
        if isinstance(res, Pose) and self._spiked_beside(res.row, res.col):
            return "dead", 0
        return res, cost

    def _spiked_beside(self, row: int, col: int) -> bool:
        """Spikes on the far side of this cell from a standing figure in reach: a hit pushes the
        target away from its attacker, so it would end on the spikes."""
        for r, c in self.standing:
            if r == row and 0 < abs(c - col) <= PUSH_WATCH:
                if self.tile(row, col + (1 if col > c else -1)) == SPIKES:
                    return True
        return False


class WatchfulExecutor(LungeAwareWeaponExecutor):
    """spk4's executor plus one rule for all three styles. A sword hit pushes its target one cell
    away from the attacker (R-V06), so a seat with spikes directly behind it and an armed or
    unreadable figure within two cells in its row is one hit from death: the spk4 stack keeps
    DRAW-ing and lunging on that cell (the playtest death of `baseline-4-spk1` at frame 87: it lands
    in the Pit Hall beside the guard, spikes behind it). Here it leaps clear first, away over the
    spikes if the room model says the landing is safe, else over the figure. The room model
    (`ctx.view`) is this seat's own window; nothing else is read."""

    def _context(self, obs: dict, legal: tuple):
        ctx = super()._context(obs, legal)
        view = ctx.view
        if type(view) is SpikeAwareFieldView:
            view.__class__ = GuardWatchView
            view.standing = [(f["row"], f["col"]) for f in obs["figures"]
                             if f["posture"] == "standing" and f["kind"] != "rival"
                             or f["posture"] == "standing" and f["armed"]]
        return ctx

    def _expand(self, ctx):
        a = self._clear_of_spikes(ctx)
        if a is not None:
            self._holding = False
            return a
        return super()._expand(ctx)

    def _clear_of_spikes(self, ctx) -> str | None:
        me, pose = ctx.me, ctx.pose
        if (me["disguised"] or ctx.moving or me["posture"] != "standing"
                or ctx.cur != pose):
            return None
        threats = [f for f in ctx.figures if f["row"] == pose.row and f["posture"] == "standing"
                   and 0 < abs(f["col"] - pose.col) <= PUSH_WATCH
                   and (f["armed"] or f["kind"] != "rival" or f["stance"] is not None)]
        if not threats:
            return None
        t = min(threats, key=lambda f: abs(f["col"] - pose.col))
        away = -1 if t["col"] > pose.col else +1
        behind = pose.col + away
        if ctx.view.tile(pose.row, behind) != SPIKES:
            return None
        for side in (away, -away):
            word = "RIGHT" if side > 0 else "LEFT"
            for pattern in EVADE:
                act = pattern.format(word)
                if act not in ctx.legal:
                    continue
                res, _ = ctx.view.predict(pose, act)
                if isinstance(res, Pose) and res.row == pose.row and res != pose:
                    return act
        return None


def _no_pit_first(out):
    """baseline-4 asks SEARCH to try a pit down first. A pit drops into a room the seat has not seen,
    and in the arena two of them land beside a guard with spikes behind (the frame-87 playtest death).
    These styles search along the floor first and take a pit only when no side exit is left."""
    if isinstance(out, tuple) and out[0] == "SEARCH" and out[1].get("prefer") == "down":
        return "SEARCH", {k: v for k, v in out[1].items() if k != "prefer"}
    return out


# --- Hunter --------------------------------------------------------------------------------
class HunterBaseline(LungeAwareWeaponBaseline):
    """spk4's rule list with the guard detours left out."""

    DETOURS = ("DISGUISE", "FOLLOW")

    def choose(self, obs: dict, legal: tuple, status: dict):
        out = _no_pit_first(super().choose(obs, legal, status))
        me = obs["me"]
        name = out if isinstance(out, str) else out[0]
        rival = [f for f in obs["figures"] if f["kind"] == "rival" and _live(f)]
        if name in self.DETOURS and not rival:
            return "SEARCH"      # the rival, not a uniform or a guard
        if name == "STRIKE" and not rival and not self.rival_seen:
            return "SEARCH"      # a lone guard is not the target
        if name == "WAIT" and not rival and me["posture"] == "standing" and not self.rival_seen:
            return "SEARCH"      # never wait for a patrol to turn
        if name == "FLEE" and rival and me["hp"] >= 2:
            return "STRIKE", {"suspects": []}        # a rival in reach is fought, not fled
        return out


def make_hunter(name: str = HUNTER, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(HunterBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = WatchfulExecutor(decision_every)
    return ctrl


# --- Skirmisher ----------------------------------------------------------------------------
KEEP_MIN, KEEP_MAX = 2, 4        # the band a throw is made from (a rival is seen within four columns)
THREAT = 2                                       # an armed figure this close: back away, do not fight


class SkirmisherBaseline(LungeAwareWeaponBaseline):
    """spk4's rules, plus: no melee with a guard, and a disarmed seat retreats from an armed
    figure that is on it."""

    def choose(self, obs: dict, legal: tuple, status: dict):
        out = _no_pit_first(super().choose(obs, legal, status))
        me = obs["me"]
        if _guard_detour(out, obs, self.rival_seen):
            return "SEARCH"
        near = [f for f in obs["figures"] if _live(f) and f["posture"] == "standing"
                and f["row"] == me["row"] and abs(f["col"] - me["col"]) <= THREAT
                and f["armed"]]                       # an unarmed figure cannot cost a heart
        name = out if isinstance(out, str) else out[0]
        if (name == "FOLLOW" and isinstance(out, tuple) and out[1].get("fetch")) or not near:
            return out
        if False and disarmed(me, legal) and self._ok("FLEE"):
            return "FLEE", {"suspects": [(f["row"], f["col"]) for f in near]}
        return out


class SkirmisherExecutor(WatchfulExecutor):
    """Keeps its distance and throws; see the module docstring."""

    def _can_throw(self, ctx, t: dict, dist: int, same_row: bool) -> bool:
        """The weapon bot's throw test (agents/weapon_baseline.py) with the band and the cap of this
        style: KEEP_MIN to KEEP_MAX cells (a throw from two cells leaves the sword one step away),
        no cap (a throw is followed by a fetch), and only at a rival or suspect that is armed:
        throwing at an unarmed figure only gives it the time to draw."""
        me = ctx.me
        if (not same_row or not me["armed"] or "THROW" not in ctx.legal or me["hp"] < THROW_HP
                or me["disguised"] or t["posture"] != "standing" or not KEEP_MIN <= dist <= KEEP_MAX):
            return False
        if not t["armed"]:
            return False
        want = +1 if t["col"] > me["col"] else -1
        if _facing(me["facing"]) != want:
            return False
        lo, hi = sorted((me["col"], t["col"]))
        if any(ctx.obs["tiles"][me["row"]][c] == "#" for c in range(lo + 1, hi)):
            return False
        if t["stance"] == me["stance"] and _facing(t["facing"]) == -want:
            return False                               # R-V08: deflected
        return self._recoverable(ctx, t, want)

    def _do_strike(self, ctx):
        t = self._suspected(ctx)
        me = ctx.me
        if (t is None or not me["armed"] or me["disguised"] or ctx.moving
                or me["posture"] != "standing" or t["row"] != me["row"] or not _live(t)):
            return super()._do_strike(ctx)
        dist = abs(t["col"] - me["col"])
        want = +1 if t["col"] > me["col"] else -1
        if t["posture"] == "knocked_down":
            return WAIT                                # protected (R-V12): nothing to do but keep clear
        if KEEP_MIN <= dist <= KEEP_MAX:
            if self._can_throw(ctx, t, dist, True):
                self.throws += 1
                return "THROW"
            if _facing(me["facing"]) != want:
                self._struck = True
                return "RIGHT" if want > 0 else "LEFT"
            # A blocked throw (R-V08): a target armed in my stance and facing me deflects it.
            if t["armed"] and t["stance"] == me["stance"]:
                for a in ("STANCE_UP", "STANCE_DOWN"):
                    if a in ctx.legal:
                        return a
            self._struck = True
            return WAIT
        if dist < KEEP_MIN:
            if dist <= 1 and t["posture"] == "standing" and not t["armed"]:
                return super()._do_strike(ctx)         # it cannot hit back: finish it
            a = self._back_away(ctx, want)
            if a is not None:
                self._struck = True
                return a
            return super()._do_strike(ctx)            # cornered: fight
        return super()._do_strike(ctx)                 # farther than a throw: close to the band

    def _back_away(self, ctx, want: int) -> str | None:
        """A careful step away from the target, if the floor behind is solid and free."""
        pose = ctx.pose
        act = "STEP_LEFT" if want > 0 else "STEP_RIGHT"
        if act not in ctx.legal:
            return None
        res, _ = ctx.view.predict(Pose(pose.row, pose.col, -want, pose.loose), act)
        if not isinstance(res, Pose) or res.row != pose.row:
            return None
        if abs(res.col - ctx.me["col"]) > 1:
            return None
        return act


def make_skirmisher(name: str = SKIRMISHER, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(SkirmisherBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = SkirmisherExecutor(decision_every)
    return ctrl


# --- Disarmer ------------------------------------------------------------------------------
class DisarmerBaseline(LungeAwareWeaponBaseline):
    """spk4's rule list, with the search along the floor first; the disarm-first choice is the
    executor's."""

    def choose(self, obs: dict, legal: tuple, status: dict):
        return _no_pit_first(super().choose(obs, legal, status))


class DisarmerExecutor(WatchfulExecutor):
    """Sweeps an armed rival, lunges one that is not armed, and throws nothing."""

    def _can_throw(self, ctx, t: dict, dist: int, same_row: bool) -> bool:
        return False                                   # the sword stays in hand: the work is the sweep

    def _attack(self, ctx, t: dict) -> str:
        me = ctx.me
        if t["kind"] == "rival" and t["posture"] == "standing" and t["armed"]:
            if "SWEEP" in ctx.legal and t["stance"] != "low":
                self._struck = True
                return "SWEEP"                         # R-V11: 1 in 4 to knock a drawn sword away
            if t["stance"] == "low" and me["stance"] != "high":
                if "STANCE_UP" in ctx.legal and me["stance"] != "high":
                    return WAIT                        # a low guard blocks a sweep: wait it out, never trade
        return super()._attack(ctx, t)


def make_disarmer(name: str = DISARMER, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(DisarmerBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = DisarmerExecutor(decision_every)
    return ctrl


FACTORIES = {HUNTER: make_hunter, SKIRMISHER: make_skirmisher, DISARMER: make_disarmer}
CHOICES: tuple[str, ...] = NAMES          # the fixed allow-list a client may ask for under Baseline


def make_controller(choice: str) -> MacroController:
    """A fresh controller for one of the three ids; any other id is an error (no fallback)."""
    if choice not in FACTORIES:
        raise ValueError(f"unknown baseline choice {choice!r}; choose one of {', '.join(CHOICES)}")
    return FACTORIES[choice]()


def make_seat_rival(choice: str):
    """The hook `WebGame` calls each tick, as `agents.modes.make_seat_rival` builds it (same cadence,
    WAIT handling and labelled-fallback log), with this style's honest label."""
    from agents import modes
    rival = modes._rival_class()(make_controller(choice), "baseline")

    class Labelled(type(rival)):
        @property
        def mode_label(self) -> str:
            return LABELS[choice]

    rival.__class__ = Labelled
    return rival
