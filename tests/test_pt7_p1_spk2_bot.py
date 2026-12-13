"""PT-7 part 1: the new sword bot `baseline-weapon-spk2` (#266 D1b, #273). Failing first."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from agents import modes
from evaluation import controllers as C
from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
NAME = "baseline-weapon-spk2"

# sha256 of the locked and prior-version bot files at be6afaf (the PT-7 part 1 base); the new bot
# is written in new files only (#268, #273).
UNCHANGED = {
    "agents/baseline.py": None, "agents/macros.py": None, "agents/versus_baseline.py": None,
    "agents/weapon_baseline.py": None, "agents/spike_aware.py": None,
}


def _base_blob(rel: str) -> bytes:
    import subprocess
    try:
        return subprocess.run(["git", "show", f"be6afaf34eab72812b3ba3859148f11289a7d875:{rel}"],
                              cwd=ROOT, check=True, capture_output=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("base commit not available")


@pytest.mark.parametrize("rel", sorted(UNCHANGED))
def test_locked_and_prior_bot_files_are_byte_identical_to_the_base(rel):
    assert hashlib.sha256((ROOT / rel).read_bytes()).digest() == hashlib.sha256(_base_blob(rel)).digest()


def test_the_name_is_registered_resolved_and_recorded():
    assert NAME in modes.RIVAL_IDS and NAME not in modes.MODE_IDS
    ctrl = C.make_scripted(NAME)
    assert ctrl.name == NAME and ctrl.kind == "scripted"
    d = C.describe(ctrl)
    assert d["version"] == "spk2" and d["bot_module"] == "agents.protected_aware"
    assert modes.make_controller(NAME).name == NAME
    assert C.make_scripted(NAME) is not ctrl
    assert NAME not in C.SPIKE_AWARE and NAME not in C.SPECIALISTS


# CHANGED (#282, ruling under #264.6): "baseline-weapon-spk4" -> "baseline-weapon-spk5". spk4 now exists
# (decision #282), so the guard against an accidental registration moves to the next name.
@pytest.mark.parametrize("name", ["baseline-weapon-spk5","baseline-4-spk2", "baseline-disguise-spk2"])
def test_other_spk2_names_do_not_exist(name):
    with pytest.raises(ValueError):
        C.make_scripted(name)


def test_the_locked_modules_do_not_import_the_new_bot():
    for rel in ("agents/baseline.py", "agents/macros.py", "agents/versus_baseline.py",
                "agents/weapon_baseline.py", "agents/spike_aware.py"):
        assert "protected_aware" not in (ROOT / rel).read_text(), rel
    for p in (ROOT / "agents" / "rl").glob("*.py"):
        assert "protected_aware" not in p.read_text(), p


class _Downed(VersusEpisode):
    """B is held in a knockdown for the whole run (the runner resets the episode, so a counter set
    in the factory would not survive)."""

    def tick(self):
        super().tick()
        self._duel.rivals["B"].knocked_down = max(self._duel.rivals["B"].knocked_down, 5)


def _inputs(name, a, b, downed=None, frames=36):
    def factory():
        return _Downed(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})
    r = VersusRunner(factory, {"A": modes.make_controller(name), "B": WaitController()},
                     limits=VersusLimits(max_frames=frames), threaded=False).run(0)
    return [(x["frame"], x["input"]) for x in r["traces"]["A"] if "input" in x]


@pytest.mark.parametrize("start", [((6, 2, 3, +1), (6, 2, 4, -1)), ((6, 2, 2, +1), (6, 2, 3, -1))])
def test_the_new_bot_never_lunges_or_sweeps_a_protected_body(start):
    a, b = start
    assert not any(i in ("LUNGE", "SWEEP") for _, i in _inputs(NAME, a, b, downed=True))


def test_the_spk1_weapon_bot_still_strikes_a_downed_body_control():
    a, b = (6, 2, 3, +1), (6, 2, 4, -1)
    assert any(i in ("LUNGE", "SWEEP") for _, i in _inputs("baseline-weapon-spk1", a, b, downed=True))


SWEEP_BOUND = 150


def _spk2_sweeps(sid, seat):
    from tests.test_t44c1_qa import _play
    return _play("validation_b", "V7", sid, seat, "b4", wrap=lambda _ctl: modes.make_controller(NAME))["sweeps"]


@pytest.mark.parametrize("sid,seat", [("V7-7", "A"), ("V7-7", "B"), ("V7-2", "A")])
def test_the_new_bot_has_no_sustained_sweep_loop_where_the_historical_one_has(sid, seat):
    """The #266 D1b symptom (457 sweeps at V7-7 seat B against the historical bound of 150). Measured
    for the new bot; the bar for it is still pending (#270)."""
    assert _spk2_sweeps(sid, seat) <= SWEEP_BOUND


@pytest.mark.xfail(strict=False, reason="FINDING (PT-7-p1-impl): at V7-2 seat B the new bot still sweeps 194 "
                   "times (spk1: 513). It is no longer sweeping a protected body; it sweeps the opponent "
                   "again each time it rises, unarmed, so the duel becomes a sweep chain. Not fixed here: "
                   "#273 limits spk2 to 'no strike on a protected downed body'.")
def test_the_new_bot_sweep_chain_at_v7_2_seat_b_is_a_known_finding():
    assert _spk2_sweeps("V7-2", "B") <= SWEEP_BOUND
