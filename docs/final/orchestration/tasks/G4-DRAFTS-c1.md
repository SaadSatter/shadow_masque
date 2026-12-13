# Task G4-DRAFTS-c1: correct packet notes N1–N5 (bug-fix)

Handoff: `reports/G4-DRAFTS-qa.md` on `gate/G4-DRAFTS-qa` @ 9fb4243 (ACCEPT WITH NOTES), reviewed ed841b5. Branch `fix/G4-DRAFTS-c1`
from `origin/release/G4-gold` ed841b5. Docs only (packet + R-C diff); doc tests only.
N1: recorder summaries in quote marks → label as "(recorded summary, row #n)" not Saad's words. N2: paraphrases in quote marks →
exact source text or unquoted. N3: replace 8077c4a with the real removal commits cddd4db (fix/T43-c2) and 43fbab1 (fix/T44-c2),
verify both. N4: mark the H1 "takes a uniform early" stance and H3 "three changed lines" [INFERRED — confirm] or make them exact.
N5: R-C diff image list must match EVIDENCE_STORAGE (PNG/JPG/GIF) and tests/test_frontend.py; re-run `git apply --check` at main.
Commit + `reports/G4-DRAFTS-c1-bug-fix.md`, push. Next: QA.
