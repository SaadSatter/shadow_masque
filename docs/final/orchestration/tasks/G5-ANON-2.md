# G5-ANON-2: replace the cold-start participant's first name in 4 more files

Owner: tech-lead (docs only), then QA. Base: g5/closure at this commit.
Source: DECISIONS-2026-12-17.md "AAR follow-up and name replacement (G5-ANON-2)".

Replace the first name with "Cold G4 Playtest" (or "the Cold G4 Playtest
participant" where grammar needs) in exactly:
- `docs/RULE_SOURCE_MAP.md` (R-T01 row only; change nothing else in the row)
- `docs/final/orchestration/g5/A-release-audit.md`
- `docs/final/orchestration/g5/B-aar-evidence.md`
- `docs/final/orchestration/g5/C-playtest-evidence.md`
Do not touch committed QA reports, DECISIONS, REVIEW_LOG, Git history or
GitHub titles. Afterwards `git grep -i` the name and list remaining hits
(expected: the two QA reports only). Run `tests/test_tracker_redaction.py`
and any test that reads RULE_SOURCE_MAP.md; report real result lines.
Branch `task/G5-ANON-2`; report `reports/G5-ANON-2-tech-lead.md`; push, never force.
