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
from tests.test_e1_i_docs import (FROZEN, LEDGER_EXEMPT, SEAL, _sealed_paths, frozen_commit_exempt, git,
                                  no_deletions)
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
    assert FROZEN in compared                  # still in the comparison; exempt only under the rule below


# ---- ledgers may only grow by appending ------------------------------------------------------------
def test_sealed_ledgers_only_grow_by_appending_in_the_real_repository():
    for p in LEDGER_EXEMPT:
        if git("cat-file", "-e", f"{SEAL}:{p}").returncode != 0:
            continue                                                       # not part of the seal
        assert no_deletions(ROOT, SEAL, "HEAD", p), p      # numstat only: no ledger line enters this process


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


# ---- E1-AMD-r2 (#235): numstat-only real-repository check -------------------------------------------
def test_no_deletions_passes_for_unchanged_and_appended_and_fails_for_any_deleted_line(repo):
    tmp, g = repo
    assert no_deletions(tmp, "seal", "HEAD", "l.jsonl")
    _commit(g, tmp, '{"a": 1}\n{"a": 2}\n{"a": 3}\n')
    assert no_deletions(tmp, "seal", "HEAD", "l.jsonl")
    _commit(g, tmp, '{"a": 1}\n{"a": 9}\n{"a": 3}\n')
    assert not no_deletions(tmp, "seal", "HEAD", "l.jsonl")


def test_the_real_repository_check_never_asks_git_for_ledger_content(monkeypatch):
    import tests.test_e1_i_docs as D
    seen = []
    real = D.subprocess.run

    def spy(cmd, *a, **k):
        seen.append(list(cmd))
        return real(cmd, *a, **k)
    monkeypatch.setattr(D.subprocess, "run", spy)
    no_deletions(ROOT, SEAL, "HEAD", "evaluation/heldout/ledger.jsonl")
    assert seen and all("--numstat" in c for c in seen)
    assert not any(x in c for c in seen for x in ("-U0", "-p", "--patch", "show", "cat-file"))


# ---- E1-AMD-r2 (#235): H7.frozen_commit exemption --------------------------------------------------
@pytest.fixture
def lineage(tmp_path):
    def g(*a):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tmp_path,
                              check=True, capture_output=True, text=True).stdout.strip()
    g("init", "-q", "-b", "main")
    (tmp_path / "f").write_text("0")
    g("add", "f")
    g("commit", "-qm", "seal")
    seal = g("rev-parse", "HEAD")
    (tmp_path / "f").write_text("1")
    g("commit", "-qam", "child")
    child = g("rev-parse", "HEAD")
    g("checkout", "-q", "--orphan", "unrelated")      # a commit with no path back to the seal
    (tmp_path / "f").write_text("2")
    g("add", "f")
    g("commit", "-qm", "unrelated")
    sibling = g("rev-parse", "HEAD")
    g("checkout", "-q", "main")
    return tmp_path, g, seal, child, sibling


def _frozen(g, tmp, text):
    (tmp / "H7.frozen_commit").write_text(text)
    g("add", "H7.frozen_commit")
    g("commit", "-qm", "frozen")


def test_a_descendant_sha_is_exempt(lineage):
    tmp, g, seal, child, _ = lineage
    _frozen(g, tmp, child + "\n")
    assert frozen_commit_exempt(tmp, seal, "HEAD", "H7.frozen_commit")


@pytest.mark.parametrize("make", [
    lambda s, c, o: o,                       # a commit that does not descend from the seal
    lambda s, c, o: s,                       # the seal itself is not a descendant
    lambda s, c, o: c[:39],                  # too short
    lambda s, c, o: c + "0",                 # too long
    lambda s, c, o: c[:-1] + "g",            # not hex
    lambda s, c, o: c.upper(),               # not lower-case hex
    lambda s, c, o: "0" * 40,                # well-formed but not a commit
    lambda s, c, o: "",                      # empty
    lambda s, c, o: c + "\n" + c,            # more than one line
    lambda s, c, o: "main",                  # a ref name
])
def test_malformed_or_non_descendant_frozen_commit_is_not_exempt(lineage, make):
    tmp, g, seal, child, sibling = lineage
    _frozen(g, tmp, make(seal, child, sibling))
    assert not frozen_commit_exempt(tmp, seal, "HEAD", "H7.frozen_commit")


def test_the_exemption_is_only_for_the_frozen_commit_file(lineage):
    tmp, g, seal, child, _ = lineage
    (tmp / "H7.json").write_text(child)
    g("add", "H7.json")
    g("commit", "-qm", "x")
    assert not frozen_commit_exempt(tmp, seal, "HEAD", "H7.json")


def test_the_seal_comparison_applies_the_exemption_to_the_frozen_commit_only():
    src = (ROOT / "tests" / "test_e1_i_docs.py").read_text()
    assert "if p in LEDGER_EXEMPT or (p == FROZEN and" in src
    assert "frozen_commit_exempt(ROOT, SEAL, \"HEAD\", p))" in src
