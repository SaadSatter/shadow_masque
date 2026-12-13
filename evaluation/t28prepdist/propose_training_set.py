"""Proposal generator for the T28-prep TRAINING start distribution (Step A, decision #169).

Builds the proposed training pairs by a written, hash-ordered rule with the tag `tr|` (a tag that
H7 `h7|` and validation `v7|` never use), from the 30 x 6 world and the used-cell lists only. It
reads no policy, baseline result, checkpoint or run log, and it does NOT generate, order or seal
any H7 or validation start: it only counts what is left for them.
Run from the repository root: python3 evaluation/t28prepdist/propose_training_set.py
Writes evaluation/t28prepdist/train_distribution.json (a proposal, not wired into the trainer).
"""
import hashlib
import json
import sys

sys.path.insert(0, ".")
from evaluation.t28prepdist import reach_counts as R  # noqa: E402
from tools.rl.env import TUNING_STARTS  # noqa: E402

H = lambda s: hashlib.sha256(s.encode("ascii")).hexdigest()  # noqa: E731
LEDGE = ("upper", "mid")                      # room rows 0 and 1: a floor above the room's bottom walk
SIGHT_KEEPOUT = 5                             # sight 4 plus margin 1 (decision #165, as for guards)
SEP = 9                                       # decision #165: the H7 rival separation, reused

# default guard posts, world coordinates (row, c0, c1)
DEFAULT_POSTS = {R.post_t(g) for g in R.arena.GUARD_POSTS.values()}


def in_default_guard_sight(cell):
    x, y = cell
    for (row, c0, c1) in DEFAULT_POSTS:
        if y == row and (c0 - SIGHT_KEEPOUT <= x <= c1 + SIGHT_KEEPOUT):
            return True
    return False


def eligible_ledge():
    out = []
    for c in R.floor:
        if R.strat(c) in LEDGE and c not in R.U_old and R.classify("nojump", c) == "strong" \
                and not in_default_guard_sight(c):
            out.append(c)
    return out


def room_of(c):
    return R.floor[c][0]


def build():
    elig = eligible_ledge()
    chosen = []                                # 2 per room: one upper, one mid
    for room in sorted(R.arena.ROOMS):
        for s in LEDGE:
            pool = sorted((c for c in elig if room_of(c) == room and R.strat(c) == s),
                          key=lambda c: H(f"tr|cell|{c[0]}|{c[1]}"))
            chosen.append(pool[0])
    # ledge-ledge pairs (4), greedily in hash order; partner: other room, >= SEP columns apart
    order = sorted(chosen, key=lambda c: H(f"tr|pair|{c[0]}|{c[1]}"))
    left, ll = list(order), []
    while len(ll) < 4:
        a = left.pop(0)
        b = next(c for c in left if room_of(c) != room_of(a) and abs(c[0] - a[0]) >= SEP)
        left.remove(b)
        ll.append((a, b))
    # ground-ledge pairs (4): the four left over, each with an existing training ground cell
    ground = sorted({R.wc(*s[:3]) for pair in TUNING_STARTS for s in pair},
                    key=lambda c: H(f"tr|ground|{c[0]}|{c[1]}"))
    gl, used = [], set()
    for a in left:
        g = next(c for c in ground if c not in used and room_of(c) != room_of(a)
                 and abs(c[0] - a[0]) >= SEP)
        used.add(g)
        gl.append((g, a))
    return ll, gl


def facing(c):
    return +1 if int(H(f"tr|face|{c[0]}|{c[1]}")[0], 16) % 2 == 0 else -1


def room_tuple(c, f=None):
    r, row, col = R.floor[c]
    return [r, row, col, f if f is not None else facing(c)]


def old_facing(cell):
    for pair in TUNING_STARTS:
        for s in pair:
            if R.wc(*s[:3]) == cell:
                return s[3]
    raise KeyError(cell)


if __name__ == "__main__":
    elig = eligible_ledge()
    print("eligible new ledge cells (floor, upper/mid, strong, not in U_old, out of default guard sight):",
          len(elig), {s: sum(1 for c in elig if R.strat(c) == s) for s in LEDGE})
    ll, gl = build()
    pairs = []
    for i, (a, b) in enumerate(ll):
        pairs.append({"id": f"tr-LL{i+1}", "kind": "ledge-ledge", "weight": 2,
                      "starts": [room_tuple(a), room_tuple(b)]})
    for i, (g, a) in enumerate(gl):
        pairs.append({"id": f"tr-GL{i+1}", "kind": "ground-ledge", "weight": 2,
                      "starts": [room_tuple(g, old_facing(g)), room_tuple(a)]})
    for i, (a, b) in enumerate(TUNING_STARTS):
        pairs.append({"id": f"tr-GG{i+1}", "kind": "ground-ground", "weight": 1,
                      "starts": [list(a), list(b)]})
    new_cells = {R.wc(*p["starts"][k][:3]) for p in pairs if p["kind"] != "ground-ground" for k in (0, 1)} \
        - {R.wc(*s[:3]) for pair in TUNING_STARTS for s in pair}
    print("new ledge cells:", len(new_cells), "| pairs:", len(pairs))
    for p in pairs:
        a, b = (R.wc(*p["starts"][0][:3]), R.wc(*p["starts"][1][:3]))
        print(f"  {p['id']:8} {p['kind']:13} w={p['weight']} A={p['starts'][0]} B={p['starts'][1]}"
              f" sep={abs(a[0]-b[0])} strata={R.strat(a)}/{R.strat(b)}")
    json.dump({"schema": "shadow-masque/t28prep-train-distribution/1",
               "rule": "evaluation/t28prepdist/propose_training_set.py (tag tr|)",
               "pairs": pairs}, open("evaluation/t28prepdist/train_distribution.json", "w"), indent=1)
    print("wrote evaluation/t28prepdist/train_distribution.json")
