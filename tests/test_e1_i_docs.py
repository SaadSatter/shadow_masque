"""E1-I: the new protocol document, and the sealed artifacts untouched (no H7 file is opened:
blob ids are compared through git, names only)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs" / "final" / "evaluation" / "PROTOCOL-E1-revised.md"
SEAL = "aa2c0dd"


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)


def test_the_document_states_every_rule_and_the_qualifications():
    t = DOC.read_text()
    for needle in ("E1-1", "E1-2", "section 3 supplement", "D1", "D2", "D3", "D4", "D5", "D6", "D7",
                   "approximate sensitivity summary, not a formally valid cluster-adjusted binomial interval",
                   "baseline-4 only", "e = 0.05", "keep-out", "greedy", "not deployable",
                   "draw:time_up", "one H7 claim", "symmetry reference"):
        assert needle in t, needle


def test_the_document_corrects_the_62_percent_wording():
    t = DOC.read_text()
    assert "62 %" in t and "measured on V7" in t
    assert "computed from H7's own reference games only at the authorised final evaluation" in t


def test_the_document_is_a_separate_seal_line_and_overwrites_nothing():
    t = DOC.read_text()
    assert "separate line" in t and SEAL in t and "PROTOCOL.md" in t and "not overwritten" in t


def test_the_document_records_its_inputs_and_decision_202():
    t = DOC.read_text()
    assert "f05a7ab" in t and "#202" in t and "E1-revised.md" in t and "E1-P-eval.md" in t


def test_the_document_does_not_claim_a_training_or_h7_authorisation():
    assert "training is still not authorised" in DOC.read_text().lower()


def _blob(ref, path):
    r = git("rev-parse", f"{ref}:{path}")
    return r.stdout.strip() if r.returncode == 0 else None


def _sealed_paths():
    r = git("ls-tree", "-r", "--name-only", SEAL, "--", "evaluation/heldout", "docs/final/evaluation/PROTOCOL.md")
    if r.returncode != 0:
        pytest.skip(f"seal commit {SEAL} not available in this clone")
    return [p for p in r.stdout.split()
            if Path(p).name.startswith("H7") or p.endswith("PROTOCOL.md") or p.endswith("ledger.jsonl")]


# E1-AMD (decision #225): the append-only ledger files the H7 run writes to, by exact path (the same
# four as `evaluation.suite.LEDGER_FILES`), are not compared byte for byte; tests/test_e1_amd_ledger.py
# checks that they only grow by appending. No directory, glob or other file is exempt.
LEDGER_EXEMPT = (
    "evaluation/heldout/ledger.jsonl",
    "evaluation/heldout/refusals.jsonl",
    "evaluation/heldout/h7_ledger.jsonl",
    "evaluation/heldout/h7_ledger.refusals.jsonl",
)

# E1-AMD-r2 (decision #235): the frozen-commit pointer moves forward with the run. It is exempt from
# the byte comparison only while its content is one 40-hex lower-case SHA of a commit that descends
# from the seal; anything else (malformed, a non-descendant, the seal itself) is compared as before.
FROZEN = "evaluation/heldout/H7.frozen_commit"


def frozen_commit_exempt(cwd, seal, ref, path):
    if path != FROZEN and Path(path).name != "H7.frozen_commit":
        return False
    def run(*a, **k):
        return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, **k)
    raw = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=cwd, capture_output=True)
    if raw.returncode != 0:
        return False
    # Bytes, not text: text mode folds CRLF to LF. Exactly 40 lower-case hex plus at most one LF.
    if not re.fullmatch(rb"[0-9a-f]{40}\n?", raw.stdout):
        return False
    sha = raw.stdout.rstrip(b"\n").decode("ascii")
    if run("cat-file", "-t", sha).stdout.strip() != "commit":
        return False
    full_seal = run("rev-parse", "--verify", f"{seal}^{{commit}}").stdout.strip()
    return sha != full_seal and run("merge-base", "--is-ancestor", full_seal, sha).returncode == 0


def no_deletions(cwd, old, new, path):
    """Real-repository append-only check: `git diff --numstat` only, so no ledger line ever enters
    this process. True when `path` has zero deleted lines between the two revisions (a binary
    diff shows `-` and fails)."""
    out = subprocess.run(["git", "diff", "--numstat", old, new, "--", path], cwd=cwd,
                         capture_output=True, text=True, check=True).stdout
    return all(line.split("\t")[1] == "0" for line in out.splitlines() if line.strip())


def test_every_h7_artifact_and_the_old_protocol_are_byte_identical_to_the_seal():
    paths = _sealed_paths()
    assert any("H7.json" in p for p in paths) and any(p.endswith("PROTOCOL.md") for p in paths)
    for p in paths:
        if p in LEDGER_EXEMPT or (p == FROZEN and frozen_commit_exempt(ROOT, SEAL, "HEAD", p)):
            continue
        assert _blob("HEAD", p) == _blob(SEAL, p), p


def test_the_sealed_decision_code_is_byte_identical_to_the_seal():
    for p in ("evaluation/h7_decision.py", "evaluation/stats.py"):
        if _blob(SEAL, p) is None:
            pytest.skip("not in seal")
        assert _blob("HEAD", p) == _blob(SEAL, p), p
