# Task G4-DRAFTS-c1-qa: re-verify packet notes N1–N5 (qa)

Verify `fix/G4-DRAFTS-c1` @ 500e9d0 against N1–N5 of `reports/G4-DRAFTS-qa.md` (gate/G4-DRAFTS-qa 9fb4243). Read
`reports/G4-DRAFTS-c1-bug-fix.md` first. Check each note resolved without new unquoted claims in Saad's voice; cddd4db and 43fbab1
do what is claimed; `git apply --check` of the R-C diff at main; diff ed841b5..500e9d0 touches only the packet, the diff and the
report. Doc tests only. Commit only `reports/G4-DRAFTS-c1-qa.md` on `gate/G4-DRAFTS-c1-qa`, push. Verdict.
