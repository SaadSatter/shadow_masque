"""TR-XR Gate 2 (evaluation) probe. Synthetic, capped games; no full experiment, no H7."""

from __future__ import annotations

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from tools.rl import ppo

SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))


@pytest.mark.xfail(strict=True, reason="TR-XR Gate 2 F4: report reads a table that is not the planned set")
def test_partial_table_is_not_read_as_a_finished_table(tmp_path):
    sha = ppo.export_json(ppo.init_params(SIZES, seed=5), tmp_path / "w.json")
    net, _ = gvs.load_checkpoint(tmp_path / "w.json", sha)
    cs = gvs.tuning_conditions()[:2]
    games = []
    for c in cs:
        games += [gvs.Game(c, "G", gvs.GREEDY_SEED), gvs.Game(c, "G", gvs.GREEDY_REPEAT_SEED, "repeat")]
        games += [gvs.Game(c, a, s) for a in gvs.SAMPLED_ARMS for s in (30000, 30001)]
    rows = gvs.run_games(games, net, tmp_path / "r.jsonl", sha=sha, max_frames=60)
    gate = {"passed": True, "weights_sha256": sha}
    full = {"passed": True, "weights_sha256": sha,
            "verified_game_ids": sorted(r["game_id"] for r in gvs.replay_set(rows))}
    rep = gvs.build_report(rows, gate, full, require_full=True)
    assert rep["cells"]["S1"]["tuning"].get("readable") is False
    assert "Unreadable" in rep["outcome_rows"]["S1"]["tuning"]["recorded_as"]
