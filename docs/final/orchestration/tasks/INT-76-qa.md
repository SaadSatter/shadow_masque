# INT-76-qa — Gate 1 on the #76/#77 integration fix (QA)
Consume: reports/INT-76-fix-bug-fix.md on fix/INT-76 @ 19e85ed (merge ead2959, test fix d3c699c). Decisions #264.6, #277, #281.
Verify: only tests/test_pt7_p1_qa2.py changed beyond the clean merge; assertion 1 follows #277 and is not weakened; assertion 2 compares 3c6ebcd..dab7c21 with the same path list and empty-output check (it must still fail if r2 had touched an engine file — prove with a probe); merge ead2959 is conflict-free and adds nothing beyond #76 + #77 + experiment/scroll; PT-7 p1, pickup and T14 behaviours present. Full suite once with uv on a clean tree; counts separated.
Commit reports/INT-76-qa.md on gate/INT-76-qa with consumed line; push.
