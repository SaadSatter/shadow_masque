"""PT-7-p1-eval hidden-information and determinism probe (development conditions only; no held-out, no training).

For each of the 80 development conditions it plays two scripted bots against each other (the weapon bot named
on the command line at the TR-2 seat, baseline-4-spk1 opposite), records for BOTH seats the structure of every
observation (the set of key paths, never values) and every legal-action tuple, plus the final state hash, and
plays each condition twice to compare the hashes. Run it on two checkouts and compare the printed digest.

    python -m evaluation.pt7_p1_probe [--weapon wpns3]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys

from evaluation import tr2_eval as T
from pop.versus_runner import VersusLimits, VersusRunner


class Recorder:
    def __init__(self, inner, sink):
        self._inner, self._sink = inner, sink

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def decide(self, observation, legal):
        self._sink["paths"].update(_paths(observation))
        self._sink["legal"].add(tuple(legal))
        self._sink["n"] += 1
        return self._inner.decide(observation, legal)


def _paths(o, pre=""):
    out = set()
    if isinstance(o, dict):
        for k, v in o.items():
            out.add(f"{pre}/{k}")
            out |= _paths(v, f"{pre}/{k}")
    elif isinstance(o, (list, tuple)):
        for v in o:
            out |= _paths(v, pre + "[]")
    return out


def play(c, mk_a, mk_b, sink):
    seat, other = c.seat, ("B" if c.seat == "A" else "A")
    r = VersusRunner(T._factory(c), {seat: Recorder(mk_a(), sink), other: Recorder(mk_b(), sink)},
                     decision_every=T.EVERY, limits=VersusLimits(), copy_mode="json", threaded=False,
                     clock=lambda: 0.0).run(T.GREEDY_SEED)
    return r["final_snapshot_sha256"], r["outcome"]["reason"], r["runner_terminal"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--weapon", default="wpns3")
    ns = ap.parse_args(argv)
    from evaluation.pt7_p1_eval import bot_table, install_counters
    install_counters()                       # the counting wrappers need their (unused here) counters
    tab = bot_table()
    mk_a, mk_b = tab[ns.weapon][2], tab["b4s1"][2]
    sink = {"paths": set(), "legal": set(), "n": 0}
    hashes, nondet, aborted = [], 0, 0
    for c in T.conditions():
        h1, reason, term = play(c, mk_a, mk_b, sink)
        h2, _, _ = play(c, mk_a, mk_b, {"paths": set(), "legal": set(), "n": 0})
        nondet += h1 != h2
        aborted += term is not None
        hashes.append(h1)
    digest = hashlib.sha256(json.dumps(sorted(sink["paths"])).encode()).hexdigest()
    vocab = hashlib.sha256(json.dumps(sorted({a for t in sink["legal"] for a in t})).encode()).hexdigest()
    print(json.dumps({"weapon": ns.weapon, "conditions": len(hashes), "decisions": sink["n"],
                      "key_paths": len(sink["paths"]), "legal_tuples": len(sink["legal"]),
                      "key_path_digest": digest[:16], "legal_vocab_digest": vocab[:16], "nondeterministic_pairs": nondet, "aborted": aborted,
                      "final_state_digest": hashlib.sha256("".join(hashes).encode()).hexdigest()[:16]}))
    print("legal tuples:", *sorted(" ".join(t) for t in sink["legal"]), sep="\n  ")
    print("legal vocabulary:", sorted({a for t in sink["legal"] for a in t}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
