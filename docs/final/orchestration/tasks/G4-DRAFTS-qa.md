# Task G4-DRAFTS-qa: Gate 1 on the Saad review packet (qa)

Verify `release/G4-gold` @ ed841b5 (report `reports/G4-DRAFTS-tech-lead.md`, the handoff; read it first).
Check, with path@commit evidence: (1) every quote of Saad/decision rows is verbatim and correctly numbered (#62/#63, #93,
#194, #201, #202, #218, #300, #302, #303, #306, #307); (2) every commit hash cited exists and says what the packet claims
(T43 da00e71, 91aaa92, a518c71, ec1267c; 76b18b8; 9d50736); (3) no fabricated playtest, CI, approval, or "passed" for TR-3;
C1/C5 numbers match gate/TR3-EVAL f511ea5; (4) every inference is marked [INFERRED — confirm] and every section is headed DRAFT;
(5) `git apply --check` of `drafts/G4-RC-qa-image-rule.diff` at main; the diff does not contradict #202 or
tests/test_frontend.py image rule; (6) P02 content matches PLAYTEST-P02-2026-12-11.md without reinterpretation; (7) the
coverage-map draft uses only course ids the tool accepts (per G4-PKG-r1 F8/F12). Verdict ACCEPT / ACCEPT WITH NOTES /
REJECT with numbered findings. Commit only your report `reports/G4-DRAFTS-qa.md` on `gate/G4-DRAFTS-qa`, push.
