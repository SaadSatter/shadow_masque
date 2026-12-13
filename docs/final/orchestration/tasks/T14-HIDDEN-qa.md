# T14-HIDDEN-qa — Gate 1 on the hidden t14 test repair (QA)
Consume: reports/T14-HIDDEN-bug-fix.md on fix/T14-hidden @ 6aa86f0 (base task/PT-7-pickup @ 16b85ff).
Verify: root cause (T19 7bbab99, #55/#89: both key sets drive own seat in human_vs_ai) by reading code and running the test at 7bbab99^ and 7bbab99; the flipped assertion is a direct contradiction of an approved rule (#264.6), documented, not weakened; local_two_players isolation still asserted; importorskip now guards only workflow tests; no web/ or pop/ change; no dependency added. Explain the 65 vs 67 skip difference. Full suite once with uv on a clean tree; counts separated.
Commit reports/T14-HIDDEN-qa.md on gate/T14-HIDDEN-qa with consumed line; push.
