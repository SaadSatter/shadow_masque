# SWEEP-FACE: a low stance blocks a sweep only when facing the sweeper

Branch: task/SWEEP-FACE (from origin/main). Gates: QA, Evaluation Specialist, orchestrator.
Decision #347 (DECISIONS-2026-12-17.md). Saad, verbatim: "Okay So direction should matter"

## Change
- `pop/versus.py` `Duel._contacts`, sweep branch: the low-stance block requires
  `facing_me` (as the lunge block does). Airborne still avoids from any direction.
  Knocked-down protection unchanged. Applies to rivals and guards as defenders.
- `docs/RULE_SOURCE_MAP.md`: amend R-V11, label `design`, locator Saad #347.
- Failing tests first: low stance facing the sweeper blocks; low stance with back
  to the sweeper is swept (knockdown, disarm roll as today); airborne from behind
  still avoids; same for a guard defender.

## Existing tests
Do not edit existing tests. If one fails because it encodes the old no-facing rule,
stop and report it with file:line; the orchestrator will ask Saad.

## Out of scope
Guard hearts (GH1, separate branch), lunge/kick rules, training. No merge.

## Gate 2 focus
Baselines and TR-3 run with 0 fallbacks; note behaviour shift; replays match.

## Report
reports/SWEEP-FACE.md on task/SWEEP-FACE with the real `uv run pytest -q` line.

## Addendum r1 (decision #349)
Update only the pop/versus.py expectations in tests/test_eval_pt7_p1_eval.py,
tests/test_t44_qa.py and tests/test_t44c1_qa.py. Then run the full suite once, keeping
the full list of failures (`-rf`). Classify every failure as pre-existing on base
(verify on origin/main) or caused by the change. If any frozen evaluation-result pin
(TR-3 final, M3, baselines, held-out ledger, T43/T44 keys) fails because of the change,
stop and report. Update reports/SWEEP-FACE-tech-lead.md.

## Addendum r2 (decision #350)
Re-pin only the pop/versus.py checksum/commit expectations in tests/test_TR3_FINAL.py
(regenerate the manifest only if that is how its pin works; change no result rows),
tests/test_TR3_WIRE.py, tests/test_ai3_difficulty.py, tests/test_bl3_baselines.py.
Add a dated note to the TR-3 evaluation record: engine changed after the freeze by
#347 (sweep block needs facing); frozen results still reproduce (name the tests).
Run the full suite once with -rf; report the real line. Any other failure: stop.
