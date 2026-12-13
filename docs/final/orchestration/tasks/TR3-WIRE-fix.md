# TR3-WIRE-fix: QA F1 and F2, output guards for the TR-3 run and the control (bug-fix)

Defects: `reports/TR3-WIRE-qa.md` @ 94692fc (gate/TR3-WIRE-qa), F1 and F2 (minor), reviewed 1d38538. Decision #290 (TR-3
launch) requires no overwrite of the output dir.
- F2: `train()` uses mkdir(exist_ok=True); the D6 run must REFUSE to start if its --out directory already exists (code guard,
  before any write), with a clear error. TR-2 tooling behaviour unchanged unless it shares the path (state which).
- F1: `evaluation.tr3_criteria run --out <file>` resumes by gid without checking engine commit or weights sha and is not guarded
  against the stale control file; make resume refuse rows whose engine/weights identity differs, and guard the stale file in
  `run` as `control` does.
Branch `fix/TR3-WIRE-c1` from 94692fc. Targeted repairs, failing regression tests first, nothing weakened. NO TRAINING (tests
use temp dirs only), no H7, no --live, no git stash. Re-generate the freeze manifest and state the new SHA. Full suite on the
clean committed tree. Report `reports/TR3-WIRE-fix.md` (to QA).
