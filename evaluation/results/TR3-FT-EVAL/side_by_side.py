"""TR3-FT-EVAL side by side: TR-2 (RC4 control), TR-3 and TR-3-FT from the committed evaluation rows. Read-only.

    PYTHONPATH=. python evaluation/results/TR3-FT-EVAL/side_by_side.py > side_by_side.json
"""
import json
from collections import Counter

from evaluation import tr3_criteria as C
from evaluation.stats import wilson

P = {
    "TR-2": ["evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl", "evaluation/results/TR3-WIRE-eval/tr2_control_rc4_kick.jsonl"],
    "TR-3": ["evaluation/results/TR3-EVAL/tr3_final.jsonl", "evaluation/results/TR3-EVAL/tr3_final_kick.jsonl"],
    "TR-3-FT": ["evaluation/results/TR3-FT-EVAL/tr3_ft.jsonl", "evaluation/results/TR3-FT-EVAL/tr3_ft_kick.jsonl"],
}
CELLS = ["b4s1", "diss1", "wpns4", "lurks1", "wpns3", "wpns2", "wpns1", "b4", "dis", "wpn", "lurk", "kick"]
rows = {k: C.load(v) for k, v in P.items()}


def wld(rs):
    c = Counter(r["result"] for r in rs)
    return [c["win"], c["loss"], c["draw"], c["aborted"]]


def stats(rs):
    n = len(rs)
    tu = [r for r in rs if r["reason"] == "draw:time_up"]
    return {"n": n, "WLDA": wld(rs), "win_wilson": [round(x, 3) for x in wilson(sum(r["result"] == "win" for r in rs), n)] if n else None,
            "time_up": len(tu), "time_up_sighted": sum(r["sighted"] for r in tu), "time_up_not_sighted": sum(not r["sighted"] for r in tu),
            "spike_deaths_learner": sum(r["learner_cause"] == "died:spikes" for r in rs),
            "sweep_loop_learner_attrib": sum(r["kd_guard_max_learner"] >= C.SWEEP_LOOP_MIN for r in rs),
            "sweep_loop_any_cause": sum(r["kd_guard_max"] >= C.SWEEP_LOOP_MIN for r in rs),
            "sighted_rate": round(sum(r["sighted"] for r in rs) / n, 3),
            "mean_first_sight_frame": round(sum(r["first_sight"] for r in rs if r["first_sight"] is not None) / max(1, sum(r["first_sight"] is not None for r in rs)), 1),
            "policy_errors": sum(r["policy_errors"] for r in rs), "fallbacks": sum(r["fallback_total"] for r in rs)}


out = {}
for name, rs in rows.items():
    out[name] = {"greedy_by_cell": {}, "sampled_by_cell": {}}
    for arm, key in (("G", "greedy_by_cell"), ("S1", "sampled_by_cell")):
        for k in CELLS:
            sel = [r for r in rs if r["opp_key"] == k and r["arm"] == arm]
            out[name][key][k] = stats(sel)
    gated = [r for r in rs if r["opp_key"] != "kick"]
    out[name]["greedy_gated_total"] = stats([r for r in gated if r["arm"] == "G"])
    out[name]["sampled_gated_total"] = stats([r for r in gated if r["arm"] != "G"])
    lurk = [r for r in gated if r["opp_key"] in ("lurks1", "lurk")]
    out[name]["greedy_lurk_cells"] = stats([r for r in lurk if r["arm"] == "G"])
    out[name]["sampled_lurk_cells"] = stats([r for r in lurk if r["arm"] != "G"])
    out[name]["greedy_lurks1_only"] = out[name]["greedy_by_cell"]["lurks1"]
    out[name]["sampled_lurks1_only"] = out[name]["sampled_by_cell"]["lurks1"]
print(json.dumps(out, indent=1))
