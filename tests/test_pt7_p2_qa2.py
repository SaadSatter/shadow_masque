"""QA2 for SPK4 (decision #282): independent checks of `baseline-weapon-spk4` on top of the
QA-PT7p2-1 fix cycle. Read-only: no production file or existing test is edited."""

from __future__ import annotations

import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from agents import lunge_aware as L
from agents.hold_aware import HoldAwareWeaponExecutor
from tests.test_pt7_p2_qa import _guard_attack_loop

ROOT = Path(__file__).resolve().parent.parent
PRIOR = "09ba56589c118b54ce3bbddc2becdf338337d0fb"
SPK4_HEAD = "5a278d5"  # head of the SPK4 task (INT-P2-fix)
LEGAL = ("WAIT", "LUNGE", "SWEEP", "STANCE_UP", "STANCE_DOWN")


def _ctx(me_armed=True, me_stance="mid", legal=LEGAL):
    return SimpleNamespace(me={"armed": me_armed, "stance": me_stance, "facing": "right", "row": 1, "col": 3},
                           obs={"room": 4}, legal=legal)


def _guard(kind="guard", stance="mid", posture="standing", col=5):
    return {"kind": kind, "row": 1, "col": col, "stance": stance, "posture": posture,
            "armed": True, "facing": "left"}


def _ex(seen_col=5, decisions=20):
    ex = L.LungeAwareWeaponExecutor(6)
    ex.reset()
    ex.decisions = decisions
    if seen_col is not None:
        ex._down_seen[(4, 1, seen_col)] = 1          # seen knocked down long ago (hold elapsed)
    return ex


def test_a_risen_guard_is_never_swept_by_spk4_but_a_never_downed_one_is():
    for stance in ("mid", "high"):
        assert _ex()._attack(_ctx(me_stance="low"), _guard(stance=stance)) == "LUNGE"
    assert _ex(seen_col=None)._attack(_ctx(), _guard()) == "SWEEP"       # spk3 behaviour kept


def test_stance_change_comes_before_the_lunge_when_heights_match():
    # equal heights: change height first (the guard mirrors stance after a delay, R-V05 / R-V15)
    assert _ex()._attack(_ctx(me_stance="mid"), _guard(stance="mid")) == "STANCE_UP"
    assert _ex()._attack(_ctx(me_stance="high"), _guard(stance="high")) == "STANCE_DOWN"
    # differing heights: lunge at once
    assert _ex()._attack(_ctx(me_stance="high"), _guard(stance="mid")) == "LUNGE"


def test_the_hold_back_still_applies_first():
    assert _ex(decisions=2)._attack(_ctx(), _guard()) == "WAIT"          # risen less than 6 frames ago


def test_an_unarmed_spk4_falls_back_to_spk3():
    ctx = _ctx(me_armed=False)
    assert _ex()._attack(ctx, _guard()) == HoldAwareWeaponExecutor._attack(_ex(), ctx, _guard())


def test_a_knocked_down_guard_is_still_never_struck():
    assert _ex()._attack(_ctx(), _guard(posture="knocked_down")) == "WAIT"


def test_finding_for_saad_a_disguised_rival_that_shows_as_a_guard_is_lunged_like_a_risen_guard():
    """Not a defect (#282 says a risen guard; R-V18 makes a disguised rival show `kind: guard`). The bot
    cannot tell them apart from its own observation, so it lunges a risen disguised rival it saw down."""
    assert _ex()._attack(_ctx(me_stance="low"), _guard(kind="guard")) == "LUNGE"
    # a figure shown as an undisguised rival that was seen down is not lunged: spk3 behaviour (sweep)
    assert _ex()._attack(_ctx(), _guard(kind="rival")) == "SWEEP"


def test_spk4_source_reads_no_private_state():
    src = (ROOT / "agents" / "lunge_aware.py").read_text()
    for word in ("_hearts", "import pop", "from pop", "GameState", "_duel"):
        assert word not in src, word


@pytest.mark.parametrize("seat,sid", [("A", "D1-a"), ("B", "D1-a-B")])
def test_spk4_is_deterministic_same_start_twice_and_ends(seat, sid):
    a = _guard_attack_loop("tuning", "D1", sid, seat, "standin", "baseline-weapon-spk4")
    b = _guard_attack_loop("tuning", "D1", sid, seat, "standin", "baseline-weapon-spk4")
    assert a == b and a[1] != "draw:time_up"


# Endpoint pinned to the SPK4 task head (not HEAD): HEAD-relative diffs break once other work merges in.
def test_the_only_existing_test_changed_since_09ba565_is_the_spk5_token():
    names = subprocess.run(["git", "diff", "--name-only", PRIOR, SPK4_HEAD, "--", "tests"], cwd=ROOT,
                           capture_output=True, text=True).stdout.split()
    if not names:
        pytest.skip("prior commit not available or no test diff")
    assert set(names) <= {"tests/test_spk4_bot.py", "tests/test_pt7_p1_spk2_bot.py", "tests/test_pt7_p2_qa2.py"}, names
    diff = subprocess.run(["git", "diff", "-U0", PRIOR, SPK4_HEAD, "--", "tests/test_pt7_p1_spk2_bot.py"], cwd=ROOT,
                          capture_output=True, text=True).stdout
    removed = [l for l in diff.splitlines() if l.startswith("-") and not l.startswith("---")]
    added = [l for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    assert len(removed) == 1 and "baseline-weapon-spk4" in removed[0]
    assert any("baseline-weapon-spk5" in l for l in added)
    assert not any("parametrize" in l and "spk4" in l for l in added)


def test_spk2_and_spk3_sources_are_byte_identical_to_the_prior_review():
    for rel in ("agents/protected_aware.py", "agents/hold_aware.py", "agents/spike_aware.py"):
        r = subprocess.run(["git", "diff", "--quiet", PRIOR, "HEAD", "--", rel], cwd=ROOT)
        assert r.returncode == 0, rel
