"""QA (E1-AMD-r2): extra checks on the numstat-only ledger check, plus a proposed content-free
mitigation for the pure-insertion residual (`git blame --incremental` emits ranges and commit ids,
never lines). Synthetic repositories only; no evaluation/heldout file is opened."""

from __future__ import annotations

import subprocess

import pytest

import tests.test_e1_i_docs as D
from tests.test_e1_i_docs import frozen_commit_exempt, no_deletions


def _g(tmp, *a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tmp,
                          check=True, capture_output=True, text=True).stdout.strip()


def _sealed_len(cwd, seal, path):
    empty = _g(cwd, "hash-object", "-t", "tree", "-w", "--stdin") if False else subprocess.run(
        ["git", "hash-object", "-t", "tree", "-w", "--stdin"], cwd=cwd, input="",
        capture_output=True, text=True, check=True).stdout.strip()
    out = _g(cwd, "diff", "--numstat", empty, seal, "--", path)
    return int(out.split()[0]) if out else 0


def prefix_untouched(cwd, seal, new, path):
    """Content-free positional check: every line at or before the sealed length is blamed to the seal
    or one of its ancestors. Reads only `git blame --incremental` metadata (sha, line ranges)."""
    out = subprocess.run(["git", "blame", "--incremental", new, "--", path], cwd=cwd,
                         capture_output=True, text=True, check=True).stdout
    n_seal = _sealed_len(cwd, seal, path)
    for ln in out.splitlines():
        parts = ln.split()
        if len(parts) == 4 and len(parts[0]) == 40 and all(p.isdigit() for p in parts[1:]):
            sha, final = parts[0], int(parts[2])
            if final <= n_seal:
                anc = subprocess.run(["git", "merge-base", "--is-ancestor", sha, seal], cwd=cwd).returncode
                if anc != 0:
                    return False
    return True


@pytest.fixture
def led(tmp_path):
    _g(tmp_path, "init", "-q", "-b", "main")
    p = tmp_path / "l.jsonl"
    p.write_text('{"a": 1}\n{"a": 2}\n')
    _g(tmp_path, "add", "l.jsonl")
    _g(tmp_path, "commit", "-qm", "seal")
    return tmp_path, p, _g(tmp_path, "rev-parse", "HEAD")


def test_residual_is_real_numstat_passes_a_pure_insertion_before_sealed_lines(led):
    tmp, p, seal = led
    p.write_text('{"a": 0}\n{"a": 1}\n{"a": 2}\n')
    _g(tmp, "commit", "-qam", "insert")
    assert no_deletions(tmp, seal, "HEAD", "l.jsonl")          # the TL residual, reproduced


def test_blame_mitigation_catches_insertion_and_passes_append_and_unchanged(led):
    tmp, p, seal = led
    assert prefix_untouched(tmp, seal, "HEAD", "l.jsonl")
    p.write_text('{"a": 1}\n{"a": 2}\n{"a": 3}\n')
    _g(tmp, "commit", "-qam", "append")
    assert prefix_untouched(tmp, seal, "HEAD", "l.jsonl")
    p.write_text('{"a": 0}\n{"a": 1}\n{"a": 2}\n{"a": 3}\n')
    _g(tmp, "commit", "-qam", "insert")
    assert not prefix_untouched(tmp, seal, "HEAD", "l.jsonl")


def test_numstat_check_fails_truncation(led):
    tmp, p, seal = led
    p.write_text('{"a": 1}\n')
    _g(tmp, "commit", "-qam", "truncate")
    assert not no_deletions(tmp, seal, "HEAD", "l.jsonl")


def test_no_deletions_output_carries_no_ledger_text(led, monkeypatch):
    tmp, p, seal = led
    p.write_text('{"a": 1}\n{"a": 2}\nSECRET\n')
    _g(tmp, "commit", "-qam", "append")
    seen = []
    real = D.subprocess.run

    def spy(cmd, *a, **k):
        r = real(cmd, *a, **k)
        seen.append(r.stdout)
        return r
    monkeypatch.setattr(D.subprocess, "run", spy)
    assert no_deletions(tmp, seal, "HEAD", "l.jsonl")
    assert not any("SECRET" in s or '"a"' in s for s in seen)


@pytest.mark.parametrize("fmt", ["{c12}\n", " {c}\n", "{c} # note\n",
    pytest.param("{c}\r\n", marks=pytest.mark.xfail(strict=True, reason="QA-1: text=True folds CRLF to LF"))])
def test_frozen_exemption_refuses_abbreviated_padded_or_crlf(led, fmt):
    tmp, p, seal = led
    p.write_text("x\n")
    _g(tmp, "commit", "-qam", "child")
    child = _g(tmp, "rev-parse", "HEAD")
    (tmp / "H7.frozen_commit").write_text(fmt.format(c=child, c12=child[:12]))
    _g(tmp, "add", "H7.frozen_commit")
    _g(tmp, "commit", "-qm", "f")
    assert not frozen_commit_exempt(tmp, seal, "HEAD", "H7.frozen_commit")
