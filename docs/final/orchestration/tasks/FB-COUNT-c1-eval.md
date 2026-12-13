# FB-COUNT-c1 — Gate 2 Evaluation brief
- Under review: `fix/FB-COUNT-c1` @ 740d365. Read first, at their commits: Bug Fix report @740d365; QA report `gate/FB-COUNT-c1-qa` 938f5c7 (ACCEPT WITH NOTES). Decisions #315–#319.
## Check
1. Fallback reporting only: fallback execution unchanged (one execution per failed decision, `"source": "fallback"` labels intact); `agents/`, `pop/`, `evaluation/`, `tools/`, weights unchanged vs 0de32d6; TR-3 manifest test passes.
2. Counting semantics are correct for evaluation/telemetry use: unique key (match, seat, call|frame) never merges distinct failures (QA N2: frame key on server); both diagnostic reasons preserved in trace/log; `failed_decisions` vs `fallbacks` documented so no consumer or analyst misreads them.
3. All interfaces agree on one failure = 1 (pygame exit message, server summary, server trace, web bridge, versus runner, evaluation counters).
4. No historical evaluation result, threshold or TR-3 REJECT record changes.
Local only: no paid calls, training, H7. Report `docs/final/orchestration/reports/FB-COUNT-c1-eval.md` on `gate/FB-COUNT-c1-eval` from 938f5c7; verdict PASS / PASS-with-notes / FAIL. No merge, no deploy.
