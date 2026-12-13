# G4-RC: integrated release candidate (decisions #318, #319)

Dispatch only after FB-COUNT-c1 passes QA and Gate 2. Worker: tech-lead. Branch `release/G4-RC` from `experiment/scroll` 967f9d9, in its own worktree.

## Integrate, in this order
1. `task/TR3-DEFAULT` 0de32d6, `gate/TR3-DEFAULT-qa` fe6d197, `gate/TR3-DEFAULT-eval` 7914c82.
2. `fix/FB-COUNT-c1` 740d365, `gate/FB-COUNT-c1-qa` 938f5c7, `gate/FB-COUNT-c1-eval` 7fe0c05. Per #320 (amends #318): delete only the two F1 tests in `tests/test_qa_TR3_DEFAULT_probes.py` (`test_f1_log_entry_count_equals_failure_count_in_the_seat_rival`, `test_f1_server_trace_fallbacks_one_per_failure`); their scenarios are covered, must-pass, by `tests/test_qa_FB_COUNT_c1.py`.
3. The N1 rename of `test_tr2_is_still_the_default_and_byte_identical`. Change the name only, so that it describes its current assertions. Assertions and coverage stay unchanged.
4. `task/cloudflare-default` 70ed1e2, `fix/CF-c1` 0d6ef45, `gate/CF-c1-qa` cd8f3c6.
5. `release/G4-docs` f9fc812, `fix/G4-KIT-c1` 32aaec0, `fix/G4-DRAFTS-c1` 500e9d0. The drafts stay drafts; do not edit any file in Saad's voice.

Resolve conflicts without changing behaviour. If a conflict needs a design choice, stop and report it.

## Resolve
- Every `[depends on TR3-DEFAULT]` and `[depends on cloudflare-default]` marker. Write each statement against the integrated code, and cite file:line.
- Trace schema note (FB-COUNT-c1 Gate 2 N1): in CONFIGURATION (and ONLINE_PLAY if it describes traces) say `trace["fallbacks"]` lists diagnostic entries (about 2 per failed TR-3 decision) and `failed_decisions` is the count of failed decisions.
- G4-DOCS notes:
  - F1: dangling links;
  - F3: "6 passed" should read 5;
  - F4: `ONLINE_PLAY.md` still says "same Wi-Fi";
  - F5: the "7 of 9" wording.
- Never describe TR-3 as passing. Its evaluation REJECT (C1 146/256, C5 186, f511ea5) and the selection exception (#300/#302) must stay visible. Do not change historical results or thresholds.

## Verify, and report real outputs
1. Run the full suite in a clean worktree with `--extra online --extra train --extra play`.
2. Run Evaluation A (#312): `tools/eval/run_versus_suite.py --split tuning --configs MvS,SvM --trials 3`, 138 rows, local, $0.
   - Label it "regression and integrity, not rival strength".
   - Add the disclosure block from G4-LIVE-NEED 5849247.
3. Browser smoke, served locally (no deployment), for the default TR-3 build, the `--rival tr2` build and the scripted baseline:
   - the correct rival is the default and the others can be selected;
   - a full game plays from start to ending.
   Save the evidence under the RC's evidence folder.
4. Force one TR-3 failure:
   - exactly one labelled `"source": "fallback"`;
   - the fallback count is 1 in the pygame exit message, the server summary, the server trace, the web label and the versus runner;
   - play recovers.
5. Process-wide rival selection (Gate 2 N3):
   - Confirm `install()` pins the rival per process on purpose.
   - Check what simultaneous online rooms on one server get: one rival for all, or a per-room choice. Write down the actual behaviour.
   - Document it accurately in `ONLINE_PLAY.md` and CONFIGURATION. Report it as a finding; do not redesign it.
6. Release identity:
   - Build the web archive twice and compare the hashes.
   - Check that the proposed Gold build, `.github/workflows/pages.yml`, `docs/final/RELEASE_ALIGNMENT.md`, the README and the local run instructions all name the same commit, rival and hashes.
   - List every mismatch.

No features, training, paid calls or H7. Do not merge, deploy, push to the official repository or tag. Push `release/G4-RC` and commit `docs/final/orchestration/reports/G4-RC-tech-lead.md`.
