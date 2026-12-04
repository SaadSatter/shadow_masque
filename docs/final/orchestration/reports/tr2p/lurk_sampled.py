"""TR-2-P read-only check 2: TR-1 checkpoint sampled at T=1.0 (no training) vs the lurker, 2 seeds, 80 dev conditions."""
import sys
import time
import warnings
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sd1_replay as R  # noqa: E402
from agents.macros import MacroController  # noqa: E402
from agents.rl.policy import MACRO_EVERY, PolicyMacro, load_net  # noqa: E402
from agents.rl.sampling import SeededSampler  # noqa: E402
from agents.versus_baseline import VersusBaseline  # noqa: E402
from pop.versus_runner import VersusRunner  # noqa: E402


class Lurker(VersusBaseline):
    def choose(self, obs, legal, status):
        out = super().choose(obs, legal, status)
        if isinstance(out, tuple) and out[0] == "SEARCH":
            return "WAIT"
        return out


warnings.simplefilter("ignore")
t0 = time.perf_counter()
conds, sc = R.plan()
conds = [c for c in conds if c["opp"] == "b4"]
net = load_net(R.RUN2, R.RUN2_SHA)
res_by = []
for seed in (50000, 50001):
    for c in conds:
        other = "B" if c["seat"] == "A" else "A"
        pol = PolicyMacro(net, MACRO_EVERY, R.EVERY, sampler=SeededSampler(1.0, c["seat"]))
        runner = VersusRunner(R.factory_for(c, sc),
                              {c["seat"]: MacroController(pol, name="ppo", kind="policy", decision_every=R.EVERY, macro_every=1),
                               other: MacroController(Lurker(6), name="lurker", kind="scripted", decision_every=6)},
                              decision_every=R.EVERY, copy_mode="json", threaded=False, clock=lambda: 0.0)
        res = runner.run(seed)
        res_by.append((seed, c["id"], R.result_of(res["outcome"]["reason"], c["seat"]), res["frames"]))
cnt = Counter(r[2] for r in res_by)
print("sampled T=1 vs lurker W/D/L", cnt["win"], cnt["draw"], cnt["loss"], "n", len(res_by))
per = {}
for _, cid, r, _f in res_by:
    per.setdefault(cid, []).append(r)
nfound = sum(1 for v in per.values() if "win" in v or "loss" in v)
print("conditions with at least one decisive replicate:", nfound, "of", len(per))
w = sorted(f for _, _, r, f in res_by if r == "win")
print("win frames median", w[len(w) // 2] if w else None)
print("runtime s", round(time.perf_counter() - t0, 1))
