"""QA (Gate 1) probes for P02-TR3-BUILD: default-path isolation, loud failure, both seats."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TR2 = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"
TR3 = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
PRE = f"import sys; sys.path.insert(0, {str(ROOT)!r})\n"


def _run(code, **env):
    e = {k: v for k, v in os.environ.items() if k != "SM_RIVAL"}
    e.update(env)
    return subprocess.run([sys.executable, "-I", "-c", code], cwd=ROOT, env=e, capture_output=True,
                          text=True, timeout=300, check=False)


def test_default_process_is_untouched_after_install():
    code = PRE + (
        "import sm_playtest, agents.modes as m\n"
        "from agents.rl import policy\n"
        "orig = m._rl_rival\n"
        "assert sm_playtest.install() == 'tr2'\n"
        "assert m._rl_rival is orig and m._rl_rival.__module__ == 'agents.modes'\n"
        f"assert policy.RIVAL_SHA256 == {TR2!r}\n"
        f"assert m.verify_shipped() == {TR2!r}\n"
        f"assert m.make_controller('ai').name == 'ppo-{TR2[:8]}'\n"
        "import web; assert policy.RIVAL_SHA256.startswith('254690a8')\n")
    r = _run(code)
    assert r.returncode == 0, r.stderr


def test_tr3_selected_in_a_fresh_process_and_web_import_follows_env():
    code = PRE + (
        "import web, agents.modes as m\n"
        f"assert m.verify_shipped() == {TR3!r}\n"
        f"assert m.make_controller('ai').name == 'ppo-tr3-{TR3[:8]}'\n")
    r = _run(code, SM_RIVAL="tr3")
    assert r.returncode == 0, r.stderr


def test_typo_fails_loudly_in_web_import_and_server():
    r = _run(PRE + "import web\n", SM_RIVAL="tr9")
    assert r.returncode != 0 and "unknown rival" in r.stderr
    e = dict(os.environ, SM_RIVAL="tr9")
    s = subprocess.run([sys.executable, "-m", "server", "--port", "8795", "--rival", "ai"], cwd=ROOT,
                       env=e, capture_output=True, text=True, timeout=60, check=False)
    assert s.returncode != 0 and "unknown rival" in s.stderr


def test_tr3_ai_seat_never_falls_back_over_a_full_duel_in_both_seats():
    code = PRE + (
        "import sm_playtest; sm_playtest.install()\n"
        "from agents import modes\n"
        "from agents.versus_baseline import make_baseline\n"
        "from pop.versus import arena_episode\n"
        "for seat in 'AB':\n"
        "    ep = arena_episode(5); ep.reset(5)\n"
        "    ai = modes.make_seat_rival('ai'); ot = modes._rival_class()(make_baseline(), 'baseline')\n"
        "    ai.reset(5); ot.reset(5)\n"
        "    n = 0\n"
        "    while ep.outcome()['status'] == 'ongoing':\n"
        "        modes.step_ai_seat(ep, ai if seat == 'A' else ot, 'A')\n"
        "        modes.step_ai_seat(ep, ot if seat == 'A' else ai, 'B')\n"
        "        ep.tick(); n += 1\n"
        "        assert n <= 3610\n"
        "    assert ai.policy_errors == 0 and ai.fallbacks == 0 and ai.fallback_log == []\n"
        "    assert ep.outcome()['frames'] <= 3600\n"
        "print('ok')\n")
    r = _run(code, SM_RIVAL="tr3")
    assert r.returncode == 0 and "ok" in r.stdout, r.stderr
