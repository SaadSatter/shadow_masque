"""M4-FA: seeded policy sampler (Option A, experimental, off by default) and the Option F gap helper.

Synthetic fixtures only: a random-init net, no checkpoint, no training, no held-out data.
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import pytest

from agents.macros import MacroController
from agents.rl import policy as pol
from agents.rl import sampling
from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from agents.rl.policy import load_net, make_rl_rival
from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner
from tools.rl import diagnostics as diag
from tools.rl import ppo

SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))
WAIT = MACRO_SLOTS.index("WAIT")
N = len(MACRO_SLOTS)
GREEDY_GOLDEN = "f084eb6bd32e7ca0767d4161c0d626370e25f717eca8b27f6e06dd7283060aaf"        # sha256 of the greedy duel on the unmodified base (0fef4a5)


@pytest.fixture(scope="module")
def weights(tmp_path_factory):
    path = tmp_path_factory.mktemp("w") / "w.json"
    sha = ppo.export_json(ppo.init_params(SIZES, seed=5), path)
    return path, sha


def _duel(rival, seed=1, frames=900):
    res = VersusRunner(lambda: VersusEpisode(arena.situation("A"), arena.STARTS, 0, 3600,
                                             arena.GUARD_POSTS),
                       {"A": rival, "B": WaitController()}, copy_mode="json",
                       threaded=False, limits=VersusLimits(max_frames=frames)).run(seed)
    return res, [(e["macro"], e["state"], e["input"]) for e in rival.log]


def _trace_hash(rival, seed=1):
    res, log = _duel(rival, seed)
    return hashlib.sha256(json.dumps([res["final_snapshot_sha256"], log]).encode()).hexdigest()


# --- default off: greedy unchanged byte for byte ----------------------------------------------

def test_greedy_default_is_byte_identical_to_the_base_trace(weights):
    path, sha = weights
    assert _trace_hash(make_rl_rival(path, sha)) == GREEDY_GOLDEN


def test_policy_macro_has_no_sampler_by_default(weights):
    path, sha = weights
    assert pol.PolicyMacro(load_net(path, sha)).sampler is None
    assert make_rl_rival(path, sha).policy_macro.sampler is None


# --- T6: a fixed, separator-safe seed encoding ------------------------------------------------

def test_seed_encoding_has_no_concatenation_collisions():
    # the T6 counter-example: seed 1 + index 23 versus seed 12 + index 3 (and seat-name splits)
    assert sampling.encode_key(1, "A", 23) != sampling.encode_key(12, "A", 3)
    assert sampling.encode_key(1, "A", 23) != sampling.encode_key(123, "A", 0)
    assert sampling.encode_key(1, "AB", 2) != sampling.encode_key(1, "A", 22)
    seen = {}
    for seed in range(0, 130):
        for seat in ("A", "B", "AB", ""):
            for idx in range(0, 130):
                key = sampling.encode_key(seed, seat, idx)
                assert key not in seen, (seed, seat, idx, seen[key])
                seen[key] = (seed, seat, idx)
    assert sampling.derive_seed(1, "A", 23) != sampling.derive_seed(12, "A", 3)


def test_encoding_is_fixed_width_and_rejects_bad_fields():
    assert len(sampling.encode_key(1, "A", 2)) == len(sampling.encode_key(2**40, "A", 2**40))
    for bad in ((-1, "A", 0), (0, "A", -1), (2**64, "A", 0), (0, "A", 2**64), (True, "A", 0),
                (0, "A" * 300, 0), (0, 7, 0), (1.5, "A", 0)):
        with pytest.raises((ValueError, TypeError)):
            sampling.encode_key(*bad)


def test_derived_seed_is_pinned_and_stateless():
    want = int.from_bytes(hashlib.sha256(sampling.encode_key(7, "B", 41)).digest()[:8], "big")
    assert sampling.derive_seed(7, "B", 41) == want == sampling.derive_seed(7, "B", 41)
    assert sampling.derive_seed(7, "A", 41) != want and sampling.derive_seed(7, "B", 42) != want


def test_derived_seed_is_the_same_in_a_fresh_process():
    code = "from agents.rl import sampling; print(sampling.derive_seed(7, 'B', 41))"
    root = str(Path(__file__).parents[1])
    out = [subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=root,
                          env={"PYTHONHASHSEED": h, "PYTHONPATH": root}).stdout.strip()
           for h in ("1", "2")]
    assert out[0] == out[1] == str(sampling.derive_seed(7, "B", 41))


# --- distribution and masking -----------------------------------------------------------------

def test_masked_slots_have_probability_exactly_zero_and_are_never_drawn():
    z = [float(i % 5) for i in range(N)]
    mask = [i % 3 == 0 for i in range(N)]
    p = sampling.masked_probs(z, mask, 1.0)
    assert all(p[i] == 0.0 for i, ok in enumerate(mask) if not ok)
    assert math.isclose(sum(p), 1.0, abs_tol=1e-12)
    for k in range(400):
        assert mask[sampling.sample_index(z, mask, 1.0, k)]


def test_a_change_only_in_a_masked_slot_changes_nothing():
    z = [0.1 * i for i in range(N)]
    mask = [i != 2 for i in range(N)]
    z2 = list(z)
    z2[2] = 50.0
    for k in range(100):
        assert sampling.sample_index(z, mask, 0.7, k) == sampling.sample_index(z2, mask, 0.7, k)


def test_all_masked_gives_wait():
    assert sampling.sample_index([0.0] * N, [False] * N, 1.0, 1) == WAIT


def test_sample_frequencies_follow_the_softmax():
    z = [0.0] * N
    z[3], z[5] = 1.0, -1.0
    mask = [i in (3, 5, 7) for i in range(N)]
    p = sampling.masked_probs(z, mask, 1.0)
    n = 6000
    counts = {3: 0, 5: 0, 7: 0}
    for k in range(n):
        counts[sampling.sample_index(z, mask, 1.0, sampling.derive_seed(9, "A", k))] += 1
    for i, c in counts.items():
        assert abs(c / n - p[i]) < 0.03, (i, c / n, p[i])


def test_low_temperature_approaches_argmax_and_bad_temperature_is_refused():
    z = [0.0] * N
    z[4] = 1.0
    assert all(sampling.sample_index(z, [True] * N, 0.01, k) == 4 for k in range(200))
    for t in (0, -1.0, float("nan"), float("inf"), True, None, "1"):
        with pytest.raises((ValueError, TypeError)):
            sampling.SeededSampler(t, "A")


def test_sampler_does_not_touch_global_random_and_is_stdlib_only():
    random.seed(123)
    before = random.getstate()
    sampling.sample_index([0.0] * N, [True] * N, 1.0, 5)
    assert random.getstate() == before
    src = Path(sampling.__file__).read_text()
    tree = ast.parse(src)
    imports = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imports |= {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert not imports & {"numpy", "pygame", "time", "torch", "anthropic"}, imports
    assert " hash(" not in src and "(hash(" not in src


# --- replay determinism (M4-T 3.6) ------------------------------------------------------------

def _sampled(path, sha, seat="A", t=1.0, clock=None):
    return make_rl_rival(path, sha, sampling=sampling.SeededSampler(t, seat, clock=clock))


def test_same_seed_twice_gives_an_identical_trace_and_other_seeds_differ(weights):
    path, sha = weights
    a = _trace_hash(_sampled(path, sha), 1)
    assert a == _trace_hash(_sampled(path, sha), 1)
    assert any(_trace_hash(_sampled(path, sha), s) != a for s in (2, 3, 4))
    assert a != GREEDY_GOLDEN


def test_replaying_the_recorded_picks_without_the_policy_reproduces_the_trace(weights):
    path, sha = weights
    rival = _sampled(path, sha)
    res, _ = _duel(rival, 1)
    picks = [p["macro"] for p in rival.policy_macro.picks]
    assert picks

    class Replay:                       # same macros fed back as actions: no net, no sampler
        def __init__(self):
            self.i, self.since = 0, 0

        def reset(self, seed):
            self.i, self.since = 0, 0

        def choose(self, obs, legal, status):
            self.since += 1
            if (status["state"] == "running" and status["macro"] in MACRO_SLOTS
                    and self.since < pol.MACRO_EVERY):
                return status["macro"], {"suspects": pol.nearest_target(obs)}
            m = picks[self.i]
            self.i += 1
            self.since = 0
            return m, {"suspects": pol.nearest_target(obs)}

    ctrl = MacroController(Replay(), name="replay", kind="policy", decision_every=6, macro_every=1)
    res2, _ = _duel(ctrl, 1)
    assert res2["final_snapshot_sha256"] == res["final_snapshot_sha256"]


def test_stream_independence_between_seats():
    a, b = sampling.SeededSampler(1.0, "A"), sampling.SeededSampler(1.0, "B")
    a.reset(5)
    b.reset(5)
    want = [b.derive(i) for i in range(20)]
    [a.derive(i) for i in range(7)]                  # draws in seat A leave seat B alone
    assert [b.derive(i) for i in range(20)] == want
    assert sampling.derive_seed(5, "A", 3) != sampling.derive_seed(5, "B", 3)


def test_the_sampler_reads_only_own_logits_and_decision_index(weights):
    path, sha = weights
    net = load_net(path, sha)
    s, s2 = sampling.SeededSampler(1.0, "A"), sampling.SeededSampler(1.0, "A")
    s.reset(3)
    s2.reset(3)
    x, mask = [0.0] * N_FEATURES, [True] * N
    assert s.act(net, x, mask) == s2.act(net, x, mask) and s.decisions == 1


# --- T7: fallback labelled and counted per seat, latency measured -----------------------------

def test_a_policy_error_under_sampling_is_a_labelled_wait_counted_for_its_seat(weights):
    path, sha = weights
    s = sampling.SeededSampler(1.0, "B")
    pm = pol.PolicyMacro(load_net(path, sha), sampler=s)
    pm.reset(0)
    assert pm.choose({"bad": 1}, ("WAIT",), {"macro": None, "state": "idle", "reason": None}) == "WAIT"
    assert pm.errors == 1
    assert s.stats()["seat"] == "B" and s.stats()["fallbacks"] == 1
    ev = s.fallback_events[0]
    assert ev["source"] == "fallback" and ev["seat"] == "B" and ev["macro"] == "WAIT"


def test_a_failing_net_is_counted_and_never_crashes_the_seat():
    s = sampling.SeededSampler(1.0, "A")
    s.reset(0)

    class Boom:
        def logits(self, x):
            raise RuntimeError("x")
    assert s.act_safe(Boom(), [0.0], [True] * N) == WAIT
    assert s.stats()["fallbacks"] == 1 and s.fallback_events[0]["source"] == "fallback"


def test_latency_needs_an_injected_clock_and_never_changes_choices(weights):
    path, sha = weights
    ticks = iter(range(10**7))
    clock = lambda: next(ticks) * 1e-3          # noqa: E731
    assert _trace_hash(_sampled(path, sha, clock=clock), 1) == _trace_hash(_sampled(path, sha), 1)
    rival = _sampled(path, sha, clock=clock)
    _duel(rival, 1)
    st = rival.policy_macro.sampler.stats()
    assert st["decisions"] > 0 and st["latency_s"]["n"] == st["decisions"]
    assert st["latency_s"]["max"] >= st["latency_s"]["mean"] > 0 and st["mode"] == "sampled"
    assert _sampled(path, sha).policy_macro.sampler.stats()["latency_s"] is None


# --- Option F gap: like-for-like greedy / sampled table ----------------------------------------

def _rec(opp, group, result, end="win"):
    return {"opponent": opp, "group": group, "result": result, "end": end, "steps": 10,
            "frames": 60, "seen_rival": True}


def test_paired_table_keeps_greedy_and_sampled_apart_and_names_unmatched_conditions():
    g = [_rec("b4", "gg", "draw", "time_up"), _rec("b4", "gl", "win"), _rec("dis", "gg", "win")]
    s = [_rec("b4", "gg", "win"), _rec("b4", "gg", "loss", "loss"), _rec("b4", "ll", "win")]
    t = diag.paired_table(g, s)
    row = t["matched"]["b4|gg"]
    assert row["greedy"]["n"] == 1 and row["sampled"]["n"] == 2
    assert row["greedy"]["draws"] == 1 and row["sampled"]["wins"] == 1 and row["sampled"]["losses"] == 1
    assert t["greedy_only"] == ["b4|gl", "dis|gg"] and t["sampled_only"] == ["b4|ll"]
    assert not any("pooled" in k or "all" == k for k in t)
