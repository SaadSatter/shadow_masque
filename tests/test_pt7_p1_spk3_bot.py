"""PT-7 part 1 r2 (#275, #276): `baseline-weapon-spk3` = spk2 plus a hold-back on a just-risen rival.
spk2 (agents/protected_aware.py) is unchanged and its tests stay in test_pt7_p1_spk2_bot.py."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import pytest

from agents import modes
from evaluation import controllers as C
from pop import arena
from pop import versus as V
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
NAME = "baseline-weapon-spk3"
SWEEP_BOUND = 150


def test_spk2_file_is_byte_identical_to_3c6ebcd():
    try:
        blob = subprocess.run(["git", "show", "3c6ebcdb78b52444535afa9161b28e68ff86b05e:agents/protected_aware.py"],
                              cwd=ROOT, check=True, capture_output=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("base commit not available")
    assert hashlib.sha256((ROOT / "agents/protected_aware.py").read_bytes()).digest() == hashlib.sha256(blob).digest()


def test_the_name_is_registered_resolved_and_recorded():
    assert NAME in modes.RIVAL_IDS and NAME not in modes.MODE_IDS
    ctrl = C.make_scripted(NAME)
    assert ctrl.name == NAME and ctrl.kind == "scripted"
    d = C.describe(ctrl)
    assert d["version"] == "spk3" and d["bot_module"] == "agents.hold_aware"
    assert modes.make_controller(NAME).name == NAME
    assert C.make_scripted(NAME) is not ctrl
    assert NAME not in C.SPIKE_AWARE and NAME not in C.SPECIALISTS and NAME not in C.PROTECTED_AWARE
    assert C.describe(C.make_scripted("baseline-weapon-spk2"))["version"] == "spk2"


def test_older_modules_do_not_import_the_new_bot():
    for rel in ("agents/baseline.py", "agents/macros.py", "agents/versus_baseline.py", "agents/weapon_baseline.py",
                "agents/spike_aware.py", "agents/protected_aware.py"):
        assert "hold_aware" not in (ROOT / rel).read_text(), rel
    for p in (ROOT / "agents" / "rl").glob("*.py"):
        assert "hold_aware" not in p.read_text(), p


def _spk_sweeps(name, sid, seat):
    from tests.test_t44c1_qa import _play
    return _play("validation_b", "V7", sid, seat, "b4", wrap=lambda _c: modes.make_controller(name))["sweeps"]


@pytest.mark.parametrize("sid,seat", [("V7-7", "A"), ("V7-7", "B"), ("V7-2", "A"), ("V7-2", "B")])
def test_spk3_has_no_sustained_sweep_loop(sid, seat):
    assert _spk_sweeps(NAME, sid, seat) <= SWEEP_BOUND


def test_spk2_still_has_the_v7_2_seat_b_chain_so_the_hold_is_what_removes_it():
    assert _spk_sweeps("baseline-weapon-spk2", "V7-2", "B") > SWEEP_BOUND


class _FeltThenFree(VersusEpisode):
    """B is held down until frame 30, then rises on its own; `rose` is the first frame it is up."""
    rose = None

    def tick(self):
        super().tick()
        b = self._duel.rivals["B"]
        if self._duel.frames < 30:
            b.knocked_down = max(b.knocked_down, 3)
        elif b.knocked_down == 0 and type(self).rose is None:
            type(self).rose = self._duel.frames


def _strikes_after_rise(name):
    a, b = (6, 2, 3, +1), (6, 2, 4, -1)
    _FeltThenFree.rose = None

    def factory():
        return _FeltThenFree(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})
    r = VersusRunner(factory, {"A": modes.make_controller(name), "B": WaitController()},
                     limits=VersusLimits(max_frames=90), threaded=False).run(0)
    rose = _FeltThenFree.rose
    assert rose is not None
    return rose, [f for f, i in ((x["frame"], x["input"]) for x in r["traces"]["A"] if "input" in x)
                  if i in ("LUNGE", "SWEEP") and f >= rose]


def test_spk3_holds_back_after_the_target_rises_and_then_strikes():
    from agents import hold_aware as H
    rose, strikes = _strikes_after_rise(NAME)
    assert strikes, "the hold is a delay, not a ban"
    assert min(strikes) - rose >= H.HOLD_FRAMES


def test_spk2_control_strikes_the_moment_the_target_rises():
    from agents import hold_aware as H
    rose, strikes = _strikes_after_rise("baseline-weapon-spk2")
    assert strikes and min(strikes) - rose < H.HOLD_FRAMES


def test_the_hold_is_one_constant_no_longer_than_the_engines_recovery_window():
    from agents import hold_aware as H
    assert 0 < H.HOLD_FRAMES <= V.INVULNERABLE_FRAMES
    assert H.HOLD_FRAMES == V.SWEEP_FRAMES
