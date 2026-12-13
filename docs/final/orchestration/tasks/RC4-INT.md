# RC4-INT: integrate RC4-DK and RC4-THROW onto experiment/scroll for the RC5 playtest (tech-lead)

Branch `int/RC4-on-scroll` from experiment/scroll `1d2583d` (PR #80 merged). Merge (merge commits, no rebase of
shared branches, never force-push): (1) `gate/RC4-THROW-fix2-qa` d99855d (whole throw chain incl. QA, fix and
gate tests), (2) `gate/RC4-THROW-eval` 6ac22f3 (eval tests/harness), (3) `gate/RC4-DK-qa` d64250a (DK chain +
QA tests), (4) `gate/RC4-DK-eval` a0806b3 (eval harness/results). Gate 3 records in REVIEW_LOG @ main.
- Resolve conflicts mechanically; any non-mechanical conflict (both changes touch pop/versus.py,
  display_view.py, render/versus_view.py, web/bridge.py, play.py) is reported with the resolution reasoning.
- One combined VERSUS_REPIN in tests/test_t44_qa.py and tests/test_t44c1_qa.py to the commit holding the final
  pop/versus.py (pin a task commit, not HEAD; #281/#283 pattern).
- Check RC4 tests against what PR #80 brought (TR-3 trainer/freeze files): list any test that now fails and
  whether it directly contradicts #289/#290-RC4 (#264.6); do not weaken tests; stop and report if not direct.
- No art, no training, no H7. TR-2 weights hash 254690a8… unchanged. Do not touch ../sm-play-rc4 or servers.
- Full suite on the clean committed tree, every shard line. Report `reports/RC4-INT-tech-lead.md` (to QA).
