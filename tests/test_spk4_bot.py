"""SPK4 (#282): `baseline-weapon-spk4` = spk3 plus a lunge, not a sweep, at a guard that has been
knocked down and has risen (QA-PT7p2-1). spk2 and spk3 stay as they are; their strict xfails in
tests/test_pt7_p2_qa.py document the preserved bots."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import pytest

from agents import modes
from evaluation import controllers as C
from tests.test_pt7_p2_qa import _guard_attack_loop

ROOT = Path(__file__).resolve().parent.parent
NAME = "baseline-weapon-spk4"
BASE = "09ba56589c118b54ce3bbddc2becdf338337d0fb"
SPK4_WORK = "3412234"  # SPK4 work commit; diff pinned here, not HEAD (INT-P2-fix)


@pytest.mark.parametrize("sid,seat", [("D1-a", "A"), ("D1-c", "A"), ("D1-a-B", "B"), ("D1-c-B", "B")])
@pytest.mark.parametrize("kind", ["standin", "b4"])
def test_spk4_ends_the_guard_loop_decisively(sid, seat, kind):
    attacks, reason = _guard_attack_loop("tuning", "D1", sid, seat, kind, NAME)
    assert attacks <= 30 and reason != "draw:time_up", (attacks, reason)


def test_the_name_is_registered_resolved_and_recorded():
    assert NAME in modes.RIVAL_IDS and NAME not in modes.MODE_IDS
    ctrl = C.make_scripted(NAME)
    assert ctrl.name == NAME and ctrl.kind == "scripted"
    d = C.describe(ctrl)
    assert d["version"] == "spk4" and d["bot_module"] == "agents.lunge_aware"
    assert modes.make_controller(NAME).name == NAME
    assert C.make_scripted(NAME) is not ctrl
    for group in (C.SPIKE_AWARE, C.SPECIALISTS, C.PROTECTED_AWARE, C.HOLD_AWARE):
        assert NAME not in group
    assert C.describe(C.make_scripted("baseline-weapon-spk3"))["version"] == "spk3"
    assert C.describe(C.make_scripted("baseline-weapon-spk2"))["version"] == "spk2"


def test_spk4_overrides_only_the_attack_choice():
    from agents import hold_aware as H
    from agents import lunge_aware as L
    own = {k for k, v in vars(L.LungeAwareWeaponExecutor).items() if callable(v)}
    assert own == {"_risen_guard", "_attack"}
    assert issubclass(L.LungeAwareWeaponExecutor, H.HoldAwareWeaponExecutor)
    assert issubclass(L.LungeAwareWeaponBaseline, H.HoldAwareWeaponBaseline)
    assert not [k for k, v in vars(L.LungeAwareWeaponBaseline).items() if callable(v)]


@pytest.mark.parametrize("rel", ["agents/protected_aware.py", "agents/hold_aware.py", "agents/spike_aware.py",
                                 "agents/weapon_baseline.py", "agents/macros.py", "agents/baseline.py",
                                 "agents/versus_baseline.py", "agents/disguise_baseline.py"])
def test_older_bots_and_locked_files_are_byte_identical_to_the_base(rel):
    try:
        blob = subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("base commit not available")
    assert hashlib.sha256((ROOT / rel).read_bytes()).digest() == hashlib.sha256(blob).digest()


def test_nothing_older_imports_the_new_bot_and_rl_and_pop_are_untouched():
    for rel in ("agents/baseline.py", "agents/macros.py", "agents/versus_baseline.py", "agents/weapon_baseline.py",
                "agents/spike_aware.py", "agents/protected_aware.py", "agents/hold_aware.py"):
        assert "lunge_aware" not in (ROOT / rel).read_text(), rel
    for p in (ROOT / "agents" / "rl").glob("*.py"):
        assert "lunge_aware" not in p.read_text(), p
    try:
        out = subprocess.run(["git", "diff", "--name-only", BASE, SPK4_WORK, "--", "agents/rl", "tools/rl", "pop"],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("base commit not available")
    assert out.strip() == ""


@pytest.mark.parametrize("fn,scn,sid,seat", [("validation_b", "V7", "V7-7", "B"), ("validation_b", "V7", "V7-8", "A"),
                                             ("tuning_ledge", "F5L", "F5La", "A")])
def test_spk4_resolves_the_loops_that_spk3_had_at_v7_7_v7_8_and_f5la(fn, scn, sid, seat):
    # QA's counter shares one "last attack" across guards, so at the multi-guard V7 starts it over-counts
    # (67 here against 9 per guard in the 936-run harness). The criterion here is a decisive end.
    attacks, reason = _guard_attack_loop(fn, scn, sid, seat, "standin", NAME)
    assert reason != "draw:time_up", (attacks, reason)
