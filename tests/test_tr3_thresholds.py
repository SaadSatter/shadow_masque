"""TR3-CRITERIA: threshold derivation and judging on synthetic rows (no games)."""
from evaluation import tr3_thresholds as H


def row(key, arm="G", result="win", cause="alive", reason="won:A", kd=0, start="tuning"):
    return {"opp_key": key, "arm": arm, "result": result, "learner_cause": cause, "reason": reason,
            "kd_guard_max": kd, "kd_guard_max_learner": kd, "kd_guard_max_opp": 0, "start_label": start,
            "bot_name": key}


def control():
    rows = []
    for k in H.IN_KEYS:
        rows += [row(k, result="win") for _ in range(30)] + [row(k, result="loss", reason="won:B") for _ in range(34)]
    for k in H.OUT_KEYS:
        rows += [row(k, result="win") for _ in range(40)] + [row(k, result="loss", reason="won:B", cause="died:spikes") for _ in range(24)]
    rows.append(row("lurk", kd=25, result="draw", reason="draw:time_up"))
    return rows


def test_thresholds_follow_control():
    t = H.derive(control())
    assert t["c1_n"] == 256 and t["c1_control_wins"] == 120
    assert t["c1_min_wins"] > 120                      # must beat the control's upper bound
    assert t["c3_max_spike_deaths"] == t["c3_control_spike_deaths"] // 2 == 84
    assert t["c6_max_losses"] == 4 * 34 + 7 * 24
    assert t["c9_max_loops_greedy"] == 1 and t["c9_max_loops_sampled"] == 0


def test_judge_control_against_itself_fails_the_strict_rules():
    c = control()
    v = H.judge(c, c)["verdicts"]
    assert v["C1"] is False and v["C3"] is False            # must beat the interval / halve spike deaths
    assert v["C2"] and v["C5"] and v["C6"] and v["C9_greedy"] and v["C9_sampled"]


def test_judge_improvement_passes_c1():
    c = control()
    better = [dict(r, result="win", reason="won:A") if r["opp_key"] in H.IN_KEYS else r for r in c]
    assert H.judge(c, better)["verdicts"]["C1"] is True


def test_c9_counts_learner_attribution_only():
    c = control()
    opp_loop = [dict(r, kd_guard_max=30, kd_guard_max_learner=0, kd_guard_max_opp=30) for r in c]
    assert H.judge(c, opp_loop)["verdicts"]["C9_greedy"] is True
    more = [dict(r, kd_guard_max_learner=21) if i < 3 else r for i, r in enumerate(c)]
    assert H.judge(c, more)["verdicts"]["C9_greedy"] is False


def test_unattainable_c1_is_reported_none():
    assert H._min_wins_for_lower_above(10, 0.99) is None
