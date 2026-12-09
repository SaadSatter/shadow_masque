import hashlib, json, sys
from pop import arena
from pop.versus import VersusEpisode

def paths(x, p=""):
    out = set()
    if isinstance(x, dict):
        for k, v in x.items():
            out |= {p + "/" + str(k)} | paths(v, p + "/" + str(k))
    elif isinstance(x, list) and x and isinstance(x[0], dict):
        for v in x:
            out |= paths(v, p + "[]")
    return out

allp, legal = set(), set()
n = 0
for jump in ("stand", "run"):
    for press in (7, 9, 11):
        for att, d, ac, dc, fa in (("A", "RIGHT", (1, 2, 1), (1, 2, 5), 1), ("B", "LEFT", (3, 2, 8), (3, 2, 4), -1)):
            dfn = "B" if att == "A" else "A"
            ep = VersusEpisode(arena.situation("A"), {att: (*ac, fa), dfn: (*dc, -fa)}, 0, 3600, arena.GUARD_POSTS)
            ep.reset(1)
            for f in range(40):
                if jump == "stand" and f == 0: ep.step(att, "JUMP_" + d)
                if jump == "run" and f == 0: ep.step(att, d)
                if jump == "run" and f == 4: ep.step(att, "RUN_JUMP_" + d)
                mo = ep.observe(att)["me"]["motion"]
                if mo and mo["frame"] >= press and "KICK" in ep.legal_actions(att) and f < 30:
                    ep.step(att, "KICK")
                for s in ("A", "B"):
                    allp |= paths(ep.observe(s))
                    legal |= set(ep.legal_actions(s))
                    n += 1
                ep.tick()
print(n, len(allp), hashlib.sha256(json.dumps(sorted(allp)).encode()).hexdigest()[:16], sorted(legal))
print("flip" in " ".join(allp), [p for p in allp if "flip" in p or "kick" in p.lower() or "take_off" in p])
