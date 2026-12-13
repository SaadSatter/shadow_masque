"""The written selection rule for H7 and validation batch (b) on the 30 x 6 world, as code
(PROTOCOL.md section 3.2, committed before this file existed), plus the eight ledge tuning scenarios
(tag `tn|`, decision #176) and the pool counts.

    python3 tools/eval/h7_rule.py              # prints counts and set relations ONLY

THIS FILE GENERATES NO REAL START WHEN RUN WITHOUT `--write-sealed` (T41-fix3: T42's one sealing
run, which refuses to overwrite; no test calls it). `main` prints the inputs, the pool and its size. The
function `generate` is the rule (tags `h7|` then `v7|`); it is exercised in tests on a synthetic
world only. `real_generate` feeds it the real inputs and is called by nothing in this repository:
the Evaluation Specialist runs it once, after the rule commit, writes the files and seals them
(proposal section 5.3). No start may be kept or dropped for how a controller plays it: the rule
reads the world map and lists of used cells and posts, never a policy, a baseline, a checkpoint or
a run log.

Coordinates. A *world cell* is `(col, row)` on the 30 x 6 grid (`pop.window.build_world`). A room
cell is `(room, row, col)`. A guard post is `(row, c0, c1)` in world columns; the engine's own post
is the room-local `(room, row, (c0, c1))`, so a span is legal only if every cell is in one room.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from evaluation import SCHEMA_VERSION, spec  # noqa: E402
from evaluation.t28prepdist import reach_counts as R  # noqa: E402

DISTRIBUTION = ROOT / "evaluation" / "t28prepdist" / "train_distribution.json"
SEP_COLS = 9              # decision #165: minimum rival separation at the start
GUARD_KEEPOUT = 5         # decision #165: sight 4 plus margin 1, from either rival (same or adjacent row)
GUARD_SEP = 9             # guard 2 at least this many columns from guard 1's span
SPAN_WIDTHS = (2, 3, 4)
MIDDLE = 15               # facing is +1 left of column 15, else -1 (toward the middle of 30)


class RuleError(RuntimeError):
    """The rule cannot be satisfied. It fails; it never adjusts (PROTOCOL.md 3.2, step 6)."""


def h(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------- inputs
def training_cells() -> set[tuple[int, int]]:
    pairs = json.loads(DISTRIBUTION.read_text())["pairs"]
    return {R.wc(*s[:3]) for p in pairs for s in p["starts"]}


def new_training_cells() -> set[tuple[int, int]]:
    """The 12 ledge cells the T28-prep distribution adds to the old ground cells."""
    return training_cells() - R.src["training"]


def old_posts() -> set[tuple[int, int, int]]:
    """Default, tuning-scenario and H6 posts (world columns), before the ledge scenarios."""
    return set(R.P)


def used_cells() -> set[tuple[int, int]]:
    """U: tuning starts, default starts, tuning scenarios, H6 (mapped), the 12 new training cells,
    and every rival cell of the ledge tuning scenarios."""
    return R.U_old | training_cells() | _scenario_cells()


def used_posts() -> set[tuple[int, int, int]]:
    """P: old posts plus the guard posts of the ledge tuning scenarios."""
    return old_posts() | _scenario_posts()


def keepout_s2() -> set[tuple[int, int]]:
    """Decision #175 (S2): the cells one column either way, on the same world row, of any
    training cell. Kept out of H7 and validation batch (b)."""
    return {(x + d, y) for (x, y) in training_cells() for d in (-1, 1)}


def pool() -> list[tuple[int, int]]:
    """Rival cell candidates for H7 and batch (b): a floor cell by `evaluation.spec._floor_ok`,
    strongly connected to the trunk with no jump, not in U, not in the S2 keep-out."""
    u, ko = used_cells(), keepout_s2()
    return sorted(c for c in R.floor if c in R.TRUNK["nojump"] and c not in u and c not in ko)


def pool_by_stratum() -> dict[str, int]:
    out = {"upper": 0, "mid": 0, "ground": 0}
    for c in pool():
        out[R.strat(c)] += 1
    return out


# ---------------------------------------------------------------------------- the rule itself
def gap_to_span(x: int, c0: int, c1: int) -> int:
    return 0 if c0 <= x <= c1 else min(abs(x - c0), abs(x - c1))


def post_candidates(floor: dict, posts: set) -> list[tuple[int, int, int]]:
    """Spans of 2 to 4 floor cells on one world row with every cell in ONE room, whose tuple
    is not in `posts`. `floor` maps a world cell to its (room, row, col)."""
    out = []
    width = max(x for x, _ in floor) + 1
    height = max(y for _, y in floor) + 1
    for y in range(height):
        for x in range(width):
            for w in SPAN_WIDTHS:
                cells = [(x + i, y) for i in range(w)]
                if not all(c in floor for c in cells):
                    continue
                if len({floor[c][0] for c in cells}) != 1:
                    continue
                if (y, x, x + w - 1) not in posts:
                    out.append((y, x, x + w - 1))
    return out


def _next_start(floor, taken, posts, spans, tag, k, cands):
    a = next((c for c in cands if c not in taken), None)
    if a is None:
        raise RuleError(f"{tag}{k}: no rival cell left")
    taken.add(a)
    b = next((c for c in cands if c not in taken and abs(c[0] - a[0]) >= SEP_COLS), None)
    if b is None:
        raise RuleError(f"{tag}{k}: no seat B cell {SEP_COLS} columns from {a}")
    taken.add(b)

    def usable(span):
        row, c0, c1 = span
        if span in posts or any(c0 <= c[0] <= c1 and c[1] == row for c in (a, b)):
            return False
        return all(abs(c[1] - row) > 1 or gap_to_span(c[0], c0, c1) >= GUARD_KEEPOUT for c in (a, b))

    order = sorted((s for s in spans if usable(s)), key=lambda s: h(f"{tag}|post|{s[0]}|{s[1]}|{s[2]}"))
    if not order:
        raise RuleError(f"{tag}{k}: no guard span left")
    g1 = order[0]
    g2 = next((s for s in order[1:] if max(s[1], g1[1]) - min(s[2], g1[2]) >= GUARD_SEP), None)
    if g2 is None:
        raise RuleError(f"{tag}{k}: no second guard span {GUARD_SEP} columns from {g1}")
    posts.update((g1, g2))
    face = lambda s: +1 if int(h(f"{tag}|face|{s[0]}|{s[1]}|{s[2]}")[:2], 16) % 2 == 0 else -1  # noqa: E731
    return {"id": f"{tag}{k}", "cells": (a, b), "posts": (g1, g2),
            "facing": tuple(+1 if c[0] < MIDDLE else -1 for c in (a, b)),
            "guard_facing": (face(g1), face(g2))}


def generate(floor: dict, used: set, posts: set, n_h7: int = 8, n_b: int = 8,
             pool_cells: list | None = None) -> dict:
    """The rule. H7 FIRST, from the full candidate list; then batch (b) from what is left (it
    excludes every cell and post H7 took). Tags `h7|` and `v7|`. Pure: no I/O, no clock.

    `pool_cells` is the candidate list (the real call passes `pool()`); when None, every floor
    cell not in `used` is a candidate (synthetic tests). Fails (RuleError), never adjusts.
    Hash strings: `h7|cell|<col>|<row>`, `v7|cell|...`, `h7|post|<row>|<c0>|<c1>`, `v7|post|...`,
    `h7|face|...`, `v7|face|...`."""
    posts = set(posts)
    base = [c for c in (sorted(floor) if pool_cells is None else pool_cells) if c not in used]
    spans = post_candidates(floor, set())
    taken: set = set()
    out = {}
    for tag, n in (("h7", n_h7), ("v7", n_b)):
        cands = sorted(base, key=lambda c: h(f"{tag}|cell|{c[0]}|{c[1]}"))
        out[tag] = [_next_start(floor, taken, posts, spans, tag, k, cands) for k in range(1, n + 1)]
    return out


def real_generate() -> dict:
    """NOT CALLED by anything here. The Evaluation Specialist's one run, after the rule commit."""
    return generate(R.floor, used_cells(), used_posts(), 8, 8, pool_cells=pool())


# ---------------------------------------------------------------------------- ledge scenarios
KINDS = (("D1L", "disguise", (2, 3), 1800), ("B2L", "blend", (3, 4), 1200),
         ("I3L", "identify", (1,), 1200), ("F5L", "fight", (2, 3), 1800))
DEFINITIONS = {
    "disguise": "Success if the agent kills a guard and picks up the disguise when no other player "
                "is on screen. (Decision #9; 'on screen' = the other rival within 4 columns and "
                "1 row, decision #168.) Ledge variant.",
    "blend": "Blend if another guard doesn't notice it or keeps low suspicion. (Decision #9.) "
             "Ledge variant.",
    "identify": "Identify if the agent can distinguish between player guard and real guard. "
                "(Decision #9.) Ledge variant.",
    "fight": "Fight or retreat if it wins a duel against a player or guard. (Decision #9.) "
             "Ledge variant."}
_cache: dict = {}


def _room_tuple(c, facing):
    r, row, col = R.floor[c]
    return [r, row, col, facing]


def author_ledge_scenarios() -> dict:
    """Eight scenario starts, two per kind, by the `tn|` rule (decision #176). Subject cells and
    the other rival's cell (except the I3 decoy) are the 12 new training ledge cells; guards are
    new one-room spans on the subject's floor. Seat A is the subject. Deterministic."""
    if "ledge" in _cache:
        return json.loads(json.dumps(_cache["ledge"]))
    new = sorted(new_training_cells())
    forbidden = R.U_old | training_cells()
    posts = set(old_posts())
    scenarios, used_subject = [], set()
    for sid, kind, widths, frames in KINDS:
        starts = []
        for i, tag in enumerate("ab"):
            key = f"{sid}{tag}"
            made = None
            for subj in sorted(new, key=lambda c: h(f"tn|subj|{key}|{c[0]}|{c[1]}")):
                if subj in used_subject:
                    continue
                try:
                    room = R.floor[subj][0]
                    row = subj[1]
                    same_floor = lambda c: R.floor[c][0] == room and c[1] == row  # noqa: E731
                    decoy = None
                    if kind == "identify":
                        decoy = next(c for c in sorted((c for c in R.floor if same_floor(c) and c not in forbidden
                                                         and 2 <= abs(c[0] - subj[0]) <= 3),
                                                        key=lambda c: h(f"tn|decoy|{key}|{c[0]}|{c[1]}")))
                        other = decoy
                    else:
                        other = next(c for c in sorted(new, key=lambda c: h(f"tn|other|{key}|{c[0]}|{c[1]}"))
                                     if R.floor[c][0] != room and abs(c[0] - subj[0]) >= SEP_COLS)
                    spans = []
                    for w in widths:
                        for x in range(30):
                            cells = [(x + j, row) for j in range(w)]
                            if not all(c in R.floor and same_floor(c) for c in cells):
                                continue
                            span = (row, x, x + w - 1)
                            gap = gap_to_span(subj[0], x, x + w - 1)
                            if span in posts or any(c in cells for c in (subj, other)) or not 2 <= gap <= 5:
                                continue
                            if decoy is not None and (x + w - 1 < subj[0]) == (decoy[0] < subj[0]):
                                continue                         # the decoy stands on the other side
                            spans.append(span)
                    spans.sort(key=lambda s: h(f"tn|post|{key}|{s[0]}|{s[1]}|{s[2]}"))
                    if not spans:
                        raise RuleError(f"{key}: no guard span for the ledge scenario")
                    gspan = spans[0]
                    posts.add(gspan)
                    side = +1 if gspan[1] > subj[0] else -1
                    gface = +1 if int(h(f"tn|face|{key}|{gspan[1]}")[:2], 16) % 2 == 0 else -1
                    rooms = {s: R.floor[c][0] for s, c in (("A", subj), ("B", other))}
                    guard_name = f"{key.lower()}-guard"
                    starts.append({
                        "id": key,
                        "rivals": {"A": _room_tuple(subj, side),
                                   "B": _room_tuple(other, +1 if other[0] < MIDDLE else -1)},
                        "hearts": {"A": 3, "B": 3},
                        "disguised": {"A": kind == "blend", "B": kind == "identify"},
                        "guards": {guard_name: [rooms["A"], R.floor[subj][1], [R.floor[(gspan[1], row)][2],
                                                                   R.floor[(gspan[2], row)][2]], gface]},
                        "other_controller": "decoy" if kind == "identify" else "wait"})
                except (RuleError, StopIteration):
                    continue                  # this cell has no room for the pieces: next cell
                used_subject.add(subj)
                made = True
                break
            if not made:
                raise RuleError(f"{key}: no ledge cell can host this scenario")
        item = {"id": sid, "name": kind.capitalize() + " (ledge)", "kind": kind,
                "definition": DEFINITIONS[kind], "duration_frames": frames, "params": {},
                "starts": starts}
        if kind == "fight":
            item["params"] = {"win_against": "either"}
        scenarios.append(item)
    out = {"schema": SCHEMA_VERSION + "/scenarios", "split": "tuning",
           "rule": "tools/eval/h7_rule.py author_ledge_scenarios (tag tn|), T28-prep decision #176",
           "scenarios": scenarios}
    _cache["ledge"] = out
    return json.loads(json.dumps(out))


def _ledge_starts():
    return [st for sc in author_ledge_scenarios()["scenarios"] for st in sc["starts"]]


def _scenario_cells() -> set[tuple[int, int]]:
    return {R.wc(*r[:3]) for st in _ledge_starts() for r in st["rivals"].values()}


def _scenario_posts() -> set[tuple[int, int, int]]:
    out = set()
    for st in _ledge_starts():
        for room, row, (c0, c1), _ in st["guards"].values():
            out.add((R.wc(room, row, c0)[1], R.wc(room, row, c0)[0], R.wc(room, row, c1)[0]))
    return out


# ---------------------------------------------------------------------------- the seal format
HELDOUT = ROOT / "evaluation" / "heldout"
DEFAULT_H7 = HELDOUT / "H7.json"                      # the paths tools/eval/run_h7.py reads
DEFAULT_MANIFEST = HELDOUT / "H7.manifest.json"
DEFAULT_BATCH_B = ROOT / "evaluation" / "scenarios" / "validation_b.json"
DUEL_FRAMES = 3600                                    # decision #5: the 5-minute duel limit
_FILES = {"h7": ("H7", "heldout", "H7 held-out duel starts (selection rule PROTOCOL.md 3.2)"),
          "v7": ("V7", "tuning", "Validation batch (b) duel starts (selection rule PROTOCOL.md 3.2)")}


def _room_post(floor: dict, post: tuple[int, int, int], face: int) -> list:
    """World post (row, c0, c1) to the engine's [room, row, [c0, c1], facing]."""
    row, c0, c1 = post
    (r0, w0, k0), (r1, _, k1) = floor[(c0, row)], floor[(c1, row)]
    if r0 != r1:
        raise RuleError(f"post {post} crosses a room boundary")
    return [r0, w0, [k0, k1], face]


def to_scenario_file(starts: list[dict], tag: str, floor: dict | None = None) -> dict:
    """Turn one `generate` list (`out["h7"]` or `out["v7"]`) into a scenario-schema dict: one
    `duel` scenario of 8 starts, hearts 3, no disguise, `other_controller` unset (both seats are
    the controllers under test), guards named `<tag><k>-g1` and `-g2`. H7 is split `heldout`;
    batch (b) is `tuning` (validation, like tuning_ledge.json). Strata are not stored: the CLI
    derives them from the rival rows (room row 2 for both = ground, else ledge). Pure."""
    floor = R.floor if floor is None else floor
    sid, split, name = _FILES[tag]
    if len(starts) != 8:
        raise RuleError(f"{tag}: need 8 starts, got {len(starts)}")
    out = []
    for k, s in enumerate(starts, 1):
        out.append({
            "id": f"{sid}-{k}",
            "rivals": {seat: [*floor[c], f] for seat, c, f in zip("AB", s["cells"], s["facing"])},
            "hearts": {"A": 3, "B": 3}, "disguised": {"A": False, "B": False},
            "guards": {f"{s['id']}-g{j}": _room_post(floor, p, gf)
                       for j, (p, gf) in enumerate(zip(s["posts"], s["guard_facing"]), 1)}})
    return {"schema": SCHEMA_VERSION + "/scenarios", "split": split,
            "scenarios": [{"id": sid, "name": name, "kind": "duel", "duration_frames": DUEL_FRAMES,
                           "params": {}, "definition": f"{name}. Outcome only: win, draw or loss by "
                           "controller slot, with seats swapped. FROZEN once sealed.",
                           "starts": out}]}


def _bytes(raw: dict) -> bytes:
    return (json.dumps(raw, indent=1) + "\n").encode("utf-8")


def write_sealed(gen: dict, *, h7_path=DEFAULT_H7, manifest_path=DEFAULT_MANIFEST,
                 batch_b_path=DEFAULT_BATCH_B, floor: dict | None = None) -> list[Path]:
    """Write H7, `H7.manifest.json` ({file, sha256 of the raw bytes}) and batch (b) from a
    `generate` output. Refuses, writing nothing, if any of the three paths exists: a sealed set
    is never overwritten. TESTED ONLY ON A TEMP DIR WITH SYNTHETIC INPUT; the real call is T42's."""
    h7_path, manifest_path, batch_b_path = Path(h7_path), Path(manifest_path), Path(batch_b_path)
    taken = [p for p in (h7_path, manifest_path, batch_b_path) if p.exists()]
    if taken:
        raise RuleError(f"refusing to overwrite sealed files: {[str(p) for p in taken]}")
    h7_raw = _bytes(to_scenario_file(gen["h7"], "h7", floor))
    b_raw = _bytes(to_scenario_file(gen["v7"], "v7", floor))
    manifest = (json.dumps({"file": h7_path.name, "sha256": hashlib.sha256(h7_raw).hexdigest()}) + "\n")
    for p in (h7_path, manifest_path, batch_b_path):
        p.parent.mkdir(parents=True, exist_ok=True)
    h7_path.write_bytes(h7_raw)
    manifest_path.write_text(manifest)
    batch_b_path.write_bytes(b_raw)
    return [h7_path, manifest_path, batch_b_path]


def build_parser():
    import argparse
    p = argparse.ArgumentParser(description="H7 selection rule: counts, or (T42 only) --write-sealed")
    p.add_argument("--write-sealed", action="store_true",
                   help="generate H7 and batch (b) with the rule and write them with the manifest "
                        "at the default paths. THE EVALUATION SPECIALIST'S ONE RUN (T42); refuses "
                        "if any file exists; never used in tests")
    return p


# ---------------------------------------------------------------------------- counts only
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.write_sealed:
        for p in write_sealed(real_generate()):
            print("wrote", p)
        return 0
    pl = pool()
    left = [c for c in pl if c[0] <= 10]
    right = [c for c in pl if c[0] >= 19]
    print("world 30 x 6 | walkable floor cells (evaluation.spec._floor_ok):", len(R.floor))
    print("used cells U:", len(used_cells()), "| used posts P:", len(used_posts()),
          "| new training cells:", len(new_training_cells()))
    print("S2 keep-out cells:", len(keepout_s2()))
    print("pool (floor, strong with no jump, not in U, outside S2):", len(pl), pool_by_stratum())
    print("disjoint 9-column pairs guaranteed (col <= 10 against col >= 19):", min(len(left), len(right)),
          "| needed: 16 (H7 8, batch (b) 8)")
    print("no H7 or validation start was generated, ordered or written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
