"""TR-2-P read-only feasibility check (scratch, not committed): is a lurker found?
Lurker = baseline-4 with its final SEARCH replaced by WAIT. Greedy TR-1 checkpoint vs lurker, and
baseline-4 vs lurker, on the SD-1 development conditions (64 train combos + 16 V7). No training."""
import sys
import time
import warnings
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sd1_replay as R  # noqa: E402
from agents.macros import MacroController  # noqa: E402
from agents.rl.policy import MACRO_EVERY, PolicyMacro, load_net  # noqa: E402
from agents.versus_baseline import VersusBaseline, make_baseline  # noqa: E402
from pop.versus_runner import VersusRunner  # noqa: E402


class Lurker(VersusBaseline):
    def choose(self, obs, legal, status):
        out = super().choose(obs, legal, status)
        if isinstance(out, tuple) and out[0] == "SEARCH":
            return "WAIT"
        return out


def make_lurker():
    return MacroController(Lurker(6), name="lurker", kind="scripted", decision_every=6)


warnings.simplefilter("ignore")
t0 = time.perf_counter()
conds, sc = R.plan()
conds = [c for c in conds if c["opp"] == "b4"]
net = load_net(R.RUN2, R.RUN2_SHA)
rows = {"ckpt": [], "b4": []}
for c in conds:
    for who in ("ckpt", "b4"):
        other = "B" if c["seat"] == "A" else "A"
        mine = (MacroController(PolicyMacro(net, MACRO_EVERY, R.EVERY), name="ppo", kind="policy",
                                decision_every=R.EVERY, macro_every=1)
                if who == "ckpt" else make_baseline("b4me"))
        runner = VersusRunner(R.factory_for(c, sc), {c["seat"]: mine, other: make_lurker()},
                              decision_every=R.EVERY, copy_mode="json", threaded=False, clock=lambda: 0.0)
        res = runner.run(R.SEED)
        start = c.get("start") or f"p{c['pair']:02d}{'f' if c['first'] else 'l'}"
        rows[who].append({"id": c["id"], "start": start, "seat": c["seat"],
                          "res": R.result_of(res["outcome"]["reason"], c["seat"]), "frames": res["frames"]})
for who, rs in rows.items():
    cnt = Counter(r["res"] for r in rs)
    print(who, "W/D/L", cnt["win"], cnt["draw"], cnt["loss"], "n", len(rs))
    by = {}
    for r in rs:
        by.setdefault(r["start"], []).append(r["res"])
    nd = sorted(s for s, v in by.items() if "draw" in v)
    print("  starts with a draw:", len(nd), "of", len(by), nd)
    wins = sorted(r["frames"] for r in rs if r["res"] == "win")
    print("  win frames median", wins[len(wins) // 2] if wins else None)
print("runtime s", round(time.perf_counter() - t0, 1))
