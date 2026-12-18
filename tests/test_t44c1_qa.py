"""T44-c1 QA (independent): full-duration recovery on the 5 stuck starts, hidden-information
probes on the new throw gate and patience counter, byte identity of untouched modules, and a sweep
of every dev start for a new sustained-disarm or sweep loop. Dev starts only; never heldout/H7."""

from __future__ import annotations

import copy
import subprocess
from pathlib import Path

import pytest

from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
from evaluation.controllers import DecoyController
from evaluation.spec import episode_factory, load_scenario_file
from pop.seats import WaitController
from pop.versus import OBSERVATION_KEYS
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
FILES = ("tuning", "tuning_ledge", "validation_b")
STUCK = [("tuning", "F5", "F5-c", "A", "standin"), ("tuning_ledge", "F5L", "F5La", "A", "standin"),
         ("tuning_ledge", "F5L", "F5La", "A", "b4"), ("validation_b", "V7", "V7-5", "A", "b4"),
         ("validation_b", "V7", "V7-7", "B", "b4")]
# pop/versus.py re-pinned to the post-fix file: R-V22a (airborne-lunge rule, decision #228), commit f1b3c13.
# PT-5-impl (decision #266 D4): re-pinned f1b3c13 -> 9f13b87 (R-V-PT5 gate cut). History: f1b3c13 (R-V22a).
# Re-pinned again for PT-4 (thrown sword crosses rooms, #249, #266 D3): commit 2bcd1a4 (was f1b3c13).
# INT-PT4-merge: re-pinned 2bcd1a4 -> 614b9b1 (merge of PT-4 onto PT-5: gate cut + throw change). History: f1b3c13, 9f13b87, 2bcd1a4.
# INT-PT6-merge: re-pinned 614b9b1 -> f6d20e6 (merge of PT-6 onto PT-4+PT-5). History: f1b3c13, 9f13b87, 2bcd1a4, 614b9b1.
# PT-7-p1-impl: re-pinned f6d20e6 -> e94b5d0 (PT-7 part 1 engine change, #264.6, #266 D4). History: ... f6d20e6.
# PT-7-pickup: re-pinned e94b5d0 -> e38c39c (pickup breaks the disguise, #277, R-V21). History: ... f6d20e6, e94b5d0.
# INT-P2: re-pinned e38c39c -> 5b7b54b (merge of PT-7 p2 guard combat onto scroll; pop/versus.py of the merge). History: ... e94b5d0, e38c39c.
# RC4-THROW-r1: re-pinned 5b7b54b -> ddcbd86 (THROW_RELEASE 4, display-only epilogue state; #289).
# RC4-DK-r1 (#290.2): re-pinned 5b7b54b -> 14e4f2a (R-V10 dive kick from the flip position). History: ... e38c39c, 5b7b54b.
# RC4-INT: one combined pin, 5b7b54b -> 888172a (merge of RC4-THROW and RC4-DK onto experiment/scroll; the pop/versus.py of that merge; replaces ddcbd86 and 14e4f2a).
# SWEEP-FACE (#347, #349): re-pinned 888172a -> 82af510 (a low-stance sweep block needs facing).
# GUARD-DISARM (#351): re-pinned 82af510 -> 899c1f7 (a guard never disarms, R-V07).
VERSUS_REPIN = "899c1f7"
UNTOUCHED = ("agents/versus_baseline.py", "agents/disguise_baseline.py", "agents/baseline.py",
             "agents/macros.py", "pop/seats.py", "pop/versus.py", "pop/observation.py",
             "pop/interface.py", "pop/versus_runner.py")
BASE = "c4d56d6"


def _opp(st, kind):
    if kind == "b4":
        return make_baseline()
    return {"decoy": DecoyController}.get(st.other_controller, WaitController)()


def _play(fn, scn, sid, seat, kind, wrap=None, frames=None):
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    st = next(s for s in sc.starts if s.id == sid)
    other = "B" if seat == "A" else "A"
    ctl = make_weapon_baseline()
    if wrap:
        ctl = wrap(ctl)
    s = {"armed": 0, "run": 0, "max_unarmed_run": 0}

    def hook(_f, view):
        a = bool(view.observe(seat)["me"]["armed"])
        s["armed"] += a
        s["run"] = 0 if a else s["run"] + 1
        s["max_unarmed_run"] = max(s["max_unarmed_run"], s["run"])

    kw = {"max_frames": frames} if frames else {}
    r = VersusRunner(episode_factory(sc, sid), {seat: ctl, other: _opp(st, kind)},
                     limits=VersusLimits(**kw), threaded=False, on_frame=hook).run(0)
    s["inputs"] = [(x["frame"], x["input"]) for x in r["traces"][seat] if "input" in x]
    s["sweeps"] = sum(1 for _, i in s["inputs"] if "SWEEP" in str(i))
    return s


@pytest.mark.parametrize("c", STUCK, ids=[f"{c[2]}-{c[3]}-{c[4]}" for c in STUCK])
def test_stuck_runs_full_duration_no_endless_sweep(c):
    s = _play(*c)
    assert s["armed"] >= 30
    assert s["sweeps"] <= 150, s["sweeps"]          # c4d56d6: 227 and 506 on two of these


class _Inject:
    def __init__(self, inner):
        self.inner, self.name, self.kind = inner, inner.name, inner.kind

    def reset(self, seed):
        self.inner.reset(seed)

    def decide(self, obs, legal):
        o = copy.deepcopy(obs)
        o.update({"_seed": 12345, "_other": {"me": {"disguised": True, "col": 0}},
                  "_trap_owner": "A", "_game_state": object(), "_rooms": {"x": 1}})
        return self.inner.decide(o, legal)


class _Spy(dict):
    reads: set = set()

    def __getitem__(self, k):
        _Spy.reads.add(k)
        return super().__getitem__(k)

    def get(self, k, default=None):
        _Spy.reads.add(k)
        return super().get(k, default)


class _SpyCtl:
    def __init__(self, inner):
        self.inner, self.name, self.kind = inner, inner.name, inner.kind

    def reset(self, seed):
        self.inner.reset(seed)

    def decide(self, obs, legal):
        return self.inner.decide(_Spy(obs), legal)


@pytest.mark.parametrize("c", STUCK, ids=[f"{c[2]}-{c[3]}-{c[4]}" for c in STUCK])
def test_junk_keys_change_nothing_on_the_throw_start(c):
    clean = _play(*c, frames=900)
    dirty = _play(*c, wrap=_Inject, frames=900)
    assert clean["inputs"] == dirty["inputs"]


def test_only_published_observation_keys_are_read_over_stuck_runs():
    _Spy.reads = set()
    for c in STUCK:
        _play(*c, wrap=_SpyCtl, frames=900)
    assert _Spy.reads and _Spy.reads <= OBSERVATION_KEYS, _Spy.reads - OBSERVATION_KEYS


def test_module_has_no_hidden_imports():
    src = (ROOT / "agents/weapon_baseline.py").read_text()
    for banned in ("import random", "import time", "from random", "from time", "evaluation",
                   "agents.rl", "pop.versus", "pop.engine"):
        assert banned not in src, banned


@pytest.mark.parametrize("path", UNTOUCHED)
def test_untouched_files_equal_the_base_commit(path):
    old = subprocess.run(("git", "show", f"{VERSUS_REPIN if path == 'pop/versus.py' else BASE}:{path}"), cwd=ROOT, capture_output=True)
    if old.returncode:
        pytest.skip("base commit not in this clone")
    assert (ROOT / path).read_bytes() == old.stdout


def test_scope_of_the_fix_branch():
    r = subprocess.run(("git", "diff", "--name-only", BASE, "3c2d7c2"), cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        pytest.skip("shas not in this clone")
    ok = {"agents/weapon_baseline.py", "docs/final/MACROS.md", "tests/test_t44c1_recovery.py",
          "docs/final/orchestration/reports/T44-c1-bug-fix.md"}
    assert set(r.stdout.split()) <= ok


def _all_starts():
    out = []
    for fn in FILES:
        for k, sc in load_scenario_file(f"evaluation/scenarios/{fn}.json").items():
            for st in sc.starts:
                out.append((fn, k, st.id))
    return out


@pytest.mark.parametrize("seat", ["A", "B"])
def test_no_start_has_a_new_sustained_sweep_loop(seat):
    """Every dev start, both opponents: no run sweeps more than 150 times
    (c4d56d6 max was 506; the c1 report says max 120)."""
    worst = []
    for fn, k, sid in _all_starts():
        for kind in ("standin", "b4"):
            s = _play(fn, k, sid, seat, kind)
            worst.append((s["sweeps"], fn, sid, kind, s["max_unarmed_run"]))
    worst.sort(reverse=True)
    assert worst[0][0] <= 150, worst[:5]
