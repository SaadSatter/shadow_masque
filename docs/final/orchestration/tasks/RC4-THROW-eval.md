# RC4-THROW-eval: Gate 2 on throw release 4 and the display epilogue (evaluation-specialist; #289, #290)

Evaluate `task/RC4-THROW-r1` @ bde708a vs base 25f7f06 (server forfeit fix QA-THROW-1 runs in parallel
as RC4-THROW-fix; out of your scope). Read first: `reports/RC4-THROW-r1-tech-lead.md` @ bde708a,
`reports/RC4-THROW-qa.md` @ 7cc6edf. Branch `gate/RC4-THROW-eval`. No training, no H7, no --live.
1. Knowledge boundary: display_observation gains display-only keys (epilogue, impacts, died_at,
   death_age); confirm none reach any seat's AI observation, encoder input, legal actions or wire
   seat_view during play, and that the post-terminal epilogue exposes nothing a seat should not see.
2. Targeted throw scenarios where throws actually happen (QA saw TR-2 issue 0 throws on dev starts):
   short and cross-room, fatal and non-fatal, thrower TR-2 / spk1–spk4 / baselines and as targets;
   base vs branch, seat-swapped, several seeds; counts of throws, hits, dodges and outcomes.
3. TR-2 weights hash 254690a8… verified; TR-2 loads, runs, no fallbacks; standard tuning set (not H7)
   outcome deltas.
4. What TR-3 must learn here; anything TR-2 needs before TR-3.
Report `reports/RC4-THROW-eval.md` on your branch (handoff to Gate 3).
