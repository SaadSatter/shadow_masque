"""TR3-DEFAULT (decision #306): TR-3 is the default AI rival at every entry point.

Without SM_RIVAL, `--rival` or a marker, `play.py`, the online server and the hosted build load the TR-3
weights by SHA-256. TR-2 stays byte-identical and selectable (`SM_RIVAL=tr2`, `build.py --rival tr2`).
No network, no key, no training.
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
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
    spec = importlib.util.spec_from_file_location("web_build_tr3d", ROOT / "tools" / "web" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def clean(monkeypatch):
    """No selector; the three names `install()` rebinds are restored afterwards."""
    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
        monkeypatch.setattr(obj, name, getattr(obj, name))
    monkeypatch.delenv("SM_RIVAL", raising=False)


def test_default_selection_is_tr3(clean):
    assert sm_playtest.active_rival() == "tr3"
    assert sm_playtest.install() == "tr3"
    assert modes.verify_shipped() == TR3_SHA == _sha(sm_playtest.TR3_WEIGHTS)
    assert modes.make_controller("ai").name == f"ppo-tr3-{TR3_SHA[:8]}"


def test_tr2_stays_selectable_and_byte_identical(clean, monkeypatch):
    monkeypatch.setenv("SM_RIVAL", "tr2")
    assert sm_playtest.install() == "tr2"
    assert modes.verify_shipped() == TR2_SHA == _sha(policy.RIVAL_WEIGHTS)
    assert modes.make_controller("ai").name == f"ppo-{TR2_SHA[:8]}"
    assert _sha(ROOT / "agents" / "rl" / "weights" / "ppo-scroll-run-3.json") == TR2_SHA


def test_tr2_can_be_selected_after_the_default_was_installed(clean, monkeypatch):
    assert sm_playtest.install() == "tr3"
    monkeypatch.setenv("SM_RIVAL", "tr2")
    assert sm_playtest.install() == "tr2"
    assert policy.RIVAL_SHA256 == TR2_SHA == modes.verify_shipped()
    assert modes.make_controller("ai").name == f"ppo-{TR2_SHA[:8]}"


def test_a_bad_selector_fails_clearly(clean, monkeypatch):
    monkeypatch.setenv("SM_RIVAL", "tr9")
    with pytest.raises(policy.WeightsError, match="unknown rival 'tr9'"):
        sm_playtest.install()


def test_the_server_entry_point_loads_tr3_by_default(clean, monkeypatch):
    import server.__main__ as sm
    monkeypatch.setattr(sm, "serve_forever", lambda args: _noop())
    sm.main(["--rival", "ai", "--port", "0", "--lan"])
    assert policy.RIVAL_SHA256 == TR3_SHA and modes.verify_shipped() == TR3_SHA


async def _noop():
    return None


def test_the_pygame_entry_point_loads_tr3_by_default(clean, tmp_path):
    pytest.importorskip("pygame")
    import play
    rc = play.main(["--mode", "ai", "--scale", "1", "--screenshot", str(tmp_path / "x.png")])
    assert rc == 0
    assert policy.RIVAL_SHA256 == TR3_SHA
    assert modes.make_controller("ai").name == f"ppo-tr3-{TR3_SHA[:8]}"


def test_the_default_web_build_ships_and_pins_tr3(clean, tmp_path):
    build = _build()
    files = dict(build.python_files())
    assert hashlib.sha256(files["rival_weights/tr3-run-1.json"]).hexdigest() == TR3_SHA
    assert json.loads(files["rival.json"]) == {"rival": "tr3"}
    assert "agents/rl/weights/ppo-scroll-run-3.json" not in files
    assert build.build(tmp_path / "dist")["weights_sha256"] == TR3_SHA


def test_the_tr2_web_build_stays_selectable(clean, tmp_path):
    build = _build()
    files = dict(build.python_files("tr2"))
    assert hashlib.sha256(files["agents/rl/weights/ppo-scroll-run-3.json"]).hexdigest() == TR2_SHA
    assert "rival_weights/tr3-run-1.json" not in files
    assert "rival.json" not in files and "sm_playtest.py" not in files   # no marker: the page keeps TR-2's pin
    assert build.build(tmp_path / "dist", rival="tr2")["weights_sha256"] == TR2_SHA
    with pytest.raises(SystemExit):
        build.python_files("tr9")


@pytest.mark.parametrize("rival,sha,name", [("tr2", TR2_SHA, f"ppo-{TR2_SHA[:8]}"),
                                            ("tr3", TR3_SHA, f"ppo-tr3-{TR3_SHA[:8]}")])
def test_each_archive_runs_its_own_rival_alone(tmp_path, rival, sha, name):
    build = _build()
    with zipfile.ZipFile(io.BytesIO(build.game_zip(build.python_files(rival)))) as z:
        z.extractall(tmp_path)
    code = ("import sys; sys.path.insert(0, %r)\nimport web\nfrom agents import modes\n"
            "print(modes.verify_shipped(), modes.make_controller('ai').name)\n") % str(tmp_path)
    env = {k: v for k, v in os.environ.items() if k != "SM_RIVAL"}
    out = subprocess.run([sys.executable, "-I", "-c", code], capture_output=True, text=True,
                         env=env, cwd=tmp_path)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == [sha, name]


# --- criterion 4 (#311): the real failure path of the default TR-3 rival at each shipped entry point ------
class Fault:
    """Replaces `EncoderTR3.features` (the TR-3 inference step): raises on `err` calls, sleeps on `slow`."""

    def __init__(self, err=(), slow=(), delay=0.3):
        self.err, self.slow, self.delay, self.calls = set(err), set(slow), delay, 0

    def __get__(self, enc, cls=None):                 # bind like a method
        import functools
        return self if enc is None else functools.partial(self._call, enc)

    def _call(self, enc, *a, **k):
        n = self.calls
        self.calls += 1
        if n in self.err:
            raise RuntimeError("injected TR-3 inference error")
        if n in self.slow:
            import time
            time.sleep(self.delay)
        return self.real(enc, *a, **k)


def _inject(monkeypatch, **kw):
    from agents.rl import tr3
    f = Fault(**kw)
    f.real = tr3.EncoderTR3.features
    monkeypatch.setattr(tr3.EncoderTR3, "features", f)
    return f


def test_pygame_ai_seat_recovers_from_a_tr3_inference_error(clean, monkeypatch):
    """The hook `play.versus_main` calls each tick (`modes.step_ai_seat`). The pygame seat has no timer
    (a slow answer just arrives late), so only the error path applies here."""
    from pop.versus import arena_episode
    sm_playtest.install()
    f = _inject(monkeypatch, err=range(10, 16))
    ep = arena_episode(0)
    ep.reset(0)
    r = modes.make_seat_rival("ai")
    r.reset(0)
    assert r.controller.name == f"ppo-tr3-{TR3_SHA[:8]}"
    acts, n = [], 0
    while ep.outcome()["status"] == "ongoing":
        acts.append(modes.step_ai_seat(ep, r, "B"))
        ep.tick()
        n += 1
        assert n <= 3700
    assert f.calls > 16, "the rival kept deciding after the fault"
    # #315 (option B): an inference error makes the controller raise, so the seat submits no input for that one
    # decision and the log carries two labelled entries for it (the controller failure and the policy error).
    assert r.policy_errors == 6 and len(r.fallback_log) == 12
    assert all(e["source"] == "fallback" and e["seat"] == "B" for e in r.fallback_log)
    assert [sum(e["reason"] == k for e in r.fallback_log) for k in
            ("policy_error", "controller_failed_no_input")] == [6, 6]
    assert ep.outcome()["status"] != "ongoing" and ep.outcome()["frames"] <= 3600
    assert r.controller.policy_macro.picks, "it chose macros again after the fault"


def test_pygame_entry_point_prints_the_labelled_fallback_and_finishes(clean, monkeypatch, capsys, tmp_path):
    pytest.importorskip("pygame")
    import play
    sm_playtest.install()
    _inject(monkeypatch, err=range(2, 6))
    rc = play.main(["--mode", "ai", "--seed", "4", "--keys", "A:RIGHT,A:RIGHT,A:DRAW",
                    "--screenshot", str(tmp_path / "s.png")])
    out = capsys.readouterr().out
    assert rc == 0 and (tmp_path / "s.png").exists()
    assert "fallback(s) to no input (source: fallback)" in out


def test_online_server_ai_seat_labels_a_tr3_error_and_a_timeout_and_the_match_ends_normally(clean, monkeypatch):
    """server/rival.py: the 0.04 s budget replaces a slow answer with no input; an inference error is a
    WAIT. Both go to the trace as `"source": "fallback"`; the room plays on to a normal end."""
    from server import modes as smodes
    from server.match import TICK_S
    sm_playtest.install()
    f = _inject(monkeypatch, err=range(5, 9), slow=(30, 31), delay=0.3)
    m = smodes.make_match("ai", seed=2)
    assert m.join(None, 0.0)["seat"] == "A"
    assert m.game.rival.inner.controller.name == f"ppo-tr3-{TR3_SHA[:8]}"
    now = 0.0
    for _ in range(4000):
        now += TICK_S
        m.advance(now)
        if m.state == "ended":
            break
    tr = m.trace()
    reasons = {e["reason"] for e in tr["fallbacks"]}
    assert {"policy_error", "controller_failed_no_input", "slow_answer_replaced_by_wait"} <= reasons
    assert all(e["source"] == "fallback" and e["seat"] == "B" for e in tr["fallbacks"])
    assert m.state == "ended" and tr["outcome"]["status"] != "ongoing"
    assert f.calls > 31
    assert "fallback" not in json.dumps([x for x in m.drain("A") if x["type"] == "state"])  # never sent to a client


def test_versus_runner_labels_tr3_error_and_timeout_and_the_run_ends_normally(clean, monkeypatch):
    from agents.rl import tr3
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner
    sm_playtest.install()

    class Idle:                                   # an idle opponent, so the duel runs to the 3,600-frame limit
        name, kind = "idle", "baseline"

        def decide(self, obs, legal):
            return "WAIT"
    # (1) a TR-3 inference error: the policy counts it and the controller raises, so the runner labels it (#315).
    f = _inject(monkeypatch, err=range(5, 9), slow=(40,), delay=0.4)
    b = modes.make_controller("ai")
    runner = VersusRunner(lambda: arena_episode(0), {"A": Idle(), "B": b},
                          limits=VersusLimits(timeout_s=0.1))
    res = runner.run(0)
    assert res["status"] != "aborted" and not res["status"].startswith("aborted")
    assert res["outcome"]["status"] != "ongoing" and res["frames"] <= 3600
    assert b.policy_errors() >= 1 and f.calls > 9            # counted, then it went on
    tb = res["traces"]["B"]
    er1 = [r for r in tb if r["fallback_reason"] == "error"]
    assert len(er1) == b.policy_errors() == res["seats"]["B"]["errors"]
    assert all(r["source"] == "fallback" and r["input"] == "WAIT" for r in er1)
    assert any(r["source"] == "controller" for r in tb[tb.index(er1[-1]) + 1:]), "it recovered"
    # (2) a timeout: labelled fallback, WAIT submitted, later calls busy-or-fine, never a crash.
    to = [r for r in tb if r["fallback_reason"] == "timeout"]
    assert to and all(r["source"] == "fallback" and r["input"] == "WAIT" for r in to)
    assert res["seats"]["B"]["timeouts"] >= 1
    after = tb[tb.index(to[0]) + 1:]       # while the stalled call runs the seat is "busy" (labelled), never silent
    assert all(r["source"] == "controller" or r["fallback_reason"] in ("busy", "timeout") for r in after)
    # (3) an error raised out of the controller itself is a labelled fallback too.
    real = tr3.Tr3MacroController.decide
    calls = []

    def flaky(self, obs, legal):
        calls.append(1)
        if len(calls) in (3, 4):
            raise RuntimeError("injected controller error")
        return real(self, obs, legal)
    monkeypatch.setattr(tr3.Tr3MacroController, "decide", flaky)
    res2 = VersusRunner(lambda: arena_episode(0), {"A": Idle(), "B": modes.make_controller("ai")}).run(0)
    er = [r for r in res2["traces"]["B"] if r["fallback_reason"] == "error"]
    assert len(er) == 2 and all(r["source"] == "fallback" and r["input"] == "WAIT" for r in er)
    assert res2["outcome"]["status"] != "ongoing" and not res2["status"].startswith("aborted")
