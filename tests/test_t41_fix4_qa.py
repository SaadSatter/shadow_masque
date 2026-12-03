"""T41-fix4 QA (short Gate 1): adversarial checks of check_frozen and the CLI path guard.
Synthetic temp git repos only; no real H7, no weights, no network."""

from __future__ import annotations

import subprocess

import pytest

from tools.eval import run_h7 as R


def git(repo, *args):
    done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
                          cwd=repo, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def make_repo(tmp_path):
    repo = tmp_path / "repo"
    (repo / "tools/eval").mkdir(parents=True)
    (repo / "evaluation/heldout").mkdir(parents=True)
    (repo / "tools/eval/run_h7.py").write_text("".join(f"line {i} of the evaluator\n" for i in range(40)))
    git(tmp_path, "init", "-q", str(repo))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "frozen")
    return repo, git(repo, "rev-parse", "HEAD")


def frozen_file(tmp_path, sha):
    p = tmp_path / "H7.frozen_commit"
    p.write_text(sha + "\n")
    return p


def test_allowed_set_is_exactly_the_briefed_one():
    from evaluation import suite
    assert R.allowed_after_seal() == frozenset(
        {"evaluation/heldout/H7.json", "evaluation/heldout/H7.manifest.json",
         "evaluation/scenarios/validation_b.json", "evaluation/heldout/H7.frozen_commit",
         "tests/test_t28prep_h7_rule.py", "tests/test_t41_fix3.py", *suite.LEDGER_FILES})


def test_sealed_files_only_passes(tmp_path):
    repo, frozen = make_repo(tmp_path)
    (repo / "evaluation/heldout/H7.json").write_text("{}")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "seal")
    assert R.check_frozen(frozen_file(tmp_path, frozen), repo) == frozen


@pytest.mark.xfail(strict=True, reason="QA-F1 check_frozen follows renames")
def test_rename_of_evaluator_onto_an_allowed_name_is_still_refused(tmp_path):
    """git diff --name-only follows renames by default (diff.renames), so moving the evaluator
    onto an allowed path would list only the allowed new name."""
    repo, frozen = make_repo(tmp_path)
    git(repo, "mv", "tools/eval/run_h7.py", "evaluation/heldout/H7.json")
    git(repo, "commit", "-qm", "seal that also removes the evaluator")
    with pytest.raises(R.H7Error):
        R.check_frozen(frozen_file(tmp_path, frozen), repo)


def test_deleted_evaluator_is_refused(tmp_path):
    repo, frozen = make_repo(tmp_path)
    git(repo, "rm", "-q", "tools/eval/run_h7.py")
    git(repo, "commit", "-qm", "delete")
    with pytest.raises(R.H7Error, match="run_h7"):
        R.check_frozen(frozen_file(tmp_path, frozen), repo)


def test_frozen_equal_to_head_passes_and_non_ancestor_refused(tmp_path):
    repo, frozen = make_repo(tmp_path)
    assert R.check_frozen(frozen_file(tmp_path, frozen), repo) == frozen
    git(repo, "checkout", "-q", "-b", "side")
    (repo / "x.txt").write_text("x")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "side")
    side = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "-q", frozen)
    with pytest.raises(R.H7Error):
        R.check_frozen(frozen_file(tmp_path, side), repo)


@pytest.mark.parametrize("text", ["", "abc", "g" * 40, "a" * 39, "a" * 41])
def test_malformed_frozen_file_refused(tmp_path, text):
    repo, _ = make_repo(tmp_path)
    p = tmp_path / "f"
    p.write_text(text)
    with pytest.raises(R.H7Error):
        R.check_frozen(p, repo)


def _capture_main(monkeypatch, tmp_path, extra):
    w = tmp_path / "w.json"
    w.write_text('{"x": 1}')
    key = tmp_path / "key"
    key.write_text("ab" * 32)
    seen = {}

    def fake_run(**kw):
        seen.update(kw)
        raise R.H7Error("stop")

    monkeypatch.setattr(R, "load_policy", lambda weights, sha: None)
    monkeypatch.setattr(R, "run_h7", fake_run)
    from agents.rl.policy import file_sha256
    rc = R.main(["--weights", str(w), "--sha256", file_sha256(w).upper(), "--seed-key-file", str(key),
                 "--out", str(tmp_path / "o"), *extra])
    return rc, seen


def test_real_cli_always_passes_the_default_frozen_file(monkeypatch, tmp_path):
    rc, seen = _capture_main(monkeypatch, tmp_path, [])
    assert rc == 2
    assert seen["frozen_commit_path"] == R.DEFAULT_FROZEN


@pytest.mark.xfail(strict=True, reason="QA-F2 --test-paths with default paths skips the frozen check")
def test_test_paths_flag_with_default_paths_must_not_skip_the_frozen_check(monkeypatch, tmp_path):
    """--test-paths is for non-default paths. Given with the default (real) paths it must not turn
    the frozen-commit guard off for the real sealed H7."""
    rc, seen = _capture_main(monkeypatch, tmp_path, ["--test-paths"])
    assert seen["frozen_commit_path"] is not None


@pytest.mark.parametrize("flag", ["--h7", "--manifest", "--ledger", "--frozen-commit-file"])
def test_each_override_refused_without_test_paths(monkeypatch, tmp_path, flag):
    rc, seen = _capture_main(monkeypatch, tmp_path, [flag, str(tmp_path / "other")])
    assert rc == 2 and seen == {}


def test_main_keys_on_lowercase_hash_even_if_sha_typed_upper(monkeypatch, tmp_path):
    rc, seen = _capture_main(monkeypatch, tmp_path, [])
    assert seen["policy_key"] == seen["policy_key"].lower() and len(seen["policy_key"]) == 64
