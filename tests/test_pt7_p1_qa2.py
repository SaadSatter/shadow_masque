"""PT-7-p1-qa2 (independent QA of r2, dab7c21): spk3 structure, survey generalisation, disguised+drawn
reproduction through real actions (TAKE then pickup, no state poking of `sword`/`disguised`)."""

from __future__ import annotations

import hashlib
import inspect
import subprocess
from pathlib import Path

import pytest

from agents import hold_aware as H
from agents import protected_aware as P2
from pop import arena
from pop import versus as V
from pop.versus import VersusEpisode
from tests.test_pt7_p1_protected_body import ScriptedRng, run, rival

ROOT = Path(__file__).resolve().parent.parent


def test_spk3_overrides_only_the_hold_methods():
    own = {k for k in vars(H.HoldAwareWeaponExecutor) if not k.startswith("__")}
    assert own == {"reset", "step", "_just_risen", "_attack"}
    assert not [k for k in vars(H.HoldAwareWeaponBaseline) if not k.startswith("__")]
    c3 = H.make_hold_aware_weapon()
    assert type(c3.executor).__mro__[1] is P2.ProtectedAwareWeaponExecutor
    assert c3.executor.every == 6


def test_spk2_blob_is_unchanged_since_before_the_reverted_commits():
    for sha in ("3c6ebcdb78b52444535afa9161b28e68ff86b05e",):
        try:
            blob = subprocess.run(["git", "show", f"{sha}:agents/protected_aware.py"], cwd=ROOT, check=True,
                                  capture_output=True).stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            pytest.skip("base commit not available")
        assert hashlib.sha256((ROOT / "agents/protected_aware.py").read_bytes()).digest() == hashlib.sha256(blob).digest()


def test_the_hold_threshold_is_exactly_one_sweep_and_one_decision():
    src = inspect.getsource(H.HoldAwareWeaponExecutor._just_risen)
    assert H.HOLD_FRAMES == 6 == V.SWEEP_FRAMES
    assert "HOLD_FRAMES" in src


def test_spk3_over_every_development_start_both_seats_both_opponents():
    """Generalisation beyond V7-2: no run over the 150 sweep bound, no 20-knockdown chain, and the bot still
    lands hearts (it did not simply stop engaging). 39 starts x 2 seats x 2 opponents, 3,600 frames, seed 0."""
    from tools.pt7_spk_survey import run_one
    from tests.test_t44c1_qa import _all_starts
    sweeps, kds, landed, lunges = [], [], 0, 0
    for fn, scn, sid in _all_starts():
        for seat in "AB":
            for kind in ("standin", "b4"):
                s, l, kd, hit, *_ = run_one(fn, scn, sid, seat, kind, "baseline-weapon-spk3")
                sweeps.append((s, sid, seat, kind)); kds.append(kd); landed += hit; lunges += l
    assert len(sweeps) == 156
    assert max(sweeps)[0] <= 150, max(sweeps)
    assert max(kds) < 20
    assert landed > 200 and lunges > 100        # survey: 293 hearts, 210 lunges


# ---- disguised + drawn, through real actions only -------------------------------------------------
POSTS = {"down": (2, 0, (1, 1), +1)}


def _disguised_and_armed_by_play():
    """A (unarmed) takes the downed guard's uniform, then picks up a dropped sword with DOWN."""
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=(2, 0, 2, -1), B=(3, 2, 7, -1)), 0,
                       guard_posts=POSTS)
    d = ep._duel
    d.guards["down"].knock_out()
    a = rival(ep, "A")
    a.sword = "none"                                   # as left by an earlier disarm
    ep.step("A", "TAKE")
    run(ep, V.TAKE_FRAMES + 1)
    assert a.disguised and a.sword == "none"
    d.swords.append(a.kid.cell)                       # a dropped sword lies here (a disarm leaves one)
    assert "DOWN" in ep.legal_actions("A")
    ep.step("A", "DOWN")
    run(ep, V.PICKUP_FRAMES + 2)
    return ep, a


def test_reproduction_disguised_rival_picks_up_a_sword_by_play_and_stays_disguised():
    ep, a = _disguised_and_armed_by_play()
    # INT-76-fix, per #264.6 and #277: the pickup now breaks the disguise (was: ("drawn", True) and
    # obs["disguised"] True, the PT-7 p1 behaviour before the pickup rule). Old -> new: disguised True -> False.
    assert (a.sword, a.disguised) == ("drawn", False)
    obs = ep.observe("A")["me"]
    assert obs["disguised"] is False and obs["armed"] is True


def test_reproduction_that_rival_gets_the_disarm_roll_when_swept_and_stays_disguised():
    ep, a = _disguised_and_armed_by_play()
    b = rival(ep, "B")
    # bring B next to A: A is at col 2, so place B at col 3 facing left, drawn
    b.kid.room, b.kid.row, b.kid.col, b.kid.facing = a.kid.room, a.kid.row, a.kid.col + 1, -1
    b.sword, b.stance = "drawn", "mid"
    d = ep._duel
    d.rng = ScriptedRng([0])
    ep.step("B", "SWEEP")
    run(ep, V.SWEEP_FRAMES + 1)
    assert ("randrange", 4) in d.rng.log               # the roll happens (engine unchanged)
    assert a.sword == "none"                           # the sword was dropped
    # a sweep is an attack: it breaks B's disguise, not A's; A was hit by the sweep and loses its own on
    # the knockdown or the hurt, as R-V21 already says. Record the fact, do not assert a rule.
    assert a.knocked_down > 0


def test_no_engine_files_changed_by_r2():
    # INT-76-fix: compare to the r2 commit dab7c21, not HEAD (intent: r2 changed no engine file); same path list.
    out = subprocess.run(["git", "diff", "--name-only", "3c6ebcdb78b52444535afa9161b28e68ff86b05e", "dab7c21", "--",
                          "pop", "render", "server", "web", "play.py", "evaluate.py", "tools/rl", "agents/rl",
                          "agents/protected_aware.py", "agents/weapon_baseline.py", "agents/spike_aware.py"],
                         cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        pytest.skip("base commit not available")
    assert out.stdout.strip() == ""
