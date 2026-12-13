# M3-F-c: default and naming per #203 (ml-agent → qa → Gate 3; #203 item 3)

Consume `reports/M3-F-eval.md@37ea1fb` and #203. Branch `ml/M3-F-c` from 37ea1fb.
1. Restore the broad greedy defaults to the sealed values (`broad_eval_every 0`, `broad_eval_seeds 2`) and revert the three existing-test assertion edits made in a9a2d11 (`tests/test_M3_qa_metrics.py`, `tests/test_M2_qa_independent.py`) to their 852d1d7 content. Adjust the M3-F tests that assert 25/1 to assert the 0/2 default and that `--broad-eval-every 25 --broad-eval-seeds 1` enables it.
2. Rename "start order" to "start slot" in the new M3-F keys (`order` → `slot`, `by_order` → `by_slot`, `by_pair_order` → `by_pair_slot`) and docs. Pre-M3-F keys unchanged.
No other change; equivalence digests must still pass. No training, no H7. Targeted tests only. Report `reports/M3-F-c-ml-agent.md` (v2 header).
