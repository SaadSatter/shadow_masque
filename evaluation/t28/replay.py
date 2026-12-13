"""Runner path vs game hook path, scripted baseline on both seats (valid on the scrolling line)."""
from agents import modes
from agents.versus_baseline import make_baseline
from pop.versus import arena_episode
from pop.versus_runner import VersusLimits, VersusRunner, snapshot

FR = 3600
same = diff = 0
rows = []
for seed in range(8):
    res = VersusRunner(lambda: arena_episode(seed),
                       {"A": make_baseline(), "B": make_baseline()},
                       limits=VersusLimits(max_frames=FR), threaded=False).run(seed)
    ep = arena_episode(seed)
    ep.reset(seed)
    a = modes._rival_class()(make_baseline(), "baseline")
    b = modes._rival_class()(make_baseline(), "baseline")
    a.reset(seed)
    b.reset(seed)
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < FR:
        modes.step_ai_seat(ep, a, "A")
        modes.step_ai_seat(ep, b, "B")
        ep.tick()
    ok = res["final_snapshot"] == snapshot(ep)
    same += ok
    diff += not ok
    rows.append((seed, res["outcome"]["reason"], res["frames"], ep.outcome()["frames"], ok))
print(rows)
print("identical", same, "different", diff)
