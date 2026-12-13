"""Item 2: the kick bot sends only WAIT or an action in its own legal list, KICK only in a flip, THROW only armed.
Independent of QA's probe: all 5 legacy opponents, 32 combos each, 2 seeds; also counts the runner's own
invalid / replaced / stale input counters for the kicker's seat."""
import copy
import json
from collections import Counter

from agents.modes import make_controller
from evaluation.tr3_act_eval import LEGACY, combos, make, play

res = Counter()
for o in ("tr2", "spk4", "b4", "dis", "lurk"):
    for seed in (10_000, 10_001):
        for (p, seat, first) in combos():
            kb = make("baseline-kick-v1")
            orig = kb.decide

            def spy(obs, legal, orig=orig):
                a = orig(obs, legal)
                res["decisions"] += 1
                if a != "WAIT" and a not in legal:
                    res["illegal"] += 1
                if a == "KICK":
                    res["kick_sent"] += 1
                    m = obs["me"].get("motion") or {}
                    res["kick_not_in_flip"] += m.get("effect") not in ("flipped", "jumped")
                    res["kick_not_listed"] += "KICK" not in legal
                if a == "THROW":
                    res["throw_sent"] += 1
                    res["throw_unarmed"] += not obs["me"]["armed"]
                    res["throw_not_listed"] += "THROW" not in legal
                return a
            kb.decide = spy
            g = play(kb, make(LEGACY[o]), p, seat, first, seed)
            res["games"] += 1
            oc = json.loads(g["outcome"])
            res["invalid_inputs_kicker"] += oc["invalid_inputs"][seat]
            res["replaced_inputs_kicker"] += oc["replaced_inputs"][seat]
            res["fallbacks"] += sum(g["fallbacks"].values())
            res["aborted"] += g["status"].startswith("aborted")
print(json.dumps(dict(res)))
