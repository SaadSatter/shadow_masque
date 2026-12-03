"""M3-F: follow-ups to the M3 diagnostics (decision #202 item 4). Logging only.

Synthetic fixtures and dev scenarios; no learning (the optimiser is patched out where a run is
made), no held-out files."""

from __future__ import annotations

import json

import numpy as np

from tools.rl import diagnostics as dg
from tools.rl import env, ppo, train

SIZES = (train.N_FEATURES, 8, 8, len(train.MACRO_SLOTS))


def _fake(opp, term, reason, frames, seat, actions, sight=None, last=None, first=True,
          status=None, gap=None, seen=0):
    d = {"first_rival_sight_decision": sight, "last_rival_sight_decision": last,
         "decisions": frames // 6 + 1, "rival_in_view_decisions": seen,
         "max_unseen_gap_decisions": gap, "learner_first": first,
         "mean_entropy": 1.0, "distinct_positions": 3, "same_position_decisions": 1,
         "max_same_position_run": 1, "max_same_macro_run": 2, "disguise_gained": 0,
         "armed_gained": 0, "armed_lost": 0, "own_hp_lost": 0, "shaping": {}}
    return {"opponent": opp, "terminal": term, "outcome": reason, "frames": frames,
            "status": status or reason, "actions": actions, "learner_seat": seat, "diag": d}


def _stub_episode(task):
    return {"features": np.zeros((1, train.N_FEATURES)), "masks": np.ones((1, 9), bool),
            "actions": [2], "logps": [0.0], "values": [0.0], "rewards": [0.0], "outcome": "draw:time_up",
            "status": "draw:time_up", "terminal": 0.0, "frames": 6, "snapshot_sha": "x",
            "learner_seat": task["learner_seat"], "fallbacks": 0, "policy_errors": 0,
            "opponent": task["opponent"]["kind"], "diag": {"learner_first": task["learner_first"]}}


# ---- defaults (item 1)
def test_default_is_off_with_two_seeds_and_flags_enable_25_1():
    cfg = train.TrainConfig()
    assert (cfg.broad_eval_every, cfg.broad_eval_seeds) == (0, 2)
    a = train.build_parser().parse_args([])
    assert (a.broad_eval_every, a.broad_eval_seeds) == (0, 2)
    on = train.config_from_args(train.build_parser().parse_args(["--broad-eval-every", "25", "--broad-eval-seeds", "1"]))
    assert (on.broad_eval_every, on.broad_eval_seeds) == (25, 1)


def test_enabled_cadence_25_triggers_only_on_multiples_of_25(tmp_path, monkeypatch):
    """With --broad-eval-every 25 --broad-eval-seeds 1, update 25 runs the 64-duel pass and updates 1..24 do not."""
    calls = []
    monkeypatch.setattr(train, "broad_eval_tasks", lambda p, s, m: (calls.append(s) or ([], [])))
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    monkeypatch.setattr(train, "_run", _stub_episode)
    cfg = train.TrainConfig(seed=0, workers=1, broad_eval_every=25, broad_eval_seeds=1, max_iters=26, episodes_per_iter=1, eval_episodes=0,
                            max_frames=60, out_dir=tmp_path, hidden=(8, 8), final_eval_seeds=0)
    train.train(cfg)
    assert calls == [1]            # one trigger (update 25), with one dev seed


def test_default_stream_and_rows_unchanged_with_every_follow_up_on(tmp_path, monkeypatch):
    """The M3 equivalence proof still holds: tasks, optimiser inputs and old log rows equal the
    aa2c0dd digests with a broad pass on every update."""
    from test_M3_qa_equivalence import GOLDEN, run_harness
    r = run_harness(tmp_path, monkeypatch, broad_eval_every=1, broad_eval_seeds=1)
    for k in ("train", "updates", "rows"):
        assert r[k] == GOLDEN[k], k


# ---- start slot (item 2)
def test_play_episode_records_start_slot_in_diag():
    params = ppo.init_params(SIZES, seed=1)
    for first in (True, False):
        ep = env.play_episode(params, env.baseline_opponent(), env.TUNING_STARTS[0], 4, "A", 11,
                              max_frames=60, learner_first=first)
        assert ep["diag"]["learner_first"] is first


def test_by_slot_splits_wdl_and_partitions_n():
    eps = [_fake("baseline", 1.0, "won:A", 900, "A", [2], first=True),
           _fake("baseline", 0.0, "draw:time_up", 3600, "A", [2], first=False),
           _fake("baseline", 0.0, "draw:time_up", 3600, "B", [2], first=False),
           _fake("baseline", -1.0, "won:B", 800, "B", [2], first=True)]
    recs = [dg.episode_record(e, 2, e["learner_seat"], "ground-ground") for e in eps]
    agg = dg.aggregate(recs, by_pair=True)
    o = agg["by_slot"]
    assert set(o) == {"first", "second"}
    assert (o["first"]["wins"], o["first"]["losses"], o["first"]["draws"]) == (1, 1, 0)
    assert (o["second"]["draws"], o["second"]["ends"]) == (2, {"time_up": 2})
    assert o["first"]["n"] + o["second"]["n"] == agg["all"]["n"]
    # the M3 stall: both seats stall when starting second, which by_seat alone cannot show
    assert agg["by_seat"]["A"]["draws"] == agg["by_seat"]["B"]["draws"] == 1
    assert set(agg["by_pair_slot"]) == {"2|first", "2|second"}
    json.dumps(agg)


def test_unknown_slot_is_labelled_not_guessed():
    e = _fake("baseline", 0.0, "draw:time_up", 3600, "A", [2])
    del e["diag"]["learner_first"]
    rec = dg.episode_record(e, 0, "A", "ground-ground")
    assert rec["slot"] == "unknown"


# ---- time since the rival was last seen (item 3)
def test_probe_tracks_last_sight_and_longest_unseen_gap():
    rival, guard = {"kind": "rival"}, {"kind": "guard"}
    base = {"me": {"row": 0, "col": 0, "disguised": False, "armed": False, "hp": 3}, "view": (1,)}
    p = dg.EpisodeProbe()
    for figs in ([], [rival], [guard], [guard], [guard], [rival], [], []):
        p.see(dict(base, figures=figs))
    s = p.summary()
    assert s["first_rival_sight_decision"] == 2 and s["last_rival_sight_decision"] == 6
    assert s["rival_in_view_decisions"] == 2
    assert s["max_unseen_gap_decisions"] == 3         # decisions 3,4,5 between the two sightings
    assert s["decisions"] == 8


def test_episode_record_frames_since_last_seen_and_never_seen():
    seen = _fake("baseline", 0.0, "draw:time_up", 3600, "A", [2], sight=2, last=6, gap=3, seen=2)
    r = dg.episode_record(seen, 0, "A", "ground-ground")
    assert r["frames_since_rival_seen"] == 3600 - (6 - 1) * 6
    assert r["max_unseen_gap_frames"] == 3 * 6 and r["rival_in_view_share"] == round(2 / 601, 4)
    never = dg.episode_record(_fake("baseline", 0.0, "draw:time_up", 3600, "A", [2]), 0, "A", "g")
    assert never["frames_since_rival_seen"] is None and never["seen_rival"] is False


def test_cell_distribution_and_time_up_after_sight_blind_spot_closed():
    """M3-eval N3: a stall that began after a first sighting is counted, not hidden."""
    eps = [_fake("baseline", 0.0, "draw:time_up", 3600, "A", [2], sight=3, last=4, gap=500, seen=2),
           _fake("baseline", 0.0, "draw:time_up", 3600, "B", [2]),
           _fake("baseline", 1.0, "won:A", 600, "A", [2], sight=2, last=90, gap=10, seen=50)]
    recs = [dg.episode_record(e, 0, e["learner_seat"], "ground-ground") for e in eps]
    c = dg.aggregate(recs)["all"]
    assert c["no_rival_sight_time_up"] == 1          # unchanged meaning
    assert c["time_up_after_sight"] == 1
    d = c["frames_since_rival_seen"]
    assert d["n"] == 2 and d["max"] == 3600 - 18 and d["min"] == 600 - 89 * 6
    assert set(d) >= {"n", "min", "p25", "median", "p75", "max", "mean"}
    assert c["max_unseen_gap_frames"]["max"] == 3000


# ---- stalemate and abort counting, duplicate labels
def test_stalemates_count_time_up_only_and_aborts_are_separate():
    eps = [_fake("baseline", 0.0, "draw:time_up", 3600, "A", [2]),
           _fake("baseline", 0.0, "draw:both_died", 900, "A", [2]),
           _fake("baseline", 0.0, "", 60, "A", [2], status="aborted:max_frames")]
    c = dg.aggregate([dg.episode_record(e, 0, "A", "g") for e in eps])["all"]
    assert (c["draws"], c["stalemates"], c["aborts"]) == (3, 1, 1)


def test_duplicate_label_marks_deterministic_repeats():
    eps = [_fake("baseline", 0.0, "draw:time_up", 3600, "A", [2], first=True) for _ in range(2)]
    eps += [_fake("baseline", 1.0, "won:B", 600, "B", [2], first=False)]
    recs = [dg.episode_record(e, 0, e["learner_seat"], "g") for e in eps]
    lab = dg.duplicate_label(recs)
    assert lab["games"] == 3 and lab["distinct_combos"] == 2 and lab["repeated_games"] == 1
    assert "not independent" in lab["note"]


def test_log_row_has_new_keys_and_keeps_old_ones(tmp_path, monkeypatch):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    cfg = train.TrainConfig(seed=0, total_seconds=60, episodes_per_iter=4, workers=1, max_iters=1,
                            max_frames=300, out_dir=tmp_path, hidden=(8, 8), eval_episodes=2,
                            snapshot_every=1, final_eval_seeds=0, broad_eval_every=1, broad_eval_seeds=1)
    train.train(cfg)
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    d = row["diag"]
    assert set(d) == {"stochastic_train", "greedy_eval", "broad_greedy_eval"}
    for blk in d.values():
        assert {"by_slot", "by_opponent", "by_group", "by_seat", "by_opponent_group"} <= set(blk)
    assert d["broad_greedy_eval"]["duplicates"]["games"] == 64
    assert d["greedy_eval"]["duplicates"]["games"] == 2
    assert "duplicates" not in d["stochastic_train"]
    assert set(d["broad_greedy_eval"]["by_slot"]) == {"first", "second"}
    assert row["eval_vs_baseline_tuning"]["n"] == 2
