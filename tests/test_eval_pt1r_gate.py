"""Gate 2 evaluation checks for PT-1R (decisions #240 to #244). Independent of the Tech Lead's
and QA's files. Methodology only: nothing here reads evaluation/heldout/** or changes the
encoder, the trainer or any success criterion.

* The AI path (observation, legal actions, encoder features, action mask, the scripted
  baseline's choices, the whole duel) is byte-identical whether or not the human view is built.
* The display path adds nothing the viewport would not show: records equal the AI observation
  record for every figure the AI sees, nothing identifies a disguised rival, and the figure
  inclusion rule is the same for a guard and a disguised rival (#244 disguise classification).
* No AI-side module imports `pop.display_view` or the renderer; `tools/rl` never names the
  held-out set; the held-out directory is not touched here.
* The clamping counts (#244) are recomputed and the two published figures reconciled.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import random

import pytest

from agents.rl.encoder import Encoder, macro_mask
from agents.versus_baseline import make_baseline
from pop.display_view import display_observation, display_view_around
from pop.versus import observe, arena_episode

ROOT = pathlib.Path(__file__).resolve().parent.parent


def digest(x) -> str:
    return hashlib.sha256(json.dumps(x, sort_keys=True, default=str).encode()).hexdigest()


def place(ep, seat, gx, gy):
    k = ep._duel.rivals[seat].kid
    k.room, k.row, k.col = ep._duel.world.cell_at(gx, gy)


def run(seed: int, human_view: bool, frames: int = 420):
    """Two scripted baselines duel in the arena; rivals start 3 columns apart so figures are
    seen. Returns digests per decision of everything the AI side reads."""
    ep = arena_episode(seed)
    place(ep, "A", 12, 2)
    place(ep, "B", 15, 2)
    ctl = {s: make_baseline() for s in ("A", "B")}
    enc = {s: Encoder() for s in ("A", "B")}
    out = []
    for f in range(frames):
        if f % 6 == 0:
            for s in ("A", "B"):
                obs, legal = ep.observe(s), tuple(ep.legal_actions(s))
                act = ctl[s].decide(obs, legal)
                feats = enc[s].encode(obs, legal)
                out.append((f, s, digest(obs), legal, digest(feats), tuple(macro_mask(obs, legal)), act))
                if act in legal:
                    ep.step(s, act)
        for s in ("A", "B"):
            if human_view:
                display_observation(ep._duel, s)       # the human screen is built each frame
        ep.tick()
    return out, ep._duel.frames, digest(ep._duel.snapshot()) if hasattr(ep._duel, "snapshot") else None


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_ai_path_is_byte_identical_with_the_human_view_on_or_off(seed):
    off, on = run(seed, False), run(seed, True)
    assert len(off[0]) > 100
    assert off == on


def test_display_never_changes_what_the_rng_or_duel_does():
    a, b = arena_episode(7), arena_episode(7)
    for _ in range(300):
        for ep, view in ((a, True), (b, False)):
            ep.release("A")
            ep.release("B")
            ep.tick()
            if view:
                display_observation(ep._duel, "A")
                display_observation(ep._duel, "B")
    assert a._duel.rng.getstate() == b._duel.rng.getstate()
    assert digest(a.observe("A")) == digest(b.observe("A"))


def _sig(f):
    m = f["motion"] or {}
    return (f["kind"], f["posture"], f["stance"], f["armed"], f["facing"], m.get("effect"), m.get("frames"))


def test_display_records_equal_the_ai_records_for_every_figure_the_ai_sees():
    """A disguised B wandering at random: for each figure in the AI observation there is a
    display record at the same world cell with the same visible fields. So the human screen
    shows no extra identity field and masks exactly as the audited AI observation does."""
    compared = 0
    for seed in (1, 2, 3):
        ep = arena_episode(seed)
        d = ep._duel
        rng = random.Random(seed * 7)
        d.guards.clear()
        place(ep, "A", 14, 2)
        for f in range(900):
            if f % 60 == 0 and d.rivals["B"].kid.posture == "standing":
                place(ep, "B", 14 + rng.choice([-4, -3, 3, 4]), 2)
            d.rivals["B"].disguised = True
            legal = ep.legal_actions("B")
            if legal and rng.random() < 0.7:
                ep.step("B", rng.choice(legal))
            else:
                ep.release("B")
            ep.release("A")
            ep.tick()
            d.rivals["B"].disguised = True
            ai, dp = observe(d, "A"), display_observation(d, "A")
            for a in ai["figures"]:
                wa = (ai["view"]["left"] + a["col"], ai["view"]["top"] + a["row"])
                got = [x for x in dp["figures"]
                       if (dp["view"]["left"] + x["col"], dp["view"]["top"] + x["row"]) == wa]
                assert any(_sig(x) == _sig(a) for x in got), (a, got)
                compared += 1
            for x in dp["figures"]:
                assert set(x) == {"kind", "row", "col", "facing", "posture", "stance", "armed", "motion"}
                assert x["kind"] == "guard"            # B is always disguised here
    assert compared > 300


def test_a_guard_and_a_disguised_rival_are_included_by_the_same_rule():
    """Inclusion: the cell or the end of the move is in the viewport. Same for both, so being
    included is no disguise tell. Checked at the edges (col -1 sliver, 0, 10, 11)."""
    ep = arena_episode(3)
    d = ep._duel
    d.guards.clear()
    place(ep, "A", 14, 2)
    for dist in (4, 5, 6):
        place(ep, "B", 14 + dist, 2)
        d.rivals["B"].disguised = True
        shown = len(display_observation(d, "A")["figures"])
        d.rivals["B"].disguised = False
        shown_open = len(display_observation(d, "A")["figures"])
        assert shown == shown_open == (1 if dist <= 5 else 0)


def test_no_ai_side_module_imports_the_human_display_or_the_renderer():
    for sub in ("agents", "tools/rl", "tools/eval", "evaluation"):
        base = ROOT / sub
        if not base.exists():
            continue
        for p in base.rglob("*.py"):
            if "heldout" in p.parts:
                continue
            text = p.read_text()
            for name in ("display_view", "display_observation", "render.", "from render", "import render"):
                assert name not in text, (str(p), name)


def test_training_code_never_names_the_heldout_set():
    for p in (ROOT / "tools" / "rl").rglob("*.py"):
        text = p.read_text().lower()
        # prose may say "H7" (completion.py names it as out of scope); no path, no import.
        assert "heldout" not in text and "h6.json" not in text and "h7.json" not in text, str(p)
        assert "import evaluation" not in text and "from evaluation" not in text, str(p)


def test_clamping_counts_reconcile_the_two_published_figures():
    """QA: 6,900 ordered pairs where either sees / 1,140 one-way, over all 180 cells (walls
    included). TL: 5,196 where A sees B / 916 one-way, over the 168 non-wall cells. Same
    quantity (ab and not ba) on two cell populations; the 6,900 and 5,196 are different
    denominators. Authoritative for play: the non-wall population (a rival cannot stand in a
    wall)."""
    ep = arena_episode(1)
    d = ep._duel
    w = d.world
    out = {}
    for filt in (False, True):
        cells = [(x, y) for y in range(w.height) for x in range(w.width)
                 if w.cell_at(x, y) is not None and (not filt or d.geom.tile(w.cell_at(x, y)) != "#")]
        ab_n = ow = either = 0
        for a in cells:
            for b in cells:
                if a == b:
                    continue
                ab = display_view_around(w, w.cell_at(*a)).contains(w.cell_at(*b))
                ba = display_view_around(w, w.cell_at(*b)).contains(w.cell_at(*a))
                ab_n += ab
                ow += ab and not ba
                either += ab or ba
        out[filt] = (len(cells), ab_n, ow, either)
    assert out[False] == (180, 5760, 1140, 6900)
    assert out[True] == (168, 5196, 916, 6112)
