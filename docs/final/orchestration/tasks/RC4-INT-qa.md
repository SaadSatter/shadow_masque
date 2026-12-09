# RC4-INT-qa: Gate 1 on the integrated RC4 build (qa)

Verify `gate/RC4-INT-eval-fix` @ 14fd665 = `int/RC4-on-scroll` 56f6712 + harness rename ac708a3, from
experiment/scroll 1d2583d. Read first: `reports/RC4-INT-tech-lead.md` @ 56f6712, `reports/RC4-INT-eval-fix.md` @ 14fd665,
Gate 3 rows (RC4-DK, RC4-THROW) at the end of REVIEW_LOG @ main. Branch `gate/RC4-INT-qa`.
1. Each conflict resolution keeps both changes correctly (rule map R-V10/R-V11/R-V49/R-V55; display_view `_motion`;
   versus_view throw index + dive-kick drawing); auto-merged pop/versus.py, play.py, web/bridge.py behave as each
   gated branch did (re-run each line's QA and eval tests).
2. Interactions between the two changes: a throw during/after a dive kick, a kick killing in the epilogue
   (epilogue display for a kill that is not a throw), knockdown protection, guards; online server end-of-match.
3. VERSUS_REPIN 888172a correct; TR-3 freeze tests and TR-2 locked pipeline unchanged; TR-2 hash 254690a8….
4. Observation/legal/wire unchanged vs 1d2583d except as gated; no display key leaks.
5. Full suite on the clean committed tree, every shard line (check shard lists are non-empty).
6. Smoke the server and play.py headless/dummy if feasible. Report `reports/RC4-INT-qa.md` (to Gate 3).
