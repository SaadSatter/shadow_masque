# TR3-ACT-r1: combine TR3-ACT and TR3-KICKBOT, wire the kicker into the pool, clean suite (ml-agent; #291, #292)

Continue `ml/TR3-ACT` from b50bf5f; merge `task/TR3-KICKBOT` cea972c (merge commit, never force-push). Read
`reports/TR3-ACT-ml.md` @ b50bf5f, `reports/TR3-KICKBOT-tech-lead.md` @ cea972c, #292 verbatim
(`DECISION-292-TR3-2026-12-09.md` @ main). No training, no H7, no --live.
1. Point `resolve_kick_opponent()` at the real factory; add baseline-kick-v1 to the TR-3 opponent kinds.
2. Mix (#292.2): kicker 20, snapshot 25, the four scripted reduced proportionally from 20/15/20/20 to sum 55
   (state the exact integers and rounding); keep pre-snapshot redistribution behaviour. Training-only; never H7.
3. Reward unchanged: knockdown 0, no shaping (#292.3). Add logging/eval counters for kick attempts, successful
   kicks, knockdowns, disarms and subsequent damage, kept separate from reward.
4. Narrow exactly two existing tests (#292.1): test_pt_dk_qa::test_dk3_no_controller_macro_or_baseline_can_emit_kick
   and test_pt7_p2_guard_hearts::test_tr2_locked_pipeline_is_byte_identical_to_the_base — allow only
   agents/kick_bot.py and agents/rl/tr3.py by exact path; keep the TR-2 8-macro, file, checkpoint and observation
   checks. No globs or future-agent exemptions.
5. The 3 other failures (test_eval_suite heldout claim; 2 test_qa_T08_probes ledger): reproduce and confirm the
   cause with evidence (clean vs dirty tree, base commit) BEFORE any test change; change none if environmental.
6. Full suite on the clean committed tree (every shard line, non-empty shards). Report `reports/TR3-ACT-r1-ml.md` (to QA).
