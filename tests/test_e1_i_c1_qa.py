"""E1-I-c1 QA: can N4 be bypassed on the (stand-in) sealed file? Synthetic files only; run_h7 is stubbed,
DEFAULT_* constants are pointed at tmp_path stand-ins, nothing under evaluation/heldout is opened."""

from __future__ import annotations

import pytest

from tools.eval import run_h7 as R


def _main(monkeypatch, tmp_path, argv):
    seen = {}

    def fake_run(**kw):
        seen.update(kw)
        raise R.H7Error("stop")
    sealed = tmp_path / "H7.json"
    sealed.write_bytes(b"standin sealed bytes")
    monkeypatch.setattr(R, "DEFAULT_H7", sealed)
    monkeypatch.setattr(R, "DEFAULT_MANIFEST", tmp_path / "H7.manifest.json")
    monkeypatch.setattr(R, "DEFAULT_LEDGER", tmp_path / "real_ledger.jsonl")
    monkeypatch.setattr(R, "DEFAULT_FROZEN", tmp_path / "real.frozen_commit")
    w = tmp_path / "w.bin"
    w.write_bytes(b"w")
    key = tmp_path / "k"
    key.write_text("ab" * 32)
    monkeypatch.setattr(R, "load_policy", lambda weights, sha: None)
    monkeypatch.setattr(R, "run_h7", fake_run)
    from agents.rl.policy import file_sha256
    R.main(["--weights", str(w), "--sha256", file_sha256(w), "--seed-key-file", str(key),
            "--out", str(tmp_path / "o"), *argv])
    return seen, sealed


@pytest.mark.parametrize("extra", [["--ledger", "fresh.jsonl"], ["--manifest", "m2.json"],
                                   ["--ledger", "fresh.jsonl", "--manifest", "m2.json"]])
def test_real_sealed_file_keeps_both_guards_under_every_ledger_manifest_combination(monkeypatch, tmp_path, extra):
    argv = ["--test-paths"] + [str(tmp_path / a) if a.endswith((".jsonl", ".json")) else a for a in extra]
    seen, _ = _main(monkeypatch, tmp_path, argv)
    assert seen["guard_ledger_path"] == tmp_path / "real_ledger.jsonl"
    assert seen["guard_frozen_path"] == tmp_path / "real.frozen_commit"


@pytest.mark.xfail(strict=True, reason="E1-I-c1-QA-F1: a custom --frozen-commit-file replaces the frozen "
                                       "check on the real sealed file; guard_frozen_path is only an elif")
def test_a_custom_frozen_file_cannot_replace_the_real_frozen_check_on_the_sealed_file(monkeypatch, tmp_path):
    crafted = tmp_path / "crafted.frozen_commit"
    crafted.write_text("a" * 40)
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--frozen-commit-file", str(crafted)])
    assert seen["guard_frozen_path"] == tmp_path / "real.frozen_commit"
    assert seen["frozen_commit_path"] in (None, tmp_path / "real.frozen_commit")


@pytest.mark.xfail(strict=True, reason="E1-I-c1-QA-F2: the guard keys on the --h7 path, not on the sealed "
                                       "file's hash; a byte copy of the sealed file at another path has no guard")
def test_a_byte_copy_of_the_sealed_file_gets_the_same_guards(monkeypatch, tmp_path):
    copy = tmp_path / "copy.json"
    copy.write_bytes(b"standin sealed bytes")
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--h7", str(copy),
                                            "--ledger", str(tmp_path / "fresh.jsonl")])
    assert seen.get("guard_ledger_path") == tmp_path / "real_ledger.jsonl"
    assert seen.get("guard_frozen_path") == tmp_path / "real.frozen_commit"
