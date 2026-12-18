# G5-ANON: anonymize the cold-start player's first name (docs/data only)

Owner: tech-lead, then QA. Base: g5/closure at this commit. Source:
DECISIONS-2026-12-17.md "Anonymization and AAR focus (G5-ANON)" (Saad's
explicit approval to edit his COLD_START_NOTES.md for this purpose only).

1. `docs/final/playtest/COLD_START_NOTES.md`: replace the participant's first
   name with "Cold G4 Playtest" (or "the participant" where grammar needs);
   change nothing else in Saad's text.
2. Tracker export (`tracker/*.csv`, `tracker/raw/*.json`): replace the first
   name in PR titles with "[participant]"; keep PR numbers, URLs, dates and all
   other fields byte-identical. Add a README note that titles are redacted.
3. `tools/tracker/export.py`: add the same redaction so `--refresh-gh`
   cannot reintroduce the name (data hygiene only, no behaviour change
   otherwise); add a test for the redaction. Run the tracker tests.
4. Do not rewrite Git history, rename branches, or edit GitHub PR titles.
   Do not edit DECISIONS, REVIEW_LOG, committed audits/reviews, or reports.
5. After the change, `git grep -i` for the name across the tree at HEAD and
   list every remaining hit with its file and a reason (e.g. immutable
   records); do not edit those without Saad.

Report `docs/final/orchestration/reports/G5-ANON-tech-lead.md` on branch
`task/G5-ANON`, committed and pushed (never force-push).
