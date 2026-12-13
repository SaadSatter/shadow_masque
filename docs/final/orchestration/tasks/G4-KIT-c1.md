# Task G4-KIT-c1: fix the weights-check command (bug-fix)

Defect handoff: `reports/G4-KIT-qa.md` on `gate/G4-KIT-qa` @ f9d6862 (QA-1 major, QA-2 minor), reviewed commit 8858436.
Branch `fix/G4-KIT-c1` from `origin/release/G4-kit` 8858436. Docs only.
QA-1: in `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md` §0.1 row 3 and `docs/final/G4_RECORDING_SCRIPT.md` before-recording
row 1, replace the command with one that honours `SM_RIVAL` (call `sm_playtest.install()` before `modes.verify_shipped()`, as QA
showed), run it with `SM_RIVAL=tr3` and with no `SM_RIVAL` on 8858436, and record both outputs. Mark it `[depends on TR3-DEFAULT]`
where the no-variable output will change to TR-3. QA-2: rebalance shots 6 and 8 inside the same 4:45 total (no content removed).
Run the doc tests. Commit + `reports/G4-KIT-c1-bug-fix.md`, push. Next: QA.
