"""INT-P Gate 1 (QA): pins the facts the proposal states, read-only.

No H7 or other held-out file is opened. The frozen-commit check is reproduced from git names only
and a fixed commit constant; `run_h7.check_frozen` itself is not called.
"""
import hashlib
import subprocess
import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RUN_WEIGHTS = Path("/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978/"
                   "tools/rl/logs/scroll-run-3/weights.json")
CANDIDATE_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"
FROZEN = "58b6115147b95707147b4455d2aed281529e38cf"


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def test_encoder_and_executor_hash_prefixes_equal_the_proposal():
    assert _sha(ROOT / "agents/rl/encoder.py").startswith("635138f621e826e9")
    assert _sha(ROOT / "agents/macros.py").startswith("70a664a12bcfe4d7")


@pytest.mark.skipif(not RUN_WEIGHTS.is_file(), reason="run folder not on this machine")
def test_candidate_weights_hash_and_load_without_warning():
    from agents.rl import encoder, policy
    assert _sha(RUN_WEIGHTS) == CANDIDATE_SHA
    assert RUN_WEIGHTS.stat().st_size == 428208
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        net = policy.load_net(RUN_WEIGHTS, CANDIDATE_SHA)
    assert tuple(net.sizes) == (251, 64, 64, 9)
    assert encoder.N_FEATURES == 251
    assert getattr(net, "encoder_valid", True) is True


def test_a_wrong_hash_is_refused_and_ppo_run_1_is_encoder_invalid():
    from agents.rl import policy
    with pytest.raises(policy.WeightsError):
        policy.load_net(policy.SHIPPED_WEIGHTS, "0" * 64)
    assert policy.SHIPPED_SHA256 in policy.INVALID_FOR_ENCODER
    assert policy.SHIPPED_WEIGHTS.stat().st_size == 429906


def test_run_h7_frozen_check_would_refuse_today_by_names_only():
    """Reproduces `check_frozen`'s rule: HEAD vs the frozen commit outside the allowed files."""
    sys_path = str(ROOT)
    import sys
    sys.path.insert(0, sys_path)
    from tools.eval import run_h7
    probe = subprocess.run(["git", "cat-file", "-e", FROZEN + "^{commit}"], cwd=ROOT, capture_output=True)
    if probe.returncode != 0:
        pytest.skip("frozen commit not in this clone")
    names = subprocess.run(["git", "diff", "--name-only", "--no-renames", f"{FROZEN}..HEAD"], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.split()
    extra = sorted(set(names) - run_h7.allowed_after_seal())
    code = [n for n in extra if not n.startswith(("docs/", "tests/"))]
    assert extra, "expected a refusal today (proposal section 7.1)"
    assert len(code) >= 20, code
