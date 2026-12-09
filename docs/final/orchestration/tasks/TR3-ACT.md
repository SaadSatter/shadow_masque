# TR3-ACT: THROW and KICK macros for TR-3 (ml-agent; decision #291, CQ-1)

Branch `ml/TR3-ACT` from `d312a56` (gate/RC4-INT-qa: RC4 rules on experiment/scroll 1d2583d). Read #289,
#290-RC4, #291 @ main; `reports/RC4-THROW-eval.md` @ 6ac22f3 and `reports/RC4-DK-eval.md` @ a0806b3 (macro gap);
the TR-3 freeze/run spec (ml/TR3-D6, freeze aa745eb, TR3-RUNSPEC). Failing tests first. No training, no H7, no --live.
1. Add THROW and KICK macros: legality from the engine's legal list only (THROW needs a held sword; KICK only
   mid-flip per R-V10, never from a vertical hop); expansion to the same per-frame inputs a human uses; masking.
2. Encoder/observation features the policy needs to use them (e.g. own flip phase, sword held, target distance)
   derived only from the seat's own observation; no hidden information. Version the encoder; TR-2 keeps its
   8-macro vocabulary and encoder byte-identical and still loads (locked weights 254690a8…, legacy tests pass).
3. Opponent pool: add the kicking opponent (from TR3-KICKBOT, tech-lead, parallel) as a training-only opponent,
   never in H7; state its proportion and why (proposal; Saad confirms numbers).
4. List exactly what the TR-3 freeze (aa745eb), D6 command, criteria protocol and manifest need rebuilt.
Full suite on the clean committed tree. Report `reports/TR3-ACT-ml.md` (to QA; Gate 2 applies).
