"""PT-6R-eval: re-run PT-6R-ML reachability under all four gate configs (open/closed) for the two arena gates."""
import os, sys, json, dataclasses
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "/private/tmp/claude-501/s/244113509349/scratchpad/pt6r")
import reach as R
import model as M
from pop import arena
from tools.rl import env
from evaluation.tr2_eval import V7_PATH, load_scenario_file
orig = arena.situation
out = {}
sc = load_scenario_file(V7_PATH)["V7"]
for name, go in (("both_open", arena.GATES_OPEN), ("gate2_closed", ((6, 2, 4),)), ("gate6_closed", ((2, 1, 5),)), ("both_closed", ())):
    arena.situation = lambda seat="A", go=go: dataclasses.replace(orig(seat), gates_open=go)
    pairs = [(tuple(a), tuple(b)) for a, b in env.TRAIN_STARTS] + [(tuple(st.rivals["A"]), tuple(st.rivals["B"])) for st in sc.starts]
    roots = sorted({(p[0], p[1], p[2], p[3], "standing", None) for pr in pairs for p in pr})
    g = R.graph("r1", roots)
    bad = []
    for a, b in pairs:
        sa, sb = (*a, "standing", None), (*b, "standing", None)
        ca, cb = {s[:3] for s in R.cells(g, [sa])}, {s[:3] for s in R.cells(g, [sb])}
        if b[:3] not in ca or a[:3] not in cb:
            bad.append((a[:3], b[:3], b[:3] in ca, a[:3] in cb))
    out[name] = {"n_pairs": len(pairs), "one_way_or_disconnected": bad}
    print(name, out[name], flush=True)
json.dump(out, open("/private/tmp/claude-501/s/244113509349/scratchpad/ev6/reach2.json", "w"))
