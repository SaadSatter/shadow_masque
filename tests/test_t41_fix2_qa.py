"""T41-fix2 short Gate 1 (QA): the H7 ledger and refusals files against the dirty-tree check.

Synthetic files in a temp git repo only. No real H7, no weights, no training.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from evaluation import suite
from tests.test_t41_fix2_run_h7 import Stub, fake_runner, seal
from tools.eval import run_h7 as R


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "evaluation" / "heldout").mkdir(parents=True)
    (root / "evaluation" / "heldout" / "README.md").write_text("x\n")
    for cmd in (["init", "-q"], ["add", "-A"],
                ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init"]):
        subprocess.run(["git", *cmd], cwd=root, check=True, capture_output=True)
    return root


def _kw(root: Path, f, m, git):
    return dict(h7_path=f, manifest_path=m, ledger_path=root / "evaluation/heldout/h7_ledger.jsonl",
                out_dir=root.parent / "out", policy_key="k" * 64, policy_factory=Stub,
                seed_key=suite.DRY_RUN_KEY, key_id=suite.DRY_RUN_KEY_ID, git=git,
                trial_runner=fake_runner({}))


def test_first_legitimate_run_is_not_blocked_by_its_own_claim(tmp_path):
    """The claim line is written after the tree check, so the first run passes."""
    root = _repo(tmp_path)
    f, m = seal(tmp_path)
    rep = R.run_h7(**_kw(root, f, m, suite.git_state(root)))
    assert rep["decision"]["n_games"] == 16
    # T41-fix3 (QA-F1): the h7 ledger is exempt, so the tree stays clean; a repeat run is still
    # refused, as "already run" (the ledger is read before the tree check)
    assert suite.git_state(root)["dirty"] is False
    with pytest.raises(R.H7Error, match="already run"):
        R.run_h7(**_kw(root, f, m, suite.git_state(root)))


def test_a_refusal_record_does_not_make_the_next_legitimate_attempt_dirty(tmp_path):
    """A refused attempt (here a hash mismatch) appends h7_ledger.refusals.jsonl; fixing the cause
    and retrying must not be refused as 'dirty' because of that record."""
    root = _repo(tmp_path)
    f, m = seal(tmp_path)
    good = f.read_text()
    f.write_text(good + " ")                                   # tampered: hash mismatch
    with pytest.raises(R.H7Error):
        R.run_h7(**_kw(root, f, m, suite.git_state(root)))
    f.write_text(good)                                         # operator restores the sealed file
    git = suite.git_state(root)
    assert git["dirty"] is False, "the refusals file left the tree dirty"
    R.run_h7(**_kw(root, f, m, git))
