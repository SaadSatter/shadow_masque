# INT-P2-fix — HEAD-relative diff tests fail on integration (Bug Fix)
Defect evidence: reports/INT-P2-tech-lead.md on int/P2-on-scroll @ 4e4c229 (code 966e8ba): 2 failed, 4252 passed.
1. tests/test_pt7_p2_qa2.py:93 test_the_only_existing_test_changed_since_09ba565_is_the_spk5_token — diffs 09ba565..HEAD; intent: "the SPK4 task changed only the spk5 token among existing tests". Compare 09ba565..5a278d5 (SPK4 head) instead of HEAD.
2. tests/test_spk4_bot.py:75 test_nothing_older_imports_the_new_bot_and_rl_and_pop_are_untouched — diffs 09ba565..HEAD over pop/ etc.; intent: "SPK4 changed no engine/rl file". Compare 09ba565..3412234 (SPK4 work commit) for the diff part; keep the import check on HEAD.
Same assertions, same path lists; no weakening. Same pattern as INT-76-fix (#281 precedent). Prove with a probe that each corrected check still fails if the SPK4 commit had touched the guarded paths.
Base: int/P2-on-scroll @ 4e4c229, branch fix/INT-P2. Full suite once with uv on a clean tree (expect 0 failed); counts separated.
Commit reports/INT-P2-fix-bug-fix.md with consumed line; push.
Process note for all future QA/implementer tests: never diff against HEAD for "this task changed only X"; pin the task's own commit.
