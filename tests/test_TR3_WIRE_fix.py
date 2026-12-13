"""TR3-WIRE-fix c1: QA F1 (resume identity and stale-file guard in tr3_criteria.run) and F2 (D6 out-dir guard).
No training, no games: temp dirs only; every refusal happens before any write."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from evaluation import tr3_criteria as C
from tools.rl import train, train_tr3

STALE = Path(C.__file__).resolve().parent / "results" / "TR3-CRITERIA" / "tr2_control.jsonl"


def _row(**kw):
    r = {"gid": "x", "engine": C.FINAL_ENGINE, "weights_sha256": C.TR2_SHA, "policy_label": "L"}
    r.update(kw)
    return json.dumps(r) + "\n"


def _run(out, label="L", sha=C.TR2_SHA):
    return C.run(C.TR2_WEIGHTS, sha, label, out, ["b4"], 1.0, "tr2", 0)


@pytest.mark.parametrize("field,value", [("engine", "25f7f06"), ("weights_sha256", "0" * 64),
                                         ("policy_label", "other")])
def test_run_refuses_to_resume_rows_of_another_identity(tmp_path, field, value):
    f = tmp_path / "r.jsonl"
    f.write_text(_row(**{field: value}))
    before = f.read_bytes()
    with pytest.raises(C.ResumeRefused):
        _run(f)
    assert f.read_bytes() == before


def test_run_refuses_a_row_with_no_identity_fields(tmp_path):
    f = tmp_path / "r.jsonl"
    f.write_text(json.dumps({"gid": "x"}) + "\n")
    with pytest.raises(C.ResumeRefused):
        _run(f)


def test_run_resumes_rows_of_the_same_identity(tmp_path):
    f = tmp_path / "r.jsonl"
    f.write_text(_row())
    assert _run(f) == 0                                   # max_games=0: nothing played, nothing refused
    assert f.read_text() == _row()


@pytest.mark.parametrize("spell", ["abs", "dotdot"])
def test_run_refuses_the_stale_control_file(spell):
    before = STALE.read_bytes()
    out = str(STALE) if spell == "abs" else str(STALE.parent / ".." / "TR3-CRITERIA" / "tr2_control.jsonl")
    with pytest.raises(C.ResumeRefused):
        _run(out)
    assert STALE.read_bytes() == before


def test_main_run_and_control_return_2_on_refusal(tmp_path, capsys):
    f = tmp_path / "r.jsonl"
    f.write_text(_row(engine="25f7f06"))
    assert C.main(["run", "--label", "L", "--out", str(f), "--max-games", "0"]) == 2
    assert C.main(["control", "--out", str(f), "--max-games", "0"]) == 2
    assert "refused" in capsys.readouterr().err
    assert C.main(["run", "--label", "L", "--out", str(STALE), "--max-games", "0"]) == 2


def test_d6_entry_refuses_an_existing_out_dir(tmp_path, monkeypatch):
    out = tmp_path / "run"
    out.mkdir()
    called = []
    monkeypatch.setattr(train, "train", lambda cfg: called.append(cfg))
    monkeypatch.setattr("sys.argv", ["train_tr3", "--out", str(out)])
    with pytest.raises(SystemExit) as e:
        train_tr3.main()
    assert e.value.code == 2 and not called and list(out.iterdir()) == []


def test_d6_entry_starts_when_out_dir_is_absent(tmp_path, monkeypatch):
    called = []
    monkeypatch.setattr(train, "train", lambda cfg: called.append(cfg) or {"stopped": "x"})
    monkeypatch.setattr("sys.argv", ["train_tr3", "--out", str(tmp_path / "fresh")])
    train_tr3.main()
    assert len(called) == 1


def test_train_itself_still_reuses_an_existing_dir():
    # the TR-2 trainer is unchanged: the guard lives only in the TR-3 entry point
    assert "exist_ok=True" in Path(train.__file__).read_text()
