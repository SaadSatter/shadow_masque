"""QA: print the key structure of the regenerated derived files and compare games with the committed file.

    python3 probe_formats.py REGEN_DIR COMMITTED_DIR
"""
import json
import sys

regen, committed = sys.argv[1], sys.argv[2]
g = json.load(open(f"{regen}/sd1_games.json"))
c = json.load(open(f"{committed}/sd1_games.json"))
print("top keys", list(g))
ga, gb = g["games"], c["games"]
print(len(ga), len(gb))


def strip(x):
    return {k: v for k, v in x.items() if k not in ("seconds", "wall")}


diff = [x["id"] for x, y in zip(ga, gb) if strip(x) != strip(y)]
print("games differing from committed:", len(diff), diff[:5])
print("game keys", list(ga[0]))
p = json.load(open(f"{regen}/sd1_picks.json"))
print(type(p).__name__, list(p)[:3] if isinstance(p, dict) else p[:1])
