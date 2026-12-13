# Task TR3-DEFAULT: make TR-3 the default AI rival (tech-lead)

Decision #306 (Saad, 2026-12-12): "TR-3 default". Base: `origin/experiment/scroll` f3fe8e1. Branch `task/TR3-DEFAULT`.

## Acceptance criteria
1. Without `SM_RIVAL` or `--rival`, `play.py` "AI Model (trained)", the online server `--rival ai`, and the hosted build from
   `tools/web/build.py` all load TR-3 weights (sha256 7723bcee…7ab, `rival_weights/tr3-run-1.json`), verified by SHA-256 as today.
2. TR-2 (254690a8…) stays byte-identical and selectable (e.g. `SM_RIVAL=tr2`); the scripted baseline stays selectable. A bad
   `SM_RIVAL` value fails clearly. Remove the runtime-rebinding freeze workaround in `sm_playtest.py` only if it is no longer needed.
3. Failing test first for the new default (all three entry points); existing tests that pin TR-2 as default: list them in your
   report and do NOT edit them; stop and report instead (existing-test edits need Saad).
4. The fallback on inference error (labelled `WAIT`, `"source": "fallback"`) is unchanged and covered for TR-3 by a forced-error
   test (new test, no network).
5. No engine, observation, action-mask or reward change. Frozen evaluation manifests are not edited; if a manifest/hash for the
   shipped build changes, record old and new hashes.
6. Full suite with `--extra online --extra train --extra play`; report the real line.
Commit code, tests and `reports/TR3-DEFAULT-tech-lead.md`; push the branch. Next: QA, then Gate 2.
