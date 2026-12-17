"""WEB-PARITY: the browser-only page (GitHub Pages) matches the online lobby.

The build ships the picker, the baseline styles and the tutorial, the heavy weights as lazy files,
and the same controller code and pins as the server. No network, no model call, no browser: the
real page is checked by .github/workflows/web-smoke.yml; here the unpacked archive is run under
CPython with the standard library only, as Pyodide runs it.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

import sm_playtest as pin

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
NODE = shutil.which("node")

AI_IDS = ("ai-aggressive", "ai-average", "ai-easy")
BASELINE_IDS = ("baseline-hunter", "baseline-skirmisher", "baseline-disarmer")
LAZY = {"rival_weights/tr4-run-1.json": pin.TR4_SHA256,
        "rival_weights/tr4-melee.json": pin.TR4_MELEE_SHA256,
        "rival_weights/tr4-pressure.json": pin.TR4_PRESSURE_SHA256,
        "rival_weights/tr4-throw.json": pin.TR4_THROW_SHA256}


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    from tools.web import build
    out = tmp_path_factory.mktemp("parity-site")
    return out, build.build(out)


@pytest.fixture(scope="module")
def unpacked(site, tmp_path_factory):
    """The archive unpacked on its own, with the lazy files copied in as the page's loader does."""
    out, manifest = site
    root = tmp_path_factory.mktemp("parity-unpacked")
    zipfile.ZipFile(out / "game.zip").extractall(root)
    (root / "rival_weights").mkdir(exist_ok=True)
    for name in manifest["lazy_files"]:
        shutil.copy(out / name, root / name)
    return root


def run_py(root: Path, code: str, timeout: int = 240) -> str:
    out = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, '.')\n" + code],
                         cwd=root, capture_output=True, text=True, timeout=timeout)
    assert out.returncode == 0, out.stderr
    return out.stdout


# --- the build ------------------------------------------------------------------------------
def test_the_page_has_the_lobby_pickers_controls_and_tutorial(site):
    out, _ = site
    html = (out / "index.html").read_text()
    for needle in ('id="controls-button"', 'id="controls-panel"', 'id="ai-pick"', 'id="baseline-pick"',
                   'id="tutorial-button"', 'id="tutorial-panel"', "Pick a game mode", "lobby.js",
                   'href="online.html"', "?mode=ai&amp;rival=idle", "?mode=ai&amp;rival=random"):
        assert needle in html, needle
    assert "lobby.js" in (out / "manifest.json").read_text()


def test_the_three_modes_are_still_the_three_modes_of_the_shared_list(site):
    _, m = site
    assert [x["id"] for x in m["modes"]] == ["ai", "baseline", "human"]


def test_the_archive_holds_the_picker_code_but_not_the_heavy_weights(site):
    out, m = site
    names = set(zipfile.ZipFile(out / "game.zip").namelist())
    assert {"web/browser_play.py", "web/srv/ai_trio.py", "web/srv/baseline_trio.py",
            "web/srv/tutorial.py", "web/srv/tutorial_room.py", "sm_tactics.py", "sm_pressure.py",
            "sm_tr4.py", "sm_playtest.py", "agents/lunge_aware.py"} <= names
    assert not any(n.startswith("server") for n in names)           # tests/test_qa_T22_probes.py
    for heavy in LAZY:
        assert heavy not in names, heavy                            # fetched only when picked
    assert "rival_weights/tr3-run-1.json" in names                  # Easy: already in the archive


def test_the_shared_code_is_the_servers_own_bytes(site):
    out, _ = site
    z = zipfile.ZipFile(out / "game.zip")
    for n in ("ai_trio", "baseline_trio", "tutorial", "tutorial_room", "match"):
        assert z.read(f"web/srv/{n}.py") == (ROOT / "server" / f"{n}.py").read_bytes(), n


def test_lazy_weight_files_are_separate_pinned_and_listed(site):
    out, m = site
    assert set(m["lazy_files"]) == set(LAZY)
    for name, sha in LAZY.items():
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == sha
        assert m["files"][name] == sha
    assert set(m["picker"]) == set(AI_IDS) | set(BASELINE_IDS) | {"tutorial"}
    # TR-3 ships in the archive: the pick lists it (the page skips a file already present) but it is not lazy
    assert m["picker"]["ai-easy"] == ["rival_weights/tr3-run-1.json"]
    assert "rival_weights/tr3-run-1.json" not in m["lazy_files"]
    assert m["picker"]["ai-aggressive"] == ["rival_weights/tr4-run-1.json",
                                            "rival_weights/tr4-pressure.json",
                                            "rival_weights/tr4-throw.json"]
    assert m["picker"]["ai-average"] == ["rival_weights/tr4-run-1.json",
                                         "rival_weights/tr4-melee.json",
                                         "rival_weights/tr4-throw.json"]
    for c in BASELINE_IDS + ("tutorial",):
        assert m["picker"][c] == []


def test_the_archive_download_is_small_for_a_visitor_who_picks_easy(site):
    out, m = site
    assert (out / "game.zip").stat().st_size < 600_000


def test_a_tr2_build_keeps_its_old_archive_and_has_no_picker(tmp_path):
    from tools.web import build
    m = build.build(tmp_path / "d", rival="tr2")
    assert m["picker"] == {} and m["lazy_files"] == []
    names = zipfile.ZipFile(tmp_path / "d" / "game.zip").namelist()
    assert "sm_playtest.py" not in names and "web/browser_play.py" not in names


def test_two_builds_are_identical(tmp_path):
    from tools.web import build
    a, b = build.build(tmp_path / "a"), build.build(tmp_path / "b")
    assert a == b


# --- the archive, run on its own ------------------------------------------------------------
@pytest.mark.parametrize("choice,label", [("ai-aggressive", "AI Model (Aggressive)"),
                                          ("ai-average", "AI Model (Average)"),
                                          ("ai-easy", "AI Model (Easy)")])
def test_an_ai_choice_plays_from_the_archive_alone(unpacked, choice, label):
    out = run_py(unpacked, f"""
import json
from web.browser_play import make_pick_game
g = make_pick_game('ai', {choice!r}, 3)
ps = [json.loads(g.tick_json()) for _ in range(150)]
assert ps[-1]['rival'] == {label!r}, ps[-1]['rival']
assert g.episode.outcome()['inputs']['B'] > 0
assert 'pygame' not in sys.modules and 'numpy' not in sys.modules
print('ok')
""")
    assert out.strip() == "ok"


@pytest.mark.parametrize("choice,label", [("baseline-hunter", "Hunter (scripted)"),
                                          ("baseline-skirmisher", "Skirmisher (scripted)"),
                                          ("baseline-disarmer", "Disarmer (scripted)")])
def test_a_baseline_style_plays_from_the_archive_alone(unpacked, choice, label):
    out = run_py(unpacked, f"""
import json
from web.browser_play import make_pick_game
g = make_pick_game('baseline', {choice!r}, 3)
ps = [json.loads(g.tick_json()) for _ in range(150)]
assert ps[-1]['rival'] == {label!r}, ps[-1]['rival']
assert g.episode.outcome()['inputs']['B'] > 0
print('ok')
""")
    assert out.strip() == "ok"


def test_a_choice_outside_the_fixed_lists_is_an_error(unpacked):
    out = run_py(unpacked, """
from web.browser_play import make_pick_game
for kind, choice in (('ai', 'ai-nope'), ('ai', 'baseline-hunter'), ('baseline', 'ai-easy'), ('x', 'y')):
    try:
        make_pick_game(kind, choice, 0)
    except ValueError:
        continue
    raise SystemExit('accepted ' + kind + ' ' + choice)
print('ok')
""")
    assert out.strip() == "ok"


def test_a_missing_or_edited_weights_file_is_refused_never_replaced(unpacked, tmp_path):
    root = tmp_path / "u"
    shutil.copytree(unpacked, root)
    (root / "rival_weights" / "tr4-pressure.json").write_bytes(b"{}")
    out = run_py(root, """
from web.browser_play import make_pick_game
from agents.rl.policy import WeightsError
try:
    make_pick_game('ai', 'ai-aggressive', 0)
except WeightsError:
    print('refused')
""")
    assert out.strip() == "refused"
    (root / "rival_weights" / "tr4-melee.json").unlink()
    out = run_py(root, """
from web.browser_play import make_pick_game
try:
    make_pick_game('ai', 'ai-average', 0)
except (OSError, FileNotFoundError):
    print('missing')
""")
    assert out.strip() == "missing"


def test_the_ai_seat_sees_only_its_own_observation_and_the_page_gets_no_extra(unpacked):
    out = run_py(unpacked, """
import json
from web.browser_play import make_pick_game
g = make_pick_game('ai', 'ai-average', 5)
seen = []
class Spy:
    def __init__(self, inner):
        self.inner = inner
    def __getattr__(self, name):
        return getattr(self.inner, name)
    def __call__(self, obs, legal):
        # the hook gets exactly seat B's own observation and legal list, and nothing else
        assert obs == g.episode.observe('B')
        assert tuple(legal) == tuple(g.episode.legal_actions('B'))
        seen.append(1)
        return self.inner(obs, legal)
g.rival.inner = Spy(g.rival.inner)
p = {}
for _ in range(60):
    p = json.loads(g.tick_json())
assert seen, 'rival never asked'
text = json.dumps(p)
for banned in ('fallback_log', 'seed', 'trap_owner', 'GameState'):
    assert banned not in text, banned
assert set(p) <= {'mode', 'seat', 'rival', 'seat_view', 'draw', 'hud', 'outcome'}, set(p)
print('ok')
""")
    assert out.strip() == "ok"


def test_a_slow_answer_becomes_a_labelled_fallback_after_the_fact(unpacked):
    out = run_py(unpacked, """
import time
from web.browser_play import MeasuredRival, BUDGET_S
assert BUDGET_S == 0.04
class Slow:
    fallback_log = []
    def __call__(self, obs, legal):
        time.sleep(0.06)
        return 'LEFT'
class Fast:
    fallback_log = []
    def __call__(self, obs, legal):
        return 'RIGHT'
r = MeasuredRival(Slow())
assert r({}, ['LEFT']) is None and r.slow == 1
e = r.fallback_log[-1]
assert e['source'] == 'fallback' and e['reason'] == 'slow_answer_replaced_by_wait', e
r = MeasuredRival(Fast())
assert r({}, ['RIGHT']) == 'RIGHT' and r.slow == 0 and r.fallback_log == []
class Boom:
    fallback_log = []
    def __call__(self, obs, legal):
        raise RuntimeError('x')
r = MeasuredRival(Boom())
assert r({}, ['LEFT']) is None
assert r.fallback_log[-1]['source'] == 'fallback'
r.reset(1)
assert r.fallback_log == [] and r.slow == 0
print('ok')
""")
    assert out.strip() == "ok"


def test_the_inner_controllers_own_fallbacks_are_passed_on_labelled(unpacked):
    out = run_py(unpacked, """
from web.browser_play import MeasuredRival
class Inner:
    def __init__(self):
        self.fallback_log = []
    def __call__(self, obs, legal):
        self.fallback_log.append({'source': 'fallback', 'reason': 'controller_failed_no_input'})
        return None
r = MeasuredRival(Inner())
r({}, [])
assert r.fallback_log == [{'source': 'fallback', 'reason': 'controller_failed_no_input'}]
print('ok')
""")
    assert out.strip() == "ok"


def test_the_tutorial_runs_in_the_archive_and_only_presses_keys_and_two_ops(unpacked):
    out = run_py(unpacked, """
import json
from web.browser_play import make_pick_game
g = make_pick_game('tutorial', None, 0)
p = json.loads(g.tick_json())
t = p['tutorial']
assert t['phase'] == 'practice' and t['index'] == 1 and t['row'] == 'Run' and not t['done']
assert set(t) == {'phase', 'index', 'total', 'row', 'tip', 'done'}
assert p['rival'] == '' and p['mode'] == 'human_vs_ai'
assert 'minutes_left' not in p['seat_view']
# a held key reaches the engine: running right completes the first lesson
done = False
for i in range(80):
    g.press({'d': True})
    p = json.loads(g.tick_json())
    if p['tutorial']['done'] or p['tutorial']['index'] > 1:
        done = True
        break
assert done, 'run lesson never completed'
g.press({})
for _ in range(40):
    p = json.loads(g.tick_json())
assert p['tutorial']['index'] == 2
g.op('back'); p = json.loads(g.tick_json())
assert p['tutorial']['index'] == 1
g.op('skip'); p = json.loads(g.tick_json())
assert p['tutorial']['index'] == 2
g.op('bogus'); p = json.loads(g.tick_json())
assert p['tutorial']['index'] == 2
g.rematch(); p = json.loads(g.tick_json())
assert p['tutorial']['index'] == 2
print('ok')
""")
    assert out.strip() == "ok"


# --- the page's JavaScript ------------------------------------------------------------------
needs_node = pytest.mark.skipif(NODE is None, reason="node not installed")


@needs_node
@pytest.mark.parametrize("name", ["lobby.js", "parity.test.js"])
def test_new_js_parses(name):
    out = subprocess.run([NODE, "--check", str(WEB / name)], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr


@needs_node
def test_js_unit_tests_pass():
    out = subprocess.run([NODE, str(WEB / "parity.test.js")], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stdout + out.stderr


@needs_node
def test_the_js_lists_agree_with_the_python_allow_lists():
    from server import ai_trio, baseline_trio
    code = ("const k = require(%s); process.stdout.write(JSON.stringify({a: k.PICKER_AI.map(c => c.id),"
            " b: k.PICKER_BASELINES.map(c => c.id)}));" % json.dumps(str(WEB / "keys.js")))
    out = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout)
    assert tuple(got["a"]) == ai_trio.CHOICES
    assert tuple(got["b"][1:]) == baseline_trio.CHOICES and got["b"][0] == "baseline"


def test_lobby_and_main_hold_no_game_rules():
    for name in ("lobby.js", "main.js"):
        src = (WEB / name).read_text()
        for word in ("LUNGE", "SWEEP", "TAKE", "suspicion", "legal_actions", "observe(", "hp -"):
            assert word not in src, (name, word)


def test_the_online_page_still_loads_no_pyodide():
    html = (WEB / "online.html").read_text().lower()
    assert "pyodide" not in html and "game.zip" not in html and "lobby.js" not in html


def test_the_workflow_runs_the_new_js_test():
    wf = (ROOT / ".github" / "workflows" / "web-smoke.yml").read_text()
    assert "node web/parity.test.js" in wf and "node --check web/lobby.js" in wf


# --- main.js, run in Node with stubs: the pick path fetches only what the pick needs ---------
PICK_HARNESS = r"""
"use strict";
const fs = require("fs"), vm = require("vm");
const [,, webDir, search, manifestJson, roomUrl] = process.argv;
const SMKeys = require(webDir + "/keys.js");
const manifest = JSON.parse(manifestJson);
const els = {};
const el = (id) => els[id] || (els[id] = { id, textContent: "", dataset: {}, hidden: false });
el("online-room-config").content = roomUrl;
const fetched = [], written = [], made = [];
const pyodide = {
  unpackArchive() {},
  runPython(src) {
    if (src.includes("make_pick_game")) {
      const f = (...a) => { made.push(a); return { press() {}, tick_json() { return "{}"; }, rematch() {} }; };
      f.destroy = () => {};
      return f;
    }
    return undefined;
  },
  FS: { analyzePath: (p) => ({ exists: p.endsWith("tr3-run-1.json") }),
        writeFile: (p, data) => written.push([p, data.length]) },
  toPy: (o) => o,
};
const sandbox = {
  SMKeys, console, document: { getElementById: el },
  fetch: async (u) => { fetched.push(u);
    return { ok: true, json: async () => manifest, arrayBuffer: async () => new ArrayBuffer(3) }; },
  loadPyodide: async () => pyodide,
  Phaser: { AUTO: 0, Game: function () {} },
  window: null,
};
sandbox.window = { location: { search }, addEventListener() {}, SM_CONFIG: { pyodideUrl: "x/" } };
sandbox.window.window = sandbox.window;
vm.runInNewContext(fs.readFileSync(webDir + "/main.js", "utf8"), sandbox);
setTimeout(() => console.log(JSON.stringify({ fetched, written, made, modes: el("modes").innerHTML })), 50);
"""


@needs_node
@pytest.mark.parametrize("search,fetched,made", [
    ("?play=ai&choice=ai-aggressive",
     ["rival_weights/tr4-run-1.json", "rival_weights/tr4-pressure.json", "rival_weights/tr4-throw.json"],
     ["ai", "ai-aggressive"]),
    ("?play=ai&choice=ai-average",
     ["rival_weights/tr4-run-1.json", "rival_weights/tr4-melee.json", "rival_weights/tr4-throw.json"],
     ["ai", "ai-average"]),
    ("?play=ai&choice=ai-easy", [], ["ai", "ai-easy"]),                  # TR-3 is already in the archive
    ("?play=baseline&choice=baseline-hunter", [], ["baseline", "baseline-hunter"]),
    ("?play=tutorial", [], ["tutorial", None]),
])
def test_a_pick_fetches_only_its_own_weights(site, tmp_path, search, fetched, made):
    _, m = site
    h = tmp_path / "harness.cjs"
    h.write_text(PICK_HARNESS)
    out = subprocess.run([NODE, str(h), str(WEB), search, json.dumps({"build": "x", "picker": m["picker"],
                                                                      "modes": m["modes"], "sheets": []})],
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    got = json.loads(out.stdout.strip().splitlines()[-1])
    assert [u for u in got["fetched"] if u.startswith("rival_weights/")] == fetched
    assert len(got["written"]) == len(fetched)
    assert got["made"] == [made + [0]]


@needs_node
def test_the_plain_modes_and_test_links_fetch_no_weights(site, tmp_path):
    _, m = site
    h = tmp_path / "harness.cjs"
    h.write_text(PICK_HARNESS)
    for search in ("?play=ai", "?play=baseline", "?mode=ai&rival=idle", "?mode=ai&rival=random"):
        out = subprocess.run([NODE, str(h), str(WEB), search, json.dumps({"build": "x", "picker": m["picker"],
                                                                          "modes": m["modes"], "sheets": []})],
                             capture_output=True, text=True, timeout=60)
        assert out.returncode == 0, out.stderr
        got = json.loads(out.stdout.strip().splitlines()[-1])
        assert not [u for u in got["fetched"] if u.startswith("rival_weights/")], search
        assert got["made"] == [], search


@needs_node
@pytest.mark.parametrize("origin", ["", "https://rooms.example.com"])
def test_hosted_human_button_opens_authoritative_lobby(site, tmp_path, origin):
    import re

    from tools.web import build

    _, manifest = site
    page = build.page(build.versions(), room_url=build.online_room_url(origin)).decode()
    room_url = re.search(r'name="shadow-masque-online-room" content="([^"]*)"', page)[1]
    harness = tmp_path / "lobby.cjs"
    harness.write_text(PICK_HARNESS)
    result = subprocess.check_output(
        [NODE, str(harness), str(WEB), "", json.dumps({"modes": manifest["modes"]}), room_url], text=True,
    )
    modes = json.loads(result)["modes"]
    assert 'href="?play=human"' not in modes
    if origin:
        assert f'href="{origin}/?mode=human">Human vs Human</a>' in modes
    else:
        assert "No online server is configured" in modes
