"""M3-F Gate 1 (QA, independent). Old-key preservation against the 852d1d7 diagnostics module,
partition identities, and real-play invariants of the new probe fields. No training."""

import importlib.util
import random
import subprocess
from pathlib import Path

import pytest

from tools.rl import diagnostics as new
from tools.rl import env, ppo, train

ROOT = Path(__file__).resolve().parents[1]
SIZES = (train.N_FEATURES, 8, 8, len(train.MACRO_SLOTS))


@pytest.fixture(scope="module")
def old(tmp_path_factory):
    src = subprocess.run(["git", "show", "852d1d7:tools/rl/diagnostics.py"], cwd=ROOT,
                         capture_output=True, text=True)
    if src.returncode:
        pytest.skip("852d1d7 not available")
    p = tmp_path_factory.mktemp("old") / "old_diag.py"
    p.write_text(src.stdout)
    spec = importlib.util.spec_from_file_location("old_diag", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _ep(rng):
    outcome = rng.choice(["win", "draw:time_up", "draw:both_died", "loss"])
    status = "aborted:max_frames" if rng.random() < 0.1 else outcome
    dec = rng.randint(10, 200)
    seen = rng.random() < 0.7
    first_sight = rng.randint(1, dec) if seen else None
    d = {"decisions": dec, "choices": dec, "mean_entropy": 1.0,
         "first_rival_sight_decision": first_sight,
         "distinct_positions": 5, "same_position_decisions": 3, "max_same_position_run": 2,
         "max_same_macro_run": 4, "disguise_gained": 0, "armed_gained": 0, "shaping": {},
         "learner_first": rng.choice([True, False]),
         "last_rival_sight_decision": rng.randint(first_sight, dec) if seen else None,
         "rival_in_view_decisions": rng.randint(1, dec) if seen else 0,
         "max_unseen_gap_decisions": rng.randint(0, dec)}
    return {"outcome": outcome, "terminal": {"win": 1, "loss": -1}.get(outcome, 0), "status": status,
            "actions": [rng.randint(0, 5) for _ in range(rng.randint(3, 30))],
            "frames": dec * 6, "opponent": rng.choice(["baseline", "self"]), "diag": d}


def _eps(n=300):
    rng = random.Random(7)
    return [(_ep(rng), i % 16, rng.choice(["A", "B"]), rng.choice(["x", "y"])) for i in range(n)]


def _subset_equal(o, n, path=""):
    if isinstance(o, dict):
        assert isinstance(n, dict), path
        for k, v in o.items():
            assert k in n, f"missing {path}/{k}"
            _subset_equal(v, n[k], f"{path}/{k}")
    else:
        assert o == n, f"{path}: {o} != {n}"


def test_old_aggregate_is_a_subset_of_new_on_identical_episodes(old):
    eps = _eps()
    ao = old.aggregate([old.episode_record(*e) for e in eps], by_pair=True)
    an = new.aggregate([new.episode_record(*e) for e in eps], by_pair=True)
    _subset_equal(ao, an)
    assert set(an) - set(ao) == {"by_order", "by_pair_order"}


def test_partitions_and_stalemate_abort_identities():
    eps = _eps()
    recs = [new.episode_record(*e) for e in eps]
    a = new.aggregate(recs, by_pair=True)
    assert sum(c["n"] for c in a["by_order"].values()) == len(recs)
    assert sum(c["n"] for c in a["by_pair_order"].values()) == len(recs)
    c = a["all"]
    assert c["stalemates"] == sum(r["end"] == "time_up" for r in recs) > 0
    assert c["aborts"] == sum(e[0]["status"].startswith("aborted") for e in eps) > 0
    assert c["stalemates"] == c["time_up_after_sight"] + c["no_rival_sight_time_up"]
    # an aborted episode is never counted as a stalemate even when its outcome string is draw:time_up
    for e, r in zip(eps, recs):
        if e[0]["status"].startswith("aborted"):
            assert r["end"] == "aborted"


def test_frames_since_seen_formula_and_never_seen_is_none():
    rng = random.Random(3)
    for _ in range(80):
        e = _ep(rng)
        r = new.episode_record(e, 0, "A", "x")
        last = e["diag"]["last_rival_sight_decision"]
        if last is None:
            assert r["frames_since_rival_seen"] is None
        else:
            assert r["frames_since_rival_seen"] == e["frames"] - (last - 1) * 6 >= 0


def test_missing_new_fields_are_none_not_guessed():
    e = _ep(random.Random(1))
    for k in ("learner_first", "last_rival_sight_decision", "rival_in_view_decisions",
              "max_unseen_gap_decisions"):
        e["diag"].pop(k)
    r = new.episode_record(e, 0, "A", "x")
    assert r["order"] == "unknown" and r["frames_since_rival_seen"] is None
    assert r["max_unseen_gap_frames"] is None and r["rival_in_view_share"] is None


def test_duplicate_label_counts_distinct_combos():
    recs = [new.episode_record(*e) for e in _eps(40)]
    d = new.duplicate_label(recs)
    assert d["games"] == 40 and d["games"] - d["repeated_games"] == d["distinct_combos"]


def test_real_play_probe_invariants_and_determinism():
    params = ppo.init_params(SIZES, seed=1)
    for first in (True, False):
        for seat in ("A", "B"):
            eps = [env.play_episode(params, env.baseline_opponent(), env.TUNING_STARTS[0], 4, seat, 11,
                                    max_frames=240, learner_first=first) for _ in range(2)]
            assert eps[0]["diag"] == eps[1]["diag"]          # same seed twice
            d = eps[0]["diag"]
            assert d["learner_first"] is first
            assert 0 <= d["rival_in_view_decisions"] <= d["decisions"]
            assert d["max_unseen_gap_decisions"] <= d["decisions"]
            fs, ls = d["first_rival_sight_decision"], d["last_rival_sight_decision"]
            assert (fs is None) == (ls is None) == (d["rival_in_view_decisions"] == 0)
            if fs is not None:
                assert 1 <= fs <= ls <= d["decisions"]
            r = new.episode_record(eps[0], 0, seat, "g")
            assert r["order"] == ("first" if first else "second")
