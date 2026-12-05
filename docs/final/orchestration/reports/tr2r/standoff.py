"""Read-only replays of logged TR-2 training games (tools.rl.replay path) with an extra positional probe.
Verifies every replay against the logged trace/final/frames/outcome before any analysis."""
import json, sys, time, warnings, collections
sys.path.insert(0, '/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978')
warnings.simplefilter("ignore")
import numpy as np
from tools.rl import env, provenance as prov
from tools.rl import replay as RP
from agents.macros import MacroController
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner
from pop.window import build_world
from agents.rl.encoder import MACRO_SLOTS

RUN = '/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-88e9978/tools/rl/logs/scroll-run-3'
WORLD = build_world(arena.situation("A").links)
games = RP.read_games(RUN)
OUT = '/Users/saadsatter/Classes/AI_Pract_Building_Games/princeofpersia_reconstruction/.claude/worktrees/agent-ab7a9ee30928007f8/docs/final/orchestration/reports/tr2r/'


def xy(kid):
    return WORLD.to_world((kid["room"], kid["row"], kid["col"]))


def dist(a, b):
    return abs(a[0] - b[0]) + 4 * abs(a[1] - b[1])


def replay_probe(rec):
    mismatch = []
    learner = RP._load(RUN and __import__('pathlib').Path(RUN), rec["learner_sha256"], mismatch)
    if rec["opponent_kind"] == "snapshot":
        net = RP._load(__import__('pathlib').Path(RUN), rec["opponent_snapshot_sha256"], mismatch)
        opponent = env.snapshot_opponent(net)
    elif rec["opponent_kind"] == "baseline":
        opponent = env.baseline_opponent()
    else:
        opponent = env.specialist_opponent(rec["opponent_kind"])
    params = RP.params_from_net(learner)
    seat = rec["learner_seat"]; other = "B" if seat == "A" else "A"
    a, b = tuple(tuple(s) for s in rec["starts"])
    mine, theirs = (a, b) if rec["learner_first"] else (b, a)
    place = {seat: mine, other: theirs}
    factory = lambda: VersusEpisode(arena.situation("A"), place, 0, rec["time_limit"], arena.GUARD_POSTS)
    pol = env.TrainPolicy(params, rec["rng_seed"], False, diagnostics=True)
    learner_c = MacroController(pol, name="ppo-train", kind="policy", decision_every=env.EVERY, macro_every=1)
    ctrls = {seat: learner_c, other: env.make_opponent(opponent)}
    series = []

    def on_frame(frame, view):
        if frame % env.EVERY:
            return
        s = view.snapshot()
        ka, kb = s["rivals"][seat]["kid"], s["rivals"][other]["kid"]
        series.append((frame, xy(ka), xy(kb), ka["hp"], kb["hp"], ka["sword"], kb["sword"], ka["posture"], kb["posture"],
                       bool(s["disguised"][seat]), bool(s["disguised"][other])))
    runner = VersusRunner(factory, ctrls, decision_every=env.EVERY, copy_mode="json", threaded=False,
                          limits=VersusLimits(max_frames=rec["max_frames"]), on_frame=on_frame, clock=lambda: 0.0)
    res = runner.run(rec["seed"])
    got = {"trace_sha256": prov.trace_sha256(res["traces"]), "final_snapshot_sha256": res["final_snapshot_sha256"],
           "frames": res["frames"], "outcome": res["outcome"]["reason"],
           "macro_decisions": len(pol.steps), "seat_decisions": {s: res["seats"][s]["decisions"] for s in ("A", "B")}}
    mismatch += [k for k, v in got.items() if rec[k] != v]
    diag = pol.probe.summary() if pol.probe is not None else {}
    return {"ok": not mismatch, "mismatch": mismatch, "series": series, "actions": [s["a"] for s in pol.steps], "diag": diag}


def analyse(rec, r):
    S = r["series"]; n = len(S)
    tail = [x for x in S if x[0] >= rec["frames"] - 1200]
    same_room = lambda x: (WORLD and True)
    d = [dist(x[1], x[2]) for x in tail]
    hp_changes = sum(1 for p, q in zip(tail, tail[1:]) if (p[3], p[4]) != (q[3], q[4]))
    sw_both = sum(1 for x in tail if x[5] and x[6]) / max(1, len(tail))
    mv = lambda i: len({x[i] for x in tail})
    acts = r["actions"]
    last = acts[-100:] if len(acts) >= 100 else acts
    mc = collections.Counter(MACRO_SLOTS[a] for a in last)
    # contiguous time in which distance <= 3 columns (same row band)
    close = sum(1 for x in d if x <= 3) / max(1, len(d))
    return {"update": rec["update"], "episode": rec["episode"], "opp": rec["opponent_kind"], "outcome": rec["outcome"],
            "frames": rec["frames"], "first_sight_mean": r["diag"].get("mean_first_rival_sight_frame"),
            "tail_mean_dist": round(sum(d) / len(d), 2), "tail_min_dist": min(d), "tail_close_share": round(close, 3),
            "tail_hp_changes": hp_changes, "tail_both_armed_share": round(sw_both, 3),
            "tail_distinct_pos_learner": mv(1), "tail_distinct_pos_opp": mv(2),
            "hp_final": (S[-1][3], S[-1][4]), "armed_final": (S[-1][5], S[-1][6]),
            "tail_learner_macros_last100": dict(mc.most_common(4))}


sel = []
tu = [g for g in games if g["opponent_kind"] == "snapshot" and g["outcome"] not in ("won:A", "won:B")]
late = [g for g in tu if g["update"] >= 2800][:: max(1, len([g for g in tu if g['update'] >= 2800]) // 12)][:12]
early = [g for g in tu if 6 <= g["update"] <= 100][:: max(1, len([g for g in tu if 6 <= g['update'] <= 100]) // 4)][:4]
# snapshot decisive games and scripted opponents for the 10-game verification set
dec = [g for g in games if g["opponent_kind"] == "snapshot" and g["outcome"] in ("won:A", "won:B") and g["update"] >= 2000][:: 997][:3]
scr = []
for k in ("baseline", "baseline-lurk", "baseline-disguise", "baseline-weapon"):
    gk = [g for g in games if g["opponent_kind"] == k and g["update"] >= 1500]
    scr += gk[:: max(1, len(gk) // 2)][:2]
sel = [("late_self_play_time_up", g) for g in late] + [("early_self_play_time_up", g) for g in early] + [("self_play_decisive", g) for g in dec] + [("scripted", g) for g in scr]
t0 = time.time(); results = []
for cat, g in sel:
    r = replay_probe(g)
    row = {"cat": cat, "ok": r["ok"], "mismatch": r["mismatch"], "trace_sha256": g["trace_sha256"]}
    if r["ok"]:
        row.update(analyse(g, r))
    else:
        row.update({"update": g["update"], "episode": g["episode"], "opp": g["opponent_kind"]})
    results.append(row)
    print(json.dumps(row), flush=True)
json.dump(results, open(OUT + 'standoff_replays.json', 'w'), indent=1)
print('replayed', len(results), 'ok', sum(x['ok'] for x in results), 'elapsed', round(time.time() - t0, 1))
