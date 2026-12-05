"""E1-AMD (decision #225): the seal test exempts only the named append-only H7 ledger files, and
everything else about the seal and the one-claim rule still holds.

Synthetic only. No file under `evaluation/heldout/` is opened: the real-repository check reads
only line counts and `@@` hunk headers from git, never ledger lines, and the one-claim checks run
`run_h7` on a synthetic sealed file in a temp directory.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

from evaluation import suite
from tests.test_e1_i_docs import LEDGER_EXEMPT, SEAL, _sealed_paths, git
from tests.test_e1_i_t2 import first_claim
from tests.test_t41_fix2_run_h7 import fake_runner, kwargs
from tools.eval import run_h7 as R

ROOT = Path(__file__).resolve().parent.parent
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+\d+(?:,\d+)? @@", re.M)


def _git_out(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def line_count(cwd: Path, rev: str, path: str) -> int:
    """Lines in one file at one revision, from numstat (a count, never the lines)."""
    empty = subprocess.run(["git", "hash-object", "-t", "tree", "-w", "--stdin"], cwd=cwd, input="",
                           capture_output=True, text=True, check=True).stdout.strip()
    out = _git_out(cwd, "diff", "--numstat", empty, rev, "--", path)
    return int(out.split()[0]) if out.strip() else 0


def only_appended(cwd: Path, old: str, new: str, path: str) -> bool:
    """True if `new` is `old` plus lines added at the end. Reads only the `@@` hunk headers of
    `git diff -U0`, never the ledger lines: every hunk must delete nothing and sit after the last
    old line."""
    n_old = line_count(cwd, old, path)
    diff = _git_out(cwd, "diff", "-U0", old, new, "--", path)
    for m in HUNK.finditer(diff):
        start, removed = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
        if removed != 0 or start != n_old:
            return False
    return not (n_old and "\\ No newline" in diff)    # an unterminated last line was rewritten


# ---- the exemption is narrow ---------------------------------------------------------------------
def test_the_exemption_is_exactly_the_four_named_ledger_files():
    assert set(LEDGER_EXEMPT) == set(suite.LEDGER_FILES) and len(LEDGER_EXEMPT) == 4
    assert all(p in R.allowed_after_seal() for p in LEDGER_EXEMPT)        # the run may append to them
    assert all(not any(c in p for c in "*?[") and not p.endswith("/") for p in LEDGER_EXEMPT)


def test_nothing_else_is_exempt():
    for p in ("evaluation/heldout/H7.frozen_commit", "evaluation/heldout/H7.json",
              "evaluation/heldout/H7.manifest.json", "docs/final/evaluation/PROTOCOL.md",
              "evaluation/h7_decision.py", "evaluation/stats.py"):
        assert p not in LEDGER_EXEMPT, p


def test_sealed_h7_data_and_protocol_are_still_compared():
    compared = [p for p in _sealed_paths() if p not in LEDGER_EXEMPT]
    assert any("H7.json" in p for p in compared)
    assert any(p.endswith("H7.manifest.json") for p in compared)
    assert any(p.endswith("PROTOCOL.md") for p in compared)
    assert "evaluation/heldout/H7.frozen_commit" in compared               # not exempted here


# ---- ledgers may only grow by appending ------------------------------------------------------------
def test_sealed_ledgers_only_grow_by_appending_in_the_real_repository():
    for p in LEDGER_EXEMPT:
        if git("cat-file", "-e", f"{SEAL}:{p}").returncode != 0:
            continue                                                       # not part of the seal
        assert only_appended(ROOT, SEAL, "HEAD", p), p


@pytest.fixture
def repo(tmp_path):
    def g(*a):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tmp_path,
                       check=True, capture_output=True)
    g("init", "-q")
    (tmp_path / "l.jsonl").write_text('{"a": 1}\n{"a": 2}\n')
    g("add", "l.jsonl")
    g("commit", "-qm", "seal")
    g("tag", "seal")
    return tmp_path, g


def _commit(g, tmp, text):
    (tmp / "l.jsonl").write_text(text)
    g("commit", "-qam", "run")


def test_unchanged_and_appended_ledgers_pass(repo):
    tmp, g = repo
    assert only_appended(tmp, "seal", "HEAD", "l.jsonl")
    _commit(g, tmp, '{"a": 1}\n{"a": 2}\n{"a": 3}\n{"a": 4}\n')
    assert only_appended(tmp, "seal", "HEAD", "l.jsonl")


@pytest.mark.parametrize("text", [
    '{"a": 1}\n',                                  # truncated
    '{"a": 1}\n{"a": 9}\n',                        # last sealed line edited
    '{"a": 7}\n{"a": 2}\n',                        # first sealed line edited
    '{"a": 0}\n{"a": 1}\n{"a": 2}\n',              # a line inserted ahead of the sealed lines
    '{"a": 1}\n{"a": 0}\n{"a": 2}\n',              # a line inserted between them
    "",                                            # emptied
])
def test_truncation_edit_or_insertion_is_caught(repo, text):
    tmp, g = repo
    _commit(g, tmp, text)
    assert not only_appended(tmp, "seal", "HEAD", "l.jsonl")


# ---- one-claim enforcement is unchanged -------------------------------------------------------------
def test_a_second_claim_without_the_strict_token_is_still_refused(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="second claim"):
        R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2"),
                 second_claim_token_path=tmp_path / "nope.json", trial_runner=fake_runner({}))


def test_the_same_weights_cannot_claim_twice(tmp_path):
    first_claim(tmp_path)
    with pytest.raises(R.H7Error, match="already run"):
        R.run_h7(**kwargs(tmp_path, policy_key="a" * 64, out_dir=tmp_path / "r2"),
                 trial_runner=fake_runner({}))


def test_a_refused_second_claim_leaves_the_ledger_a_pure_append(tmp_path):
    kw = first_claim(tmp_path)
    ledger = Path(kw["ledger_path"])
    before = ledger.read_text()
    with pytest.raises(R.H7Error):
        R.run_h7(**kwargs(tmp_path, policy_key="a" * 64, out_dir=tmp_path / "r2"),
                 trial_runner=fake_runner({}))
    assert ledger.read_text().startswith(before)
