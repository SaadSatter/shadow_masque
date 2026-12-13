# RC4-DK: dive-kick art spec (PixelLab strip, for the orchestrator to generate)

Decisions #288 and #289 (Saad, 2026-12-08): new art for a genuine diagonal dive kick; credits
approved. The code slot is `render/versus_view.py` `DIVE_KICK_STRIP = "dive_kick"` (file
`assets/generated/rival/dive_kick.png`, entry `rival.dive_kick` in `assets/generated/sprites.json`).
A strip with `n == 4` is drawn one frame per kick tick with no code change. The current 6-frame
strip stays in the slot until then (frames 1 to 4 of it are shown, in order).

| Item | Value |
| --- | --- |
| Frames | 4, one per kick tick (`KICK_FRAMES = 4`); tick 1 and 2 are the wind-up, 3 and 4 are the active (hit) frames |
| Frame size | 48 x 48 px per frame, strip 192 x 48 (same cell as every rival strip) |
| Anchor | `type: "feet"`, `x: 23`, `y: 37` (feet point of the body's centre line, as `stand`, `throw`, `sweep`); the engine places this point on a straight line from the flip's last drawn pose to the landing cell's feet |
| Facing | right (the build flips it for left) |
| Style | the existing 32 px player (character `200624a1-3d6e-4098-b4a6-781eb38a7312`), same palette and outline; no sword in the strip (the kick is a body attack; a held sword, if drawn, stays low and behind) |

Per-frame pose (body moves down and to the right along the dive; the strip itself holds no
translation, the engine supplies it):

1. Tuck out of the flip: knees drawn up, torso pitched forward about 45 degrees, kicking leg bent
   and starting to extend down and forward, arms out for balance. Reads as the end of a somersault.
2. Extending: torso pitched forward and down about 30 degrees, kicking leg (front leg) half
   extended down and forward along the dive line, trailing leg bent behind.
3. Full dive kick (active): kicking leg fully extended straight down and forward at about 35 to 45
   degrees below horizontal, foot toes forward, trailing leg bent behind, torso leaning back
   slightly over the leg, arms out. The foot is the rightmost, lowest point of the sprite.
4. Impact and landing (active): kicking foot at its lowest, knee slightly bent absorbing, torso
   upright to leaning forward, trailing foot touching down; the last frame is close to a low crouch so
   the next idle pose follows without a snap.

Not wanted: a horizontal "roundhouse" leg, a standing or ground-level kick, any frame with the leg
only out to the side, or a frame identical to the stand pose.

The engine unwinds the flip's turn over the first two ticks (the body arrives upside down from the
flip), so frame 1 may be drawn rotated by up to about 150 degrees; keep frame 1 symmetric enough to
look right rotated.
