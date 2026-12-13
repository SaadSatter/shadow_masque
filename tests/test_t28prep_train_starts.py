"""T28-prep Step B (decisions #169, #174, #176): the training start list is the proposed
distribution (`evaluation/t28prepdist/train_distribution.json`), wired into `tools/rl/env.py`.

Proposal sections 5 and 6 (`proposals/T28-start-distribution.md`): every training cell is a valid
floor cell and strongly connected, no cell is in H6, the 8 new pairs are 9 or more columns apart,
every pair loads in the real engine, the trainer never reads a held-out path, and the guards are
the default two. These tests play no training: a pair is loaded and run for a few frames only.
"""

from __future__ import annotations

import inspect
import json
from collections import Counter
from pathlib import Path

import pytest

from evaluation import manifest, spec
from evaluation.t28prepdist import propose_training_set as rule
from evaluation.t28prepdist import reach_counts as R
from tools.rl import env, train

DIST = Path("evaluation/t28prepdist/train_distribution.json")


def pairs():
    return json.loads(DIST.read_text())["pairs"]


def cell(s):
    return R.wc(*s[:3])


# ---- the list the trainer reads --------------------------------------------------------------
def test_the_trainer_start_list_is_the_proposed_sixteen_pairs():
    assert len(env.TRAIN_STARTS) == 16
    by_id = {p["id"]: p for p in pairs()}
    assert set(env.TRAIN_IDS) == set(by_id) and len(env.TRAIN_IDS) == 16
    for ident, starts, weight in zip(env.TRAIN_IDS, env.TRAIN_STARTS, env.TRAIN_WEIGHTS):
        assert [list(s) for s in starts] == by_id[ident]["starts"] and weight == by_id[ident]["weight"]


def test_the_eight_old_ground_pairs_come_first_and_are_unchanged():
    assert env.TRAIN_STARTS[:8] == env.TUNING_STARTS
    assert len(env.TUNING_STARTS) == 8                       # the old name keeps its old meaning


def test_old_combos_keep_their_old_meaning():
    assert len(env.COMBOS) == 32 and {c[0] for c in env.COMBOS} == set(range(8))


def test_combos_repeat_each_pair_by_its_weight_and_cover_both_seats_and_orders():
    assert len(env.TRAIN_COMBOS) == 96                             # 24 pair units x 4 combos
    per_pair = Counter(p for p, _, _ in env.TRAIN_COMBOS)
    for i, (ident, w) in enumerate(zip(env.TRAIN_IDS, env.TRAIN_WEIGHTS)):
        assert per_pair[i] == 4 * w, ident
    assert set(env.TRAIN_COMBOS) == {(i, seat, first) for i in range(16) for seat in "AB"
                               for first in (True, False)}
    # the round-robin begins exactly as before (pair 0, pair 1 of the old list), so the greedy
    # per-update evaluation still sees the two midterm starts first
    assert [p for p, _, _ in env.TRAIN_COMBOS[:8]] == [0] * 4 + [1] * 4


def test_ledge_share_of_start_slots_is_half_and_the_pair_mix_is_a_third_each():
    slots = Counter()
    for (i, _, _) in env.TRAIN_COMBOS:
        for s in env.TRAIN_STARTS[i]:
            slots["ledge" if R.strat(cell(s)) != "ground" else "ground"] += 1
    total = sum(slots.values())
    assert slots["ledge"] * 2 == total, slots                # decision #174: 50 %
    kinds = Counter()
    for i, p in enumerate(pairs()):
        kinds[p["kind"]] += p["weight"]
    assert set(kinds.values()) == {8}, kinds                 # 1/3 each of 24 units


def test_the_trainer_reads_pairs_through_train_starts_not_the_old_list():
    src = inspect.getsource(train._combo)
    assert "TRAIN_STARTS" in src and "TUNING_STARTS" not in src


def test_final_check_plays_each_distinct_combo_once_per_seed():
    src = inspect.getsource(train.final_check)
    assert "dict.fromkeys(env.TRAIN_COMBOS)" in src                # repeats would replay identical games
    assert "for i in range(len(env.COMBOS))" in src                # the midterm-era 32, unchanged


# ---- validity of every training cell ---------------------------------------------------------
def test_every_training_cell_is_a_floor_cell_and_connected_to_the_trunk():
    for p in pairs():
        a, b = (cell(s) for s in p["starts"])
        assert a != b, p["id"]
        for s in p["starts"]:
            assert spec._floor_ok(*s[:3]), (p["id"], s)
            assert s[3] in (-1, 1)
            assert cell(s) in R.TRUNK["jump"], (p["id"], s)
    new = {cell(s) for p in pairs() for s in p["starts"]} - R.src["training"]
    assert len(new) == 12
    assert all(c in R.TRUNK["nojump"] for c in new)          # new cells need no jump


def test_the_json_is_what_the_written_rule_produces():
    ll, gl = rule.build()
    got = {p["id"]: p["starts"] for p in pairs()}
    for i, (a, b) in enumerate(ll):
        assert got[f"tr-LL{i+1}"] == [rule.room_tuple(a), rule.room_tuple(b)]
    for i, (g, a) in enumerate(gl):
        assert got[f"tr-GL{i+1}"] == [rule.room_tuple(g, rule.old_facing(g)), rule.room_tuple(a)]


def test_the_eight_new_pairs_are_nine_or_more_columns_apart():
    for p in pairs():
        if p["kind"] != "ground-ground":
            a, b = (cell(s) for s in p["starts"])
            assert abs(a[0] - b[0]) >= 9, p["id"]


# ---- separation ------------------------------------------------------------------------------
def test_no_training_cell_is_a_cell_of_h6_read_through_the_hash_checked_loader():
    held = manifest.load_heldout()                           # raises on any hash difference
    h6 = {R.wc(*r[:3]) for sc in held.values() for st in sc.starts for r in st.rivals.values()}
    assert h6
    t = {cell(s) for p in pairs() for s in p["starts"]}
    assert not (t & h6), sorted(t & h6)


def test_new_training_cells_are_outside_every_old_used_cell():
    new = {cell(s) for p in pairs() for s in p["starts"]} - R.src["training"]
    assert not (new & R.U_old)


def test_training_uses_the_default_guard_posts_only():
    src = inspect.getsource(env.play_episode)
    assert "arena.GUARD_POSTS" in src
    assert "guards" not in json.dumps(json.loads(DIST.read_text()))


def test_the_trainer_source_names_no_held_out_path():
    for mod in (env, train):
        src = inspect.getsource(mod).lower()
        assert "heldout" not in src.replace("held-out", "") and "evaluation/" not in src


def test_the_distribution_loader_reads_no_held_out_file():
    path = env.DISTRIBUTION_PATH
    assert path.name == "train_distribution.json" and "heldout" not in str(path).lower()
    assert path.is_file()


# ---- every pair loads in the real engine ------------------------------------------------------
@pytest.mark.parametrize("index", range(16))
def test_every_training_pair_loads_and_runs_in_the_engine_for_both_seats(index):
    from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
    from tools.rl import ppo
    params = ppo.init_params((N_FEATURES, 8, len(MACRO_SLOTS)), seed=0)
    for seat in ("A", "B"):
        for first in (True, False):
            ep = env.play_episode(params, env.baseline_opponent(), env.TRAIN_STARTS[index],
                                  seed=2, learner_seat=seat, rng_seed=2, max_frames=120,
                                  learner_first=first)
            assert ep["status"] and ep["policy_errors"] == 0, (index, seat, first, ep["status"])
