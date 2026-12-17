"""WEB-PARITY Gate 2 (Evaluation Specialist): the in-browser controllers decide as the server's do.

Builds the page, runs the browser path from the extracted game.zip (web.browser_play, vendored web/srv)
and the server path (server/match.py's construction) in separate interpreters with the same seed and the
same scripted human keys, and compares a digest of every tick's payload. Also: a tampered weights file is
refused, an over-budget answer is a labelled fallback, and the payload holds only the human seat's view.
No network, no training, no held-out data.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "tools" / "eval" / "web_parity_probe.py"
CHOICES = "ai-aggressive,ai-average,ai-easy,baseline-default,baseline-hunter,baseline-skirmisher,baseline-disarmer"


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    out = tmp_path_factory.mktemp("site")
    subprocess.run([sys.executable, str(ROOT / "tools/web/build.py"), "--out", str(out)], check=True,
                   cwd=ROOT, capture_output=True)
    ex = tmp_path_factory.mktemp("zip")
    zipfile.ZipFile(out / "game.zip").extractall(ex)
    (ex / "rival_weights").mkdir(exist_ok=True)
    for f in json.loads((out / "manifest.json").read_text())["lazy_files"]:
        shutil.copy(out / f, ex / f)               # what the page fetches into the Pyodide file system
    return ex


def _run(mode, root, **env):
    e = dict(os.environ, PYTHONHASHSEED="3", TICKS="120", SEEDS="0", CHOICES=CHOICES, **env)
    r = subprocess.run([sys.executable, str(PROBE), mode, str(root)], capture_output=True, text=True, env=e, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    return [json.loads(line) for line in r.stdout.splitlines()]


def test_browser_path_and_server_path_play_identically(site):
    web, srv = _run("web", site), _run("server", ROOT)
    assert [w["choice"] for w in web] == CHOICES.split(",") == [s["choice"] for s in srv]
    for w, s in zip(web, srv):
        assert (w["digest"], w["pos_digest"], w["label"], w["fallbacks"]) == \
               (s["digest"], s["pos_digest"], s["label"], s["fallbacks"]), w["choice"]


def test_the_page_payload_is_only_the_human_seats_view(site):
    keys = {tuple(r["payload_keys"]) for r in _run("web", site)}
    assert keys == {("draw", "hud", "mode", "outcome", "rival", "seat", "seat_view")}


def test_a_tampered_weights_file_is_refused_not_substituted(site, tmp_path):
    bad = tmp_path / "game"
    shutil.copytree(site, bad)
    p = bad / "rival_weights" / "tr4-pressure.json"
    p.write_bytes(p.read_bytes() + b" ")
    code = ("import sys; sys.path.insert(0, sys.argv[1])\n"
            "from web.browser_play import make_pick_game\n"
            "for c in ('ai-aggressive',):\n"
            "    try: make_pick_game('ai', c, 0); print('BUILT')\n"
            "    except Exception as e: print('REFUSED', type(e).__name__)\n"
            "g = make_pick_game('ai', 'ai-average', 0); print('AVERAGE_OK')\n")
    r = subprocess.run([sys.executable, "-c", code, str(bad)], capture_output=True, text=True, cwd=bad)
    assert "REFUSED" in r.stdout and "BUILT" not in r.stdout and "AVERAGE_OK" in r.stdout, r.stdout + r.stderr


def test_an_over_budget_answer_is_a_labelled_fallback_wait(site):
    code = ("import sys; sys.path.insert(0, sys.argv[1])\n"
            "import time, json\n"
            "from web.browser_play import MeasuredRival\n"
            "def slow(o, l): time.sleep(0.06); return 'RIGHT'\n"
            "m = MeasuredRival(slow); out = m({}, ['WAIT', 'RIGHT'])\n"
            "print(json.dumps({'out': out, 'slow': m.slow, 'log': m.fallback_log}))\n")
    r = subprocess.run([sys.executable, "-c", code, str(site)], capture_output=True, text=True, cwd=site)
    d = json.loads(r.stdout)
    assert d["out"] is None and d["slow"] == 1 and d["log"][0]["source"] == "fallback"
