"""P02-TR3-BUILD (decision #300): TR-3 as an opt-in playtest rival.

TR-2 stays the default and byte-identical (tests/test_int_i_pin.py is untouched). TR-3 is selected only
by `SM_RIVAL=tr3` (pygame, server) or by a build made with `--rival tr3` (hosted page). Both reach the
same hash-checked loader. No training, no model call, no held-out file.
"""

from __future__ import annotations

import hashlib
import io
import json
import zipfile
from pathlib import Path

import pytest

from agents import modes
from agents.rl import policy

import sm_playtest

ROOT = Path(__file__).resolve().parent.parent
TR3_SHA = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
TR2_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"


def _sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _build():
    import importlib.util
    spec = importlib.util.spec_from_file_location("web_build_p02", ROOT / "tools" / "web" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def tr3_on(monkeypatch):
    """SM_RIVAL=tr3 then install(); monkeypatch restores the three rebound names afterwards."""
    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
        monkeypatch.setattr(obj, name, getattr(obj, name))
    monkeypatch.setenv("SM_RIVAL", "tr3")
    assert sm_playtest.install() == "tr3"


def test_the_tr3_weights_file_is_the_run_bytes():
    p = ROOT / "agents" / "rl" / "weights" / "tr3-run-1.json"
    assert _sha(p) == TR3_SHA == sm_playtest.TR3_SHA256
    assert Path(sm_playtest.TR3_WEIGHTS) == p


def test_tr2_is_still_the_default_and_byte_identical(monkeypatch):
    monkeypatch.delenv("SM_RIVAL", raising=False)
    assert policy.RIVAL_SHA256 == TR2_SHA == _sha(policy.RIVAL_WEIGHTS)
    assert modes.verify_shipped() == TR2_SHA
    assert modes.make_controller("ai").name == f"ppo-{TR2_SHA[:8]}"


def test_an_unknown_selector_is_an_error_not_a_silent_tr2(monkeypatch):
    monkeypatch.setenv("SM_RIVAL", "tr9")
    with pytest.raises(policy.WeightsError):
        sm_playtest.install()


def test_tr3_loads_by_its_sha_and_the_shipped_check_passes(tr3_on):
    assert modes.verify_shipped() == TR3_SHA == modes.verify_rival()
    c = modes.make_controller("ai")
    assert c.name == f"ppo-tr3-{TR3_SHA[:8]}" and c.kind == "policy"
    assert c.policy_macro.sampler is None                       # greedy only


def test_a_wrong_or_tampered_tr3_file_is_refused(tr3_on, monkeypatch, tmp_path):
    monkeypatch.setattr(policy, "RIVAL_SHA256", "0" * 64)
    with pytest.raises(policy.WeightsError):
        modes.verify_shipped()
    monkeypatch.setattr(policy, "RIVAL_SHA256", TR3_SHA)
    bad = tmp_path / "w.json"
    bad.write_bytes(Path(sm_playtest.TR3_WEIGHTS).read_bytes() + b"\n")
    monkeypatch.setattr(policy, "RIVAL_WEIGHTS", bad)
    with pytest.raises(policy.WeightsError):
        modes.verify_shipped()
    with pytest.raises(policy.WeightsError):
        modes.make_controller("ai")


@pytest.mark.parametrize("seed", [0, 7])
def test_a_full_duel_reaches_a_terminal_state_with_no_errors_or_fallbacks(tr3_on, seed):
    from agents.versus_baseline import make_baseline
    from pop.versus import arena_episode
    ep = arena_episode(seed)
    ep.reset(seed)
    assert ep._time_limit == 3600
    a = modes._rival_class()(make_baseline(), "baseline")
    b = modes.make_seat_rival("ai")
    a.reset(seed)
    b.reset(seed)
    n = 0
    while ep.outcome()["status"] == "ongoing":
        modes.step_ai_seat(ep, a, "A")
        modes.step_ai_seat(ep, b, "B")
        ep.tick()
        n += 1
        assert n <= 3600 + 10, "the duel did not stop at the 3,600-frame limit"
    out = ep.outcome()
    assert out["status"] != "ongoing"
    assert out["frames"] <= 3600
    assert b.policy_errors == 0 and b.fallbacks == 0 and b.fallback_log == []
    assert b.controller.policy_macro.picks, "the rival never chose a macro"


def test_the_labels_do_not_name_the_rival_type(tr3_on):
    assert modes.label("ai") == "AI Model (trained)"
    assert modes.manifest_modes() == [
        {"id": "ai", "label": "AI Model (trained)", "ai": True},
        {"id": "baseline", "label": "Baseline (scripted)", "ai": True},
        {"id": "human", "label": "Human vs Human", "ai": False}]


def test_the_web_build_bundles_exactly_one_rival(monkeypatch, tmp_path):
    build = _build()
    monkeypatch.delenv("SM_RIVAL", raising=False)
    names2 = {n for n, _ in build.python_files()}
    assert "agents/rl/weights/tr3-run-1.json" not in names2          # the default build is unchanged
    assert "rival.json" not in names2
    files3 = dict(build.python_files("tr3"))
    assert "agents/rl/weights/ppo-scroll-run-3.json" not in files3
    assert hashlib.sha256(files3["agents/rl/weights/tr3-run-1.json"]).hexdigest() == TR3_SHA
    assert json.loads(files3["rival.json"]) == {"rival": "tr3"}
    assert "agents/rl/tr3.py" in files3
    m = build.build(tmp_path / "dist", rival="tr3")
    assert m["weights_sha256"] == TR3_SHA
    z = zipfile.ZipFile(io.BytesIO((tmp_path / "dist" / "game.zip").read_bytes()))
    assert "agents/rl/weights/tr3-run-1.json" in z.namelist()


def test_the_default_web_build_still_pins_tr2(monkeypatch, tmp_path):
    build = _build()
    monkeypatch.delenv("SM_RIVAL", raising=False)
    assert build.build(tmp_path / "dist")["weights_sha256"] == TR2_SHA


def test_the_tr3_archive_runs_the_rival_on_its_own(tmp_path):
    """Unzipped alone (as the page does), no SM_RIVAL: the marker picks TR-3, the hash check passes."""
    import os
    import subprocess
    import sys
    build = _build()
    with zipfile.ZipFile(io.BytesIO(build.game_zip(build.python_files("tr3")))) as z:
        z.extractall(tmp_path)
    code = (
        "import sys; sys.path.insert(0, %r)\n"
        "import sm_playtest; sm_playtest.install()          # what web/bridge.make_game does\n"
        "from agents import modes\n"
        "from pop.versus import arena_episode\n"
        "print(modes.verify_shipped())\n"
        "r = modes.make_seat_rival('ai'); ep = arena_episode(0); ep.reset(0); r.reset(0)\n"
        "for _ in range(600):\n"
        "    modes.step_ai_seat(ep, r, 'B'); ep.tick()\n"
        "print(r.controller.name, r.policy_errors, len(r.fallback_log))\n") % str(tmp_path)
    env = {k: v for k, v in os.environ.items() if k != "SM_RIVAL"}
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                         env=env, cwd=tmp_path)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == [TR3_SHA, f"ppo-tr3-{TR3_SHA[:8]}", "0", "0"]


@pytest.mark.parametrize("seed", [0, 3])
def test_against_an_idle_opponent_the_duel_runs_to_exactly_3600_frames(tr3_on, seed):
    from pop.versus import arena_episode
    ep = arena_episode(seed)
    ep.reset(seed)
    b = modes.make_seat_rival("ai")
    b.reset(seed)
    while ep.outcome()["status"] == "ongoing":
        modes.step_ai_seat(ep, b, "B")
        ep.tick()
    out = ep.outcome()
    assert out["reason"] == "draw:time_up" and out["frames"] == 3600
    assert b.policy_errors == 0 and b.fallback_log == []
