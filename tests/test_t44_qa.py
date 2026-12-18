"""T44 QA (independent): byte identity against the base commit, hidden-information injection,
determinism, seat swap, legal-list fuzz, evidence hygiene. Synthetic starts only; never heldout/H7."""

from __future__ import annotations

import copy
import json
import random
import subprocess
from pathlib import Path

import pytest

from agents.macros import MACROS, RESERVED
from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
from tests.test_t44_support import episode, run, start

ROOT = Path(__file__).resolve().parent.parent
BASE = "07a141e"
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
FROZEN = ("agents/versus_baseline.py", "agents/disguise_baseline.py", "agents/baseline.py",
          "agents/macros.py", "pop/seats.py", "pop/versus.py", "pop/observation.py",
          "pop/interface.py", "pop/versus_runner.py")


def _git(*a) -> bytes | None:
    r = subprocess.run(("git", *a), cwd=ROOT, capture_output=True)
    return r.stdout if r.returncode == 0 else None


@pytest.mark.parametrize("path", FROZEN)
def test_frozen_files_equal_the_base_commit_byte_for_byte(path):
    old = _git("show", f"{VERSUS_REPIN if path == 'pop/versus.py' else BASE}:{path}")
    if old is None:
        pytest.skip("base commit not in this clone")
    assert (ROOT / path).read_bytes() == old


def test_macro_vocabulary_unchanged():
    assert MACROS == ("BLEND", "DISGUISE", "WAIT", "FOLLOW", "STRIKE", "FLEE", "CLIMB", "SEARCH")
    assert RESERVED == ("RIG_TRAP",)


class _Inject:
    """Wraps a controller; hands it the observation plus junk 'hidden' keys. A policy that read
    them (or whose output depended on them) would diverge from the clean run."""

    def __init__(self, inner):
        self.inner, self.name, self.kind = inner, inner.name, inner.kind

    def reset(self, seed):
        self.inner.reset(seed)

    def decide(self, obs, legal):
        o = copy.deepcopy(obs)
        o.update({"_seed": 12345, "_other": {"me": {"disguised": True, "col": 0}}, "_trap_owner": "A",
                  "_game_state": object(), "_rooms": {"x": 1}})
        return self.inner.decide(o, legal)


ST = start()
FRAMES = 500


def test_hidden_keys_in_the_observation_change_nothing():
    ef = episode(ST, FRAMES)
    clean = run(make_weapon_baseline, ef, FRAMES, opponent=make_baseline())
    dirty = run(lambda: _Inject(make_weapon_baseline()), ef, FRAMES, opponent=make_baseline())
    assert clean["inputs"] == dirty["inputs"]


def test_same_seed_twice_is_identical_and_seat_swap_runs():
    for subject in ("A", "B"):
        ef = episode(ST, FRAMES)
        a = run(make_weapon_baseline, ef, FRAMES, opponent=make_baseline(), seed=3, subject=subject)
        b = run(make_weapon_baseline, ef, FRAMES, opponent=make_baseline(), seed=3, subject=subject)
        assert a["inputs"] == b["inputs"] and a["final_sha"] == b["final_sha"]
        assert a["inputs"], f"seat {subject} sent nothing"


def test_a_reused_controller_after_reset_replays_exactly():
    ctrl = make_weapon_baseline()
    ef = episode(ST, FRAMES)
    a = run(lambda: ctrl, ef, FRAMES, opponent=make_baseline(), seed=1)
    b = run(lambda: ctrl, ef, FRAMES, opponent=make_baseline(), seed=1)
    assert a["inputs"] == b["inputs"]


def test_decisions_survive_random_legal_lists_and_stay_inside_them():
    """Fuzz: replay real observations with randomly reduced legal lists. The output is always a
    member of the legal list (or WAIT) and nothing raises."""
    frames = []

    class Rec:
        name, kind = "rec", "scripted"

        def __init__(self):
            self.c = make_weapon_baseline()

        def reset(self, s):
            self.c.reset(s)

        def decide(self, o, legal):
            frames.append((copy.deepcopy(o), tuple(legal)))
            return self.c.decide(o, legal)

    run(Rec, episode(ST, 400, disarmed=("A",)), 400, opponent=make_baseline())
    assert len(frames) > 20
    rng = random.Random(7)
    ctrl = make_weapon_baseline()
    ctrl.reset(0)
    for obs, legal in frames:
        sub = tuple(a for a in legal if rng.random() < 0.6) or legal[:1]
        out = ctrl.decide(copy.deepcopy(obs), sub)
        assert out in sub or out == "WAIT", (out, sub)


def test_committed_evidence_names_no_heldout_or_h7():
    base = ROOT / "docs/final/orchestration/evidence/T44"
    text = (base / "episodes.json").read_text() + (base / "summary.txt").read_text()
    low = text.lower()
    assert "heldout" not in low and "h7" not in low
    json.loads((base / "episodes.json").read_text())


def test_default_rival_ids_and_modes_unchanged():
    from agents import modes
    assert len(modes.MODE_IDS) == 3
    assert "baseline-weapon" in modes.RIVAL_IDS and "baseline-weapon" not in modes.MODE_IDS
