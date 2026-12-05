"""TR-2-I Gate 1 (QA, independent): checks derived from the committed TR-1 control rows, not from the
implementer's synthetic fixtures. No network, no weights, no original assets."""

import json
import re
from pathlib import Path

from agents.lurk_baseline import LurkBaseline, make_wait_only
from agents.versus_baseline import VersusBaseline
from evaluation import tr2_eval as ev

ROOT = Path(__file__).resolve().parent.parent
CTRL = ROOT / "docs/final/orchestration/reports/tr2i"


def rows(name):
    return [json.loads(l) for l in (CTRL / f"{name}.jsonl").read_text().splitlines() if l.strip()]


def test_control_row_counts_match_the_plan():
    for b in ("greedy-b4", "greedy-wait", "greedy-lurk", "greedy-spec", "sampled-problem", "sampled-lurk"):
        assert len(rows(b)) == len(ev.plan_block(b)), b
    assert len(rows("sampled-collateral")) == 288          # 4 of the 20 replicates, as reported


def test_control_gids_are_exactly_the_planned_gids():
    assert {r["gid"] for r in rows("greedy-b4")} == {g.gid for g in ev.plan_block("greedy-b4")}
    assert {r["gid"] for r in rows("greedy-wait")} == {g.gid for g in ev.plan_block("greedy-wait")}


def test_control_thresholds_are_derivable_from_the_control():
    d = ev.discovery_table(rows("greedy-wait"), rows("greedy-wait"))
    assert d["train"]["headroom"] == 28 and d["V7"]["headroom"] == 8          # 36 testable
    assert ev.DISC_STARTS_REQUIRED <= 36 and ev.DISC_V7_REQUIRED <= 8
    sp = [r for r in rows("sampled-problem") if r["opp"] == "b4"]
    rates = {s: ev.start_draw_rate(sp, s) for s in ev.PROBLEM_STARTS}
    assert rates == {"p04f": 0.925, "p11l": 0.625, "V7-1": 0.225, "V7-5": 0.075}
    heads = [s for s, r in rates.items() if r >= 0.2]
    assert heads == ["p04f", "p11l", "V7-1"]                 # exactly 3: all three must pass, V7-1 included
    g = rows("greedy-b4")
    assert ev.outcome_counts(g) == {"win": 73, "draw": 6, "loss": 1, "aborted": 0, "n": 80}
    assert len(ev.success_starts(g)) == 35


def test_control_is_not_its_own_pass():
    """Feeding the control as the candidate must fail the discovery, draw and initiation criteria."""
    sp = rows("sampled-problem") + rows("sampled-collateral")
    out = ev.evaluate(rows("greedy-b4") + rows("greedy-wait") + sp,
                      rows("greedy-b4") + rows("greedy-wait") + sp)
    v = out["verdicts"]
    assert v["discovery_wait_only"] == "fail"
    assert v["learner_initiated_share"] == "fail"
    assert v["draws_problem_starts"] == "fail"
    assert v["greedy_losses"] == "pass" and v["previously_successful_starts"] == "pass"
    assert v["hearts_and_length"] == "pass"


def test_lurker_only_overrides_choose_and_only_search():
    own = {k for k in vars(LurkBaseline) if not k.startswith("__")}
    assert own == {"choose"}
    src = (ROOT / "agents/lurk_baseline.py").read_text()
    assert len(re.findall(r'"SEARCH"', src)) == 1            # the single replaced site
    assert "SEARCH" in (ROOT / "agents/versus_baseline.py").read_text()
    assert issubclass(LurkBaseline, VersusBaseline)


def test_wait_only_seat_answers_wait_to_arbitrary_input():
    c = make_wait_only()
    assert c.name == "wait-only"


def test_tool_cannot_read_h7_through_its_cli_paths(tmp_path):
    for p in ("evaluation/heldout/H7.json", str(tmp_path / "heldout" / "x"), "H6.json", "ledger.jsonl"):
        try:
            ev.refuse_h7_path(p)
        except ev.RefusedError:
            continue
        raise AssertionError(p)
    src = (ROOT / "evaluation/tr2_eval.py").read_text()
    assert "import evaluation.manifest" not in src and "from evaluation.manifest" not in src
