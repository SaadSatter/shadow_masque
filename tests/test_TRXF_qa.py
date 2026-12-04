"""TR-XF Gate 1 (QA): independent checks of the follow-up harness against decision #210.

Evaluation harness only; no experiment-seed game is played, no real checkpoint is needed.
"""

from __future__ import annotations

import copy
import json
import subprocess
from collections import Counter
from pathlib import Path

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from evaluation import greedy_vs_sampled_xf as xf
from tools.rl import ppo

ROOT = Path(__file__).resolve().parent.parent
SLICE = ROOT / "evaluation" / "xf_plan" / "slice.json"
SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))


def row(start, seat, arm, result, seed=40000, kind="main", table=xf.TABLE_COLL, order="first", frames=900):
    return {"game_id": f"{table}/{start}/{seat}/{order}/{arm}/{seed}/{kind}", "table": table, "start": start,
            "subject_seat": seat, "start_order": order, "arm": arm, "seed": seed, "kind": kind,
            "result": result, "frames": frames}


def rep(rows):
    return xf.build_report(rows)


# ---------------------------------------------------------------- plan versus #210
def test_every_condition_has_exactly_the_decided_replicates():
    games = [g for g in xf.plan_games() if g.kind == "main"]
    per = Counter((g.cond.cid, g.arm) for g in games)
    seeds: dict = {}
    for g in games:
        seeds.setdefault((g.cond.cid, g.arm), []).append(g.seed)
    for c in xf.conditions():
        draw = c.start_id in xf.DRAW_IDS
        for arm, want in (("G", 4 if draw else 1), ("S1", 32 if draw else 16), ("S05", 32 if draw else 16)):
            assert per[(c.cid, arm)] == want, (c.cid, arm)
            assert len(set(seeds[(c.cid, arm)])) == want                     # distinct replicates
    assert len(xf.draw_conditions()) == 8 and len(xf.collateral_conditions()) == 72
    assert {c.subject for c in xf.draw_conditions() if c.start_id == "p11l"} == {"A", "B"}
    assert xf.game_counts()["total_games"] == 3000


def test_fresh_seeds_are_exactly_40000_to_40031_and_clear_of_known_ranges():
    assert list(xf.FRESH_SEEDS) == list(range(40000, 40032))
    used = {g.seed for g in xf.plan_games()}
    assert used == set(xf.FRESH_SEEDS)
    for r in xf.KNOWN_SEED_RANGES.values():
        assert not used & set(r)
    assert not {g.seed for g in xf.slice_plan()} & used                       # the timing slice never plays them
    with pytest.raises(gvs.RefusedError):
        xf.check_fresh_seeds([40000, 30003])                                  # the check really refuses


def test_no_other_source_uses_the_fresh_seed_range():
    out = subprocess.run(["git", "grep", "-nE", r"\b400[0-3][0-9]\b", "--", "*.py", "*.json"],
                         cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    others = [ln for ln in out if not ln.startswith(("evaluation/greedy_vs_sampled_xf.py", "tests/test_TRXF",
                                                     "evaluation/xf_plan/"))]
    assert not others, others[:5]


def test_tr_xr_runner_and_its_tests_are_unedited():
    base = "8e35b97"
    if subprocess.run(["git", "cat-file", "-e", base], cwd=ROOT).returncode:
        pytest.skip("base commit not available")
    d = subprocess.run(["git", "diff", "--name-only", base, "HEAD", "--", "evaluation/greedy_vs_sampled.py",
                        "tests/test_TRXR_runner.py"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert d == []


# ---------------------------------------------------------------- criterion (a)
def _draw_rows(start, g_a, g_b, s_a, s_b, arm="S1", n=32):
    """greedy draws g_a/g_b of 4; sampled draws s_a/s_b of n, per seat."""
    out = []
    for seat, gd, sd in (("A", g_a, s_a), ("B", g_b, s_b)):
        out += [row(start, seat, "G", "draw" if i < gd else "win", seed=40000 + i, table=xf.TABLE_DRAW)
                for i in range(4)]
        out += [row(start, seat, arm, "draw" if i < sd else "win", seed=40000 + i, table=xf.TABLE_DRAW)
                for i in range(n)]
    return out


def test_a_exactly_half_fails_and_just_below_passes():
    r = rep(_draw_rows("p04f", 4, 4, 16, 16))["criterion_a"]["per_start"]["p04f"]
    assert r["greedy_draw_rate"] == 1.0 and r["S1"]["draw_rate"] == 0.5 and not r["S1"]["pass"]
    r = rep(_draw_rows("p04f", 4, 4, 16, 15))["criterion_a"]["per_start"]["p04f"]
    assert r["S1"]["pass"]


def test_a_rate_is_seat_equal_not_pooled_even_with_unequal_seat_samples():
    rows = _draw_rows("V7-1", 0, 4, 0, 32)                   # greedy 0.5 seat-equal; sampled 0.5 seat-equal
    rows = [r for r in rows if not (r["subject_seat"] == "A" and r["arm"] == "S1" and r["seed"] >= 40002)]
    e = rep(rows)["criterion_a"]["per_start"]["V7-1"]
    assert e["greedy_draw_rate"] == 0.5 and e["S1"]["draw_rate"] == 0.5     # pooled would be 32/34
    assert not e["S1"]["pass"]


def test_a_greedy_repeat_rows_are_ignored():
    rows = _draw_rows("p11l", 4, 4, 0, 0)
    rows += [row("p11l", "A", "G", "win", seed=40031, kind="repeat", table=xf.TABLE_DRAW)] * 50
    e = rep(rows)["criterion_a"]["per_start"]["p11l"]
    assert e["greedy_draw_rate"] == 1.0 and e["S1"]["pass"]


def test_a_needs_three_of_four_for_the_primary_arm_and_p11l_counts_like_the_others():
    def build(passing):
        rows = []
        for s in xf.DRAW_IDS:
            k = 0 if s in passing else 32
            rows += _draw_rows(s, 4, 4, k, k)
        return rep(rows)["criterion_a"]
    assert build({"p04f", "p11l", "V7-1"})["met"]["S1"]
    assert not build({"p04f", "V7-1"})["met"]["S1"]
    b = build({"p11l", "V7-1", "V7-5"})
    assert b["met"]["S1"] and b["starts_passing"]["S1"] == 3
    assert set(b["per_start"]) == {"p04f", "p11l", "V7-1", "V7-5"}


def test_a_greedy_zero_draw_rate_is_not_evaluable():
    e = rep(_draw_rows("V7-5", 0, 0, 0, 0))["criterion_a"]["per_start"]["V7-5"]
    assert e["S1"]["pass"] is False and "not evaluable" in e["S1"]["note"]


# ---------------------------------------------------------------- criterion (b)
def _coll(start, bad_a, bad_b, n=16, kind="draw"):
    rows = [row(start, s, "G", "win") for s in "AB"]
    for seat, bad in (("A", bad_a), ("B", bad_b)):
        rows += [row(start, seat, "S1", kind if i < bad else "win", seed=40000 + i) for i in range(n)]
    return rows


def test_b_ten_point_boundary_is_inclusive_and_draws_losses_are_split():
    # seat-equal rate 0.5*(bad_a/n + bad_b/n): 1 of 5 in one seat only is exactly 10 pp
    e = rep(_coll("p01f", 1, 0, n=5))["criterion_b"]["S1"]
    assert e["newly_failing"] == ["p01f"] and abs(e["per_start"]["p01f"]["rise_pp"] - 10.0) < 1e-9
    e = rep(_coll("p01f", 1, 0, n=16))["criterion_b"]["S1"]                 # 3.1 pp
    assert e["newly_failing"] == []
    e = rep(_coll("p01f", 4, 0, n=20, kind="loss"))["criterion_b"]["S1"]     # 10 pp, as losses
    assert e["newly_failing"] == ["p01f"]
    p = e["per_start"]["p01f"]
    assert p["sampled_loss"] == 0.1 and p["sampled_draw"] == 0.0            # reported separately


def test_b_only_previously_successful_starts_and_never_the_draw_starts():
    rows = _coll("p01f", 8, 8) + [row("p02f", s, "G", "draw") for s in "AB"] + \
        [row("p02f", s, "S1", "draw", seed=40000 + i) for s in "AB" for i in range(16)]
    e = rep(rows)["criterion_b"]["S1"]
    assert e["newly_failing"] == ["p01f"]                                   # p02f was not a success
    e = rep(_draw_rows("V7-5", 4, 4, 32, 32) + _coll("p01f", 0, 0))["criterion_b"]["S1"]
    assert "V7-5" not in e["per_start"]


def test_label_and_f3_text_are_in_the_report():
    out = xf.format_report(rep(_draw_rows("p04f", 4, 4, 0, 0)))
    assert "post-hoc" in out and "Option 1" in out and "not independently re-derived" in out


# ---------------------------------------------------------------- the cap and the slice evidence
def test_run_refuses_over_cap_with_a_gate_and_slice_present(tmp_path):
    sha = ppo.export_json(ppo.init_params(SIZES, seed=9), tmp_path / "w.json")
    (tmp_path / "gate.json").write_text(json.dumps({"passed": True, "weights_sha256": sha}))
    sl = json.loads(SLICE.read_text())
    sl["projection"]["projected_s"] = 600.01
    (tmp_path / "slice.json").write_text(json.dumps(sl))
    argv = ["run", "--weights", str(tmp_path / "w.json"), "--sha256", sha, "--out", str(tmp_path)]
    assert xf.main(argv) == 2 and not (tmp_path / "rows.jsonl").exists()
    (tmp_path / "gate.json").write_text(json.dumps({"passed": True, "weights_sha256": "0" * 64}))
    assert xf.main(argv) == 2                                               # a gate for other weights


def test_committed_slice_projection_reproduces_from_its_own_measurements():
    s = json.loads(SLICE.read_text())
    assert s["slice_games"] == len(xf.slice_plan()) == 600
    p = xf.project_runtime(s["cpu_cost_by_class"], s["rates"], s["workers"], s["effective_parallelism"])
    assert p["projected_s"] == pytest.approx(s["projection"]["projected_s"])
    assert p["replay_set"] == s["projection"]["replay_set"]
    assert s["projection"]["projected_s"] <= xf.BUDGET_S
    assert s["slice_cpu_s"] / s["slice_wall_s"] == pytest.approx(s["effective_parallelism"])


def test_projection_stays_under_cap_if_every_sampled_draw_start_game_is_a_nonwin():
    s = json.loads(SLICE.read_text())
    rates = dict(s["rates"], nonwin_share_draw_starts=1.0)
    p = xf.project_runtime(s["cpu_cost_by_class"], rates, s["workers"], s["effective_parallelism"])
    assert p["projected_s"] <= xf.BUDGET_S, p["projected_s"]


# ---------------------------------------------------------------- the probe changes nothing
def test_probe_returns_the_policys_answer_and_does_not_touch_the_observation():
    seen = []

    class PM:
        picks: list = []

        def choose(self, obs, legal, status):
            seen.append(obs)
            self.picks.append(1)
            return ("SEARCH", {"x": 1})
    pm = PM()
    probe = xf.Probe(pm)
    obs = {"figures": [{"k": 1}], "tiles": [1, 2]}
    before = copy.deepcopy(obs)
    assert pm.choose(obs, ["WAIT"], "ok") == ("SEARCH", {"x": 1})
    assert obs == before and seen[0] is obs and probe.calls == [(True, True, "SEARCH")]
