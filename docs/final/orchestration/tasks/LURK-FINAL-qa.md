# LURK-FINAL-qa — lurk-spk1 on the final engine (QA)
Consume: reports/TR3-D6-ml-agent.md on ml/TR3-D6 @ b4ba9a0. At e367e7f (25f7f06 + merge of LURK-SPK1 566b18d, no trainer change) 3 tests in tests/test_lurk_spk1_qa.py fail.
Reproduce at e367e7f; for each: stale expectation from the pre-guard-combat engine (cite the rule change, #278/#282) or a real lurk-spk1 defect on the final engine. Run lurk-spk1 vs TR-2 and vs baseline-4-spk1 on dev starts on e367e7f: crashes, illegal actions, loops, spike/guard deaths, time-up draws, compared with its gate/LURK-SPK1-eval numbers. Do not change production code or existing tests; propose exact assertion changes if stale.
Commit reports/LURK-FINAL-qa.md on gate/LURK-FINAL-qa with consumed line; push.
