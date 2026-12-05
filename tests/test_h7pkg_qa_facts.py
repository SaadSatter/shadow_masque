"""H7-PKG QA: pin the package's facts (no held-out file is read; code, git objects and the weights only)."""
import hashlib
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SEAL, CAND = "aa2c0dd", "c604be6"
H7_DECISION = "a02144ae433abdf494429ac8b606304bd387282e7460cc35e4e46fdd497d52b1"
STATS = "9ac0fb371449e8b4c2f42ed46dcced86157855769920b58fad3d8dd744be66d0"
WEIGHTS = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"


def _show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True)
    if r.returncode:
        pytest.skip(f"{rev} not in this clone")
    return r.stdout


def test_decision_and_stats_unchanged_since_seal():
    for path, want in (("evaluation/h7_decision.py", H7_DECISION), ("evaluation/stats.py", STATS)):
        assert hashlib.sha256(_show(SEAL, path)).hexdigest() == want
        assert hashlib.sha256(_show(CAND, path)).hexdigest() == want


def test_score_denominator_is_16_and_reference_only_in_wlcheck():
    src = _show(CAND, "evaluation/h7_decision.py").decode()
    assert "N_GAMES = 16" in src and "wilson(t[\"score\"], N_GAMES)" in src
    assert "\"score_share\": t[\"score\"] / N_GAMES" in src
    assert "r[\"score\"]" not in src


def test_run_h7_play_loop_and_decide_input_unchanged_since_seal():
    loop = ("for scenario, start in pairs:", "play(scenario, start, POLICY_CONFIG[seat], 0)",
            "play(scenario, start, REFERENCE_CONFIG, n)",
            "h7_decision.decide(policy_games, reference_games, strata)")
    old, new = _show(SEAL, "tools/eval/run_h7.py").decode(), _show(CAND, "tools/eval/run_h7.py").decode()
    for needle in loop:
        assert needle in old and needle in new


def test_weights_pinned():
    data = _show(CAND, "agents/rl/weights/ppo-scroll-run-3.json")
    assert len(data) == 428208 and hashlib.sha256(data).hexdigest() == WEIGHTS
