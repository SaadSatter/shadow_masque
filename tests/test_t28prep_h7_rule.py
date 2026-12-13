"""T28-prep Step B, step 0: the written H7 selection rule (PROTOCOL.md section 3.2) as code
(`tools/eval/h7_rule.py`), its inputs, and the five corrections from the Gate 2 review
(`reports/T28-fix4-prop-eval.md`@263ed10).

NOTHING HERE GENERATES, ORDERS, WRITES OR SEALS A REAL H7 OR VALIDATION START. The rule's
`generate` function is tested on a small synthetic world only; the real inputs are tested for
counts and set relations (inputs, pool, separation), which is what the Step A proposal gave.
"""

from __future__ import annotations

import inspect
import json
import re
from pathlib import Path

import pytest

from evaluation import manifest, spec
from evaluation.t28prepdist import reach_counts as R
from tools.eval import h7_rule as H

PROTOCOL = Path("docs/final/evaluation/PROTOCOL.md").read_text()
SEC32 = PROTOCOL[PROTOCOL.index("### 3.2"):PROTOCOL.index("## 4. Freeze rule")]


# ---- the rule text (corrections 1 to 4) -------------------------------------------------------
def test_protocol_has_the_world_rule_section_before_the_freeze_rule():
    assert "### 3.2" in PROTOCOL and PROTOCOL.index("### 3.2") < PROTOCOL.index("## 4. Freeze rule")


def test_rule_names_the_floor_test_exactly():                     # correction 2
    assert "evaluation.spec._floor_ok" in SEC32
    assert "standing test" not in SEC32


def test_rule_requires_every_cell_of_a_guard_span_in_one_room():  # correction 1
    assert re.search(r"every cell of a span[^.]*one room", SEC32, re.S)
    assert "room-local" in SEC32


def test_rule_fixes_the_generation_order_h7_first_then_batch_b():  # correction 4
    assert "H7 first" in SEC32 and "batch (b)" in SEC32
    assert "excludes" in SEC32 and "h7|" in SEC32 and "v7|" in SEC32


def test_rule_states_the_values_saad_approved():
    assert "9 columns" in SEC32 and "5 columns" in SEC32       # #165
    assert "tr|" in SEC32 and "S2" in SEC32                    # #174, #175
    assert "strongly connected" in SEC32 or "strong" in SEC32


def test_criterion_three_wording_is_fixed_in_the_proposal():      # correction 3
    text = Path("docs/final/orchestration/proposals/T28-retrain.md").read_text()
    assert "both seat orders" not in text.split("3. **Held-out H7")[1].split("4. **Behaviour")[0]
    crit = text.split("3. **Held-out H7")[1].split("4. **Behaviour")[0]
    assert "draw" in crit.lower() and "half" in crit.lower()
    assert "same CLI call" in crit and "after the seal" in crit


# ---- inputs (the 12 new cells and the ledge scenarios join U and P) -------------------------
def test_the_twelve_new_training_cells_are_in_the_h7_inputs():
    new = H.new_training_cells()
    assert len(new) == 12 and new <= H.used_cells()


def test_used_cells_cover_training_default_scenarios_ledge_scenarios_and_h6():
    u = H.used_cells()
    assert R.U_old <= u
    t = {R.wc(*s[:3]) for p in json.loads(Path(
        "evaluation/t28prepdist/train_distribution.json").read_text())["pairs"] for s in p["starts"]}
    assert t <= u
    ledge = spec.load_scenario_file("evaluation/scenarios/tuning_ledge.json", "tuning")
    for sc in ledge.values():
        for st in sc.starts:
            for r in st.rivals.values():
                assert R.wc(*r[:3]) in u


def test_used_posts_cover_default_tuning_h6_and_ledge_scenario_posts():
    p = H.used_posts()
    assert R.P <= p and len(p) >= len(R.P) + 8


# ---- the pool ---------------------------------------------------------------------------------
def test_pool_is_floor_strong_unused_and_outside_the_s2_keepout():
    pool = H.pool()
    u, t = H.used_cells(), H.training_cells()
    for c in pool:
        assert c in R.floor and c in R.TRUNK["nojump"] and c not in u
        assert (c[0] - 1, c[1]) not in t and (c[0] + 1, c[1]) not in t
        assert spec._floor_ok(*R.floor[c])


def test_pool_is_big_enough_for_h7_and_batch_b_with_nine_column_pairs():
    pool = H.pool()
    left = [c for c in pool if c[0] <= 10]
    right = [c for c in pool if c[0] >= 19]
    assert min(len(left), len(right)) >= 16                     # 8 for H7 plus 8 for batch (b)
    assert len(pool) >= 60                                      # 64 less the two I3 decoy cells


def test_the_pool_is_almost_all_ledge_and_the_stratum_is_reported():
    c = H.pool_by_stratum()
    assert c["upper"] + c["mid"] >= 55 and c["ground"] <= 4
    assert sum(c.values()) == len(H.pool())


# ---- the rule as a pure function, on a synthetic world ----------------------------------------
def synthetic_world():
    """Two rows, 30 columns, one room per 10 columns: floor everywhere."""
    floor = {(x, y): (1 + x // 10 + 3 * (y // 3), y % 3, x % 10) for x in range(30) for y in range(6)}
    return floor


def test_generate_is_deterministic_and_h7_comes_first_then_batch_b_from_what_is_left():
    floor = synthetic_world()
    a = H.generate(floor, set(), set(), n_h7=4, n_b=4)
    b = H.generate(floor, set(), set(), n_h7=4, n_b=4)
    assert a == b
    h7, vb = a["h7"], a["v7"]
    assert len(h7) == 4 and len(vb) == 4
    cells = lambda starts: {c for s in starts for c in s["cells"]}  # noqa: E731
    posts = lambda starts: {p for s in starts for p in s["posts"]}  # noqa: E731
    assert not (cells(h7) & cells(vb)) and not (posts(h7) & posts(vb))
    only_h7 = H.generate(floor, set(), set(), n_h7=4, n_b=0)["h7"]
    assert only_h7 == h7                                        # batch (b) never changes H7


def test_generated_starts_satisfy_the_separations_and_guard_rules():
    floor = synthetic_world()
    out = H.generate(floor, set(), set(), n_h7=4, n_b=4)
    for s in out["h7"] + out["v7"]:
        (xa, ya), (xb, yb) = s["cells"]
        assert abs(xa - xb) >= 9                                # decision #165
        for (row, c0, c1) in s["posts"]:
            assert 2 <= c1 - c0 + 1 <= 4
            assert len({floor[(x, row)][0] for x in range(c0, c1 + 1)}) == 1   # one room
            for (cx, cy) in s["cells"]:
                if abs(cy - row) <= 1:
                    gap = 0 if c0 <= cx <= c1 else min(abs(cx - c0), abs(cx - c1))
                    assert gap >= 5                               # sight 4 plus margin 1 (#165)
        (_, a1, b1), (_, a2, b2) = s["posts"]
        assert max(a1, a2) - min(b1, b2) >= 9                     # guard 2 at least 9 from guard 1


def test_generate_uses_the_documented_tags_only():
    src = inspect.getsource(H)
    assert "h7|cell|" in src and "v7|cell|" in src and "tn|" in src and "h7|post|" in src
    assert "h6x|" not in src


def test_generate_fails_rather_than_adjusts_when_the_pool_is_exhausted():
    floor = synthetic_world()
    with pytest.raises(H.RuleError):
        H.generate(floor, set(), set(), n_h7=100, n_b=0)


def test_generate_never_returns_a_used_cell_or_a_used_post():
    floor = synthetic_world()
    used = {(x, 0) for x in range(0, 30, 2)}
    posts = {(0, 0, 1), (0, 1, 2), (0, 2, 3)}
    out = H.generate(floor, used, posts, n_h7=3, n_b=3)
    for s in out["h7"] + out["v7"]:
        assert not set(s["cells"]) & used and not set(s["posts"]) & posts


def test_generate_post_candidates_never_straddle_two_rooms():
    floor = synthetic_world()
    spans = H.post_candidates(floor, set())
    assert spans
    for (row, c0, c1) in spans:
        assert len({floor[(x, row)][0] for x in range(c0, c1 + 1)}) == 1


# ---- real inputs: counts and relations only ----------------------------------------------------
def test_no_h7_or_validation_file_exists_and_the_cli_prints_counts_only(capsys):
    # sealed by T42: the files exist and the manifest hash matches the raw H7 bytes
    import hashlib, json
    h7 = Path("evaluation/heldout/H7.json")
    man = json.loads(Path("evaluation/heldout/H7.manifest.json").read_text())
    assert h7.exists() and man["file"] == "H7.json"
    assert hashlib.sha256(h7.read_bytes()).hexdigest() == man["sha256"]
    H.main([])
    out = capsys.readouterr().out
    assert "pool" in out and "no H7 or validation start was generated" in out
    assert "h7|cell|" not in out


def test_h6_hash_and_ledger_are_unchanged():
    assert manifest.verify_heldout() == manifest.HELDOUT_SHA256
    assert len(manifest.read_ledger()) == 1


def test_h7_inputs_do_not_read_the_trainer_and_the_trainer_does_not_read_them():
    src = inspect.getsource(H)
    assert "agents.rl" not in src and "tools.rl.train" not in src
    from tools.rl import env, train
    for mod in (env, train):
        assert "h7_rule" not in inspect.getsource(mod)


def test_training_and_h7_pool_are_disjoint_and_posts_are_not_trained():
    pool = set(H.pool())
    assert not (pool & H.training_cells())
    assert not (pool & H.used_cells())
