"""SD-1: is a WAIT lock a deterministic fixed point? Hash the policy's input vector at every pick.

    python docs/final/orchestration/reports/sd1/sd1_fixedpoint.py OUT.json

For two games (a WAIT lock and a BLEND/turn loop) records, per pick, the SHA-256 of the 251-feature vector
and the greedy choice, then reports how many distinct vectors the policy saw after frame 300. If one vector
maps to one choice repeatedly, the lock is a fixed point of the greedy policy (same input, same argmax).
"""
import hashlib
import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sd1_replay as R  # noqa: E402


class HashNet(R.RecNet):
    log = []

    def act(self, x, mask):
        a = super().act(x, mask)
        HashNet.log.append((R.MACRO_SLOTS[a], hashlib.sha256(json.dumps(x).encode()).hexdigest()[:12], list(mask)))
        return a


def main(out):
    warnings.simplefilter("ignore")
    base = R.load_net(R.RUN2, R.RUN2_SHA)
    conds, sc = R.plan()
    res_all = {}
    for cid in ("T:p11l:A:b4", "T:p04f:A:b4", "S:p00f:A:self"):
        HashNet.log = []
        orig = R.RecNet
        R.RecNet = HashNet
        try:
            c = next(x for x in conds if x["id"] == cid)
            res, pols, ctrls, samples = R.play(c, sc, base)
        finally:
            R.RecNet = orig
        log = HashNet.log[100:]                   # after the first ~600 frames
        distinct = {}
        for a, h, m in log:
            distinct.setdefault(h, set()).add(a)
        res_all[cid] = {"frames": res["frames"], "picks_after_pick_100": len(log), "distinct_input_vectors": len(distinct),
                        "choices_per_vector": {h: sorted(v) for h, v in distinct.items()},
                        "one_choice_per_vector": all(len(v) == 1 for v in distinct.values())}
        print(cid, res_all[cid]["picks_after_pick_100"], "picks,", res_all[cid]["distinct_input_vectors"], "distinct vectors;",
              "each vector -> one choice:", res_all[cid]["one_choice_per_vector"], flush=True)
    Path(sys.argv[1]).write_text(json.dumps(res_all, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
