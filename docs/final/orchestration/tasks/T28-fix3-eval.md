# T28-fix3-eval: short Gate 2 (decisions #160–#162)

Handoff id: HO-T28-fix3-eval-orchestrator. Assigned: evaluation-specialist. Then Gate 3.
Review `gate/T28-fix3-qa` at 235ee76 (code c142c75, tests d51337f). Read `reports/T28-fix3-tech-lead.md`@4013125 and `reports/T28-fix3-qa.md`@235ee76. Branch `gate/T28-fix3-eval` from 235ee76.

## Do

1. Hidden information after #160/#161: confirm no figure-identifying leak; weigh QA-N1 (a sword thrown at a disguised rival vs at a guard 4 cells away is listed differently: in flight then landed vs landed at once). Say whether it is a disguise tell a seat can exploit, its severity, and whether it blocks integration into `experiment/scroll`. Pre-existing on 19b3c6f; check whether it also exists before T28 (43784bb).
2. Baseline `SIGHT = 5` vs engine guard sight 4: effect with numbers, using your `evaluation/t28/` harness (seat-swapped, multi-seed, scripted only), compared with your 19b3c6f results.
3. Note the timing flake (QA-N2).
No production code changes, H6, training or paid calls.

## Output

`reports/T28-fix3-eval.md` on `gate/T28-fix3-eval`, verdict, pushed; end with the report commit.
