"""E1-I-c2 QA probes for remaining bypasses. Synthetic stand-ins only; nothing under evaluation/heldout opened."""

from __future__ import annotations

import os

from tests.test_e1_i_c1_qa import _main
from tools.eval import run_h7 as R


def test_a_symlink_to_the_sealed_file_is_guarded(monkeypatch, tmp_path):
    (tmp_path / "H7.json").write_bytes(b"standin sealed bytes")
    link = tmp_path / "link.json"
    os.symlink(tmp_path / "H7.json", link)
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--h7", str(link), "--ledger",
                                            str(tmp_path / "f.jsonl"), "--frozen-commit-file", str(tmp_path / "x")])
    assert seen["guard_ledger_path"] == tmp_path / "real_ledger.jsonl"
    assert seen["guard_frozen_path"] == tmp_path / "real.frozen_commit"


def test_an_edited_copy_is_a_different_set_and_unguarded(monkeypatch, tmp_path):
    copy = tmp_path / "edited.json"
    copy.write_bytes(b"standin sealed bytes!")
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--h7", str(copy), "--ledger",
                                            str(tmp_path / "f.jsonl")])
    assert "guard_ledger_path" not in seen


def test_custom_frozen_file_still_honoured_for_unrelated_file(monkeypatch, tmp_path):
    copy = tmp_path / "other.json"
    copy.write_bytes(b"unrelated")
    crafted = tmp_path / "x"
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--h7", str(copy), "--frozen-commit-file", str(crafted)])
    assert seen["frozen_commit_path"] == crafted
    assert "guard_frozen_path" not in seen


def test_missing_default_sealed_file_does_not_crash_detection(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "DEFAULT_H7", tmp_path / "nope.json")
    monkeypatch.setattr(R, "DEFAULT_MANIFEST", tmp_path / "nope.manifest.json")
    f = tmp_path / "f.json"
    f.write_bytes(b"x")
    assert R.is_real_sealed(f) is False
