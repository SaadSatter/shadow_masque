"""T28-prep Step C (evaluation-specialist review): independent checks on the Step B branch.

Read-only: nothing here trains, generates or seals anything. Each test is an independent
re-derivation of a claim in `reports/T28-prep-tech-lead.md` / `proposals/T28-prep-final.md`.
"""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from evaluation import manifest, monitors as M
from pop import arena
from pop.versus import Duel
from pop.window import build_world
from tools.rl import env

ROOT = Path(__file__).resolve().parents[1]


def _cells_of_starts(starts):
    out = set()
    for st in starts:
        for r in st.rivals.values():
            out.add(tuple(r[:3]))
    return out


def test_figure_sight_parity_on_every_cell_of_every_room():
    """Step B's own parity test samples rooms 1, 2, 4, 6; this one covers all of them."""
    world = build_world(arena.LINKS)
    cells = [(r, row, c) for r in arena.ROOMS for row in range(3) for c in range(10)]
    duel = Duel.__new__(Duel)
    duel.world = world
    for a in cells:
        duel.rivals = {"A": SimpleNamespace(kid=SimpleNamespace(cell=a))}
        for b in cells:
            assert M.figure_visible(a, b) == duel.sees_figure("A", b), (a, b)


def test_training_cells_and_h6_cells_are_disjoint_by_an_independent_read():
    held = manifest.load_heldout()                      # hash-checked
    h6 = set()
    for sc in held.values():
        h6 |= _cells_of_starts(sc.starts)
    train = {tuple(s[:3]) for pair in env.TRAIN_STARTS for s in pair}
    assert h6 and train and not (h6 & train)


def test_every_distinct_train_combo_is_covered_by_the_final_check_plan():
    """final_check plays COMBOS (8 old pairs) then the distinct TRAIN_COMBOS of pairs >= 8."""
    old = {(p, s, f) for (p, s, f) in env.COMBOS}
    new = {c for c in env.TRAIN_COMBOS if c[0] >= len(env.TUNING_STARTS)}
    assert len(old) == 32 and len(new) == 32
    assert old | new == set(env.TRAIN_COMBOS) and len(set(env.TRAIN_COMBOS)) == 64


def test_distribution_file_is_the_only_evaluation_path_the_trainer_reads():
    p = env.DISTRIBUTION_PATH.resolve()
    assert p.parent == (ROOT / "evaluation" / "t28prepdist").resolve()
    assert not any(part in str(p).lower() for part in ("heldout", "h6", "h7", "validation"))


def test_heldout_hash_and_ledger_unchanged():
    import hashlib
    h = hashlib.sha256((ROOT / "evaluation" / "heldout" / "H6.json").read_bytes()).hexdigest()
    assert h == "d013152a84aed5d6ddf189a306e1dfa66f8b178a68dde2f6d5039684e82a5266"
    ledger = (ROOT / "evaluation" / "heldout" / "ledger.jsonl").read_text().strip().splitlines()
    assert len(ledger) == 1


def test_ledge_scenarios_share_no_cell_or_guard_cell_with_h6():
    held = manifest.load_heldout()
    h6 = set()
    for sc in held.values():
        for st in sc.starts:
            h6 |= _cells_of_starts([st])
            for g in st.guards.values():
                room, row, (lo, hi), _ = g
                h6 |= {(room, row, c) for c in range(lo, hi + 1)}
    data = json.loads((ROOT / "evaluation" / "scenarios" / "tuning_ledge.json").read_text())
    ledge = set()
    for sc in data["scenarios"]:
        for st in sc["starts"]:
            ledge |= {tuple(v[:3]) for v in st["rivals"].values()}
            for g in st["guards"].values():
                room, row, (lo, hi), _ = g
                ledge |= {(room, row, c) for c in range(lo, hi + 1)}
    assert ledge and not (ledge & h6), sorted(ledge & h6)
