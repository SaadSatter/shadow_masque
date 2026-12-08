"""PT-7-p2-eval hidden-information and determinism probe (development conditions only; no held-out, no training).

For each of the 80 development conditions it plays a scripted weapon bot (seat of the TR-2 condition) against
baseline-4-spk1, records for BOTH seats the set of observation key paths (never values), every legal-action tuple
and the final state hash, and plays each condition twice to compare hashes. Run it for the engine at 8babd41
(`--variant base`) and the candidate (`--variant none`) and compare the printed digests: guard hearts, stagger and
walk-back state must not add a single key path or legal action.

    python -m evaluation.pt7_p2_probe [--weapon wpns4] [--variant none|base]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys

sys.argv.insert(1, "run")                   # evaluation.pt7_p2_eval installs `--variant V` on import when argv[1] == 'run'
import evaluation.pt7_p2_eval as E2   # noqa: E402
del sys.argv[1]


from evaluation import pt7_p1_probe as P1   # noqa: E402
from evaluation import tr2_eval as T         # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--weapon", default="wpns4")
    ap.add_argument("--dump")
    ap.add_argument("--variant", choices=E2.VARIANTS, default="none")
    ns = ap.parse_args(argv)
    import pop.versus as V
    tab = E2.bot_table()
    mk_a, mk_b = tab[ns.weapon][2], tab["b4s1"][2]
    sink = {"paths": set(), "legal": set(), "n": 0}
    hashes, nondet, aborted = [], 0, 0
    for c in T.conditions():
        h1, reason, term = P1.play(c, mk_a, mk_b, sink)
        h2, _, _ = P1.play(c, mk_a, mk_b, {"paths": set(), "legal": set(), "n": 0})
        nondet += h1 != h2
        aborted += term is not None
        hashes.append(h1)
    if ns.dump:
        json.dump({"paths": sorted(sink["paths"]), "legal": sorted(" ".join(t) for t in sink["legal"])}, open(ns.dump, "w"))
    digest = hashlib.sha256(json.dumps(sorted(sink["paths"])).encode()).hexdigest()
    vocab = hashlib.sha256(json.dumps(sorted({a for t in sink["legal"] for a in t})).encode()).hexdigest()
    print(json.dumps({"weapon": ns.weapon, "variant": ns.variant, "guard_hearts_attr": hasattr(V.Duel, "_hit_guard"),
                      "conditions": len(hashes), "decisions": sink["n"], "key_paths": len(sink["paths"]),
                      "legal_tuples": len(sink["legal"]), "key_path_digest": digest[:16],
                      "legal_vocab_digest": vocab[:16], "nondeterministic_pairs": nondet, "aborted": aborted,
                      "final_state_digest": hashlib.sha256("".join(hashes).encode()).hexdigest()[:16]}))
    print("legal vocabulary:", sorted({a for t in sink["legal"] for a in t}))
    print("key paths mentioning heart/stagger/displaced:",
          sorted(p for p in sink["paths"] if any(w in p.lower() for w in ("heart", "stagger", "displaced"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
