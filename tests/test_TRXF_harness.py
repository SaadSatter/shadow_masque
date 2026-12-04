"""TR-XF: the focused follow-up harness (#210). Synthetic fixtures only: a random-init net, a few
real short games, hand-made rows. No checkpoint, no training, no H7, no full experiment."""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from evaluation import greedy_vs_sampled_xf as xf
from tools.rl import env as rl_env, ppo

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


def row(start, seat, arm, result, seed=40000, kind="main", table=xf.TABLE_COLL, order="first", frames=900, **extra):
    base = {"game_id": f"{table}/{start}/{seat}/{order}/{arm}/{seed}/{kind}", "table": table, "start": start,
            "subject_seat": seat, "start_order": order, "arm": arm, "seed": seed, "kind": kind,
            "opponent": "baseline-4", "result": result, "reason": "draw:time_up" if result == "draw" else "won:A",
            "state_hash": "h", "trace_sha": "t", "frames": frames, "status": "ok",
            "fallbacks": {"A": 0, "B": 0}, "sampler_fallbacks": 0, "policy_errors": 0, "weights_sha256": "w"}
    base.update(extra)
    return base


# ------------------------------------------------------------------ the frozen plan
def test_frozen_minima_and_counts():
    c = xf.game_counts()
    assert (c["conditions"], c["draw_conditions"], c["collateral_conditions"]) == (80, 8, 72)
    assert (c["main_games"], c["greedy_repeats"], c["total_games"]) == (2920, 80, 3000)
    g = xf.plan_games()
    for cond in xf.draw_conditions():           # >= 20 per seat condition per sampled arm (proposed 32)
        for arm in xf.SAMPLED_ARMS:
            assert len([x for x in g if x.cond == cond and x.arm == arm]) == 32 >= 20
    for cond in xf.collateral_conditions():     # >= 16 collateral
        for arm in xf.SAMPLED_ARMS:
            assert len([x for x in g if x.cond == cond and x.arm == arm]) == 16
    assert len({x.gid for x in g}) == len(g)


def test_draw_starts_are_the_four_with_both_seats():
    by = {}
    for c in xf.draw_conditions():
        by.setdefault(c.start_id, set()).add(c.subject)
    assert by == {s: {"A", "B"} for s in ("p04f", "p11l", "V7-1", "V7-5")}
    assert xf.start_id(4, "first") == "p04f" and xf.start_id(11, "second") == "p11l"
    assert not {c.start_id for c in xf.collateral_conditions()} & set(xf.DRAW_IDS)


def test_start_p04f_matches_option_1_tuning_start_and_p11l_is_new():
    """TR-XP T4 = TRAIN_STARTS[4]; the factory builds the same episode as TR-XR's tuning one."""
    a = next(c for c in xf.draw_conditions() if c.cid == "xf-draw/p04f/A/first")
    t = gvs.Condition("tuning", "T4", "A", "first", 4)
    ea, et = xf.episode_factory_for(a)(), gvs._episode_factory(t)()
    ea.reset(1), et.reset(1)
    assert ea.outcome() == et.outcome()
    assert rl_env.TRAIN_STARTS[11] not in rl_env.TUNING_STARTS


def test_fresh_seeds_disjoint_and_slice_never_plays_them():
    r = xf.check_fresh_seeds()
    assert r["fresh"] == [40000, 40031]
    assert not set(xf.FRESH_SEEDS) & set(gvs.SEEDS)
    assert not set(xf.FRESH_SEEDS) & set(range(0, 5184))
    assert not set(xf.FRESH_SEEDS) & set(range(900_000, 902_000))
    with pytest.raises(gvs.RefusedError):
        xf.check_fresh_seeds([30003, 40000])
    assert not {g.seed for g in xf.slice_plan()} & set(xf.FRESH_SEEDS)
    assert len(xf.slice_plan()) == 600


def test_opponent_and_h7_refused():
    for bad in ("specialist", "model", "H7", "versus-baseline-disguise"):
        with pytest.raises(gvs.RefusedError):
            gvs.check_opponent(bad)
    with pytest.raises(gvs.RefusedError):
        gvs.refuse_h7_path(ROOT / "evaluation" / "heldout" / "H7.json")
    assert xf.main(["plan", "--opponent", "x"]) == 2


def test_source_never_opens_heldout():
    src = (ROOT / "evaluation" / "greedy_vs_sampled_xf.py").read_text()
    tree = ast.parse(src)
    strings = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    assert not [s for s in strings if "heldout" in s.lower() and "refus" not in s.lower() and len(s) < 40]
    assert "H7.json" not in src and "ledger" not in src.replace("ledger.jsonl", "")


# ------------------------------------------------------------------ the game and its instrumentation
def test_xf_game_equals_tr_xr_game_and_instrumentation_changes_nothing(net, weights):
    """Same engine path as TR-XR on a tuning-equivalent start; the probe alters no trace."""
    sha = weights[1]
    c = next(c for c in xf.conditions() if c.cid == "xf-coll/p01f/B/first")
    t = gvs.Condition("tuning", "T1", "B", "first", 1)
    for arm, seed in (("G", 40000), ("S1", 40001), ("S05", 40002)):
        a = xf.play_game(gvs.Game(c, arm, seed), net, sha=sha, max_frames=600, instrument=True)
        b = xf.play_game(gvs.Game(c, arm, seed), net, sha=sha, max_frames=600, instrument=False)
        r = gvs.play_game(gvs.Game(t, arm, seed), net, sha=sha, max_frames=600)
        assert (a["state_hash"], a["trace_sha"]) == (b["state_hash"], b["trace_sha"]) \
            == (r["state_hash"], r["trace_sha"])
        assert "metrics" in a and "metrics" not in b
        m = a["metrics"]
        assert m["nofig_picks"] >= m["search_nofig_picks"] >= 0 and m["decisions"] > 0


def test_probe_metrics_on_fabricated_calls():
    class PM:
        picks = []
    probe = xf.Probe(type("P", (), {"picks": [], "choose": lambda *a: "WAIT"})())
    calls = [(False, True, "SEARCH")] * 2 + [(False, True, "WAIT")] + [(True, True, "STRIKE")]
    probe.calls = calls + [(False, False, "WAIT")] * xf.LAST_DECISIONS
    m = probe.summary([6 * i for i in range(len(probe.calls))], [xf.WAIT] * xf.LAST_DECISIONS)
    assert m["nofig_picks"] == 3 and m["search_nofig_picks"] == 2
    assert m["first_sight_frame"] == 6 * 3
    assert m["wait_lock_macro"] and m["wait_lock_input"]
    probe.calls = calls
    assert not probe.summary([0] * 4, ["x"] * 4)["wait_lock_macro"]       # shorter than the window


def test_metrics_row_in_real_game_and_resumable_run(net, weights, tmp_path):
    path, sha = weights
    c = next(c for c in xf.conditions() if c.cid == "xf-coll/p00f/A/first")
    games = [gvs.Game(c, "S1", 40000), gvs.Game(c, "S1", 40001)]
    out = tmp_path / "rows.jsonl"
    rows = xf.run_games(games, path, sha, out, workers=1, max_frames=300)
    assert len(rows) == 2 and all(r["result"] in ("aborted", "win", "draw", "loss") for r in rows)
    assert len(gvs.load_rows(out)) == 2
    again = xf.run_games(games, path, sha, out, workers=1, max_frames=300)
    assert len(gvs.load_rows(out)) == 2 and [r["trace_sha"] for r in again] == [r["trace_sha"] for r in rows]
    with pytest.raises(gvs.RefusedError):
        xf.run_games(games, path, "f" * 64, out, workers=1, max_frames=300)


# ------------------------------------------------------------------ replay set, report, criteria
def test_replay_set_rule():
    rows = [row("p00f", "A", "G", "win", kind="repeat", seed=40031),
            row("p00f", "A", "S1", "win", seed=40000), row("p00f", "A", "S1", "win", seed=40005),
            row("p00f", "A", "S1", "draw", seed=40006), row("p00f", "A", "S1", "loss", seed=40007),
            row("p00f", "A", "S1", "aborted", seed=40008),
            row("p00f", "A", "S1", "win", seed=40009, fallbacks={"A": 1, "B": 0})]
    ids = {r["seed"] for r in xf.replay_set(rows)}
    assert ids == {40031, 40000, 40006, 40007, 40008, 40009}


def _six(start, seat, arm, results, table=xf.TABLE_COLL):
    return [row(start, seat, arm, res, seed=40000 + i, table=table) for i, res in enumerate(results)]


def test_criterion_a_is_seat_equal_weighted_and_strict_half():
    rows = []
    for s in xf.DRAW_IDS:
        rows += _six(s, "A", "G", ["draw"] * 4, xf.TABLE_DRAW) + _six(s, "B", "G", ["win"] * 4, xf.TABLE_DRAW)
    # greedy seat-equal rate = 0.5. sampled must be strictly below 0.25 in the seat-equal sense.
    spec = {"p04f": (["draw"] * 3 + ["win"] * 7, ["win"] * 10),            # 0.15 -> pass
            "p11l": (["draw"] * 5 + ["win"] * 5, ["win"] * 10),            # 0.25 -> not below half
            "V7-1": (["draw"] * 10, ["win"] * 10),                         # 0.5  -> fail
            "V7-5": (["draw"] * 2 + ["win"] * 8, ["draw"] * 2 + ["win"] * 8)}  # 0.2 -> pass
    for s, (a_res, b_res) in spec.items():
        for arm in xf.SAMPLED_ARMS:
            rows += _six(s, "A", arm, a_res, xf.TABLE_DRAW) + _six(s, "B", arm, b_res, xf.TABLE_DRAW)
    rep = xf.build_report(rows)
    a = rep["criterion_a"]
    assert {s: a["per_start"][s]["S1"]["pass"] for s in xf.DRAW_IDS} == \
        {"p04f": True, "p11l": False, "V7-1": False, "V7-5": True}
    assert a["starts_passing"]["S1"] == 2 and not a["met"]["S1"]
    assert a["per_start"]["p04f"]["greedy_draw_rate"] == 0.5
    assert "post-hoc" in rep["label"] and xf.F3_TEXT == rep["f3"]


def test_criterion_a_met_needs_three_of_four_and_zero_greedy_is_not_evaluable():
    rows = []
    for s in xf.DRAW_IDS:
        g = ["win"] * 4 if s == "V7-5" else ["draw"] * 4
        rows += _six(s, "A", "G", g, xf.TABLE_DRAW) + _six(s, "B", "G", g, xf.TABLE_DRAW)
        for arm in xf.SAMPLED_ARMS:
            for seat in "AB":
                rows += _six(s, seat, arm, ["win"] * 10, xf.TABLE_DRAW)
    a = xf.build_report(rows)["criterion_a"]
    assert a["starts_passing"]["S1"] == 3 and a["met"]["S1"]
    assert not a["per_start"]["V7-5"]["S1"]["pass"] and a["per_start"]["V7-5"]["S1"]["note"]


def test_criterion_b_ten_point_rise_and_separate_draw_loss():
    rows = []
    for seat in "AB":
        rows += _six("p00f", seat, "G", ["win"], xf.TABLE_COLL) + _six("p01f", seat, "G", ["win"], xf.TABLE_COLL)
        rows += _six("p02f", seat, "G", ["loss"], xf.TABLE_COLL)
    # p00f: 1 bad in 20 per seat = 5 pp (no); p01f: 2 bad in 10 per seat = 20 pp (newly failing, 1 draw 1 loss)
    for seat in "AB":
        rows += _six("p00f", seat, "S1", ["draw"] + ["win"] * 19, xf.TABLE_COLL)
        rows += _six("p01f", seat, "S1", ["draw", "loss"] + ["win"] * 8, xf.TABLE_COLL)
        rows += _six("p02f", seat, "S1", ["win"] * 10, xf.TABLE_COLL)
    b = xf.build_report(rows)["criterion_b"]["S1"]
    assert b["newly_failing"] == ["p01f"]
    assert b["previously_successful_starts"] == 2
    e = b["per_start"]["p01f"]
    assert (e["sampled_draw"], e["sampled_loss"], round(e["rise_pp"])) == (0.1, 0.1, 20)
    assert round(b["per_start"]["p00f"]["rise_pp"]) == 5


def test_report_needs_a_passing_replay_and_f3_wording(tmp_path, weights):
    out = tmp_path / "o"
    out.mkdir()
    (out / "rows.jsonl").write_text(json.dumps(row("p00f", "A", "G", "win")) + "\n")
    assert xf.main(["report", "--out", str(out)]) == 2
    (out / "replay-full.json").write_text(json.dumps({"passed": True}))
    assert xf.main(["report", "--out", str(out)]) == 0
    assert (out / "report.txt").read_text().rstrip().endswith(xf.F3_TEXT)


# ------------------------------------------------------------------ projection and the 600 s cap
def test_projection_arithmetic_and_cap():
    costs = {"xf-draw/G": 1.0, "xf-draw/sampled": 1.0, "xf-coll/G": 0.1, "xf-coll/sampled": 0.1,
             "sampled_nonwin": 1.0, "n_nonwin_seen": 5}
    rates = {"nonwin_share_draw_starts": 0.5, "nonwin_share_collateral": 0.0}
    es = xf.expected_replay_set(rates)
    assert es["greedy"] == 8 * 5 + 72 * 2 and es["first2"] == 8 * 2 * 2 + 72 * 2 * 2 and es["rest_nonwin"] == 8 * 2 * 30 // 2
    p = xf.project_runtime(costs, rates, workers=8, speedup=8.0)
    assert p["total_games"] == 3000 and p["play_cpu_s"] == pytest.approx(552 * 1.0 + 2448 * 0.1)
    assert p["projected_s"] == pytest.approx((p["play_cpu_s"] + p["replay_cpu_s"]) / 8)
    slow = xf.project_runtime(costs, rates, workers=1, speedup=1.0)
    assert slow["projected_s"] > xf.BUDGET_S and not slow["within_budget"]
    assert p["within_budget"] == (p["projected_s"] <= xf.BUDGET_S)


def test_run_refuses_without_gate_slice_or_over_cap(tmp_path, weights):
    path, sha = weights
    base = ["run", "--weights", str(path), "--sha256", sha, "--out", str(tmp_path), "--workers", "1"]
    assert xf.main(base) == 2                                   # no gate
    (tmp_path / "gate.json").write_text(json.dumps({"passed": True, "weights_sha256": sha}))
    assert xf.main(base) == 2                                   # no timed slice
    (tmp_path / "slice.json").write_text(json.dumps({"projection": {"projected_s": 601.0}}))
    assert xf.main(base) == 2                                   # over the 600 s cap
    assert not (tmp_path / "rows.jsonl").exists()


def test_gate_small_slice_passes(weights, tmp_path):
    path, sha = weights
    c = sorted(xf.collateral_conditions(), key=lambda c: c.cid)[:1]
    g = xf.replay_gate(path, sha, c, seeds=xf.REPLAY_SEEDS, max_frames=240, fresh_process=False)
    assert g["failed"] == [] and g["skipped"] == ["fresh_processes"] and not g["passed"]
    assert g["items"]["greedy_path"]["passed"] and g["items"]["replay_without_policy"]["passed"]
