"""TR-2-I: the `baseline-lurk` training opponent and the WAIT-only evaluation seat.

Written before the code. No learning anywhere: nothing here calls `ppo.update` or trains. The golden
values were computed at base 8e35b97 (before any change) with baseline-4 against itself and with the
M2/M5 planner, so they pin "baseline-4 is unchanged" and "default and TR-1 draws are unchanged".
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from agents.macros import MacroController
from agents.versus_baseline import VersusBaseline, make_baseline
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusRunner
from tools.rl import env, train

ROOT = Path(__file__).resolve().parent.parent

# Computed at 8e35b97 with `make_baseline` in both seats, seed 10,000, json/unthreaded runner.
B4_GOLDEN = {(0, True): "fa1a0437521a649d", (0, False): "591ed92b70acaddb",
             (3, True): "498be73625dba511", (3, False): "b075affcc8fd63bd",
             (7, True): "6e8a81edf5d27a8c", (7, False): "57c9c59d6c8e2dc6"}
DEFAULT_PLAN = "e4e937926d802e19"          # TrainConfig() default rule, 3-snapshot pool, 16 episodes
TR1_PLAN = "c2eb9f0c55f93ca6"              # TR-1 mix, same pool, second stream seed 99
TR1_MIX = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0), ("snapshot", 50.0))
TR2_MIX = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0),
           ("baseline-lurk", 20.0), ("snapshot", 30.0))
POOL = [{"sizes": [1], "layers": [], "tag": i} for i in range(3)]


def _game(p, first, ctrls, seed=10_000):
    a, b = env.TUNING_STARTS[p]
    mine, theirs = (a, b) if first else (b, a)
    factory = lambda: VersusEpisode(arena.situation("A"), {"A": mine, "B": theirs}, 0, 3600, arena.GUARD_POSTS)
    return VersusRunner(factory, ctrls, decision_every=6, copy_mode="json", threaded=False,
                        clock=lambda: 0.0).run(seed)


def _sig(plans):
    rows = [[p["opponent"]["kind"], p["starts"], p["seed"], p["learner_seat"], p["rng_seed"],
             p["learner_first"]] for p in plans]
    return hashlib.sha256(json.dumps(rows, default=str).encode()).hexdigest()[:16]


# ------------------------------------------------------------ baseline-4 is untouched
# PT-6-impl (decision #266 D4): regenerated at the PT-6 commit (spike deaths and guard springs change
# the final snapshots); `make_baseline` itself is unchanged. B4_GOLDEN above is the pre-PT-6 record (8e35b97).
B4_GOLDEN_PT6 = {(0, True): '2785848a2ee79f7c', (0, False): 'd223c7caedbb1719', (3, True): '476dadbada99df28', (3, False): '6bcf0fb055a08406', (7, True): 'caa0337db0d3a013', (7, False): 'b80f57432fce0af5'}

@pytest.mark.parametrize("key", sorted(B4_GOLDEN))
def test_baseline_4_outcome_hashes_unchanged(key):
    p, first = key
    res = _game(p, first, {"A": make_baseline("x"), "B": make_baseline("y")})
    assert res["final_snapshot_sha256"][:16] == B4_GOLDEN_PT6[key]


def test_versus_baseline_module_is_not_edited():
    import subprocess
    out = subprocess.run(["git", "diff", "--name-only", "8e35b97", "HEAD", "--", "agents/versus_baseline.py"],
                         cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:                     # shallow clone or detached export: nothing to compare
        pytest.skip("git history for 8e35b97 not available")
    assert out.stdout.strip() == ""


# ------------------------------------------------------------ the lurker rule
class Tee:
    """Feeds the same (obs, legal, status) to baseline-4 and to the lurker, drives the game with
    baseline-4's answer, and records the pair. The lurker keeps its own tracker state."""

    def __init__(self, lurker):
        self.base, self.lurk = VersusBaseline(6), lurker
        self.pairs = []

    def reset(self, seed=0):
        for c in (self.base, self.lurk):
            if hasattr(c, "reset"):
                c.reset(seed)

    def choose(self, obs, legal, status):
        a = self.base.choose(obs, legal, status)
        b = self.lurk.choose(obs, legal, status)
        self.pairs.append((a, b))
        return a


def _is_search(out):
    return isinstance(out, tuple) and out[0] == "SEARCH"


def test_lurker_equals_baseline_4_except_search_becomes_wait():
    from agents.lurk_baseline import LurkBaseline
    seen_search = 0
    for p, first in ((0, True), (3, False), (7, True), (5, False)):
        tee = Tee(LurkBaseline(6))
        ctrl = MacroController(tee, name="tee", kind="scripted", decision_every=6)
        _game(p, first, {"A": ctrl, "B": make_baseline("opp")})
        assert tee.pairs
        for a, b in tee.pairs:
            if _is_search(a):
                seen_search += 1
                assert b == "WAIT"
            else:
                assert b == a
    assert seen_search > 0                      # the test is not vacuous: baseline-4 does fall back to SEARCH


def test_lurker_never_asks_for_search_even_against_a_wait_only_seat():
    from agents.lurk_baseline import LurkBaseline, make_wait_only
    outs = []

    class Spy(LurkBaseline):
        def choose(self, obs, legal, status):
            out = super().choose(obs, legal, status)
            outs.append(out)
            return out
    a, b = env.TUNING_STARTS[3]
    factory = lambda: VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, 1200, arena.GUARD_POSTS)
    ctrl = MacroController(Spy(6), name="spy", kind="scripted", decision_every=6)
    VersusRunner(factory, {"A": ctrl, "B": make_wait_only()}, decision_every=6, copy_mode="json",
                 threaded=False, clock=lambda: 0.0).run(1)
    assert outs and not any(_is_search(o) for o in outs)


def test_lurker_reads_only_the_engine_free_modules():
    src = (ROOT / "agents" / "lurk_baseline.py").read_text()
    mods = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.ImportFrom):
            mods.add(n.module)
        elif isinstance(n, ast.Import):
            mods.update(a.name for a in n.names)
    assert not {m for m in mods if m.split(".")[0] in ("pygame", "evaluation", "tools")}
    assert not {m for m in mods if m in ("pop.versus", "pop.engine", "pop.versus_runner")}


def test_wait_only_seat_always_waits():
    from agents.lurk_baseline import make_wait_only
    w = make_wait_only()
    assert isinstance(w, MacroController) and w.name == "wait-only" and w.kind == "scripted"
    res = _game(3, True, {"A": w, "B": make_baseline("opp")})
    assert {r["input"] for r in res["traces"]["A"]} == {"WAIT"}


# ------------------------------------------------------------ registration and default behaviour
def test_registered_as_a_training_opponent_kind():
    assert train.OPPONENT_KINDS == ("baseline", "snapshot", "baseline-disguise", "baseline-weapon",
                                    "baseline-lurk")
    assert "baseline-lurk" in env.SPECIALIST_KINDS
    assert env.specialist_opponent("baseline-lurk") == {"kind": "baseline-lurk"}
    a = env.make_opponent({"kind": "baseline-lurk"})
    b = env.make_opponent({"kind": "baseline-lurk"})
    assert isinstance(a, MacroController) and a.name == "baseline-lurk" and a is not b


def test_default_config_draws_are_unchanged():
    cfg = train.TrainConfig()
    plans, mix, un = train._plan(cfg, POOL, np.random.default_rng(cfg.seed), 0, None)
    assert _sig(plans) == DEFAULT_PLAN and mix == {"baseline": 10, "snapshot": 6} and un == {}


def test_tr1_mix_draws_are_unchanged_and_the_lurker_is_never_drawn():
    cfg = train.TrainConfig(opponent_mix=TR1_MIX)
    plans, mix, _ = train._plan(cfg, POOL, np.random.default_rng(cfg.seed), 0, np.random.default_rng(99))
    assert _sig(plans) == TR1_PLAN
    assert mix == {"baseline": 0, "snapshot": 9, "baseline-disguise": 7, "baseline-weapon": 0,
                   "baseline-lurk": 0}           # the only log difference: one new key, value 0


def test_tr2_mix_validates_and_draws_the_lurker():
    cfg = train.TrainConfig(opponent_mix=TR2_MIX)
    train.validate_sampling(cfg)
    rng2 = np.random.default_rng(7)
    total = {k: 0 for k in train.OPPONENT_KINDS}
    for u in range(60):
        _, mix, _ = train._plan(cfg, POOL, np.random.default_rng(cfg.seed), u * 16, rng2)
        for k, v in mix.items():
            total[k] += v
    n = sum(total.values())
    assert n == 960 and abs(total["baseline-lurk"] / n - 0.20) < 0.05 and abs(total["snapshot"] / n - 0.30) < 0.05


def test_plans_carry_a_lurker_opponent_dict_the_worker_can_build():
    cfg = train.TrainConfig(opponent_mix=(("baseline-lurk", 1.0),))
    plans, mix, _ = train._plan(cfg, [], np.random.default_rng(0), 0, np.random.default_rng(1))
    assert mix["baseline-lurk"] == cfg.episodes_per_iter
    assert all(p["opponent"] == {"kind": "baseline-lurk"} for p in plans)
    assert env.make_opponent(plans[0]["opponent"]).name == "baseline-lurk"


def test_cli_help_lists_the_kind():
    assert "baseline-lurk" in train.build_parser().format_help()
