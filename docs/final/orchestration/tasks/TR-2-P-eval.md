# TR-2-P-eval: Gate 2 on the iteration-2 proposal (evaluation-specialist; #210)

handoff_id: HO-TR-2-P-eval · Review `ml/TR-2-P` 9dfa68c after QA `reports/TR-2-P-qa.md@1a99099` (branch gate/TR-2-P-qa, ACCEPT WITH NOTES N1–N4). Read QA first.

#210 text the repo record abbreviates (orchestrator transcribes Saad's directive for N1):
- Investigate: whether a roaming opponent simply approaches the learner and reinforces reactive combat; whether exploration rewards can be exploited through repetitive movement or repeated sightings; whether increased entropy harms combat competence; whether the intervention improves proactive encounter initiation rather than movement alone.
- Readiness contents (14): recommended intervention and alternatives; evidence; exact reward or training-configuration changes; scratch vs initialise from TR-1; opponent distribution; exact command, seed, worker count, runtime cap; frozen implementation commit; replay logging and storage estimates; exploration and stalemate metrics; combat non-regression criteria; self-play diagnostics; matched comparison against TR-1; candidate-selection rules; independent QA and Evaluation Specialist verdicts.

Assess: whether the lurker evidence supports it as the primary intervention vs the three alternatives; whether the design isolates its effect (self-play 50→30 confound; one seed) and how to interpret; N3 (lurker keeps FOLLOW/STRIKE chase/CLIMB; only the final SEARCH fallback becomes WAIT); validation criteria soundness (proactive initiation metric, combat non-regression, self-play diagnostics, matched TR-1 comparison with a corrected cost per N2 using measured 0.30–0.39 s/game); rollback. Report `reports/TR-2-P-eval.md` on branch `gate/TR-2-P-eval` from 1a99099; commit, push. No training, no H7, no code.
