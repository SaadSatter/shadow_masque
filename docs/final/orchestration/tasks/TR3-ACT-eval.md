# TR3-ACT-eval: Gate 2 on TR-3 vocabulary, encoder, kicking bot and mix (evaluation-specialist; #291, #292.4)

Evaluate `ml/TR3-ACT` @ 371df95 (QA: gate/TR3-ACT-qa @ 8220292 ACCEPT WITH NOTES). Read reports TR3-ACT-ml @ b50bf5f,
TR3-KICKBOT @ cea972c, TR3-ACT-r1 @ 371df95, TR3-ACT-qa @ 8220292 and #292 verbatim (DECISION-292-TR3-2026-12-09.md).
Branch `gate/TR3-ACT-eval`. No training, no H7, no --live.
1. #292.4: explicit early, MIDDLE and late flip-cancellation kicks (standing and running), for the kick bot and for a
   TR-3 seat. Investigate why the kick bot produced no middle-flip kicks in duels (cadence, planner, legality) and
   report the cause; do not redesign the bot.
2. Kicker uses only legal actions and its own observation (independent probe, not QA's).
3. Kick bot vs TR-2, spk4, baseline-4, disguise, lurk: win/loss/draw rates ALONGSIDE kick attempts, successful kicks,
   knockdowns, disarms, damage after a kick (KickMeter; review its 60-frame window and recommend), seat-swapped,
   several starts/seeds. Counts and rates with intervals where samples are random.
4. TR-2 unchanged (hash, identical outcomes vs d312a56 on the standard set) and every legacy opponent's behaviour
   identical vs d312a56 (spk1–spk4, baseline-4, disguise, lurk).
5. TR-3 encoder/vocab knowledge boundary: no hidden information in the 12 new features or masks.
Report `reports/TR3-ACT-eval.md` (to Gate 3).
