"""QA re-check of TR3-WIRE F1/F2 repairs. Temp dirs only; no games, no training."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from evaluation import tr3_criteria as C

SHA = C.TR2_SHA


def _row(**kw):
    r = {"gid": "g1", "engine": C.FINAL_ENGINE, "weights_sha256": SHA, "policy_label": "L"}
    r.update(kw)
    return json.dumps(r) + "\n"


def test_stale_file_via_symlink_refused(tmp_path):
    link = tmp_path / "ln.jsonl"
    link.symlink_to(C.STALE_CONTROL)
    before = C.STALE_CONTROL.read_bytes() if C.STALE_CONTROL.exists() else None
    with pytest.raises(C.ResumeRefused):
        C._guard_out(link, SHA, "L")
    assert (C.STALE_CONTROL.read_bytes() if C.STALE_CONTROL.exists() else None) == before


def test_stale_file_relative_spelling_refused():
    rel = os.path.relpath(C.STALE_CONTROL)
    assert C.main(["control", "--out", rel, "--max-games", "0"]) == 2
    assert C.main(["run", "--out", rel, "--label", "x", "--weights", "/nonexistent", "--max-games", "0"]) == 2


def test_mixed_file_second_row_bad_refused(tmp_path):
    f = tmp_path / "o.jsonl"
    f.write_text(_row() + _row(gid="g2", policy_label="other"))
    with pytest.raises(C.ResumeRefused):
        C._guard_out(f, SHA, "L")


def test_uppercase_sha_same_identity_ok(tmp_path):
    f = tmp_path / "o.jsonl"
    f.write_text(_row(weights_sha256=SHA.upper()))
    assert len(C._guard_out(f, SHA, "L")) == 1


def test_blank_lines_and_empty_file_ok(tmp_path):
    f = tmp_path / "o.jsonl"
    f.write_text("\n\n")
    assert C._guard_out(f, SHA, "L") == []


def test_missing_engine_field_refused(tmp_path):
    f = tmp_path / "o.jsonl"
    r = json.loads(_row())
    del r["engine"]
    f.write_text(json.dumps(r) + "\n")
    with pytest.raises(C.ResumeRefused):
        C._guard_out(f, SHA, "L")


@pytest.mark.parametrize("kind", ["dir", "file"])
def test_train_tr3_refuses_existing_out_before_any_write(tmp_path, kind):
    p = tmp_path / "o"
    if kind == "dir":
        p.mkdir()
    else:
        p.write_text("x")
    snap = sorted(x.name for x in tmp_path.rglob("*"))
    r = subprocess.run([sys.executable, "-m", "tools.rl.train_tr3", "--out", str(p)],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 2 and "REFUSED" in r.stderr
    assert sorted(x.name for x in tmp_path.rglob("*")) == snap


def test_d6_entry_checks_out_before_calling_train():
    src = Path("tools/rl/train_tr3.py").read_text()
    assert src.index(".exists()") < src.index("train.train(")
