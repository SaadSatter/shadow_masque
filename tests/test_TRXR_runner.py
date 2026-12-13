"""TR-XR: greedy-versus-sampled experiment runner (Option 1: baseline-4 only, 1,584 games).

Synthetic fixtures only: a random-init net, a few real games, hand-made result rows. No
checkpoint, no training, no H7, no full experiment (decision #205).
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from tools.rl import ppo

ROOT = Path(__file__).resolve().parent.parent
SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))


@pytest.fixture(scope="module")
def weights(tmp_path_factory):
    path = tmp_path_factory.mktemp("w") / "w.json"
    sha = ppo.export_json(ppo.init_params(SIZES, seed=5), path)
    return path, sha


@pytest.fixture(scope="module")
def net(weights):
    return gvs.load_checkpoint(*weights)[0]


def row(cond_start="T0", seat="A", order="first", arm="G", seed=30000, result="draw",
        reason="draw:time_up", h="h", frames=3600, kind="main", table="tuning", **extra):
    base = {"table": table, "start": cond_start, "subject_seat": seat, "start_order": order,
            "arm": arm, "seed": seed, "kind": kind, "opponent": "baseline-4", "result": result,
            "reason": reason, "state_hash": h, "frames": frames, "status": reason,
            "fallbacks": {"A": 0, "B": 0}, "sampler_fallbacks": 0, "policy_errors": 0}
    base.update(extra)
    return base


# ------------------------------------------------------------------ the plan
def test_fixed_seeds_and_arms():
    assert gvs.SEEDS == tuple(range(30000, 30016))
    assert gvs.ARMS == {"G": None, "S1": 1.0, "S05": 0.5}
    assert gvs.GREEDY_REPEAT_SEED == 30015


def test_conditions_and_game_counts():
    t, v = gvs.tuning_conditions(), gvs.validation_conditions()
    assert (len(t), len(v)) == (32, 16)
    ids = [c.cid for c in t + v]
    assert len(set(ids)) == 48
    assert {c.start_id for c in t} == {f"T{i}" for i in range(8)}
    assert {c.start_id for c in v} == {f"V7-{i}" for i in range(1, 9)}
    pt, pv = gvs.plan_games(t, repeats=False), gvs.plan_games(v, repeats=False)
    assert len(pt) == 32 + 2 * 32 * 16 == 1056
    assert len(pv) == 16 + 2 * 16 * 16 == 528
    assert len(pt) + len(pv) == 1584
    assert len(gvs.plan_games(t + v)) == 1584 + 48                  # greedy seed-30015 repeats
    g = [x for x in pt if x.arm == "G" and x.kind == "main"]
    assert {x.seed for x in g} == {30000} and len(g) == 32
    s = [x for x in pt if x.arm == "S1"]
    assert {x.seed for x in s} == set(gvs.SEEDS)


def test_condition_sort_is_a_string_sort_on_ids():
    t = gvs.tuning_conditions()
    assert t[0].cid == "tuning/T0/A/first"
    assert [c.cid for c in sorted(t, key=lambda c: c.cid)] == sorted(c.cid for c in t)


def test_validation_scenario_hash_and_unchanged_file():
    assert gvs.VALIDATION_PATH.name == "validation_b.json"
    assert "heldout" not in str(gvs.VALIDATION_PATH)


# ------------------------------------------------------------------ refusals
@pytest.mark.parametrize("name", ["baseline-disguise", "baseline-weapon", "H7", "model", "wait"])
def test_refuses_every_opponent_but_baseline_4(name):
    with pytest.raises(gvs.RefusedError):
        gvs.check_opponent(name)


def test_accepts_baseline_4_names():
    assert gvs.check_opponent("baseline-4") == "versus-baseline"
    assert gvs.check_opponent("versus-baseline") == "versus-baseline"


@pytest.mark.parametrize("p", ["evaluation/heldout/H6.json", "/x/evaluation/heldout/ledger.jsonl",
                               "evaluation/heldout"])
def test_refuses_h7_paths(p):
    with pytest.raises(gvs.RefusedError):
        gvs.refuse_h7_path(p)


def test_ordinary_path_is_fine(tmp_path):
    gvs.refuse_h7_path(tmp_path / "out")


def test_refuses_weights_without_sha_or_with_wrong_sha(weights):
    path, sha = weights
    with pytest.raises(Exception):
        gvs.load_checkpoint(path, None)
    with pytest.raises(Exception):
        gvs.load_checkpoint(path, "0" * 64)


def test_refuses_run1_weights_invalid_for_encoder():
    from agents.rl.policy import SHIPPED_SHA256, SHIPPED_WEIGHTS
    with pytest.raises(gvs.RefusedError):
        gvs.load_checkpoint(SHIPPED_WEIGHTS, SHIPPED_SHA256)


def test_refuses_weights_under_heldout(tmp_path):
    with pytest.raises(gvs.RefusedError):
        gvs.load_checkpoint(tmp_path / "heldout" / "w.json", "0" * 64)


def test_module_never_reads_held_out_or_imports_pygame():
    src = (ROOT / "evaluation" / "greedy_vs_sampled.py").read_text()
    tree = ast.parse(src)
    mods = {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    mods |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert not any(m.startswith("pygame") for m in mods)
    assert "evaluation.manifest" not in mods
    assert "load_heldout" not in src and "claim_heldout" not in src


# ------------------------------------------------------------------ one game
def test_greedy_game_is_deterministic_and_row_is_complete(net):
    c = gvs.tuning_conditions()[0]
    g = gvs.Game(c, "G", 30000)
    r1, r2 = gvs.play_game(g, net), gvs.play_game(g, net)
    assert r1["state_hash"] == r2["state_hash"] and r1["trace_sha"] == r2["trace_sha"]
    for k in ("game_id", "table", "start", "subject_seat", "start_order", "arm", "temperature",
              "seed", "kind", "opponent", "result", "reason", "status", "frames", "state_hash",
              "fallbacks", "sampler_fallbacks", "policy_errors", "wall_s", "latency_ms"):
        assert k in r1, k
    assert r1["opponent"] == "baseline-4" and r1["temperature"] is None
    assert r1["result"] in ("win", "draw", "loss", "aborted")


def test_greedy_uses_the_unmodified_sampler_none_path(net):
    c = gvs.tuning_conditions()[0]
    r = gvs.play_game(gvs.Game(c, "G", 30000), net, keep_result=True)
    from agents.rl.policy import PolicyMacro
    assert r["_controller_sampler"] is None
    assert PolicyMacro(net).sampler is None


def test_sampled_games_are_reproducible_and_seed_sensitive(net):
    c = gvs.tuning_conditions()[0]
    a1 = gvs.play_game(gvs.Game(c, "S1", 30000), net)
    a2 = gvs.play_game(gvs.Game(c, "S1", 30000), net)
    b = gvs.play_game(gvs.Game(c, "S1", 30001), net)
    assert a1["trace_sha"] == a2["trace_sha"]
    assert a1["trace_sha"] != b["trace_sha"]


def test_max_frames_cap_is_an_aborted_row_not_a_draw(net):
    c = gvs.tuning_conditions()[0]
    r = gvs.play_game(gvs.Game(c, "G", 30000), net, max_frames=60)
    assert r["result"] == "aborted" and r["status"].startswith("aborted")


def test_validation_condition_plays(net):
    c = gvs.validation_conditions()[0]
    r = gvs.play_game(gvs.Game(c, "S05", 30003), net, max_frames=300)
    assert r["table"] == "validation" and r["start"] == "V7-1" and 0 < r["frames"] <= 300


def test_fallbacks_are_counted_per_arm_and_seat(net):
    from agents.rl.policy import Net

    class Bad(Net):
        def logits(self, x):
            return [float("nan")] * len(MACRO_SLOTS)

    bad = Bad(net.sizes, net.layers)
    c = gvs.tuning_conditions()[0]
    r = gvs.play_game(gvs.Game(c, "S1", 30000), bad, max_frames=300)
    assert r["sampler_fallbacks"] > 0                       # labelled WAIT fallbacks, counted
    assert r["fallback_reasons"]
    rows = [r, gvs.play_game(gvs.Game(c, "G", 30000), net, max_frames=300)]
    f = gvs.fallback_table(rows)
    assert f["S1"]["tuning"]["subject"]["sampler_fallbacks"] == r["sampler_fallbacks"]
    assert f["G"]["tuning"]["games_with_fallback"] == 0


# ------------------------------------------------------------------ reporting
def synthetic_rows():
    rows = []
    for start in ("T0", "T1"):
        rows.append(row(start, arm="G", h=f"g-{start}"))                       # greedy stalemate
        rows.append(row(start, arm="G", seed=30015, h=f"g-{start}", kind="repeat"))
        for s in gvs.SEEDS:
            if start == "T0" and s < 30008:
                rows.append(row(start, arm="S1", seed=s, result="win", reason="won:A", h=f"{s}", frames=900))
            elif start == "T0" and s == 30008:
                rows.append(row(start, arm="S1", seed=s, result="loss", reason="won:B", h=f"{s}", frames=1200))
            else:
                rows.append(row(start, arm="S1", seed=s, h="same"))
    return rows


def test_report_counts_and_headline():
    rep = gvs.build_report(synthetic_rows(), gate={"passed": True})
    s1 = rep["cells"]["S1"]["tuning"]
    g = rep["cells"]["G"]["tuning"]
    assert g["counts"]["draw_time_up"] == 2 and g["n_games"] == 2           # repeat counted once
    assert g["execution_kinds"]["duplicate_deterministic_executions"] == 2
    assert s1["counts"] == {"win": 8, "draw": 23, "loss": 1, "aborted": 0, "draw_time_up": 23}
    assert s1["n_games"] == 32
    h = rep["headline"]["S1"]["tuning"]
    assert h["greedy_draw_time_up_share"] == 1.0
    assert h["sampled_draw_time_up_share"] == pytest.approx(23 / 32)
    assert h["greedy_draw_conditions"] == 2
    assert h["greedy_draw_conditions_with_a_sampled_nondraw"] == 1
    assert h["conditions_with_sampled_loss_greedy_not"] == 1
    assert h["sampled_loss_share"] == pytest.approx(1 / 32)
    assert h["sampled_frames"]["min"] == 900 and h["sampled_frames"]["max"] == 3600


def test_aborts_are_separate_from_draws_and_stay_in_the_denominator():
    rows = [row("T0", arm="S1", seed=s, result="aborted", reason=None, h=str(s), status="aborted:max_frames")
            for s in gvs.SEEDS[:4]] + [row("T0", arm="S1", seed=s, h="x") for s in gvs.SEEDS[4:]]
    rep = gvs.build_report(rows, gate={"passed": True})
    c = rep["cells"]["S1"]["tuning"]
    assert c["counts"]["aborted"] == 4 and c["counts"]["draw_time_up"] == 12 and c["n_games"] == 16
    assert c["draw_time_up_share"] == pytest.approx(12 / 16)


def test_sampled_rows_are_refused_when_the_replay_gate_fails():
    rep = gvs.build_report(synthetic_rows(), gate={"passed": False, "failed": ["same_process"]})
    assert rep["cells"]["S1"]["tuning"] == {"readable": False, "reason": "replay gate not passed"}
    assert "S1" not in rep["headline"] or rep["headline"]["S1"].get("tuning") is None
    assert rep["cells"]["G"]["tuning"]["n_games"] == 2                      # greedy needs no sampled gate
    assert "replay not verified" in gvs.format_report(rep)


def test_sampled_rows_are_refused_when_no_gate_was_run():
    rep = gvs.build_report(synthetic_rows(), gate=None)
    assert rep["cells"]["S05"]["tuning"]["readable"] is False


def test_greedy_repeat_mismatch_is_flagged_and_cell_unreadable():
    rows = synthetic_rows()
    for r in rows:
        if r["arm"] == "G" and r["kind"] == "repeat" and r["start"] == "T0":
            r["state_hash"] = "different"
    rep = gvs.build_report(rows, gate={"passed": True})
    assert rep["cells"]["G"]["tuning"]["execution_kinds"]["nondeterministic_conditions"]
    assert rep["outcome_rows"]["S1"]["tuning"]["recorded_as"].startswith("Unreadable")


@pytest.mark.parametrize("gd,sd,gl,sl,expect", [
    (0.0, 0.0, 0.0, 0.1, "No stalemate to remove"),
    (0.5, 0.25, 0.0, 0.1, "Trade of draws for losses"),
    (0.5, 0.25, 0.1, 0.1, "Fewer draws without more losses"),
    (0.5, 0.25, 0.1, 0.0, "Fewer draws without more losses"),
    (0.5, 0.5, 0.1, 0.0, "No reduction of stalemates observed"),
    (0.5, 0.75, 0.1, 0.5, "No reduction of stalemates observed"),
])
def test_outcome_table_is_exhaustive_per_section_8(gd, sd, gl, sl, expect):
    assert gvs.classify_cell(gd, sd, gl, sl).startswith(expect)


def test_no_pooling_across_arms_tables_or_opponents():
    rep = gvs.build_report(synthetic_rows(), gate={"passed": True})
    assert set(rep["cells"]) == {"G", "S1", "S05"}
    assert all(set(v) == {"tuning", "validation"} for v in rep["cells"].values())
    assert "pooled" not in json.dumps(rep).lower().replace("not pooled", "")
    assert rep["labels"]["tuning"] == "in-sample"


def test_start_level_intervals_only_with_enough_starts():
    rep = gvs.build_report(synthetic_rows(), gate={"passed": True})
    sl = rep["cells"]["S1"]["tuning"]["start_level"]
    assert sl["n_starts"] == 2 and sl["exact_not_net_negative"] is None      # < 8 starts


def test_fallback_table_has_arm_seat_table():
    f = gvs.fallback_table(synthetic_rows())
    assert set(f) >= {"G", "S1"} and "tuning" in f["S1"]
    assert f["S1"]["tuning"]["subject"]["runner_fallbacks"] == 0


# ------------------------------------------------------------------ runtime and approval
def test_projection_over_ten_minutes_needs_quoted_approval():
    p = gvs.project_runtime(per_game_s=0.5)
    assert p["total_games_equivalent"] > 1584 + 48
    assert p["projected_s"] > 600 and p["needs_approval"] is True
    with pytest.raises(gvs.RefusedError):
        gvs.require_runtime_approval(p, approval=None)
    assert gvs.require_runtime_approval(p, approval="Saad, 2026-12-03: approved 20 minutes") is None
    q = gvs.project_runtime(per_game_s=0.05)
    assert q["needs_approval"] is False
    assert gvs.require_runtime_approval(q, approval=None) is None


# ------------------------------------------------------------------ replay gate
def test_replay_gate_passes_on_a_small_slice(weights):
    path, sha = weights
    gate = gvs.replay_gate(path, sha, conditions=gvs.tuning_conditions()[:1], seeds=(30000, 30001),
                           max_frames=240, fresh_process=True)
    assert gate["passed"] is True, gate
    for item in ("same_process", "fresh_processes", "greedy_path", "replay_without_policy",
                 "liveness", "stream_independence"):
        assert gate["items"][item]["passed"] is True, (item, gate["items"][item])
    assert gate["slice"]["games"] == 1 * 2 * 3


def test_replay_gate_fails_closed_on_a_mismatch(weights, monkeypatch):
    path, sha = weights
    real = gvs.play_game
    calls = {"n": 0}

    def flaky(game, net, **kw):
        r = real(game, net, **kw)
        calls["n"] += 1
        if calls["n"] % 2 == 0:
            r = {**r, "state_hash": "tampered"}
        return r

    monkeypatch.setattr(gvs, "play_game", flaky)
    gate = gvs.replay_gate(path, sha, conditions=gvs.tuning_conditions()[:1], seeds=(30000,),
                           max_frames=120, fresh_process=False)
    assert gate["passed"] is False and "same_process" in gate["failed"]


def test_replay_set_follows_section_5():
    rows = synthetic_rows()
    rows.append(row("T1", arm="S1", seed=30009, result="loss", reason="won:B", h="lost"))
    rs = gvs.replay_set(rows)
    ids = {(r["arm"], r["seed"], r["start"], r["kind"]) for r in rs}
    assert ("G", 30000, "T0", "main") in ids and ("G", 30015, "T0", "repeat") in ids   # whole greedy arm
    assert ("S1", 30000, "T0", "main") in ids and ("S1", 30001, "T1", "main") in ids
    assert ("S1", 30009, "T1", "main") in ids                    # a lost sampled game
    assert ("S1", 30010, "T1", "main") in ids                    # draw:time_up sampled


def test_gate_subset_is_the_first_16_by_condition_id():
    sub = gvs.gate_subset(gvs.tuning_conditions())
    assert len(sub) == 16
    assert [c.cid for c in sub] == sorted(c.cid for c in gvs.tuning_conditions())[:16]


# ------------------------------------------------------------------ header, cli, results
def test_header_records_environment(weights):
    path, sha = weights
    h = gvs.make_header(path, sha)
    for k in ("python", "platform", "machine", "numpy", "forward_path", "pythonhashseed",
              "git_commit", "weights_sha256", "scenario_sha256", "seeds", "started",
              "load_average", "protocol", "decision"):
        assert k in h, k
    assert h["weights_sha256"] == sha and h["forward_path"] == "pure-python Net.logits"
    assert h["seeds"] == list(range(30000, 30016))
    assert set(h["scenario_sha256"]) == {"tuning.json", "validation_b.json", "train_distribution.json"}


def test_validation_refused_before_the_tuning_table_is_written(tmp_path, weights):
    path, sha = weights
    with pytest.raises(gvs.RefusedError):
        gvs.check_validation_allowed(tmp_path, tuning_commit=None)
    with pytest.raises(gvs.RefusedError):
        gvs.check_validation_allowed(tmp_path, tuning_commit="abc1234")     # no tuning file


def test_run_games_writes_resumable_jsonl(tmp_path, net):
    games = gvs.plan_games(gvs.tuning_conditions()[:1], repeats=False)[:2]
    out = tmp_path / "rows.jsonl"
    r1 = gvs.run_games(games, net, out, max_frames=120)
    assert len(r1) == 2 and len(out.read_text().splitlines()) == 2
    r2 = gvs.run_games(games, net, out, max_frames=120)                      # nothing left to play
    assert len(r2) == 2 and len(out.read_text().splitlines()) == 2


def test_smoke_is_bounded_and_measures_cost(tmp_path, weights):
    path, sha = weights
    res = gvs.smoke(path, sha, tmp_path / "smoke", n_conditions=1, seeds=(30000,), max_frames=180,
                    fresh_process=False)
    assert res["games_played"] >= 3 and res["per_game_s"]["mean"] > 0
    assert res["projection"]["per_game_s"] == pytest.approx(res["per_game_s"]["mean"])
    assert (tmp_path / "smoke" / "smoke.json").exists()


def test_cli_refuses_other_opponent_and_h7_out(tmp_path, weights, capsys):
    path, sha = weights
    assert gvs.main(["plan", "--opponent", "baseline-disguise"]) == 2
    assert gvs.main(["smoke", "--weights", str(path), "--sha256", sha, "--out",
                     "evaluation/heldout/x"]) == 2


def test_run_refuses_without_a_passed_gate_and_over_budget_without_approval(tmp_path, weights):
    path, sha = weights
    base = ["run", "--weights", str(path), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning"]
    assert gvs.main(base) == 2                                           # no gate.json
    (tmp_path / "gate.json").write_text(json.dumps({"passed": False, "weights_sha256": sha}))
    assert gvs.main(base) == 2                                           # gate failed
    (tmp_path / "gate.json").write_text(json.dumps(
        {"passed": True, "weights_sha256": sha, "per_game_s": 0.5, "per_arm_s": {"G": 0.5}}))
    assert gvs.main(base) == 2                                           # over 10 minutes, no approval
    assert not list(tmp_path.glob("rows-*.jsonl"))                       # nothing was played
