"""T44: `baseline-weapon`, the weapon-specialist scripted opponent (ARCH-2 backlog, #187, #192, #198).

Written before the module (failing first). Offline and deterministic; only synthetic starts and
tuning/validation scenario files are read, never `evaluation/heldout/**`.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import random
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import pytest

from agents import modes
from agents.versus_baseline import make_baseline
from pop.seats import WaitController
from tests.test_t43_support import play, scenarios
from tests.test_t44_support import episode, first, run, start

ROOT = Path(__file__).resolve().parent.parent
NAME = "baseline-weapon"


def make_weapon():
    from agents.weapon_baseline import make_weapon_baseline
    return make_weapon_baseline()


# --- baseline-4 and baseline-disguise are unchanged, byte for byte -------------------------------
# Hashes taken at 07a141e (task/T43), before any T44 change.
FROZEN_SOURCES = {
    "agents/versus_baseline.py": "54fabb83016d9c29017eb73abfa835c9b59b2718189ea811ef93d8ea4630fc5f",
    "agents/macros.py": "70a664a12bcfe4d7d6b13bb5b5b4d7f57de5d27c7853c62cba99993c2d78567e",
    "agents/baseline.py": "aacf45171f4efb4e2247a5e35de05d1a06d273eb42893513c2ada56f5e3706a1",
    "agents/disguise_baseline.py": "500bac2c594a0533264a00b883636d24736287d014a51773afcfee5ae8d5cfba",
}
# (scenario file, scenario, start, frames) -> (input trace sha256, final snapshot sha256)
BASELINE4_TRACES = {
    ("tuning.json", "D1", "D1-a", 600): (
        "080b7837b280be4a57f28adbe3569e04c3a48530547a2ef3b1b427e3d02608fa",
        "4890748a4e195d63a906efc4fe9c3caf194280740766d91344b3e3f249aede94"),
    ("tuning.json", "B2", "B2-b", 600): (
        "ab754d86829780c3dc483868f49accc8dd3dd84d5d9a13f74a3e6bc1c9976507",
        "4001da64e164efa7b6fdd88eb0838a6b09f1681d40b19ea614d2052ab2bc1f80"),
    ("validation_b.json", "V7", "V7-3", 900): (
        "70c40bb1a57adaf4b675469ed43a423267c1bfa54579a9e5fcc7d0f22bcb58e8",
        "658e06be8171d2fae1bf2df24a3c88223a0fbfc8e54c30e2e91133d67dd8575f"),
    ("validation_b.json", "V7", "V7-8", 1000): (
        "8bdba934cd3fc709906747b6aef915e1ed8571e298bf5d18a0e070a0f7f5df40",
        "b90991eb3b6e7b2bb2f8b28f7729c24b6b5b7356cff21ee65e1fc60e7505e58c"),
}
DISGUISE_TRACES = {
    ("tuning.json", "D1", "D1-a", 600): (
        "080b7837b280be4a57f28adbe3569e04c3a48530547a2ef3b1b427e3d02608fa",
        "4890748a4e195d63a906efc4fe9c3caf194280740766d91344b3e3f249aede94"),
    ("tuning.json", "B2", "B2-b", 600): (
        "2fed22f69943ce88353e6d5fdd97e2b48828c4ff28fab46583cc874e5af47061",
        "978dd7cf03805ddecc7010a5376f3376410673ccb2f881a6140a7f9758f4bad9"),
    ("validation_b.json", "V7", "V7-3", 900): (
        "a8a3e65332fa1505072a1c01d6d39977509e92a44626baa560bc99f08caa3fbb",
        "4ca78d1d4d6cdc03f5a37cb697cde38b259574c0d3dd44c8a68fa6236e9c9a30"),
    ("validation_b.json", "V7", "V7-8", 1000): (
        "55739d201b039df79cfc061804c8303eef20e3c753578f93c57e2e4f66b7660d",
        "d744babc077973fe8b53e08336c9bca3b6b7dcd821c833d8d6c4ca9e8ba02dc6"),
}


@pytest.mark.parametrize("rel", sorted(FROZEN_SOURCES))
def test_existing_baselines_are_byte_identical(rel):
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == FROZEN_SOURCES[rel]


# PT-6-impl (lethal spikes R-V-PT6a to c, decision #266 D4): the digests below were regenerated at the
# PT-6 commit because the fixed-seed games now include spike deaths or the guard-spring change. The
# controller sources are unchanged (the byte pins above still hold). The earlier values stay above as
# the historical record (they hold on the pre-PT-6 engine, 254aab7).
BASELINE4_TRACES_PT6 = {
    ('tuning.json', 'B2', 'B2-b', 600): (
        '9b362924585014952b7848d6194ba27093cf240e7ec9d747f01b5667c5339ced',
        '4576a42961aa8a5d37417b15ba41f979e9aa9f27780d8dd942344121bf2c484c'),
    ('tuning.json', 'D1', 'D1-a', 600): (
        'b8d721a95877ee38e98e644745aa09a839ab0c1086cb31e32d35723108df10dd',
        '9f78f5f598dc20581f03cc969eca7f8ba47a097d85eb2bf55dcd08aef0f8ec3c'),
    ('validation_b.json', 'V7', 'V7-3', 900): (
        'eb1b70d7d625719bd9dec575cfb643729a7ccdcd1e55b90c387e6b8685680df2',
        'c87cbed7ce7b1b75d8b065d83444e08eaea55b595c1f52bc7abfead6dbaa95f2'),
    ('validation_b.json', 'V7', 'V7-8', 1000): (
        '8bdba934cd3fc709906747b6aef915e1ed8571e298bf5d18a0e070a0f7f5df40',
        'b90991eb3b6e7b2bb2f8b28f7729c24b6b5b7356cff21ee65e1fc60e7505e58c'),
}
DISGUISE_TRACES_PT6 = {
    ('tuning.json', 'B2', 'B2-b', 600): (
        '95355b24045d1e7595bd227489803233dd594d7c1d28c542df5f6066205e4b3d',
        '75bb7c092dae4421bad2f1ccfcdd9d889000dd43d3c9ca041487f4fe901130ec'),
    ('tuning.json', 'D1', 'D1-a', 600): (
        'b8d721a95877ee38e98e644745aa09a839ab0c1086cb31e32d35723108df10dd',
        '9f78f5f598dc20581f03cc969eca7f8ba47a097d85eb2bf55dcd08aef0f8ec3c'),
    ('validation_b.json', 'V7', 'V7-3', 900): (
        '2d4fdf0cc187d6655200c6956f2102e17510d2342958e869175b1d5421432ce6',
        '1d4f5b8a5262c89340ec1eeafd79745ddd234d54ce85f29558ac0ac1105b9d2a'),
    ('validation_b.json', 'V7', 'V7-8', 1000): (
        '55739d201b039df79cfc061804c8303eef20e3c753578f93c57e2e4f66b7660d',
        'd744babc077973fe8b53e08336c9bca3b6b7dcd821c833d8d6c4ca9e8ba02dc6'),
}


# PT-7-p1-impl (R-V12, R-V-PT7a, decision #266 D4): the two keys below changed because the fixed-seed games
# now include a protected knockdown or a disarm roll; no rule is asserted here and the controller sources
# are unchanged. The PT-6 values above are kept as the historical record (they hold on be6afaf).
BASELINE4_TRACES_PT7 = {**BASELINE4_TRACES_PT6,
    ('tuning.json', 'D1', 'D1-a', 600): (
        'b32adcdeba2d37dca1f9f6c4e1251db22aeb8760c2b7c97be8fbd9a3ac5b28f1',
        'b461041d653cfb09595d50a3efbca8f4411d652f9b04f8c08d8fe570a7406c41'),
    ('validation_b.json', 'V7', 'V7-8', 1000): (
        '2ba185fd18cabf3288877807b9882380e029357f4307285fa225e33e047e1782',
        'e24e08cd4f20cdaefa9bc7f9be0d22f54319e18c69acc8641a59a547e8f88472')}
DISGUISE_TRACES_PT7 = {**DISGUISE_TRACES_PT6,
    ('tuning.json', 'D1', 'D1-a', 600): (
        '0f1bb4a5611dfe75c4e6789b2d97d016819632ecd077635f4579d9429dc57a35',
        'fb2f0aa5a92ba230d667ebc2220d4243b6691e30b7e926cd84550123d2366220'),
    ('validation_b.json', 'V7', 'V7-8', 1000): (
        '2ba185fd18cabf3288877807b9882380e029357f4307285fa225e33e047e1782',
        'e24e08cd4f20cdaefa9bc7f9be0d22f54319e18c69acc8641a59a547e8f88472')}


# PT-7-p2-impl (R-V16 two hearts, #264.3, #266 D4): the two keys below changed because the fixed-seed
# games now include a guard that takes a hit and is pushed instead of being downed; no rule is asserted
# here and the controller sources are unchanged. The PT-7 p1 values above are kept as the history.
BASELINE4_TRACES_PT7P2 = {**BASELINE4_TRACES_PT7,
    ('tuning.json', 'D1', 'D1-a', 600): (
        '5f898ce9acc6823c6bfe0ba536e89c07c6445839f391c414359e0b6cf86b3571',
        '03b93484590c2b961416407aa75159d3522cdc1abbebacd64eaab93f2e88af19'),
    ('validation_b.json', 'V7', 'V7-3', 900): (
        'f266c84d232e8e6af8c8ebe6d2fd5c954d68ae3b02b6e1f5655c088014721be2',
        '7e057893d8a731842471d1932c724e36f5d56bdd3553e437b4dad8eec19f531d')}
DISGUISE_TRACES_PT7P2 = {**DISGUISE_TRACES_PT7,
    ('tuning.json', 'D1', 'D1-a', 600): (
        'f5a225fcff65a1916843d4ab4a603bdc0b8476b93407f5f8477fae6378ed14aa',
        '1a7b63aec319683df3021eb8e5833d1c93637a1f29cfa534f38e4d227e98c34c'),
    ('validation_b.json', 'V7', 'V7-3', 900): (
        'b597a437e1478bdbcfec977f3f0754a957559c30192a5306e67c6604107b4c08',
        '51ec72fab88c14506a40daaeb42f3a0fb498f58f162b37a2bdb0c32c7838f36d')}


@pytest.mark.parametrize("key", sorted(BASELINE4_TRACES))
def test_baseline4_decisions_are_identical_on_fixed_seeds(key):
    fname, sid, st, frames = key
    m = play(make_baseline, scenarios(fname)[sid], st, frames=frames, seed=0)
    assert (m["trace_sha"], m["final_sha"]) == BASELINE4_TRACES_PT7P2[key]


@pytest.mark.parametrize("key", sorted(DISGUISE_TRACES))
def test_baseline_disguise_decisions_are_identical_on_fixed_seeds(key):
    from agents.disguise_baseline import make_disguise_baseline
    fname, sid, st, frames = key
    m = play(make_disguise_baseline, scenarios(fname)[sid], st, frames=frames, seed=0)
    assert (m["trace_sha"], m["final_sha"]) == DISGUISE_TRACES_PT7P2[key]


# --- the controller ----------------------------------------------------------------------
def test_controller_is_labelled_a_scripted_baseline():
    c = make_weapon()
    assert (c.name, c.kind) == (NAME, "scripted")
    assert c.name != make_baseline().name


def test_same_seed_same_trace_and_no_ambient_state():
    st = start()
    a = run(make_weapon, episode(st, 400), 400)
    random.seed(12345)
    time.sleep(0)
    b = run(make_weapon, episode(st, 400), 400)
    assert a["trace_sha"] == b["trace_sha"] and a["final_sha"] == b["final_sha"]


def _imports(path: Path) -> set[str]:
    out = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.level == 0:
            out.add(node.module or "")
        elif isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
    return out


def test_module_imports_only_the_seat_side_of_the_code():
    """No engine, duel, episode, evaluator or RL package: it sees an observation dict and a legal
    tuple (hidden-information boundary)."""
    imports = _imports(ROOT / "agents" / "weapon_baseline.py")
    allowed = {"__future__", "agents.macros", "agents.versus_baseline", "agents.baseline",
               "pop.seats"}
    assert imports <= allowed, imports - allowed
    src = (ROOT / "agents" / "weapon_baseline.py").read_text()
    for banned in ("import random", "import time", "from random", "from time", "evaluation",
                   "agents.rl", "pop.versus", "pop.engine"):
        assert banned not in src, banned


class _Spy(dict):
    """An observation that records which top-level keys the controller reads."""

    reads: set

    def __getitem__(self, k):
        self.reads.add(k)
        return super().__getitem__(k)

    def get(self, k, default=None):
        self.reads.add(k)
        return super().get(k, default)


def test_it_reads_only_published_observation_keys_and_never_mutates_it():
    from pop.versus import OBSERVATION_KEYS
    ep = episode(start(), 400, disarmed=("A",), swords=((2, 0, 4),))()
    ep.reset(0)
    c = make_weapon()
    c.reset(0)
    reads: set = set()
    for _ in range(60):
        o = ep.observe("A")
        before = copy.deepcopy(o)
        spy = _Spy(o)
        spy.reads = reads
        ep.step("A", c.decide(spy, tuple(ep.legal_actions("A"))))
        assert o == before
        for __ in range(6):
            ep.tick()
    assert reads and reads <= OBSERVATION_KEYS, reads - OBSERVATION_KEYS


def test_decision_depends_on_own_observation_only_across_other_seat_inputs():
    """Two duels that differ only in what the other seat does, in a room it is not in, give this
    seat the same decisions (its own screen is the same)."""
    st = start(b=(3, 0, 6, -1))
    a = run(make_weapon, episode(st, 300, disarmed=("A",), swords=((2, 0, 5),)), 300)
    b = run(make_weapon, episode(st, 300, disarmed=("A",), swords=((2, 0, 5),)), 300,
            opponent=make_baseline())
    assert [i for i in a["inputs"] if i[0] < 120] == [i for i in b["inputs"] if i[0] < 120]


# --- selectable by name, defaults unchanged -----------------------------------------------------
def test_modes_registry_and_defaults_unchanged():
    assert modes.MODE_IDS == ("ai", "baseline", "human")
    assert [m["id"] for m in modes.manifest_modes()] == ["ai", "baseline", "human"]
    assert modes.make_controller("baseline").name == "versus-baseline"
    assert modes.make_controller("baseline-disguise").name == "baseline-disguise"
    c = modes.make_controller(NAME)
    assert (c.name, c.kind) == (NAME, "scripted")
    rival = modes.make_seat_rival(NAME)
    assert "eapon" in rival.mode_label and rival.mode_label != modes.label("baseline")
    assert NAME in modes.RIVAL_IDS


def test_server_accepts_the_name_and_keeps_the_default():
    from server import modes as smodes
    from server.match import Match
    assert smodes.rival_for(NAME) == NAME
    assert Match().rival is None
    m = Match(rival=NAME, honest=True)
    assert m.rival == NAME
    with pytest.raises(ValueError):
        Match(rival="nope")


def test_server_cli_lists_the_name_as_a_choice(capsys):
    from server.__main__ import main
    with pytest.raises(SystemExit):
        main(["--rival", "nope"])
    assert NAME in capsys.readouterr().err


def test_web_bridge_builds_the_rival_by_name_and_default_is_baseline4():
    from web import bridge
    assert NAME in bridge.RIVALS
    for honest in (False, True):
        g = bridge.make_game("human_vs_ai", "A", 0, NAME, False, honest)
        assert getattr(g.rival, "controller").name == NAME
    g = bridge.make_game()
    assert g.rival.controller.name == "versus-baseline"


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_page_query_play_and_rival_select_the_name():
    code = ("const K = require(%s);"
            "process.stdout.write(JSON.stringify(["
            "K.parseOptions('?play=baseline-weapon').rival,"
            "K.parseOptions('?rival=baseline-weapon').rival,"
            "K.parseOptions('').rival, K.parseOptions('?play=baseline').rival,"
            "K.parseOptions('?play=baseline-disguise').rival,"
            "K.currentPlay(K.parseOptions('?play=baseline-weapon'))]))"
            % json.dumps(str(ROOT / "web/keys.js")))
    out = subprocess.run([shutil.which("node"), "-e", code], capture_output=True, text=True,
                         timeout=60)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout) == [NAME, NAME, "baseline", "baseline", "baseline-disguise", NAME]


def test_build_ships_the_module_and_the_archive_loads_it(tmp_path):
    """T43 QA-F1 again: the archive carries the module and builds the rival from itself alone."""
    from tools.web import build
    assert "weapon_baseline.py" in build.AGENT_MODULES
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "web" / "build.py"),
                          "--out", str(tmp_path / "d")], cwd=ROOT, capture_output=True,
                         text=True, timeout=300)
    assert out.returncode == 0, out.stderr
    unpack = tmp_path / "u"
    zipfile.ZipFile(tmp_path / "d" / "game.zip").extractall(unpack)
    assert (unpack / "agents" / "weapon_baseline.py").is_file()
    code = ("import sys, json; sys.path.insert(0, '.'); from web.bridge import make_game; "
            "g = make_game(seed=3, rival='baseline-weapon'); p = json.loads(g.tick_json()); "
            "[g.tick_json() for _ in range(30)]; assert g.rival_label; "
            "assert g.rival.controller.name == 'baseline-weapon'; "
            "assert 'pygame' not in sys.modules; print('ok')")
    run_ = subprocess.run([sys.executable, "-I", "-c", code], cwd=unpack, capture_output=True,
                          text=True, timeout=60)
    assert run_.returncode == 0, run_.stderr
    assert run_.stdout.startswith("ok")


# --- distinct behaviour from baseline-4, on the same starts and seeds ---------------------------
def test_it_retrieves_a_dropped_sword_and_baseline4_does_not():
    """A is disarmed with a sword four cells ahead; the other rival is in another room."""
    st = start(b=(3, 0, 6, -1))
    ef = episode(st, 400, disarmed=("A",), swords=((2, 0, 5),))
    mine = run(make_weapon, ef, 400)
    base = run(make_baseline, ef, 400)
    assert any(mine["seen"]["armed"]), "never armed again"
    assert first(mine["inputs"], "DOWN") is not None          # kneel: the pickup (R-V09)
    rearmed = mine["seen"]["armed"].index(True)
    assert rearmed <= 150, rearmed
    assert not any(base["seen"]["armed"]), "baseline-4 has no way to pick a sword up"


def test_it_does_not_walk_into_a_sword_that_is_not_there():
    """No sword on the floor, nothing to fetch: it never kneels for one."""
    st = start(b=(3, 0, 6, -1))
    mine = run(make_weapon, episode(st, 300, disarmed=("A",)), 300)
    assert not any(mine["seen"]["armed"])


def test_it_draws_no_later_than_baseline4_at_a_visible_rival():
    ef = episode(start(b=(2, 0, 5, -1)), 300)
    mine = run(make_weapon, ef, 300)
    base = run(make_baseline, ef, 300)
    d_mine, d_base = first(mine["inputs"], "DRAW"), first(base["inputs"], "DRAW")
    assert d_mine is not None and d_base is not None and d_mine <= d_base, (d_mine, d_base)


def test_it_throws_the_sword_at_an_unarmed_rival_and_then_fetches_it():
    ef = episode(start(b=(2, 0, 5, -1)), 600)
    mine = run(make_weapon, ef, 600)
    base = run(make_baseline, ef, 600)
    thrown = first(mine["inputs"], "THROW")
    assert thrown is not None, mine["inputs"][:12]
    assert first(base["inputs"], "THROW") is None
    # A hit (the target was unarmed and could not block); then it kneels for the sword again.
    assert min(h[1] for h in mine["seen"]["hp"]) < 3
    pick = [f for f, a in mine["inputs"] if a == "DOWN" and f > thrown]
    assert pick, "never went back for the thrown sword"
    assert any(mine["seen"]["armed"][pick[0]:]), "armed again after the retrieval"


def test_it_does_not_throw_into_a_block():
    """An armed rival in the thrower's own stance and facing it would deflect the sword (R-V08):
    no throw is made at it."""
    ef = episode(start(a=(2, 0, 1, 1), b=(2, 0, 5, -1)), 120, swords=())
    # B starts sheathed; make it armed in the thrower's stance via its own controller.
    from pop.seats import SeatController

    class Drawn(SeatController):
        name, kind = "drawn", "scripted"

        def reset(self, seed):
            self.n = 0

        def decide(self, obs, legal):
            self.n += 1
            return "DRAW" if "DRAW" in legal else "WAIT"

    mine = run(make_weapon, ef, 120, opponent=Drawn())
    # A sword drawn by the thrower stands "mid"; B is "mid" too, facing A: a throw would be blocked.
    late = [f for f, a in mine["inputs"] if a == "THROW" and f > 30]
    assert not late, late


def test_a_disarmed_seat_with_no_sword_in_view_and_a_rival_beside_it_sweeps_not_waits():
    ef = episode(start(a=(2, 0, 3, 1), b=(2, 0, 4, -1)), 200, disarmed=("A",))
    mine = run(make_weapon, ef, 200)
    assert first(mine["inputs"], "SWEEP") is not None, mine["inputs"][:10]


# --- on the project's tuning / validation starts: same seeds, distinct play ---------------------
def test_on_validation_starts_the_play_differs_and_includes_throws():
    """Validation batch (b), 1200 frames, against the start's stand-in and against baseline-4."""
    sc = scenarios("validation_b.json")["V7"]
    differs = throws = 0
    for st in sc.starts:
        for opp in (None, make_baseline):
            a = play(make_weapon, sc, st.id, frames=1200, seed=0, opponent=opp() if opp else None)
            b = play(make_baseline, sc, st.id, frames=1200, seed=0, opponent=opp() if opp else None)
            differs += a["trace_sha"] != b["trace_sha"]
            throws += sum(1 for _, x in a["inputs"] if x == "THROW")
            assert not any(x == "THROW" for _, x in b["inputs"])
    assert differs >= 3 and throws >= 3, (differs, throws)
