"""T43: `baseline-disguise`, the scripted disguise specialist (ARCH-2 backlog, #187, #192).

Written before the module (failing first). Offline and deterministic; only tuning and
validation scenario files are read, never `evaluation/heldout/**`.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import random
import shutil
import subprocess
import time
from pathlib import Path

import pytest

from agents import modes
from agents.versus_baseline import make_baseline
from tests.test_t43_support import disguised_vs_visible_rival, play, scenarios

ROOT = Path(__file__).resolve().parent.parent
NAME = "baseline-disguise"


def make_disguise():
    from agents.disguise_baseline import make_disguise_baseline
    return make_disguise_baseline()


# --- baseline-4 is unchanged, byte for byte ------------------------------------------------
# Hashes taken at aa2c0dd, before any T43 change.
BASELINE4_SOURCES = {
    "agents/versus_baseline.py": "54fabb83016d9c29017eb73abfa835c9b59b2718189ea811ef93d8ea4630fc5f",
    "agents/macros.py": "70a664a12bcfe4d7d6b13bb5b5b4d7f57de5d27c7853c62cba99993c2d78567e",
    "agents/baseline.py": "aacf45171f4efb4e2247a5e35de05d1a06d273eb42893513c2ada56f5e3706a1",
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


@pytest.mark.parametrize("rel", sorted(BASELINE4_SOURCES))
def test_baseline4_sources_are_byte_identical(rel):
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == BASELINE4_SOURCES[rel]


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


@pytest.mark.parametrize("key", sorted(BASELINE4_TRACES))
def test_baseline4_decisions_are_identical_on_fixed_seeds(key):
    fname, sid, start, frames = key
    m = play(make_baseline, scenarios(fname)[sid], start, frames=frames, seed=0)
    assert (m["trace_sha"], m["final_sha"]) == BASELINE4_TRACES_PT7P2[key]


# --- the controller ----------------------------------------------------------------------
def test_controller_is_labelled_a_scripted_baseline():
    c = make_disguise()
    assert (c.name, c.kind) == (NAME, "scripted")
    assert c.name != make_baseline().name


def test_same_seed_same_trace_and_no_ambient_state():
    sc = scenarios("tuning.json")["B2"]
    a = play(make_disguise, sc, "B2-b", frames=600, seed=3)
    random.seed(12345)
    time.sleep(0)
    b = play(make_disguise, sc, "B2-b", frames=600, seed=3)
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
    """It never reaches the engine, the episode, the evaluator or the RL package (hidden-information
    boundary: it sees an observation dict and a legal tuple, nothing else)."""
    imports = _imports(ROOT / "agents" / "disguise_baseline.py")
    allowed = {"__future__", "agents.macros", "agents.versus_baseline"}
    assert imports <= allowed, imports - allowed
    src = (ROOT / "agents" / "disguise_baseline.py").read_text()
    for banned in ("import random", "import time", "from random", "from time", "evaluation", "agents.rl"):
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
    sc = scenarios("tuning.json")["B2"]
    ep = __import__("evaluation.spec", fromlist=["x"]).episode_factory(sc, "B2-b")()
    ep.reset(0)
    c = make_disguise()
    c.reset(0)
    reads: set = set()
    for _ in range(40):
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
    """Two duels that differ only in what the other seat does give this seat the same decision on
    any frame where its own observation is the same."""
    sc = scenarios("tuning.json")["B2"]
    a = play(make_disguise, sc, "B2-a", frames=300, seed=0)
    b = play(make_disguise, sc, "B2-a", frames=300, seed=0, opponent=make_baseline())
    # Until the other rival is in view (frame 72 here) the two runs show this seat the same screen.
    assert [i for i in a["inputs"] if i[0] < 72] == [i for i in b["inputs"] if i[0] < 72]


# --- selectable by name, defaults unchanged -----------------------------------------------------
def test_modes_registry_and_defaults_unchanged():
    assert modes.MODE_IDS == ("ai", "baseline", "human")
    assert [m["id"] for m in modes.manifest_modes()] == ["ai", "baseline", "human"]
    assert modes.make_controller("baseline").name == "versus-baseline"
    c = modes.make_controller(NAME)
    assert (c.name, c.kind) == (NAME, "scripted")
    rival = modes.make_seat_rival(NAME)
    assert "isguise" in rival.mode_label and rival.mode_label != modes.label("baseline")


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
            "K.parseOptions('?play=baseline-disguise').rival,"
            "K.parseOptions('?rival=baseline-disguise').rival,"
            "K.parseOptions('').rival, K.parseOptions('?play=baseline').rival,"
            "K.currentPlay(K.parseOptions('?play=baseline-disguise'))]))" % json.dumps(str(ROOT / "web/keys.js")))
    out = subprocess.run([shutil.which("node"), "-e", code], capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout) == [NAME, NAME, "baseline", "baseline", NAME]


# --- distinct behaviour from baseline-4, on the same seeds -----------------------------------------
B2_STARTS = ("B2-a", "B2-b", "B2-c", "B2-a-B", "B2-b-B", "B2-c-B")


@pytest.fixture(scope="module")
def b2():
    sc = scenarios("tuning.json")["B2"]
    return {s: (play(make_disguise, sc, s, frames=600), play(make_baseline, sc, s, frames=600))
            for s in B2_STARTS}


def test_b2_keeps_suspicion_under_the_threshold_where_baseline4_does_not(b2):
    """B2 (#58): every guard's suspicion below 50 for the whole run. (The bot also hunts the
    waiting rival, so "still disguised at the end" is not the claim here: it strikes and the
    disguise ends by its own draw, never by full suspicion.)"""
    for s, (mine, base) in b2.items():
        assert mine["susp_max"] < 50, (s, mine["susp_max"])
    assert max(base["susp_max"] for _, base in b2.values()) >= 50      # baseline-4 does breach it
    assert (sum(m["mean_susp"] for m, _ in b2.values())
            < sum(b["mean_susp"] for _, b in b2.values()))


def test_b2_the_disguise_lasts_longer_before_it_first_breaks(b2):
    """Frames until the disguise first breaks (the run length if it never does), summed over starts."""
    first = lambda m: m["break_frame"] if m["break_frame"] is not None else m["frames"]  # noqa: E731
    assert sum(first(m) for m, _ in b2.values()) > sum(first(b) for _, b in b2.values())


def test_d1_takes_a_uniform_early_in_every_start():
    sc = scenarios("tuning.json")["D1"]
    for s in ("D1-a", "D1-b", "D1-c"):
        mine = play(make_disguise, sc, s, frames=600)
        base = play(make_baseline, sc, s, frames=600)
        assert mine["take_frame"] is not None and mine["take_frame"] <= 120, (s, mine["take_frame"])
        assert mine["take_frame"] <= base["take_frame"], s
        assert mine["first_disguised"] is not None


def test_duels_it_keeps_the_uniform_on_longer_than_baseline4_and_takes_it_as_often():
    """Validation batch (b) starts against a standing rival: both take the uniform when they meet a
    guard (baseline-4 already does); the specialist stays disguised for a larger share of the duel."""
    sc = scenarios("validation_b.json")["V7"]
    mine_t = base_t = 0
    mine_s = base_s = 0.0
    for st in sc.starts:
        a = play(make_disguise, sc, st.id, frames=1800)
        b = play(make_baseline, sc, st.id, frames=1800)
        mine_t += a["take_frame"] is not None
        base_t += b["take_frame"] is not None
        mine_s += a["share_disguised"]
        base_s += b["share_disguised"]
    assert mine_t >= base_t >= 1 and mine_s > base_s, (mine_t, base_t, mine_s, base_s)


def test_it_approaches_disguised_and_strikes_from_the_disguise():
    st, factory = disguised_vs_visible_rival()
    mine = play(make_disguise, None, "", ep_factory=factory, frames=600)
    assert mine["break_frame"] is not None and mine["break_dist"] is not None
    # The strike is made from beside the target, not from across the room, and it wins.
    assert mine["break_dist"] <= 1 and mine["outcome"] == "won:A"
    assert mine["first_disguised"] <= 1 and mine["break_frame"] <= 60
