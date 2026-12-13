"""M3 QA (independent): metric correctness on synthetic fixtures, own-observation-only probe,
real short episodes for end reasons, errors labelled per decision #47. No training."""
from __future__ import annotations

import json

import numpy as np

from agents.rl.encoder import MACRO_SLOTS
from tools.rl import diagnostics as dg
from tools.rl import env, ppo, train

SIZES = (train.N_FEATURES, 8, 8, len(MACRO_SLOTS))
WAIT = MACRO_SLOTS.index("WAIT")
OTHER = 1 if WAIT != 1 else 2


def ep(opp, term, outcome, frames, seat, actions, sight=None, status=None, shaping=None):
    return {"opponent": opp, "terminal": term, "outcome": outcome, "frames": frames,
            "status": status or outcome, "actions": actions, "learner_seat": seat,
            "diag": {"first_rival_sight_decision": sight, "shaping": shaping or {}}}


def rec(e, pair):
    return dg.episode_record(e, pair, e["learner_seat"], env.TRAIN_KINDS[pair])


def pair_of(kind):
    return env.TRAIN_KINDS.index(kind)


def test_wdl_pairgroup_seat_endreason_exact_counts():
    g, l, ll = pair_of("ground-ground"), pair_of("ground-ledge"), pair_of("ledge-ledge")
    rows = [
        rec(ep("baseline", 1.0, "won:A", 600, "A", [WAIT, OTHER], sight=2), g),
        rec(ep("baseline", -1.0, "won:B", 900, "A", [WAIT], sight=1), g),
        rec(ep("baseline", 0.0, "draw:time_up", 3600, "A", [WAIT] * 4), l),            # never saw a rival
        rec(ep("baseline", 0.0, "draw:time_up", 3600, "B", [WAIT] * 4, sight=5), l),   # saw one
        rec(ep("snapshot", 0.0, "draw:both_died", 700, "B", [OTHER]), ll),
        rec(ep("snapshot", 0.0, "", 300, "B", [OTHER, OTHER], status="aborted:max_frames"), ll),
        rec(ep("snapshot", 1.0, "won:B", 800, "B", [OTHER], sight=1), ll),
    ]
    a = dg.aggregate(rows)
    c = a["all"]
    assert (c["n"], c["wins"], c["draws"], c["losses"]) == (7, 2, 4, 1)
    assert c["ends"] == {"aborted": 1, "both_died": 1, "loss": 1, "time_up": 2, "win": 2}
    assert c["no_rival_sight_time_up"] == 1
    assert a["by_opponent"]["baseline"]["n"] == 4 and a["by_opponent"]["snapshot"]["n"] == 3
    assert a["by_opponent"]["baseline"]["no_rival_sight_time_up"] == 1
    assert a["by_opponent"]["snapshot"]["no_rival_sight_time_up"] == 0
    assert (a["by_group"]["ground-ground"]["wins"], a["by_group"]["ground-ground"]["losses"]) == (1, 1)
    assert a["by_group"]["ground-ledge"]["ends"] == {"time_up": 2}
    assert a["by_group"]["ledge-ledge"]["n"] == 3
    assert (a["by_seat"]["A"]["n"], a["by_seat"]["B"]["n"]) == (3, 4)
    # splits partition the whole
    for key in ("by_opponent", "by_group", "by_seat"):
        assert sum(v["n"] for v in a[key].values()) == 7
        assert sum(v["wins"] + v["draws"] + v["losses"] for v in a[key].values()) == 7
    assert a["by_opponent_group"]["snapshot|ledge-ledge"]["n"] == 3
    assert c["mean_frames"] == round((600 + 900 + 3600 + 3600 + 700 + 300 + 800) / 7, 4)
    assert c["mean_steps"] == round((2 + 1 + 4 + 4 + 1 + 2 + 1) / 7, 4)
    # sight: decisions 2,1,5,1 -> frames (d-1)*6 = 6,0,24,0 ; sight-to-end = frames - that
    assert c["seen_rival_episodes"] == 4
    assert c["mean_first_rival_sight_frame"] == round((6 + 0 + 24 + 0) / 4, 4)
    assert c["mean_sight_to_end_frames"] == round(((600 - 6) + (900 - 0) + (3600 - 24) + (800 - 0)) / 4, 4)
    n_wait = 1 + 1 + 4 + 4
    assert c["wait_share"] == round(n_wait / 15, 4)
    assert abs(sum(c["macro_share"].values()) - 1) < 1e-3
    json.dumps(a)


def test_aggregate_empty_and_by_pair_keys():
    assert dg.aggregate([])["all"]["n"] == 0
    a = dg.aggregate([rec(ep("baseline", 1.0, "won:A", 6, "A", [WAIT]), 3)], by_pair=True)
    assert set(a["by_pair"]) == {"3"}


def test_no_rival_sight_requires_time_up_not_other_draws():
    r = [rec(ep("baseline", 0.0, "draw:both_died", 100, "A", [WAIT]), 0),
         rec(ep("baseline", 0.0, "", 100, "A", [WAIT], status="aborted:max_frames"), 0)]
    assert dg.aggregate(r)["all"]["no_rival_sight_time_up"] == 0


def _obs(col=0, row=0, view=(0, 0), kinds=(), armed=False, dis=False, hp=3):
    return {"me": {"row": row, "col": col, "armed": armed, "disguised": dis, "hp": hp},
            "figures": [{"kind": k} for k in kinds], "view": view}


def test_probe_loop_and_event_counters_on_synthetic_observation_sequence():
    p = dg.EpisodeProbe()
    seq = [_obs(1), _obs(1), _obs(1), _obs(2), _obs(2), _obs(3, kinds=("guard",)),
           _obs(3, kinds=("rival",), armed=True), _obs(3, armed=False, dis=True, hp=1)]
    for o in seq:
        p.see(o)
    for s in (WAIT, WAIT, WAIT, OTHER, WAIT):
        p.chose(s, 0.5)
    s = p.summary()
    assert s["decisions"] == 8
    assert s["first_rival_sight_decision"] == 7            # a guard is not a rival
    assert s["distinct_positions"] == 3
    assert s["same_position_decisions"] == 2 + 1 + 2       # cols 1,1,1 -> 2; 2,2 -> 1; 3,3,3 -> 2
    assert s["max_same_position_run"] == 2
    assert s["max_same_macro_run"] == 3
    assert s["armed_gained"] == 1 and s["armed_lost"] == 1 and s["disguise_gained"] == 1
    assert s["own_hp_lost"] == 2 and s["choices"] == 5 and abs(s["mean_entropy"] - 0.5) < 1e-9


def test_probe_reads_only_me_figures_view():
    """Every key the probe touches is something the seat's own observation carries; hidden
    facts planted in extra keys are never read."""
    touched = set()

    class Spy(dict):
        def __getitem__(self, k):
            touched.add(k)
            return super().__getitem__(k)

        def get(self, k, d=None):
            touched.add(k)
            return super().get(k, d)

        def __iter__(self):
            raise AssertionError("probe must not iterate the observation")

        def items(self):
            raise AssertionError("probe must not iterate the observation")

    o = Spy(_obs(1, kinds=("rival",)))
    for hidden in ("seed", "rng", "trap_owner", "other_room", "opponent_identity", "state", "guard_script"):
        dict.__setitem__(o, hidden, "SECRET")
    p = dg.EpisodeProbe()
    p.see(o)
    assert touched <= {"me", "figures", "view"}, touched


def test_real_episode_probe_matches_own_observation_only_and_is_json_safe():
    params = ppo.init_params(SIZES, seed=1)
    e = env.play_episode(params, env.baseline_opponent(), env.TRAIN_STARTS[13], 5, "A", 3, max_frames=300)   # PT-6-impl (#266 D4): was [0], which now ends won:A (spike death); [13] is still cut at max_frames
    r = dg.episode_record(e, 0, "A", env.TRAIN_KINDS[0])
    json.dumps(dg.aggregate([r]))
    assert e["diag"]["decisions"] >= len(e["actions"])
    assert e["status"].startswith("aborted") and r["end"] == "aborted"


def test_real_time_up_episode_is_labelled_time_up():
    params = ppo.init_params(SIZES, seed=1)
    e = env.play_episode(params, env.baseline_opponent(), env.TRAIN_STARTS[0], 5, "A", 3,
                         greedy=True, time_limit=90)
    r = dg.episode_record(e, 0, "A", env.TRAIN_KINDS[0])
    assert e["outcome"] in ("draw:time_up", "won:A", "won:B", "draw:both_died")
    if e["outcome"] == "draw:time_up":
        assert r["end"] == "time_up" and r["result"] == "draw"


def test_probe_fault_does_not_change_episode_and_is_not_a_policy_error(monkeypatch):
    params = ppo.init_params(SIZES, seed=1)
    kw = dict(params=params, opponent=env.baseline_opponent(), starts=env.TRAIN_STARTS[0], seed=9,
              learner_seat="A", rng_seed=2, max_frames=240)
    ref = env.play_episode(**kw, diagnostics=False)

    def boom(self, obs):
        raise RuntimeError("probe bug")
    monkeypatch.setattr(dg.EpisodeProbe, "see", boom)
    got = env.play_episode(**kw)
    assert got["policy_errors"] == ref["policy_errors"] == 0 and "diag" not in got
    assert got["actions"] == ref["actions"] and got["frames"] == ref["frames"]


def test_broad_eval_errors_counted_as_policy_errors_and_stop_run(tmp_path, monkeypatch):
    """#47: a policy error inside the wider eval is counted in eval_policy_errors / policy_errors
    and, with fail_on_policy_error, stops the run (it is never silently a WAIT)."""
    real = train._run

    def inject(task):
        out = real(task)
        if task.get("greedy") and task["seed"] == 901_000:
            out["policy_errors"] = 2
        return out
    monkeypatch.setattr(train, "_run", inject)
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    cfg = train.TrainConfig(seed=0, total_seconds=120, episodes_per_iter=2, workers=1, max_iters=2,
                            max_frames=60, out_dir=tmp_path, hidden=(8, 8), eval_episodes=1,
                            final_eval_seeds=0, broad_eval_every=1, broad_eval_seeds=1)
    try:
        train.train(cfg)
        raised = None
    except train.TrainingError as ex:
        raised = ex
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    assert row["eval_policy_errors"] == 2 * 64 and row["policy_errors"] >= 2 * 64
    assert row["diag"]["broad_greedy_eval"]["policy_errors"] == 128
    assert raised is not None


def test_broad_eval_plan_is_disjoint_from_per_update_eval_and_default_off():
    assert train.TrainConfig().broad_eval_every == 0 and train.TrainConfig().diagnostics is True
    tasks, _ = train.broad_eval_tasks(ppo.init_params(SIZES, seed=0), 3, 100)
    assert len(tasks) == 192 and {t["seed"] for t in tasks} == {901_000, 901_001, 901_002}
    keys = {(t["learner_seat"], t["learner_first"], json.dumps(t["starts"])) for t in tasks}
    assert len(keys) == 64
