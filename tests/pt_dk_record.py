"""PT-DK-qa: record a human-input dive kick through play.py's real window loop.

Not a test (no test_ prefix). Usage, from the project folder:

    uv run --extra play python tests/pt_dk_record.py OUT_DIR

Runs `play.py ARENA --versus` (generated art, scale 3, SDL dummy driver) with pygame's key
state scripted as a person would hold it (see SCRIPT), saves every frame as a PNG with the
held keys written under the picture, then assembles OUT_DIR/dive_kick.gif (12 fps, the
game's tick rate) with Pillow if it is importable. Output stays outside git.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import test_pt_dk_qa as T  # noqa: E402

# frame -> keys held from that frame on (seat A, WASD set). Rival B stands 2 cells ahead.
SCRIPT = {0: {"d", "w"}, 1: set(), 8: {"f"}, 12: set()}
LABEL = {0: "D+W held: standing flip right", 1: "keys released", 8: "F pressed in the air: dive kick",
         12: "keys released"}


def main(out: str) -> int:
    import pygame
    outdir = Path(out)
    outdir.mkdir(parents=True, exist_ok=True)
    state = {"keys": set(), "caption": ""}
    names = sorted(SCRIPT)

    def on_frame(n, surf):
        for k in names:
            if k <= n:
                state["keys"], state["caption"] = SCRIPT[k], LABEL[k]
        if n > 30:
            return
        img = surf.copy()
        font = pygame.font.Font(None, 22)
        text = "frame %02d  held: %s  | %s" % (n, "+".join(sorted(x.upper() for x in state["keys"])) or "-",
                                              state["caption"])
        img.blit(font.render(text, True, (255, 255, 120)), (110, 8))
        pygame.image.save(img, str(outdir / ("f%02d.png" % n)))

    ep = T.drive_play(SCRIPT, lambda: T.episode(2, 4), on_frame=on_frame,
                      extra=("--scale", "3", "--art", "generated"))
    kicks = [(f, s, a) for f, s, a in ep.log if a == "KICK"]
    print("KICK in the engine log:", kicks, "| B knocked down at some point:",
          ep._duel.rivals["B"].knocked_down)
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not importable here: frames only (assemble elsewhere)")
        return 0
    frames = [Image.open(p) for p in sorted(outdir.glob("f*.png"))]
    frames[0].save(outdir / "dive_kick.gif", save_all=True, append_images=frames[1:],
                   duration=83, loop=0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
