# INT-PT4-merge — integrate PT-4 onto experiment/scroll after PT-5 (Tech Lead)

#269 approved merging PR #72 after #70 and #71, "subject to their reviewed SHAs and integration checks remaining valid". #70 merged as 239f2cf, #71 as a94303f. PR #72 (gate/PT-4-impl-eval @ 7fa95d5) now conflicts only in tests/test_t44_qa.py and tests/test_t44c1_qa.py (VERSUS_REPIN: PT-5 pinned 9f13b87, PT-4 pinned 2bcd1a4).
Do, on a new branch int/PT-4-on-PT-5 from origin/experiment/scroll (a94303f):
- Merge origin/gate/PT-4-impl-eval (no force, no rewrite). Resolve only the VERSUS_REPIN conflict: pin to the commit whose pop/versus.py equals the merged file, keep both prior pins in the history comment. No other edits; do not weaken the lock mechanism (#269).
- Confirm pop/versus.py merged cleanly and contains both the PT-5 gate cut and the PT-4 throw change.
- Full suite once (`uv run --all-extras pytest -q`); real line. Run PT-4 and PT-5 QA/eval test files explicitly too.
Commit reports/INT-PT4-merge-tech-lead.md with consumed line; push. QA follows before PR #72 is merged.
