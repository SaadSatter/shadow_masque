"""E1-I-c2: QA-F1 and QA-F2 regressions. Synthetic stand-ins only; DEFAULT_* are always patched to tmp
files first, so nothing under evaluation/heldout is opened."""

from __future__ import annotations

import hashlib
import json

from tests.test_e1_i_c1_qa import _main
from tools.eval import run_h7 as R


def test_real_frozen_check_is_the_one_used_with_a_custom_frozen_file(monkeypatch, tmp_path):
    crafted = tmp_path / "crafted.frozen_commit"
    crafted.write_text("a" * 40)
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--frozen-commit-file", str(crafted)])
    assert seen["frozen_commit_path"] in (None, tmp_path / "real.frozen_commit")
    assert seen["guard_frozen_path"] == tmp_path / "real.frozen_commit"


def test_copy_with_a_copied_manifest_and_custom_frozen_file_is_guarded(monkeypatch, tmp_path):
    copy = tmp_path / "sub_copy.json"
    copy.write_bytes(b"standin sealed bytes")
    seen, _ = _main(monkeypatch, tmp_path, ["--test-paths", "--h7", str(copy), "--ledger",
                                            str(tmp_path / "fresh.jsonl"), "--manifest", str(tmp_path / "m2.json"),
                                            "--frozen-commit-file", str(tmp_path / "x")])
    assert seen["guard_ledger_path"] == tmp_path / "real_ledger.jsonl"
    assert seen["guard_frozen_path"] == tmp_path / "real.frozen_commit"
    assert seen["frozen_commit_path"] in (None, tmp_path / "real.frozen_commit")


def test_hash_match_through_the_manifest_record_is_the_sealed_set(monkeypatch, tmp_path):
    (tmp_path / "H7.manifest.json").write_text(json.dumps({"sha256": hashlib.sha256(b"other").hexdigest()}))
    monkeypatch.setattr(R, "DEFAULT_MANIFEST", tmp_path / "H7.manifest.json")
    monkeypatch.setattr(R, "DEFAULT_H7", tmp_path / "absent.json")
    copy = tmp_path / "copy.json"
    copy.write_bytes(b"other")
    assert R.is_real_sealed(copy) is True


def test_a_genuinely_different_file_is_not_the_sealed_one(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "DEFAULT_H7", tmp_path / "H7.json")
    monkeypatch.setattr(R, "DEFAULT_MANIFEST", tmp_path / "H7.manifest.json")
    (tmp_path / "H7.json").write_bytes(b"sealed")
    other = tmp_path / "other.json"
    other.write_bytes(b"synthetic")
    assert R.is_real_sealed(other) is False
    assert R.is_real_sealed(tmp_path / "missing.json") is False
