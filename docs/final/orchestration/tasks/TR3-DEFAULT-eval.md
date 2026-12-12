# TR3-DEFAULT — Gate 2 Evaluation brief

- Under review: `task/TR3-DEFAULT` @ `0de32d6`. Read first, at their commits:
  - Tech Lead report `docs/final/orchestration/reports/TR3-DEFAULT-tech-lead.md` @ 0de32d6;
  - QA report `docs/final/orchestration/reports/TR3-DEFAULT-qa.md` @ `gate/TR3-DEFAULT-qa` fe6d197 (ACCEPT WITH NOTES).
- Decisions: #300/#302 (TR-3 ships by documented exception, failed C1 146/256 vs ≥148 and C5 186 vs ≤71 at gate/TR3-EVAL f511ea5; never describe as passing), #306, #314, #315, #316. #317's double-count repair is a separate task (FB-COUNT-c1); out of scope here.

## Check
1. Shipped default rival is byte-identical to evaluated TR-3: sha256 `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`; inference path unchanged (`agents/rl/tr3.py` untouched); observation/action interface unchanged; no hidden information added to TR-3's input.
2. TR-2 (`254690a8…`) stays immutable and selectable; historical TR-2 evaluation invariants and frozen results unchanged.
3. Fallback (#315): a TR-3 inference error is labelled `"source": "fallback"` in the versus runner, the fallback executes once, play recovers; evaluation harnesses do not go through `sm_playtest._tr3_rival` and their figures are unaffected.
4. Determinism: same seed + actions → identical trace with TR-3 default.
5. Documentation wording on the branch never claims TR-3 passed.
Local checks only. No paid calls, no training, no held-out (H7) runs (#312 C Hold).

Commit your report `docs/final/orchestration/reports/TR3-DEFAULT-eval.md` on `gate/TR3-DEFAULT-eval` from 0de32d6 and push. Verdict PASS / PASS-with-notes / FAIL. No merge, no deploy.
