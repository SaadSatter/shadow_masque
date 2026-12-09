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
    res, ep = run_duel(make_controller(NAME), WaitController(), 1,
                       {"A": (2, 0, 1, +1), "B": (2, 0, 14, -1)}, frames=30)
    assert ep.started["A"] == 0
    assert not any(a.startswith(("JUMP_", "RUN_JUMP_")) for a in inputs(res, "A"))


def test_it_presses_kick_only_when_the_engine_lists_it():
    res, ep = run_duel(make_controller(NAME), WaitController(), 1, staged(3), frames=240)
    for r in res["traces"]["A"]:
        if r["input"] == "KICK":
            assert r["source"] != "fallback"
    assert fallbacks(res) == 0


def test_presses_cover_early_mid_and_late_in_the_flip():
    """Across target distances and run-ups the bot presses at more than one phase of the flip
    (early, mid, late thirds of the move), as #291 asks of the kicking opponent."""
    phases = set()
    for dist in (2, 3, 4):
        for seed in range(6):
            ctrl = make_controller(NAME)
            run_duel(ctrl, WaitController(), seed, staged(dist), frames=240)
            phases |= {p["phase"] for p in ctrl.executor.kick_log}
    assert {"early", "mid", "late"} <= phases, phases


# --- against TR-2 and spk4, across seeds --------------------------------------------------------
def tr2():
    return make_controller("ai")


@pytest.mark.parametrize("opp", ["tr2", "baseline-weapon-spk4"])
def test_it_actually_kicks_against_the_opponent_across_seeds(opp):
    kicks = landed = games = 0
    for seed in range(10_000, 10_012):
        other = tr2() if opp == "tr2" else make_controller(opp)
        res, ep = run_duel(make_controller(NAME), other, seed)
        games += 1
        kicks += ep.started["A"]
        landed += ep.landed["A"]
        assert fallbacks(res) == 0, (opp, seed, res["seats"])
        assert res["status"] != "aborted:max_fallbacks:A"
    assert kicks >= 3, (opp, kicks, games)
    assert landed >= 1, (opp, landed, kicks)


def test_it_kicks_from_both_seats():
    ok = {"A": 0, "B": 0}
    for seat in "AB":
        for seed in range(10_000, 10_010):
            other = make_controller("baseline-weapon-spk4")
            ctrls = {seat: make_controller(NAME), ("B" if seat == "A" else "A"): other}
            ep_box = {}

            def factory():
                ep_box["ep"] = Counting(arena.situation("A"), arena.STARTS, 0, 3600, arena.GUARD_POSTS)
                return ep_box["ep"]

            VersusRunner(factory, ctrls, limits=VersusLimits(max_frames=900), copy_mode="json",
                         threaded=False, clock=lambda: 0.0).run(seed)
            ok[seat] += ep_box["ep"].started[seat]
    assert ok["A"] >= 1 and ok["B"] >= 1, ok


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
