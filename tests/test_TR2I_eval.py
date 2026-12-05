"""TR-2-I: the TR-2 criteria script (`evaluation/tr2_eval.py`). Written before the code.

Synthetic fixtures only: hand-made rows, one random-init net, two short real games. No checkpoint
is read here, nothing trains, no H7 and no held-out file is touched.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from tools.rl import ppo

ROOT = Path(__file__).resolve().parent.parent
SIZES = (N_FEATURES, 16, 16, len(MACRO_SLOTS))


@pytest.fixture(scope="module")
def ev():
    from evaluation import tr2_eval
    return tr2_eval


@pytest.fixture(scope="module")
def weights(tmp_path_factory):
    path = tmp_path_factory.mktemp("w") / "w.json"
    sha = ppo.export_json(ppo.init_params(SIZES, seed=3), path)
    return path, sha


def row(start="p04f", seat="A", opp="b4", arm="G", seed=10_000, result="draw", frames=3600, sighted=False,
        first=None, init=None, hearts=0, kind="train", block="b"):
    return {"gid": f"{kind}/{start}/{seat}/{opp}/{arm}/{seed}", "block": block, "set": kind, "start": start,
            "seat": seat, "opp": opp, "arm": arm, "seed": seed, "result": result, "frames": frames,
            "sighted": sighted, "first_sight": first, "init": init, "hearts_lost": hearts,
            "policy_errors": 0}


# ------------------------------------------------------------------ the plan
def test_conditions_are_the_80_development_conditions(ev):
    conds = ev.conditions()
    assert len(conds) == 80 and len({c.cid for c in conds}) == 80
    starts = {c.start for c in conds}
    assert len(starts) == 40
    assert {"p04f", "p11l", "V7-1", "V7-5"} <= starts
    assert sum(c.set == "V7" for c in conds) == 16 and sum(c.set == "train" for c in conds) == 64
    assert {c.start for c in conds if c.set == "V7"} == {f"V7-{i}" for i in range(1, 9)}


def test_frozen_seeds_and_problem_starts(ev):
    assert ev.GREEDY_SEED == 10_000
    assert ev.SAMPLED_SEEDS == tuple(range(60_000, 60_020))
    assert ev.PROBLEM_STARTS == ("p04f", "p11l", "V7-1", "V7-5")
    used = set(range(30_000, 30_016)) | set(range(40_000, 40_032)) | {50_000, 50_001}
    assert not used & set(ev.SAMPLED_SEEDS) and ev.GREEDY_SEED not in used


def test_blocks_and_game_counts(ev):
    counts = {b: len(ev.plan_block(b)) for b in ev.BLOCKS}
    assert counts["greedy-b4"] == 80 and counts["greedy-wait"] == 80 and counts["greedy-lurk"] == 80
    assert counts["greedy-spec"] == 128
    assert counts["sampled-problem"] == 4 * 2 * 3 * 20 == 480
    assert counts["sampled-collateral"] == 36 * 2 * 20 == 1440
    assert counts["sampled-lurk"] == 80 * 2 == 160
    assert len(ev.plan_block("sampled-collateral", reps=2)) == 144
    assert len({g.gid for b in ev.BLOCKS for g in ev.plan_block(b)}) == sum(counts.values())


def test_the_projection_names_every_block_and_exceeds_ten_minutes_for_the_full_run(ev):
    proj = ev.project_runtime(0.40, {b: len(ev.plan_block(b)) for b in ev.BLOCKS})
    assert proj["total_games"] == sum(len(ev.plan_block(b)) for b in ev.BLOCKS)
    assert proj["over_budget"] is True
    small = ev.project_runtime(0.40, {"greedy-b4": 80})
    assert small["over_budget"] is False and small["total_s"] == pytest.approx(32.0)


# ------------------------------------------------------------------ initiation (discovery)
def pos(**kw):                                   # frame -> (learner (x, y), opponent (x, y))
    return {f: v for f, v in kw.items()}


def test_initiation_learner_closes_the_distance(ev):
    p = {0: ((0, 0), (30, 0)), 60: ((20, 0), (30, 0))}
    assert ev.initiation_class(p, 60) == "learner"


def test_initiation_opponent_closes_the_distance(ev):
    p = {0: ((0, 0), (30, 0)), 60: ((0, 0), (10, 0))}
    assert ev.initiation_class(p, 60) == "opponent"


def test_initiation_tie_is_not_learner_initiated(ev):
    p = {0: ((0, 0), (30, 0)), 60: ((10, 0), (20, 0))}      # each closes 10: a tie
    assert ev.initiation_class(p, 60) == "tie"
    assert ev.initiation_class({0: ((0, 0), (3, 0))}, 0) == "tie"                  # sighted at frame 0
    still = {0: ((0, 0), (3, 0)), 60: ((0, 0), (3, 0))}
    assert ev.initiation_class(still, 60) == "tie"                                  # nobody moved


def test_initiation_window_is_sixty_frames_and_clips_at_zero(ev):
    p = {0: ((0, 0), (100, 0)), 30: ((0, 0), (100, 0)), 90: ((40, 0), (100, 0))}
    assert ev.initiation_class(p, 90) == "learner"          # window 30..90, not from frame 0
    p2 = {0: ((0, 0), (100, 0)), 30: ((15, 0), (100, 0))}
    assert ev.initiation_class(p2, 30) == "learner"         # t0 clipped to 0


def test_initiation_cross_room_and_rows_use_the_world_metric(ev):
    assert ev.cell_distance((0, 0), (3, 2)) == 3 + 4 * 2
    p = {0: ((0, 0), (0, 5)), 60: ((0, 3), (0, 5))}          # two rows closer in y counts 4 per row
    assert ev.initiation_class(p, 60) == "learner"


def test_initiation_undefined_when_a_position_is_unknown(ev):
    assert ev.initiation_class({0: (None, (3, 0)), 60: ((0, 0), (3, 0))}, 60) == "undefined"
    assert ev.initiation_class({60: ((0, 0), (3, 0))}, 60) == "undefined"          # no sample at t0


# ------------------------------------------------------------------ discovery table (WAIT-only probe)
def test_discovery_scores_headroom_and_improvement(ev):
    def probe(sighted_by_start):
        rows = []
        for start, (a, b) in sighted_by_start.items():
            for seat, s in (("A", a), ("B", b)):
                rows.append(row(start, seat, "wait", sighted=s, first=120 if s else None, block="greedy-wait",
                                kind="V7" if start.startswith("V7") else "train"))
        return rows
    tr1 = probe({"p00f": (True, True), "p01f": (False, False), "p02f": (True, False), "V7-1": (False, False)})
    tr2 = probe({"p00f": (True, True), "p01f": (True, True), "p02f": (False, False), "V7-1": (True, False)})
    d = ev.discovery_table(tr1, tr2)
    by = {r["start"]: r for r in d["starts"]}
    assert by["p00f"]["headroom"] is False and by["p00f"]["change"] == 0
    assert by["p01f"]["headroom"] is True and by["p01f"]["change"] == 2
    assert by["p02f"]["change"] == -1 and by["V7-1"]["change"] == 1
    assert d["train"] == {"headroom": 2, "improved": 1, "worsened": 1}
    assert d["V7"] == {"headroom": 1, "improved": 1, "worsened": 0}


def test_discovery_excludes_starts_where_the_wait_only_seat_died_unaided(ev):
    tr1 = [row("p02f", "A", "wait", result="win", frames=46, block="greedy-wait"),
           row("p02f", "B", "wait", result="win", frames=46, block="greedy-wait"),
           row("p00f", "A", "wait", block="greedy-wait"), row("p00f", "B", "wait", block="greedy-wait")]
    tr2 = [row("p02f", "A", "wait", result="win", frames=46, block="greedy-wait"),
           row("p02f", "B", "wait", result="win", frames=46, block="greedy-wait"),
           row("p00f", "A", "wait", sighted=True, first=90, block="greedy-wait"),
           row("p00f", "B", "wait", sighted=True, first=90, block="greedy-wait")]
    by = {r["start"]: r for r in ev.discovery_table(tr1, tr2)["starts"]}
    assert by["p02f"]["headroom"] is False and by["p02f"]["unaided_end"] is True
    assert by["p00f"]["headroom"] is True and by["p00f"]["unaided_end"] is False


def test_discovery_verdict_needs_27_starts_and_6_v7(ev):
    def probe(n_train, n_v7, sighted):
        rows = []
        for i in range(n_train):
            for seat in "AB":
                rows.append(row(f"p{i:02d}f", seat, "wait", sighted=sighted, first=90 if sighted else None))
        for i in range(n_v7):
            for seat in "AB":
                rows.append(row(f"V7-{i + 1}", seat, "wait", sighted=sighted, first=90 if sighted else None, kind="V7"))
        return rows
    ctl = probe(28, 8, False)
    assert ev.discovery_table(ctl, probe(28, 8, True))["verdict"] == "pass"       # 36 improved, 8 V7
    mixed = probe(21, 6, True) + probe(28, 8, False)[2 * 21:2 * 28] + probe(28, 8, False)[2 * 28 + 12:]
    d = ev.discovery_table(ctl, [r for r in mixed])
    assert d["improved_total"] == 27 and d["V7"]["improved"] == 6 and d["verdict"] == "pass"
    short = ev.discovery_table(ctl, probe(21, 5, True) + probe(28, 8, False)[2 * 21:2 * 28]
                               + probe(28, 8, False)[2 * 28 + 10:])
    assert short["improved_total"] == 26 and short["verdict"] == "fail"


def test_discovery_first_sight_frames_use_jointly_sighted_conditions(ev):
    tr1 = [row("p00f", "A", "wait", sighted=True, first=300), row("p00f", "B", "wait", sighted=False)]
    tr2 = [row("p00f", "A", "wait", sighted=True, first=120), row("p00f", "B", "wait", sighted=True, first=600)]
    d = ev.discovery_table(tr1, tr2)
    assert d["first_sight_joint"] == {"n": 1, "tr1_median": 300, "tr2_median": 120}


# ------------------------------------------------------------------ initiation share
def test_initiation_pass_needs_the_floor_and_non_overlapping_intervals(ev):
    def share(k, n):
        lo, hi = ev.wilson(k, n)
        return {"share": k / n, "wilson": (lo, hi)}
    assert ev.initiation_pass(share(285, 1000), share(480, 1000)) is True
    assert ev.initiation_pass(share(285, 1000), share(380, 1000)) is False          # below the 0.385 floor
    assert ev.initiation_pass(share(285, 1000), share(40, 100)) is False            # above the floor, intervals overlap
    assert ev.initiation_pass(share(30, 100), share(45, 100)) is False           # wide intervals overlap
    assert ev.initiation_pass({"share": None, "wilson": (0, 1)}, share(400, 1000)) is False


def test_initiation_share_counts_ties_and_unsighted_separately(ev):
    rows = ([row(sighted=True, first=60, init="learner")] * 3 + [row(sighted=True, first=60, init="opponent")]
            + [row(sighted=True, first=60, init="tie")] + [row(sighted=False)] * 2)
    s = ev.initiation_share(rows)
    assert (s["learner"], s["opponent"], s["tie"], s["undefined"], s["sighted"], s["never_sighted"]) == (3, 1, 1, 0, 5, 2)
    assert s["share"] == pytest.approx(0.6) and s["wilson"][0] < 0.6 < s["wilson"][1]


# ------------------------------------------------------------------ draws (decisive outcomes)
def sampled_start(start, draws_a, draws_b, n=20, kind="train", opp="b4"):
    rows = []
    for seat, d in (("A", draws_a), ("B", draws_b)):
        for i in range(n):
            rows.append(row(start, seat, opp, "S1", 60_000 + i, "draw" if i < d else "win", kind=kind))
    return rows


def test_draw_criterion_headroom_halving_and_v7_requirement(ev):
    ctl = (sampled_start("p04f", 14, 13) + sampled_start("p11l", 10, 10)
           + sampled_start("V7-1", 2, 14, kind="V7") + sampled_start("V7-5", 1, 1, kind="V7"))
    good = (sampled_start("p04f", 5, 5) + sampled_start("p11l", 4, 4)
            + sampled_start("V7-1", 1, 5, kind="V7") + sampled_start("V7-5", 0, 0, kind="V7"))
    out = ev.draw_criterion(ctl, good)
    by = {r["start"]: r for r in out["starts"]}
    assert by["V7-5"]["headroom"] is False and by["V7-5"]["pass"] is False      # 1/20 control: no headroom
    assert by["p04f"]["control_rate"] == pytest.approx(27 / 40) and by["p04f"]["pass"] is True
    assert by["V7-1"]["control_rate"] == pytest.approx(0.4) and by["V7-1"]["pass"] is True
    assert out["passed_starts"] == 3 and out["v7_passed"] == 1 and out["verdict"] == "pass"
    weak = (sampled_start("p04f", 5, 5) + sampled_start("p11l", 4, 4)
            + sampled_start("V7-1", 2, 14, kind="V7") + sampled_start("V7-5", 0, 0, kind="V7"))
    assert ev.draw_criterion(ctl, weak)["verdict"] == "fail"                       # no V7 start passes


def test_draw_criterion_not_testable_without_three_headroom_starts(ev):
    ctl = (sampled_start("p04f", 14, 13) + sampled_start("p11l", 10, 10)
           + sampled_start("V7-1", 1, 1, kind="V7") + sampled_start("V7-5", 1, 1, kind="V7"))
    out = ev.draw_criterion(ctl, ctl)
    assert out["headroom_starts"] == 2 and out["verdict"] == "not testable"


def test_start_rate_weights_both_seats_equally(ev):
    rows = sampled_start("p04f", 20, 0, n=20)
    assert ev.start_draw_rate(rows, "p04f") == pytest.approx(0.5)
    uneven = sampled_start("p04f", 20, 0, n=20)[:30]                                   # 20 draws on A, 10 on B
    assert ev.start_draw_rate(uneven, "p04f") == pytest.approx(0.5 * 1.0 + 0.5 * 0.0)


# ------------------------------------------------------------------ combat non-regression
def test_paired_wins_need_the_same_game_won_by_both(ev):
    a = [row("p00f", "A", seed=1, result="win"), row("p00f", "A", seed=2, result="win"),
         row("p00f", "A", seed=3, result="draw")]
    b = [row("p00f", "A", seed=1, result="win"), row("p00f", "A", seed=2, result="loss"),
         row("p00f", "A", seed=3, result="win")]
    assert [r["seed"] for r, _ in ev.paired_wins(a, b)] == [1]


def test_combat_summary_reports_mean_share_and_length(ev):
    def wins(hearts, frames):
        return [row("p00f", "A", seed=i, result="win", hearts=h, frames=f)
                for i, (h, f) in enumerate(zip(hearts, frames))]
    c = ev.combat_summary(wins([0, 1, 2, 3], [1000, 1000, 1000, 1000]), wins([0, 1, 2, 3], [1000, 1000, 1000, 1000]))
    assert c["n_paired"] == 4 and c["tr1_mean_hearts"] == 1.5 and c["tr1_share_ge2"] == 0.5
    ok = ev.combat_summary(wins([0, 1, 2, 3], [1000] * 4), wins([0, 1, 2, 3], [1100] * 4))
    assert ok["fails"] == []                                                        # +10% length is inside 1.25
    worse = ev.combat_summary(wins([0, 1, 2, 3], [1000] * 4), wins([2, 2, 2, 3], [1300] * 4))
    assert worse["mean_hearts_diff"] == pytest.approx(2.25 - 1.5)
    assert worse["share_ge2_diff"] == pytest.approx(0.5)
    assert worse["length_ratio_mean"] == pytest.approx(1.3)
    assert worse["fails"] == ["hearts_mean", "hearts_share_ge2", "win_length"]
    assert c["fails"] == []


def test_failing_starts_use_a_ten_point_rise_and_allow_two(ev):
    def start(name, ctl_bad, cand_bad, n=40):
        def mk(bad):
            return [row(name, "A", "b4", "S1", 60_000 + i, "draw" if i < bad else "win") for i in range(n)]
        return mk(ctl_bad), mk(cand_bad)
    ctl, cand, success = [], [], set()
    for name, cb, kb in (("s1", 2, 2), ("s2", 2, 6), ("s3", 0, 1)):
        c, k = start(name, cb, kb)
        ctl += c
        cand += k
        success.add(name)
    out = ev.failing_starts(ctl, cand, success)
    assert [r["start"] for r in out["failing"]] == ["s2"] and out["n_failing"] == 1 and out["pass"] is True
    c, k = start("s4", 0, 8)
    out2 = ev.failing_starts(ctl + c, cand + k, success | {"s4"})
    assert out2["n_failing"] == 2 and out2["pass"] is True                          # two are allowed
    c5, k5 = start("s5", 1, 9)
    out3 = ev.failing_starts(ctl + c + c5, cand + k + k5, success | {"s4", "s5"})
    assert out3["n_failing"] == 3 and out3["pass"] is False


def test_greedy_loss_limits(ev):
    rows = ([row("p00f", "A", result="loss")] + [row("p01f", "A", result="win")] * 5
            + [row("V7-1", "A", result="loss", kind="V7"), row("V7-2", "A", result="loss", kind="V7")])
    out = ev.greedy_loss_check(rows)
    assert out == {"train_losses": 1, "train_limit": 1, "v7_losses": 2, "v7_limit": 2, "pass": True}
    rows.append(row("V7-3", "A", result="loss", kind="V7"))
    assert ev.greedy_loss_check(rows)["pass"] is False


# ------------------------------------------------------------------ refusals and one real game
def test_refuses_held_out_paths_and_over_budget_without_approval(ev, tmp_path):
    for bad in (tmp_path / "heldout" / "w.json", tmp_path / "H7.json"):
        with pytest.raises(ev.RefusedError):
            ev.refuse_h7_path(bad)
    proj = ev.project_runtime(0.4, {"sampled-collateral": 1440, "sampled-problem": 480})
    with pytest.raises(ev.RefusedError):
        ev.require_runtime_approval(proj, None)
    ev.require_runtime_approval(proj, "Saad: quoted 10 min, approved")           # a quoted approval passes
    ev.require_runtime_approval(ev.project_runtime(0.4, {"greedy-b4": 80}), None)


def test_module_imports_neither_pygame_nor_the_held_out_manifest():
    tree = ast.parse((ROOT / "evaluation" / "tr2_eval.py").read_text())
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module:
            mods.add(n.module)
        elif isinstance(n, ast.Import):
            mods.update(a.name for a in n.names)
    assert not any(m.split(".")[0] == "pygame" or m == "evaluation.manifest" for m in mods)
    assert "tools.rl.ppo" not in mods and "tools.rl.train" not in mods          # evaluation only: no trainer


def test_one_greedy_game_against_the_wait_only_seat_records_its_fields(ev, weights):
    net, sha = ev.load_checkpoint(*weights)
    g = ev.plan_block("greedy-wait")[0]
    r = ev.play_game(g, net, sha, max_frames=240)
    for k in ("gid", "result", "frames", "sighted", "first_sight", "init", "hearts_lost", "state_hash", "policy_errors"):
        assert k in r
    assert r["opp"] == "wait" and r["arm"] == "G" and r["seed"] == ev.GREEDY_SEED
    assert r["result"] in ("win", "draw", "loss", "aborted")
    r2 = ev.play_game(g, net, sha, max_frames=240)
    assert r2["state_hash"] == r["state_hash"]                                      # deterministic


def test_a_sampled_game_is_deterministic_and_resumable(ev, weights, tmp_path):
    net, sha = ev.load_checkpoint(*weights)
    games = ev.plan_block("sampled-problem", reps=1)[:2]
    out = tmp_path / "rows.jsonl"
    rows = ev.run_games(games, net, sha, out, max_frames=120)
    again = ev.run_games(games, net, sha, out, max_frames=120)                    # resumes: nothing replayed
    assert [r["state_hash"] for r in rows] == [r["state_hash"] for r in again]
    assert len(out.read_text().splitlines()) == 2
    assert all(json.loads(l)["arm"] == "S1" for l in out.read_text().splitlines())


def test_checkpoint_load_requires_the_hash_and_refuses_run1(ev, weights):
    with pytest.raises(ev.RefusedError):
        ev.load_checkpoint(weights[0], None)
    from agents.rl.policy import SHIPPED_SHA256, SHIPPED_WEIGHTS
    with pytest.raises(ev.RefusedError):
        ev.load_checkpoint(SHIPPED_WEIGHTS, SHIPPED_SHA256)


def test_evaluate_returns_one_verdict_per_criterion_on_synthetic_rows(ev):
    ctl = (sampled_start("p04f", 14, 13) + sampled_start("p11l", 10, 10) + sampled_start("V7-1", 2, 14, kind="V7")
           + sampled_start("V7-5", 1, 1, kind="V7"))
    for r in ctl:
        r["block"] = "sampled-problem"
        r["sighted"], r["first_sight"], r["init"] = True, 120, "opponent"
    out = ev.evaluate(ctl, ctl)
    assert set(out["verdicts"]) == {"discovery_wait_only", "learner_initiated_share", "draws_problem_starts",
                                    "greedy_losses", "previously_successful_starts", "hearts_and_length"}
    assert out["verdicts"]["draws_problem_starts"] == "fail"           # same rows: nothing halves
    assert out["verdicts"]["learner_initiated_share"] == "fail"
