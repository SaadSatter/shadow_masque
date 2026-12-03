"""T41-fix5 (QA-F1, QA-F2 from reports/T41-fix4-qa.md): written before the code.

QA-F1  check_frozen diffs with --no-renames, so a rename onto an allowed name is refused.
QA-F2  --test-paths skips the frozen check only when a non-default path is in use; with all-default
       paths (or --frozen-commit-file given) the check always runs.
Synthetic temp git repos only; no real H7, no network.
"""

from __future__ import annotations

import pytest

from tests.test_t41_fix4_qa import _capture_main, frozen_file, git, make_repo
from tools.eval import run_h7 as R


def test_rename_onto_an_allowed_name_is_refused(tmp_path):
    repo, frozen = make_repo(tmp_path)
    git(repo, "mv", "tools/eval/run_h7.py", "evaluation/heldout/H7.json")
    git(repo, "commit", "-qm", "rename")
    with pytest.raises(R.H7Error, match="run_h7"):
        R.check_frozen(frozen_file(tmp_path, frozen), repo)


def test_rename_refused_even_when_git_config_disables_rename_detection(tmp_path):
    repo, frozen = make_repo(tmp_path)
    git(repo, "config", "diff.renames", "false")
    git(repo, "mv", "tools/eval/run_h7.py", "evaluation/heldout/H7.json")
    git(repo, "commit", "-qm", "rename")
    with pytest.raises(R.H7Error):
        R.check_frozen(frozen_file(tmp_path, frozen), repo)


def test_plain_seal_still_passes(tmp_path):
    repo, frozen = make_repo(tmp_path)
    (repo / "evaluation/heldout/H7.json").write_text("{}")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "seal")
    assert R.check_frozen(frozen_file(tmp_path, frozen), repo) == frozen


def test_test_paths_with_default_paths_still_runs_the_frozen_check(monkeypatch, tmp_path):
    rc, seen = _capture_main(monkeypatch, tmp_path, ["--test-paths"])
    assert seen["frozen_commit_path"] == R.DEFAULT_FROZEN


@pytest.mark.parametrize("flag", ["--h7", "--manifest", "--ledger"])
def test_test_paths_with_a_non_default_path_skips_the_check(monkeypatch, tmp_path, flag):
    rc, seen = _capture_main(monkeypatch, tmp_path, ["--test-paths", flag, str(tmp_path / "other")])
    assert seen["frozen_commit_path"] is None


def test_explicit_frozen_commit_file_is_used(monkeypatch, tmp_path):
    """Decision #203 (E1-I-T2): on a synthetic, non-sealed --h7 an explicit frozen file replaces the
    default (on the real sealed set it is ignored, E1-I-c2)."""
    from tests.test_t41_fix2_run_h7 import seal
    h7, manifest = seal(tmp_path)
    f = tmp_path / "f"
    rc, seen = _capture_main(monkeypatch, tmp_path, ["--test-paths", "--h7", str(h7),
                                                     "--manifest", str(manifest),
                                                     "--frozen-commit-file", str(f)])
    assert seen["frozen_commit_path"] == f
    assert seen["frozen_commit_path"] != R.DEFAULT_FROZEN


def test_without_test_paths_the_default_is_used(monkeypatch, tmp_path):
    rc, seen = _capture_main(monkeypatch, tmp_path, [])
    assert seen["frozen_commit_path"] == R.DEFAULT_FROZEN
