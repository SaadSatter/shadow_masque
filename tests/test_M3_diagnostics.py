"""M3: training diagnostics are logging only (no learning, no RNG change)."""

from __future__ import annotations

import hashlib
import json

import numpy as np
from _m3_portable import canon

from tools.rl import env, ppo, train


def _record_digest(tmp_path, monkeypatch, **cfg_over):
    """Run the trainer with the optimiser patched out (no learning) and hash every task and every
    existing episode field. Returns (digest of training tasks, digest of all tasks)."""
    seen = []
    real = train._run

    def rec(task):
        ep = real(task)
        h = hashlib.sha256()
        h.update(json.dumps([task["opponent"]["kind"], task["starts"], task["seed"],
                             task["learner_seat"], task["rng_seed"], task["learner_first"],
                             task["greedy"] if "greedy" in task else False]).encode())
        h.update(np.ascontiguousarray(ep["features"]).tobytes())
        # Discrete fields bit-exact; logps and values rounded (BLAS ulp noise), CI-T-c1.
        h.update(json.dumps([ep["actions"], ep["rewards"], ep["outcome"], ep["status"],
                             ep["terminal"], ep["frames"], ep["snapshot_sha"],
                             ep["fallbacks"]]).encode())
        h.update(repr(canon({"logps": ep["logps"], "values": ep["values"]})).encode())
        seen.append((bool(task.get("greedy", False)), h.hexdigest(), task.get("_broad", False)))
        return ep

    monkeypatch.setattr(train, "_run", rec)
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})        # no optimiser step ever
    cfg = dict(seed=5, total_seconds=120, episodes_per_iter=4, workers=1, max_iters=3,
               max_frames=240, out_dir=tmp_path, hidden=(8, 8), eval_episodes=2,
               snapshot_every=1, final_eval_seeds=0)
    cfg.update(cfg_over)
    train.train(train.TrainConfig(**cfg))
    d = lambda items: hashlib.sha256("".join(items).encode()).hexdigest()
    return (d([h for g, h, _ in seen if not g]), d([h for g, h, _ in seen]))


# Recomputed on aa2c0dd (before any M3 change) with the harness above (CI-T-c1: logps/values rounded
# to 6 decimals, everything else bit-exact, so the goldens hold on macOS and Linux).
# PT-6-impl (decision #266 D4): regenerated at the PT-6 commit (spike deaths in the seeded training
# episodes); no rule is asserted. Historical values, at aa2c0dd:
#   GOLDEN_TRAIN = 5c00fd2434fc77c126fea61a2e19ec02b36457095b4529c2c4e378a2743c81db
#   GOLDEN_ALL   = 6471f6a3b19d0b2c7584255b4ded16f7c27885a6640c8d7bd45f5de77ad4d9c3
GOLDEN_TRAIN = "8262b9f005c53a729a3852045d0293f892e35b40fcb534bc3856aaf357c4ec0b"
GOLDEN_ALL = "a43762feff545f8e70fb6d0c3a7b73e397dfa79a968dd7cea228045d9f96835b"
SIZES = (train.N_FEATURES, 8, 8, len(train.MACRO_SLOTS))


def test_default_trajectories_and_rng_stream_equal_the_pre_M3_code(tmp_path, monkeypatch):
    # No optimiser step (ppo.update patched out): tasks, seeds, opponents, sampled actions, logps,
    # features, rewards and outcomes hash to the values taken on the base commit.
    assert _record_digest(tmp_path, monkeypatch) == (GOLDEN_TRAIN, GOLDEN_ALL)


def test_diagnostics_off_and_broad_eval_on_leave_training_rollouts_identical(tmp_path, monkeypatch):
    off = _record_digest(tmp_path / "a", monkeypatch, diagnostics=False)
    assert off == (GOLDEN_TRAIN, GOLDEN_ALL)
    on = _record_digest(tmp_path / "b", monkeypatch, broad_eval_every=2, broad_eval_seeds=1)
    assert on[0] == GOLDEN_TRAIN          # training rollouts unchanged; only extra greedy games exist


def test_diag_is_additive_on_an_episode():
    params = ppo.init_params(SIZES, seed=1)
    kw = dict(params=params, opponent=env.baseline_opponent(), starts=env.TUNING_STARTS[0],
              seed=4, learner_seat="A", rng_seed=11, max_frames=360)
    a, b = env.play_episode(**kw), env.play_episode(**kw, diagnostics=False)
    assert "diag" in a and "diag" not in b
    for k in b:
        if k in ("features", "masks"):
            assert np.array_equal(a[k], b[k])
        else:
            assert a[k] == b[k], k
    d = a["diag"]
    assert d["decisions"] >= d["choices"] > 0 and 0 <= d["mean_entropy"] <= np.log(9) + 1e-6
    assert d["distinct_positions"] >= 1 and d["max_same_macro_run"] >= 1


def _fake(opp, term, reason, frames, pair, seat, actions, sight=None, status=None):
    return {"opponent": opp, "terminal": term, "outcome": reason, "frames": frames,
            "status": status or reason, "actions": actions, "learner_seat": seat,
            "diag": {"first_rival_sight_decision": sight, "mean_entropy": 1.0, "distinct_positions": 3,
                     "same_position_decisions": 1, "max_same_position_run": 1, "max_same_macro_run": 2,
                     "disguise_gained": 1, "armed_gained": 0, "armed_lost": 0, "own_hp_lost": 2,
                     "shaping": {"hearts_dealt": 1, "credit": 0.1}}}


def test_aggregate_separates_opponent_group_seat_and_end_reasons():
    from tools.rl import diagnostics as dg
    eps = [(_fake("baseline", 1.0, "won:A", 900, 0, "A", [2, 4, 4], sight=3), 0),
           (_fake("baseline", 0.0, "draw:time_up", 3600, 0, "B", [2, 2, 2]), 0),
           (_fake("snapshot", -1.0, "won:B", 1200, 8, "A", [4, 5], sight=1), 8),
           (_fake("baseline", 0.0, "", 300, 15, "B", [2], status="aborted:max_frames"), 15)]
    recs = [dg.episode_record(e, p, e["learner_seat"], env.TRAIN_KINDS[p]) for e, p in eps]
    agg = dg.aggregate(recs, by_pair=True)
    a = agg["all"]
    assert (a["n"], a["wins"], a["draws"], a["losses"]) == (4, 1, 2, 1)
    assert a["ends"] == {"aborted": 1, "loss": 1, "time_up": 1, "win": 1}
    assert a["no_rival_sight_time_up"] == 1 and a["wait_share"] == round(5 / 9, 4)
    assert agg["by_opponent"]["baseline"]["n"] == 3 and agg["by_opponent"]["snapshot"]["losses"] == 1
    assert set(agg["by_seat"]) == {"A", "B"}
    assert set(agg["by_group"]) <= {"ground-ground", "ground-ledge", "ledge-ledge"}
    assert agg["by_opponent_group"][f"snapshot|{env.TRAIN_KINDS[8]}"]["n"] == 1
    assert a["mean_first_rival_sight_frame"] == round((12 + 0) / 2, 4)    # decisions 3 and 1
    assert a["shaping_totals"]["hearts_dealt"] == 4 and a["own_hp_lost_total"] == 8
    assert set(agg["by_pair"]) == {"0", "8", "15"}
    json.dumps(agg)


def test_pair_groups_cover_ground_and_ledge_pairs():
    assert len(env.TRAIN_KINDS) == len(env.TRAIN_STARTS) == 16
    assert {"ground-ground", "ground-ledge", "ledge-ledge"} >= set(env.TRAIN_KINDS)
    assert env.TRAIN_KINDS[0] == "ground-ground" and env.TRAIN_KINDS[-1] != "ground-ground"


def test_broad_eval_plan_covers_all_16_pairs_and_every_distinct_combo():
    params = ppo.init_params(SIZES, seed=0)
    tasks, idxs = train.broad_eval_tasks(params, 2, 600)
    combos = list(dict.fromkeys(env.TRAIN_COMBOS))
    assert len(tasks) == len(idxs) == 2 * len(combos) == 128
    assert {env.TRAIN_COMBOS[i][0] for i in idxs} == set(range(16))
    assert {t["seed"] for t in tasks} == {901_000, 901_001} and all(t["greedy"] for t in tasks)


def test_log_rows_keep_every_existing_key_and_add_diag(tmp_path):
    cfg = train.TrainConfig(seed=0, total_seconds=60, episodes_per_iter=4, workers=1, max_iters=1,
                            max_frames=300, out_dir=tmp_path, hidden=(8, 8), eval_episodes=2,
                            snapshot_every=1, final_eval_seeds=0, broad_eval_every=1,
                            broad_eval_seeds=1)
    summary = train.train(cfg)
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    old = {"update", "steps", "episodes", "mean_return", "mean_terminal", "train_win_rate_vs_baseline",
           "win_rate_vs_baseline_tuning", "eval_vs_baseline_tuning", "opponent_mix", "fallbacks",
           "policy_errors", "eval_policy_errors", "elapsed_s"}
    assert old <= set(row)
    assert set(row["eval_vs_baseline_tuning"]) == {"wins", "draws", "losses", "n"}
    assert row["eval_vs_baseline_tuning"]["n"] == 2            # the old eval set, not the broad one
    d = row["diag"]
    assert set(d) == {"stochastic_train", "greedy_eval", "broad_greedy_eval"}
    assert d["stochastic_train"]["all"]["n"] == 4 and d["greedy_eval"]["all"]["n"] == 2
    assert d["broad_greedy_eval"]["all"]["n"] == 64 and len(d["broad_greedy_eval"]["by_pair"]) == 16
    assert set(summary) == {"commit", "seed", "updates", "episodes", "steps", "wall_seconds", "stopped",
                            "policy_errors", "weights_sha256", "checkpoint_chosen_by_score",
                            "weights_file", "weights_failed", "final_check_vs_baseline_tuning_pure_python"}


def test_zero_update_call_logs_nothing_and_keeps_summary_keys(tmp_path):
    cfg = train.TrainConfig(seed=0, workers=1, max_iters=0, out_dir=tmp_path, hidden=(8, 8),
                            final_eval_seeds=0, broad_eval_every=1)
    summary = train.train(cfg)
    assert summary["updates"] == 0 and summary["stopped"] == "max_iters"
    assert (tmp_path / "log.jsonl").read_text() == ""
