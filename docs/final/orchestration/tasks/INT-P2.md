# INT-P2 — integrate guard combat + spk4 onto experiment/scroll (Tech Lead)
Inputs: gate/PT-7-p2-qa2 @ c86474b; origin/experiment/scroll @ a7f34ff. Branch int/P2-on-scroll from origin/experiment/scroll; merge origin/gate/PT-7-p2-qa2 --no-ff (no rewrite).
Resolve only mechanical conflicts: VERSUS_REPIN → pin to the commit whose pop/versus.py equals the merged file, history kept; regenerate M3 goldens/outcome hashes only if the combined engine changes them (old values kept). Any non-mechanical conflict: stop and report.
Confirm guard combat, pickup-breaks-disguise, PT-7 p1, PT-6, PT-5, PT-4 all present; locked files and agents/rl/** identical to 9b551c8. Full suite once with uv on a clean tree (expect 0 failed now that INT-76 fixed the r2 diff test); counts separated.
Commit reports/INT-P2-tech-lead.md with consumed line; push.
