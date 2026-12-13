"""T41-fix4 (combined Gate 2 F1, F2 and the override note): written before the code.

F1  the one-run ledger is keyed on the lower-case SHA-256 of the weights bytes, so an upper-case
    copy of the hash cannot buy a second run.
F2  `run_h7` records the frozen commit from the committed file `evaluation/heldout/H7.frozen_commit`
    and refuses to run when HEAD differs from it by anything other than the sealed data files, the
    ledgers, that file and the two seal-commit test files. Tested in a temp git repo.
F3' the real CLI refuses non-default --h7/--manifest/--ledger unless --test-paths is given.

Everything is synthetic; no real H7 is generated, nothing is trained, no network.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from agents.rl.policy import file_sha256
from evaluation import suite
from tests.test_t41_fix2_run_h7 import Stub, fake_runner, kwargs, seal
from tools.eval import run_h7 as R


def all_results(wl=(8, 8)):
    """Scripted results: every start the policy wins or loses per `wl` is not needed here; a
    uniform draw is enough for the ledger tests."""
    return {}


# ---- F1 ----------------------------------------------------------------------------------------
def test_upper_case_copy_of_the_hash_is_refused_as_already_run(tmp_path):
    R.run_h7(**kwargs(tmp_path, policy_key="a" * 64), trial_runner=fake_runner(all_results()))
    log: list = []
    with pytest.raises(R.H7Error, match="already run"):
        R.run_h7(**kwargs(tmp_path, policy_key="A" * 64, out_dir=tmp_path / "run2"),
                 trial_runner=fake_runner({}, log))
    assert log == []


def test_ledger_and_header_hold_the_lower_case_key(tmp_path):
    rep = R.run_h7(**kwargs(tmp_path, policy_key="AbCd" * 16), trial_runner=fake_runner(all_results()))
    assert rep["header"]["policy_key"] == "abcd" * 16
    assert '"policy_key": "abcd' in (tmp_path / "ledger.jsonl").read_text()


def test_main_keys_the_ledger_on_the_hash_of_the_weights_bytes(tmp_path, monkeypatch):
    w = tmp_path / "w.json"
    w.write_text('{"x": 1}')
    seen = {}

    def fake_run(**kw):
        seen.update(kw)
        raise R.H7Error("stop")

    monkeypatch.setattr(R, "load_policy", lambda weights, sha: Stub)
    monkeypatch.setattr(R, "run_h7", fake_run)
    key = tmp_path / "key"
    key.write_text("ab" * 32)
    f, m = seal(tmp_path)
    rc = R.main(["--weights", str(w), "--sha256", file_sha256(w).upper(), "--seed-key-file", str(key),
                 "--test-paths", "--h7", str(f), "--manifest", str(m), "--ledger", str(tmp_path / "l.jsonl")])
    assert rc == 2
    assert seen["policy_key"] == file_sha256(w)


def test_main_requires_the_hash():
    with pytest.raises(SystemExit):
        R.main(["--weights", "w", "--seed-key-file", "k"])


# ---- F3' ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("flag", ["--h7", "--manifest", "--ledger"])
def test_non_default_paths_are_refused_without_test_paths(tmp_path, monkeypatch, flag, capsys):
    called = []
    monkeypatch.setattr(R, "load_policy", lambda *a: called.append(1))
    rc = R.main(["--weights", "w", "--sha256", "a" * 64, "--seed-key-file", "k", flag, str(tmp_path / "x")])
    assert rc == 2 and called == []
    assert "--test-paths" in capsys.readouterr().err


def test_default_paths_are_accepted_without_the_flag():
    args = R.build_parser().parse_args(["--weights", "w", "--sha256", "a" * 64, "--seed-key-file", "k"])
    assert R.non_default_paths(args) == []
    assert args.test_paths is False


def test_the_docstring_says_t42_uses_defaults():
    assert "--test-paths" in R.__doc__ and "defaults" in R.__doc__


# ---- F2: temp git repo -------------------------------------------------------------------------
def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=root,
                          capture_output=True, text=True, check=True)
    return done.stdout.strip()


def commit(root: Path, files: dict[str, str], msg: str) -> str:
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    frozen = commit(root, {"tools/eval/run_h7.py": "x = 1\n",
                           "tests/test_t28prep_h7_rule.py": "a\n", "tests/test_t41_fix3.py": "a\n"}, "frozen")
    return root, frozen


SEAL_FILES = {"evaluation/heldout/H7.json": "{}", "evaluation/heldout/H7.manifest.json": "{}",
              "evaluation/scenarios/validation_b.json": "{}",
              "evaluation/heldout/h7_ledger.jsonl": "", "evaluation/heldout/ledger.jsonl": "",
              "tests/test_t28prep_h7_rule.py": "b\n", "tests/test_t41_fix3.py": "b\n"}


def seal_commit(root: Path, sha: str, extra: dict | None = None) -> None:
    commit(root, {R.FROZEN_REL: sha + "\n", **SEAL_FILES, **(extra or {})}, "seal")


def test_seal_commit_descendant_passes(repo):
    root, frozen = repo
    seal_commit(root, frozen)
    assert R.check_frozen(root / R.FROZEN_REL, root) == frozen


def test_changed_evaluator_code_after_the_seal_is_refused(repo):
    root, frozen = repo
    seal_commit(root, frozen)
    commit(root, {"tools/eval/run_h7.py": "x = 2\n"}, "tamper")
    with pytest.raises(R.H7Error, match="tools/eval/run_h7.py"):
        R.check_frozen(root / R.FROZEN_REL, root)


def test_any_other_changed_file_is_refused(repo):
    root, frozen = repo
    seal_commit(root, frozen, {"agents/rl/weights/w.json": "{}"})
    with pytest.raises(R.H7Error, match="agents/rl/weights/w.json"):
        R.check_frozen(root / R.FROZEN_REL, root)


def test_missing_or_unknown_frozen_commit_is_refused(repo):
    root, frozen = repo
    with pytest.raises(R.H7Error, match="frozen"):
        R.check_frozen(root / R.FROZEN_REL, root)                 # no file
    commit(root, {R.FROZEN_REL: "0" * 40 + "\n"}, "bad")
    with pytest.raises(R.H7Error, match="frozen"):
        R.check_frozen(root / R.FROZEN_REL, root)


def test_run_h7_refuses_before_claiming_and_records_the_frozen_commit(repo, tmp_path):
    root, frozen = repo
    seal_commit(root, frozen)
    kw = kwargs(tmp_path, frozen_commit_path=root / R.FROZEN_REL, repo_root=root)
    rep = R.run_h7(**kw, trial_runner=fake_runner(all_results()))
    assert rep["header"]["frozen_commit"] == frozen
    commit(root, {"tools/eval/run_h7.py": "x = 3\n"}, "tamper")
    (tmp_path / "b").mkdir()
    kw2 = kwargs(tmp_path / "b", policy_key="z" * 64, frozen_commit_path=root / R.FROZEN_REL, repo_root=root)
    with pytest.raises(R.H7Error, match="frozen"):
        R.run_h7(**kw2, trial_runner=fake_runner({}))
    ledger = tmp_path / "b" / "ledger.jsonl"
    assert not ledger.exists() or "claimed" not in ledger.read_text()


def test_allowed_set_names_the_ledgers_and_the_two_tests():
    allowed = R.allowed_after_seal()
    assert set(suite.LEDGER_FILES) <= allowed
    assert {"tests/test_t28prep_h7_rule.py", "tests/test_t41_fix3.py", R.FROZEN_REL,
            "evaluation/heldout/H7.json", "evaluation/heldout/H7.manifest.json",
            "evaluation/scenarios/validation_b.json"} <= allowed
