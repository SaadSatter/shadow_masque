# RC4-DK-ART-qa: Gate 1 on the 4-frame dive-kick strip (#290-RC4.3)

- Commit to verify: `art/RC4-DK-ART` @ `769f5bc` (base `experiment/scroll` @ `f3fe8e1`).
- Implementer: the orchestrator placed art Saad accepted on 2026-12-12 (no worker report;
  the change summary is this brief and the commit). Spec: `docs/final/RC4_DK_ART_SPEC.md`.
- Changed: `assets/generated/rival/dive_kick.png` (192x48, 4 frames), `assets/generated/sprites.json`
  (`rival.dive_kick` n 6 -> 4, anchor unchanged), `docs/final/ART_PROVENANCE.md` (new row),
  new `tools/art/rc4_dk_compose.py`. No engine, interface or code change. Gate 2 not required
  (art only; no AI, observation, action or replay change).

Verify, and report each as met / not met with evidence:
1. The strip is 192x48 RGBA, 4 non-empty 48x48 frames, and matches the sprites.json entry; the
   loader accepts it and `render/versus_view.py` draws one frame per kick tick (KICK_FRAMES = 4)
   with no code change and no index past frame 4.
2. Frames are drawn in the desktop build (`--placeholder` not required for generated art) and in
   the web build during a dive kick, both facings (left is the mirrored strip). Capture one render
   of each kick tick.
3. Full suite `uv run --all-extras pytest -q` at 769f5bc, real result line; compare with the base.
4. No original-art or level data committed; provenance row present.
Do not judge the look (Saad accepted it). Commit your report to `gate/RC4-DK-ART-qa` as
`docs/final/orchestration/reports/RC4-DK-ART-qa.md`.
