"""G4-RC (decision #323): a driver runs the Evaluation A plan with the shipped default rival (TR-3 via
sm_playtest.install()) in the M seat, through the harness's policy_factory hook. evaluation/controllers.py keeps its
legacy ppo-run-1 default. Local, no network, no key."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from evaluation import controllers as C

ROOT = Path(__file__).resolve().parent.parent
TR3 = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
LEGACY = "80e4a1100fddbdbbb8a4504fc8f7a2aa1b6d8a28bb4b053519634d742b5aba4c"


def _driver():
    from tools.eval import run_default_rival_suite as d
    return d


@pytest.fixture
def clean(monkeypatch):
    from agents import modes
    from agents.rl import policy
    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
        monkeypatch.setattr(obj, name, getattr(obj, name))
    monkeypatch.delenv("SM_RIVAL", raising=False)


def test_the_m_seat_is_tr3_by_hash(clean):
    ctrl = _driver().default_rival_policy()
    assert ctrl.kind == "policy" and ctrl.weights_sha256 == TR3 and ctrl.name == f"ppo-tr3-{TR3[:8]}"
    assert ctrl.version == "tr3-run-1"


def test_the_harness_default_is_untouched_and_restored(clean):
    before = C.make_shipped_policy
    with _driver().default_rival_in_m_seat():
        assert C.make_shipped_policy is not before
    assert C.make_shipped_policy is before
    assert C.make_shipped_policy().weights_sha256 == LEGACY
    src = (ROOT / "evaluation" / "controllers.py").read_bytes()
    assert b"tr3" not in src.lower().replace(b"tr3_", b"")      # no TR-3 default written into the harness


def test_a_small_plan_runs_with_tr3_and_records_it(clean, tmp_path):
    d = _driver()
    key = tmp_path / "key.txt"
    from tools.eval import run_versus_suite as R
    assert R.main(["--make-seed-key", str(key)]) == 0
    rc = d.main(["--split", "tuning", "--scenarios", "F5", "--configs", "MvS", "--trials", "1",
                 "--seed-key-file", str(key), "--out", str(tmp_path / "run"), "--dry-run"])
    assert rc == 0
    rows = json.loads((tmp_path / "run" / "results.json").read_text())["rows"]
    seats = {(r["controllers"]["A"]["name"], r["controllers"]["A"]["weights_sha256"]) for r in rows
             if r["controllers"]["A"]["kind"] == "policy"}
    assert seats == {(f"ppo-tr3-{TR3[:8]}", TR3)}
    assert C.make_shipped_policy().weights_sha256 == LEGACY      # restored after the run


def test_the_driver_never_runs_the_heldout_split(clean, capsys):
    assert _driver().main(["--split", "heldout", "--configs", "MvS", "--trials", "1"]) == 2
    assert "held-out" in capsys.readouterr().err
