# Task G4-KIT-c1-qa: re-verify the kit fix (qa)

Verify `fix/G4-KIT-c1` @ 32aaec0 against QA-1/QA-2 in `reports/G4-KIT-qa.md` (gate/G4-KIT-qa f9d6862). Read the Bug Fix report
`reports/G4-KIT-c1-bug-fix.md` first. Run the corrected command with SM_RIVAL=tr3 and without; check both files; shot totals
4:45 and no content removed; diff 8858436..32aaec0 touches only those two docs and the report; doc tests. Commit only
`reports/G4-KIT-c1-qa.md` on `gate/G4-KIT-c1-qa`, push. Verdict.
