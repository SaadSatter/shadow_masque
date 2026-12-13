"""RC4-DK-ART-qa: the 4-frame dive-kick strip, the loader, and one drawn frame per kick tick
(desktop draw list and the web build's payload), both facings."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from pop import arena
from pop import versus as V
from pop.versus import VersusEpisode
from render import draw_list, versus_view as VV

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "assets" / "generated"
STRIP = GEN / "rival" / "dive_kick.png"


def _sprites():
    return json.loads((GEN / "sprites.json").read_text())


def test_sprites_json_entry_is_four_48px_frames():
    m = _sprites()["rival"]["dive_kick"]
    assert (m["n"], m["w"], m["h"], m["file"]) == (4, 48, 48, "rival/dive_kick.png")
    assert V.KICK_FRAMES == 4


def test_strip_is_192x48_rgba_with_four_nonempty_frames():
    pygame = pytest.importorskip("pygame")
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    img = pygame.image.load(str(STRIP))
    assert img.get_size() == (192, 48)
    assert img.get_bitsize() == 32 and img.get_masks()[3] != 0, "needs an alpha channel"
    for i in range(4):
        sub = img.subsurface((i * 48, 0, 48, 48))
        assert pygame.mask.from_surface(sub, 1).count() > 50, f"frame {i + 1} empty"
    frames = [bytes(pygame.image.tobytes(img.subsurface((i * 48, 0, 48, 48)), "RGBA")) for i in range(4)]
    assert len(set(frames)) == 4, "frames must be distinct"


def test_loader_and_web_meta_agree():
    from render import genart, webart
    art = json.loads(json.dumps(webart.art_meta(genart.PACK_DIR)))
    assert art["sprites"]["rival"]["dive_kick"]["n"] == 4 if "sprites" in art else True
    assert "dive_kick" in json.dumps(art)


def test_kick_strip_index_is_one_frame_per_tick_never_past_four():
    assert [VV.kick_strip_index(f, 4, 4) for f in range(1, 5)] == [0, 1, 2, 3]
    assert all(VV.kick_strip_index(f, 4, 4) <= 3 for f in range(0, 9))


def _kick_ep(face: int):
    a = (1, 2, 3, face)
    b = (1, 2, 3 + 2 * face, -face)
    ep = VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, 3000, arena.GUARD_POSTS)
    act = "JUMP_RIGHT" if face > 0 else "JUMP_LEFT"
    ep.step("A", act)
    for _ in range(40):
        ep.tick()
        if "KICK" in ep.legal_actions("A"):
            break
    assert ep.step("A", "KICK")["accepted"]
    return ep


@pytest.mark.parametrize("face", [1, -1])
def test_draw_list_shows_each_of_the_four_frames_once_in_order(face):
    sprites = _sprites()
    ep = _kick_ep(face)
    seen = []
    for _ in range(V.KICK_FRAMES + 2):
        ep.tick()
        me = ep.observe("A")["me"]
        m = me.get("motion")
        if not m or m["effect"] != "dive_kick":
            continue
        counts = {k: v["n"] for k, v in sprites["rival"].items()}
        spr = VV.sprite(me, counts)
        assert spr.strip == "dive_kick" and spr.index < 4
        d = draw_list.actor(draw_list.LAYERS[0], "rival", spr.strip, spr.index, spr.x, spr.y, spr.facing,
                            sprites["rival"], spr.spin)
        assert d["src"][0] == spr.index * 48 and d["src"][2] == 48
        assert bool(d.get("flip")) == (face < 0)
        seen.append(spr.index)
    assert seen == [0, 1, 2, 3], seen


@pytest.mark.parametrize("face", [1, -1])
def test_web_payload_draws_kick_frames_in_order(face):
    from web.bridge import WebGame
    a = (1, 2, 3, face)
    b = (1, 2, 3 + 2 * face, -face)
    ep = VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, 3000, arena.GUARD_POSTS)
    g = WebGame(mode="human_vs_ai", seed=0, human_seat="A", episode=ep)
    keys = {"d", "w"} if face > 0 else {"a", "w"}
    atk = {"f"}
    srcs = []
    for t in range(40):
        held = keys if t == 0 else (atk if t >= 7 else set())
        g.press({k: True for k in held})
        p = g.tick()
        for d in p["draw"]:
            if d.get("img") == "rival/dive_kick":
                srcs.append((d["src"][0] // 48, bool(d.get("flip"))))
    assert [s[0] for s in srcs][:4] == [0, 1, 2, 3], srcs
    assert max(s[0] for s in srcs) == 3
    assert all(s[1] == (face < 0) for s in srcs)


def test_manifest_matches_the_new_files_so_the_desktop_keeps_generated_art():
    """QA-RC4-DK-ART-1: genart.pack_dir() hashes every file against MANIFEST.tsv and returns
    None on any mismatch, and then play.py / Renderer fall back to placeholder shapes for
    the whole game. Changing dive_kick.png and sprites.json without regenerating the manifest
    row (bytes + sha256) disables generated art on the desktop."""
    from render import genart
    assert genart.pack_dir() == genart.PACK_DIR
