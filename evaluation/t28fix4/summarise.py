"""Wilson 95% intervals and trace-identity checks for the fix4_*.json files (run from evaluation/t28fix4)."""
import json
import math


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / 2 / n) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)


def load(v, k):
    return json.load(open(f"evaluation/t28fix4/fix4_{v}_{k}.json"))


for v in ["s5", "shipped", "m0"]:
    d = load(v, "base_rand")
    print(v, "base_rand wins", d["wins"], "of", d["episodes"], wilson(d["wins"], d["episodes"]), "frames", d["mean_frames"])
for k in ["mirror", "base_rand"]:
    print(k, "shipped trace == s5 trace (first-seed final-state hashes):",
          load("shipped", k)["sha_first_seed"] == load("s5", k)["sha_first_seed"],
          "| m0 == s5:", load("m0", k)["sha_first_seed"] == load("s5", k)["sha_first_seed"])
