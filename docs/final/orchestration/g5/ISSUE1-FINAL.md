# Final comment for course issue #1 (Saad posts it himself; agents never post)

Prepared 2026-12-18 for the corrective successor `g5-final-v2` (G5-V2), from the `g5-final` comment. **Not posted (Saad posts it himself).** `g5-final-v2` was tagged and published on 2026-12-18 with Saad's approval; `g5-final` stays published. Everything below the rule is the comment.

---

## G5 Gate decisions comment

**Shadow Masque, G5 closure, 2026-12-18.** Release: https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/g5-final-v2 (successor of `g5-final`, which remains published and unchanged). Repositories: development `SaadSatter/shadow_masque`, official
`columbia-university-ai-games/final-saadsatter`.

### 1. Gold identity

| Tag | Development commit | Official commit | State |
| --- | --- | --- | --- |
| `gold` | `eb997e601fb676e5cc77caccb87e4e5129586c1c` (tag object `579cd8f`) | `f5c2cc064372c4e64ae502b97bb06498396e8bf8` (tag object `02f224a`) | Original Gold build. Unchanged since 2026-12-13 |
| `gold-controls-panel` | `c19f5004f76c183b127e99c331769c67a5fbc2c2` | `d6cb1ec` | Gold successor candidate (Controls panel). Unchanged |
| `gold-end-screen` | `2841d2a9f79fac4a93847b04fe07434448648bba` | `d6772d0` | Gold candidate chosen by Saad 2026-12-14 (end-of-duel popup). Unchanged |

None of these tags was moved or deleted at G5.

### 2. No instructor approval is recorded here

This issue has no instructor decision on Gold, no Hold and no approval of any later tag or change. The tag
messages for the three tags say the instructor decision is pending. For G5 preparation the project has continued on Saad's
instruction to assume Gold approval ("Continue assuming Gold approval for G5 preparation purposes." Saad, 2026-12-17). That is an
assumption by the student, not a record of an instructor decision, and nothing below claims otherwise.

### 3. Post-Gold change inventory (`gold` to development `4d6b6ac`)

| Change | Class | Dev PR (merge) | Course PR |
| --- | --- | --- | --- |
| Controls panel | feature | #87 (`c19f500`, 2026-12-13) | #10 |
| End-of-duel popup | feature | #99 (`2841d2a`, 2026-12-14) | #21 |
| Tutorial (TUT-1, TUT-1-c1) | feature | #103 (`ff4bd4a`, 2026-12-15) | #23 |
| Baseline picker: Hunter, Skirmisher, Disarmer (BL3) | feature | #104 (`6b3f840`, 2026-12-15) | (with #24) |
| Spike-death fix (SPK-DEATH) | **corrective** | #105 (`f5b339b`, 2026-12-15) | #24 |
| AI picker, TR-4 Pressure and Tactics (AI3) | AI opponent addition | #106 (`24a0452`, 2026-12-16) | #25 |
| Browser-only page parity (WEB-PARITY) | feature | #107 (`851241a`, 2026-12-16) | #26 (`291978a`) |
| Open online rooms from GitHub Pages (#108) | feature (hosting; the only runtime change after `851241a`) | #108 (`4d6b6ac`, merged 2026-12-18T00:27Z) | #28 (`g5/pr108-port`, port and docs-sync head `9c83e928`, CI run 50227516044 passed; unchanged port; merged as `0f3fc38`; CI runs 50227516044, 50228669708, 50229643824 passed) |
| G4 documentation and records | documentation | #85, #86, #88 to #98, #100, #101 | #8 to #22 other than the code syncs #10 and #21 |

Full table with QA and Evaluation links: `docs/final/RELEASE_NOTES_G5.md` sections 2 and 7. TR-3 stays the default
rival. TR-4 is an additional opponent style, is not claimed stronger than TR-3 and was not evaluated on the held-out test set.

### 4. Saad's approvals, with dates

From `docs/final/orchestration/REVIEW_LOG.md` and `docs/final/orchestration/DECISIONS-2026-12-17.md`:

- 2026-12-14, tag message of `gold-end-screen`: "Approved by Saad 2026-12-14."
- 2026-12-15, Tutorial, after a browser play-through: "Tutorial looks good!"; Skip and Back allowed (REVIEW_LOG).
- 2026-12-15, SPK-DEATH defect report: "There is an issue or bug with the existing baseline, it dies almost immediately by being pushed into spikes when fighting the guard"; naming: "It can just be the called  Default"; lobby text: "Keep \"Baseline\""; test edits: "Yes, edit them" (`tasks/SPK-DEATH.md`, `tasks/SPK-DEATH-c1.md`).
- 2026-12-16, after playing Hunter, Skirmisher, Disarmer and Default: "Okay the three baselines are good, and the default" (REVIEW_LOG row of 2026-12-17, original context kept).
- 2026-12-16, after playing all three AI levels: "I played all three and its good, aggressive isn't necessarily the hardest, but different which is what I was going for. A different play style that makes user try to adapt to throwing swords".
- 2026-12-16, on the hosted page: "Okay this is fine then, you can merge it, it is running normal now". Test edits for the page work: "Yes, edit the test"; "Yes, move its base".
- 2026-12-17, decision #347: "Approved. Record my statement that I have approved all post-Gold changes, using today's actual date." His stated reason: "to improve onboarding, provide greater opponent variety, and address gameplay issues." The earlier quotes approve the implementations; they make no claim about comparative AI strength.
- 2026-12-17, decision #348 (release): "Prepare the release and archive, but do not publish or create the final tag until I approve the completed submission package."

### 5. QA and CI evidence

- #108 evidence: no separate QA or Evaluation report exists for #108 (it was merged with CI and deployed to Pages). For v2 the Tech Lead ran, on the `f1f1adab` candidate, the full suite (`5091 passed, 71 skipped, 55 xfailed, 16 xpassed, 30 warnings in 990.84s (0:16:30)` (`uv run --all-extras pytest -q`)), the five fallback tests from the unpacked archive (`5 passed`), and a static-serve browser load of the web zip (Chrome: ready, frames advance, no console errors); the web and room tests from the unpacked archive gave 126 passed, 1 skipped, 1 failed (`tests/test_web_build.py::test_dist_is_gitignored`, which checks git ignore rules and fails only because an unpacked archive has no `.git`; it passes in a git checkout and does not affect gameplay, installation or replay). Independent QA (Gate 1, ACCEPT WITH NOTES) and the rubric reassessment are recorded in `docs/final/orchestration/reports/G5-V2-qa.md` and `G5-V2-AUDIT.md` (development repository). v2 course CI on PR #28: runs 50227516044, 50228669708 and 50229643824 (final head `fe31577`), all passed.
- Development CI on `851241a`: run 49958823017, Python 3.11 and 3.12 each `4942 passed, 72 skipped, 49 xfailed`; Pages deploy run 49958823059 (site build `0378fa32`). Branch protection requires `pytest (Python 3.11)`, `pytest (Python 3.12)` and `smoke`.
- Official CI on `291978a`: run 49961055622 (fast subset, `579 passed, 21 skipped, 1 xfailed`).
- QA and Evaluation reports for the Tutorial, the baselines, the spike fix (QA only), the AI picker and the browser-page parity: `docs/final/RELEASE_NOTES_G5.md` section 7 (paths on `main`).
- The Controls panel (#87) and the end-of-duel popup (#99) had no independent QA or Evaluation report when they merged; their evidence then was CI run 49211981243 (push on `c19f500`) and 49436636849 (PR #99 run on head `a02058f`) and Saad's play-through. **New independent check, 2026-12-17, not historical QA:** `docs/final/orchestration/reports/G5-QA-UI-qa.md` (`fdbbf35`, ACCEPT WITH NOTES, reviewed `851241a`). Its notes: no historical QA exists; a live "You Won" was not produced (covered by unit tests only); the popup is a styled `div`; the browser script is not run by CI.
- CI on the final G5 documentation PRs: development PR #111 (merge `f1f1adab`), runs 50221720852 (pytest 3.11 and 3.12 pass) and 50221720824 (smoke pass); official PR #27 (merge `62dd7ea`), run 50221786656 (pass).

### 6. Corrective patch evidence (SPK-DEATH)

Defect: the scripted Default baseline died on spikes beside a guard (a guard's hit pushes it onto the spikes). Patch:
`web/spike_backed.py`, dev PR #105. Regression tests: `tests/test_spk_death_guard.py` (7 of 10 failed before the fix) and
`tests/test_runtime_spike_default.py`. QA: `docs/final/orchestration/reports/SPK-DEATH-qa.md` (0 spike deaths in 90 runs with the patch, 90 of 90 without).
Approval: Saad, 2026-12-15 (above). **The Evaluation Specialist gate was waived by Saad at the time and the waiver is kept as history**
(REVIEW_LOG row documented 2026-12-17). The fix ships in `g5-final`; no separate tag is created unless the course requires one.

### 7. Archive checklist

| Item | Where | State 2026-12-17 |
| --- | --- | --- |
| Runnable game archive | `shadow-masque-f1f1ada-source.tar.gz` and `shadow-masque-web-d97d98f3.zip`, built by `tools/release/build_archive.py --commit f1f1adab` (two runs identical) | published as `g5-final-v2` assets, downloaded and hash-verified; SHA-256 `29a3d8caece2ee0a65db2d415d9850d6488d9b331a5ffaf656fbefd19e4334c5` (source) and `e7671f6e0a88cbde364e8bb703c4a56827a59091ca617393b9a5b2678fa014f8` (web). The `g5-final` assets (`ae08401c...64e4`, `475e76bf...e64b`) stay as published |
| Replay and installation instructions | `docs/final/G5_REPLAY_AND_INSTALL.md` | written; commands run from the archive |
| Deployed in-game agent configurations | `docs/final/RELEASE_NOTES_G5.md` section 3 (SHA-256 pins) | written |
| CI evidence | section 5 above | written |
| Deterministic fallback evidence | `docs/final/RELEASE_NOTES_G5.md` section 6; README fallback table | written |
| Post-Gold changelog | section 3 above; release notes section 2 | written |
| Corrective patch and regression tests | section 6 above | written |
| QA reports | release notes section 7 | on `main` |
| Gate decisions and approvals | sections 2 and 4 above | written |
| Final AAR | `game/docs/final/AAR.md` (unchanged since `62dd7ea`) | written |
| Final Playtest Log | `game/docs/final/playtest/FINAL_PLAYTEST_LOG.md` v1.0 at `62dd7ea` | written |
| Tracker export | `game/tracker/` at `62dd7ea` | written |

### 8. G5 release identity

- `g5-final` (published, unchanged): official commit `62dd7ea5ffca636a536951bb2c6286975568f03f`, game code of development `851241a`.
- **`g5-final-v2` (published corrective successor, https://github.com/columbia-university-ai-games/final-saadsatter/releases/tag/g5-final-v2):** includes development PR #108. Game-code commit: development `4d6b6ac67340c05587026b95a83ad766a3547ff4`; archive source commit `f1f1adab3b5b7643a765589ade0e74d7972ee27f` (adds only documentation, tracker and QA tests). Official release commit (tag target): `0f3fc381fd29caadc348ec92ac10554589729fe4`, the merge of course PR #28 (port of #108 plus documentation). Archives: `shadow-masque-f1f1ada-source.tar.gz` SHA-256 `29a3d8caece2ee0a65db2d415d9850d6488d9b331a5ffaf656fbefd19e4334c5`; `shadow-masque-web-d97d98f3.zip` SHA-256 `e7671f6e0a88cbde364e8bb703c4a56827a59091ca617393b9a5b2678fa014f8`. Web build `d97d98f3` (no online origin; the hosted page links the lobby through the Pages variable `SHADOW_MASQUE_ONLINE_ORIGIN`).
- PR #108 is the only runtime change after `851241a`. The final AAR, Final Playtest Log v1.0 and the tracker prose were not edited; tracker CSVs were regenerated.
- Not part of either release: #109 (SWEEP-FACE) and #110 (GUARD-DISARM), deferred.
- `gold`, `gold-controls-panel`, `gold-end-screen` and `g5-final` are unchanged in both repositories.

### 9. Request for approval

I am requesting instructor approval of the `g5-final-v2` release, including the corrective SPK-DEATH patch and the documented post-Gold improvements.

I consider Shadow Masque complete for G5. The core gameplay mechanics are implemented, and the game supports Human vs Human, scripted opponents, and trained AI opponents. The additional playtesting after G4 motivated improvements to onboarding, navigation, opponent variety, and gameplay reliability.

I have personally tested and approved these improvements. The remaining recommendations are opportunities for future development rather than changes I consider necessary for this submission.

The original Gold tags remain unchanged, and the G5 release contains the playable game, final AAR, Final Playtest Log, production tracker, replay instructions, and supporting verification evidence.

I am requesting formal approval of this release under the corrective-release requirements.
