# RC4-THROW: killing-throw display and throw release timing (tech-lead; decisions #288, #289)

Branch `task/RC4-THROW` from experiment/scroll `25f7f06`. Consume `reports/RC4-TRIAGE-tech-lead.md`
@ e831ad4 (task/RC4-TRIAGE) and decisions #288–#289 @ main. Failing tests first. Do not touch
`../sm-play-rc4` or servers on 8000, 8765, 8452, 8471–8473.

1. Rule (R-V08): `THROW_RELEASE` 3 → 4, ONLY if frame 4 of the throw art is the forward arm swing.
   Verify against the strip first and state the evidence; if 4 does not match, stop and report
   (do not pick another number). Rule-map row update, failing test first, re-pin affected
   timing/digest tests only where they directly contradict #289 (list each, #264.6).
2. Display, gameplay frozen: after `terminal`, keep producing frames (start 8 ticks, long enough
   for sword flight, impact and the full death animation). The epilogue must not change outcome,
   hearts, trace hashes or anything a seat's observation/legal actions contain during play.
   Online (server/match.py, web) and local play.py alike.
3. Display: drawn heart loss and the loser's death pose happen when the drawn sword visibly
   reaches the rival; the victory overlay appears only after the death animation completes.
4. Tests: short-distance and cross-room throws, fatal and non-fatal; interactions with spikes,
   gates, walls, guards and downed opponents. Keep TR-2 weights and legacy bots (spk1–spk4)
   untouched; report how the release change alters their behaviour (scratch measurement).
5. Update RULE_SOURCE_MAP and affected docs (VERSUS_SPEC/GDD throw text).
Report `reports/RC4-THROW-tech-lead.md` on your branch (handoff to QA; Gate 2 applies).
