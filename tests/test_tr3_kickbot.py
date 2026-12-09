"""TR3-KICKBOT (decision #291, with #290-RC4): `baseline-kick-v1`, a scripted opponent that flips
and dive-kicks at a rival in reach (R-V10), for the TR-3 training pool only.

Written before the bot. Offline, deterministic, no network, no weights beyond the committed TR-2 file.
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from agents import modes
from agents.modes import make_controller
from pop import arena
from pop import versus as V
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

NAME = "baseline-kick-v1"
ROOT = Path(__file__).resolve().parent.parent


# --- harness ---------------------------------------------------------------------------
class Counting(VersusEpisode):
    """Counts, from the trusted engine state, kicks that were started and kicks that landed a
    knockdown. Observation only; it changes no rule."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._reset_counts()

    def _reset_counts(self):
        self.started = {"A": 0, "B": 0}
        self.landed = {"A": 0, "B": 0}
        self._was_kicking = {"A": False, "B": False}
        self._was_down = {"A": False, "B": False}
        self._guard_down: dict = {}

    def reset(self, seed):
        super().reset(seed)
        self._reset_counts()

    def tick(self):
        super().tick()
        rv = self._duel.rivals
        for s in "AB":
            kicking = (rv[s].plan or {}).get("effect") == "dive_kick" and self._duel.busy(s)
            if kicking and not self._was_kicking[s]:
                self.started[s] += 1
            self._was_kicking[s] = kicking
            o = "B" if s == "A" else "A"
            down = bool(rv[o].knocked_down)
            if down and not self._was_down[o] and (rv[s].plan or {}).get("effect") == "dive_kick":
                self.landed[s] += 1
            self._was_down[o] = down
        for k, g in self._duel.guards.items():
            gd = bool(g.knocked_down)
            if gd and not self._guard_down.get(k):
                for s in "AB":
                    if (rv[s].plan or {}).get("effect") == "dive_kick":
                        self.landed[s] += 1          # a suspected guard kicked down counts too
            self._guard_down[k] = gd


def run_duel(ctrl_a, ctrl_b, seed, place=None, frames=900):
    place = place or arena.STARTS
    box = {}

    def factory():
        ep = Counting(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)
        box["ep"] = ep
        return ep

    res = VersusRunner(factory, {"A": ctrl_a, "B": ctrl_b}, limits=VersusLimits(max_frames=frames),
                       copy_mode="json", threaded=False, clock=lambda: 0.0).run(seed)
    return res, box["ep"]


def inputs(res, seat):
    return [r["input"] for r in res["traces"][seat]]


def fallbacks(res):
    return sum(s["fallbacks"] + s["errors"] + s["timeouts"] + s["refused"] + s["busy"]
               for s in res["seats"].values())


# --- registration: by name, not a menu mode, legacy untouched -----------------------------
def test_selectable_by_name_and_not_a_menu_mode():
    assert NAME in modes.RIVAL_IDS
    assert NAME not in modes.MODE_IDS
    assert modes.MODE_IDS == ("ai", "baseline", "human")
    assert NAME not in [m["id"] for m in modes.manifest_modes()]
    assert "kick" in modes.label(NAME).lower()
    assert modes.get(NAME).ai is True


def test_factory_builds_a_labelled_scripted_controller_each_time():
    a, b = make_controller(NAME), make_controller(NAME)
    assert a is not b and a.kind == "scripted" and a.name == NAME


def test_legacy_bots_and_tr2_do_not_import_the_new_file():
    for path in (ROOT / "agents").glob("*.py"):
        if path.name == "kick_bot.py":
            continue
        text = path.read_text()
        if path.name == "modes.py":
            continue                       # the registry imports it lazily, by name
        assert "kick_bot" not in text, path.name
    for path in (ROOT / "agents" / "rl").glob("*.py"):
        if path.name == "tr3.py":
            continue                       # TR3-ACT-r1 (#292): the TR-3 pool hook, by exact name, imports it lazily
        assert "kick_bot" not in path.read_text(), path.name


def test_the_bot_imports_no_engine_module():
    tree = ast.parse((ROOT / "agents" / "kick_bot.py").read_text())
    mods = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            mods += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            mods.append(n.module or "")
    banned = [m for m in mods if m in ("pop.versus", "pop.engine", "pop.versus_runner", "pop.game")
              or m.startswith(("render", "web", "pygame"))]
    assert not banned, banned


# --- it kicks ------------------------------------------------------------------------------
def staged(dist):
    """The bot (seat A) faces an idle rival `dist` cells ahead in one row of the Gatehouse."""
    return {"A": (2, 0, 2, +1), "B": (2, 0, 2 + dist, -1)}


@pytest.mark.parametrize("dist", [2, 3, 4])
def test_it_flips_and_dive_kicks_an_idle_rival_in_reach(dist):
    res, ep = run_duel(make_controller(NAME), WaitController(), 1, staged(dist), frames=240)
    assert any(a.startswith(("JUMP_", "RUN_JUMP_")) for a in inputs(res, "A")), inputs(res, "A")
    assert "KICK" in inputs(res, "A")
    assert ep.started["A"] >= 1
    assert ep.landed["A"] >= 1, (dist, ep.started, inputs(res, "A"))
    assert fallbacks(res) == 0


def test_it_does_not_flip_at_a_rival_out_of_reach():
    ctrl = make_controller(NAME)
    res, ep = run_duel(ctrl, WaitController(), 1, {"A": (2, 0, 1, +1), "B": (2, 0, 9, -1)}, frames=12)
    assert ep.started["A"] == 0
    assert ctrl.executor.flips == 0 and ctrl.executor.kick_log == []


def test_it_presses_kick_only_when_the_engine_lists_it():
    res, ep = run_duel(make_controller(NAME), WaitController(), 1, staged(3), frames=240)
    for r in res["traces"]["A"]:
        if r["input"] == "KICK":
            assert r["source"] != "fallback"
    assert fallbacks(res) == 0


def test_the_planner_offers_early_mid_and_late_presses():
    """#291: kicks at early, mid and late presses. The runner asks every 6 frames, so which phase a
    flip's press falls in depends on how much of the current move is left when the flip is queued."""
    from agents.kick_bot import plan_flips
    phases = {p for d in (2, 3, 4) for left in range(0, 8) for _, p in plan_flips(d, left)}
    assert phases == {"early", "mid", "late"}
    assert plan_flips(1, 0) == [] and plan_flips(6, 0) == []      # out of reach: no flip


def test_idle_flips_rotate_between_an_early_and_a_late_press():
    """A flip started from rest at 3 cells could be a running flip (early press) or a standing flip
    (late press); successive flips take the options in turn, so both are pressed."""
    seen = set()
    for turn in range(3):
        ctrl = make_controller(NAME)
        reset = ctrl.executor.reset

        def reset_to(turn=turn, reset=reset, ex=ctrl.executor):
            reset()
            ex.flips = turn                        # as if `turn` flips had been started already

        ctrl.executor.reset = reset_to
        res, ep = run_duel(ctrl, WaitController(), 1, staged(3), frames=200)
        seen |= {k["phase"] for k in ctrl.executor.kick_log}
        assert ep.landed["A"] >= 1, turn
    assert {"early", "late"} <= seen, seen


# --- the bot's model of R-V10 against the engine --------------------------------------------------
@pytest.mark.parametrize("prefix,frames,span,ahead,first,last",
                         [("JUMP_RIGHT", 12, 3, 0, 7, 12), ("RUN_JUMP_RIGHT", 8, 4, 1, 1, 8)])
def test_the_hit_model_agrees_with_the_engine(prefix, frames, span, ahead, first, last):
    from agents.kick_bot import hit_offset
    checked = 0
    for body in range(1, 5 - ahead):          # cells ahead of take-off a flip is started for (dist <= 4)
        for press in range(first, last + 1):
            ep = VersusEpisode(arena.situation("A"), {"A": (2, 0, 2, +1), "B": (2, 0, 2 + ahead + body, -1)},
                               0, guard_posts={})
            ep.step("A", prefix)
            for _ in range(200):
                ep.tick()
                m = ep._duel.motion("A")
                if m and m["effect"] == "flipped" and m["frame"] == press:
                    break
            assert "KICK" in ep.legal_actions("A"), (prefix, press)
            ep.step("A", "KICK")
            for _ in range(12):
                ep.tick()
            engine = bool(ep._duel.rivals["B"].knocked_down)
            assert engine == (hit_offset(press, frames, span, body) == body), (prefix, body, press)
            checked += 1
    assert checked >= 20


# --- against TR-2 and spk4, across starts and seats ---------------------------------------------------
# The eight ground start pairs of the TR-2 tuning set (tools/rl/env.py TUNING_STARTS), both seats and
# both ways round: 32 distinct duels. The seed does not change a greedy duel, the start does.
PAIRS = [(arena.STARTS["A"], arena.STARTS["B"]), ((1, 2, 3, +1), (3, 2, 6, -1)),
         ((1, 2, 8, -1), (4, 2, 4, +1)), ((2, 2, 6, -1), (5, 2, 4, +1)),
         ((3, 2, 1, +1), (6, 2, 6, -1)), ((4, 2, 9, -1), (2, 2, 1, +1)),
         ((5, 2, 5, -1), (1, 2, 9, -1)), ((6, 2, 3, +1), (3, 2, 0, +1))]


def matrix(opp_factory, seed=10_000, frames=1800):
    out = {"games": 0, "started": 0, "landed": 0, "flips": 0, "fallbacks": 0, "aborted": 0,
           "phases": set()}
    for mine_first in (True, False):
        for a, b in PAIRS:
            for seat in "AB":
                other = "B" if seat == "A" else "A"
                mine, theirs = (a, b) if mine_first else (b, a)
                place = {seat: mine, other: theirs}
                ctrl = make_controller(NAME)
                box = {}

                def factory():
                    box["ep"] = Counting(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)
                    return box["ep"]

                res = VersusRunner(factory, {seat: ctrl, other: opp_factory()},
                                   limits=VersusLimits(max_frames=frames), copy_mode="json",
                                   threaded=False, clock=lambda: 0.0).run(seed)
                out["games"] += 1
                out["started"] += box["ep"].started[seat]
                out["landed"] += box["ep"].landed[seat]
                out["flips"] += ctrl.executor.flips
                out["fallbacks"] += fallbacks(res)
                out["aborted"] += res["status"].startswith("aborted")
                out["phases"] |= {k["phase"] for k in ctrl.executor.kick_log}
    return out


@pytest.mark.parametrize("opp", ["ai", "baseline-weapon-spk4"])
def test_it_actually_kicks_the_opponent_across_starts_and_seats(opp):
    r = matrix(lambda: make_controller(opp))
    assert r["games"] == 32
    assert r["started"] >= 10 and r["landed"] >= 5, r      # it flips, presses and lands kicks
    assert r["fallbacks"] == 0 and r["aborted"] == 0, r    # no crash, no fallback, no runner abort


# --- determinism ------------------------------------------------------------------------------
def test_same_seed_same_trace():
    def play():
        res, _ = run_duel(make_controller(NAME), make_controller("baseline-weapon-spk4"), 10_003)
        return json.dumps({"t": res["traces"], "o": res["outcome"], "h": res["final_snapshot_sha256"]},
                          sort_keys=True, default=str)
    assert play() == play()


def test_two_instances_do_not_share_state():
    a, b = make_controller(NAME), make_controller(NAME)
    run_duel(a, WaitController(), 1, staged(3), frames=120)
    assert len(b.executor.kick_log) == 0
    assert a.executor.kick_log


# --- who it will not kick ----------------------------------------------------------------------------
def test_it_never_flips_at_a_blocker_or_a_protected_body():
    from agents.kick_bot import KickExecutor
    blocker = {"armed": True, "stance": "high", "facing": "left", "posture": "standing"}
    assert KickExecutor._blocks(blocker, {}, +1)                 # R-V10: a high stance facing it blocks
    assert not KickExecutor._blocks({**blocker, "stance": "mid"}, {}, +1)
    assert not KickExecutor._blocks({**blocker, "facing": "right"}, {}, +1)
    assert not KickExecutor._blocks({**blocker, "armed": False}, {}, +1)
    ex = KickExecutor(6)
    obs = {"me": {"row": 2, "col": 2, "facing": "right",
                  "motion": {"effect": "flipped", "frame": 7, "frames": 12, "to": [2, 5]}},
           "figures": [{"kind": "rival", "row": 2, "col": 5, "posture": "knocked_down", "armed": False,
                        "stance": None, "facing": "left"}]}
    assert ex.step(obs, ("KICK", "WAIT")) == "WAIT"              # R-V12: the kick would be spent
    assert ex.kick_log == []
