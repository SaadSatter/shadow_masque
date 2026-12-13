# TR3-FINAL: final TR-3 freeze (ml-agent; #293)

Branch `freeze/TR3-final` from `gate/TR3-WIRE-fix-qa` 8fcc8a7; merge `gate/TR3-WIRE-eval` 7234f00 (RC4 control file
846b67a4… and eval results). Merge commits, never force. Read #293 verbatim (DECISION-293-TR3-FREEZE-2026-12-10.md),
reports TR3-WIRE-ml, TR3-WIRE-qa, TR3-WIRE-eval, TR3-WIRE-fix, TR3-WIRE-fix-qa. NO TRAINING, no H7, no --live, no git stash.
1. Manifest pins the RC4 control `evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl` (sha 846b67a4…); verify and record its
   engine commit, policy label, weights sha 254690a8… and evaluation config; thresholds C1–C9 unchanged and NOT provisional;
   remove every provisional/stale marker.
2. C7 wording corrected to match mix_check (episodes per update) without changing what it accepts; show before/after.
3. Kicker as 12th reported, ungated cell for TR-2 and TR-3 under identical conditions with win rate, kick attempts,
   successful kicks, knockdowns, disarms, hearts lost 30f/60f, victim armed; in the manifest before training; no threshold.
4. Training config unchanged (#293.4): mix 15/11/15/14/20/25, redistribution, reward, D6 command (tr3-run-1, 5100 s, 2 workers).
5. The three test narrowings stay exactly as approved (#293.3); no new exemptions.
6. Known limitation documented: malformed results line raises JSONDecodeError, no write, cannot modify existing results.
7. Full suite on the clean committed tree, run when no other suite is running (check load; report load average); must be clean.
Report `reports/TR3-FINAL-ml.md` with: final commit, manifest SHA, exact command, opponent distribution, budget (seconds,
workers, expected updates if derivable, else say so), evaluation criteria table. Push. To QA.
