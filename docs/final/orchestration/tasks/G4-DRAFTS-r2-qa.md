# G4-DRAFTS-r2 — Gate 1 QA brief
Under review: `release/G4-drafts-r2` @ 4752179 (work b53dcd3, base 500e9d0). Read first: `reports/G4-DRAFTS-r2-tech-lead.md` at 4752179; brief `tasks/G4-DRAFTS-r2.md`; decision #322; `SAAD-TEXTS-2026-12-12.md` on main.
## Verify
1. T1–T4 and Saad's P02 sections appear byte-for-byte unchanged (diff against main's `SAAD-TEXTS-2026-12-12.md` and `PLAYTEST-P02-2026-12-11.md`).
2. #322 compliance: no "did/did not read" statements remain; every T43 sentence labelled recorded (with a real decision row that says it) or retrospective; no invented approvals; no delay/time-saved or retraining-delay claims; no "TR-2 passed" statement; TR-2 = selectable alternative, WAIT = failure fallback; REJECT, C1 146/256 vs ≥148, C5 186 vs ≤71, #300 intact; P02 fields not in his record or a cited launch record say "not recorded"; P02 not credited with verifying a fix; P03 pending; Gold request student → instructor for one build, blockers vs evidence gaps split. Spot-check every cited commit/decision number exists and says what is claimed.
3. R-C in both QA files, dated, citing 3286e3e, d984ab2, 76b18b8, cddd4db, 43fbab1, #201, #202 correctly. Routing fix commit separate.
4. Image check: `tools/check_staged_images.py`, `tools/hooks/pre-commit`, CI step, `tests/test_staged_image_check.py`. Show it catches staged additions (incl. .jpg/.jpeg) and already-tracked images; failing-test-first claim; no existing test edited; CI change limited to the check step.
5. drafts/official/: validate/render output reproducible in your own scratch clone of the official repo (push disabled, nothing pushed); Bug Fix not misclassified.
6. Full suite in a clean worktree at 4752179 with `--extra online --extra train --extra play`; real line.
Report `docs/final/orchestration/reports/G4-DRAFTS-r2-qa.md` on `gate/G4-DRAFTS-r2-qa` from 4752179. Verdict ACCEPT / ACCEPT-with-notes / REJECT. No production-code fixes, no merge, no official push.
