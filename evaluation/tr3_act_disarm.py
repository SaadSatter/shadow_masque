"""Does KickMeter see disarms? Staged: the rival holds a drawn sword, the kicker flips and kicks it (R-V10: one
randrange(4) roll). Counts engine truth (sword state of the victim) against the meter, over many seeds."""
import json

from agents.rl.tr3 import KickMeter, metered_episode_factory
from pop import arena
from pop.versus import VersusEpisode


def one(seed, body=3):
    meter = KickMeter()
    starts = {"A": (2, 0, 1, +1), "B": (2, 0, 1 + body, -1)}
    factory = metered_episode_factory(lambda: VersusEpisode(arena.situation("A"), starts, seed, guard_posts={}), meter)
    ep = factory()
    ep.step("B", "DRAW")
    for _ in range(30):
        ep.tick()
    armed = ep._duel.rivals["B"].sword == "drawn"
    ep.step("A", "JUMP_RIGHT")
    for _ in range(80):
        m = ep._duel.motion("A")
        if m and m["effect"] == "flipped" and m["frame"] == 8:
            break
        ep.tick()
    kicked = False
    if "KICK" in ep.legal_actions("A"):
        ep.step("A", "KICK")
        kicked = True
    downed = False
    for _ in range(20):
        ep.tick()
        downed = downed or bool(ep._duel.rivals["B"].knocked_down)
    return {"armed": armed, "kicked": kicked, "downed": downed, "dropped": ep._duel.rivals["B"].sword != "drawn",
            "meter_disarms_by_kick": meter.counts["A"]["disarms_by_kick"], "meter_knockdowns": meter.counts["A"]["kick_knockdowns"]}


rows = [one(s) for s in range(200)]
sel = [r for r in rows if r["armed"] and r["kicked"] and r["downed"]]
print(json.dumps({"seeds": len(rows), "armed_and_kicked_and_downed": len(sel),
                  "engine_dropped": sum(r["dropped"] for r in sel),
                  "meter_disarms_by_kick": sum(r["meter_disarms_by_kick"] for r in sel),
                  "meter_knockdowns": sum(r["meter_knockdowns"] for r in sel),
                  "agree_each_game": all(r["dropped"] == bool(r["meter_disarms_by_kick"]) for r in sel)}))
