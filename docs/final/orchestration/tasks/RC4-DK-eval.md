# RC4-DK-eval: Gate 2 on the diagonal dive kick (evaluation-specialist; #289, #290.5)

Evaluate `task/RC4-DK-r1` @ e1c061e against base 25f7f06. Read first: `reports/RC4-DK-r1-tech-lead.md`
@ e1c061e and `reports/RC4-DK-qa.md` @ d64250a (gate/RC4-DK-qa, ACCEPT WITH NOTES), #289–#290 verbatim
in `PLAYTEST-RC4-2026-12-08.md` @ main. Branch `gate/RC4-DK-eval`. No training, no H7, no --live.
1. Saad (#290.5): the 60-seed comparison is NOT sufficient because no KICK was played. Build targeted
   scenarios where dive kicks actually happen: (a) a scripted attacker that flip-kicks at early, mid and
   late presses (standing and running) against TR-2, spk4 and baseline-disguise as defenders; (b) TR-2
   and each bot as the attacker in start states where a flip+KICK is legal and useful — measure how often
   each actually chooses KICK (TR-2 greedy and sampled) and the outcome; (c) kicks near spikes, gates,
   walls, guards and downed opponents. Base vs branch, seat-swapped, fixed seeds; report counts.
2. Observation and legal-action set unchanged for every seat; TR-2 weights hash 254690a8… verified;
   TR-2 still loads and runs without fallbacks on the branch.
3. Any change in TR-2/bot outcomes beyond the kick scenarios on the standard tuning set (not H7).
4. State whether TR-2 needs anything before TR-3 and what TR-3 must learn here.
Report `reports/RC4-DK-eval.md` on your branch (handoff to Gate 3).
