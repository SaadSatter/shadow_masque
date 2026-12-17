# DRAFT: G5 Gate decisions comment for course issue #1 (for Saad to review and post himself)

**Status: DRAFT written 2026-12-17 (task G5-REL, decision #350: "I will review and post the statement myself.").
An agent never posts it.** Nothing is posted, tagged or published. Everything between the two rules below is the
proposed comment; the text above and below is for Saad only. Edit freely. Check each `pending` before posting.

What this draft does not do: it does not say the instructor approved Gold or any later change. It
says plainly that no such approval is recorded in this issue. As read on 2026-12-17, issue #1 ("Gate decisions",
opened 2026-11-21) has 0 comments and was last updated 2026-11-21.

---

## G5 Gate decisions comment (proposed)

**Shadow Masque, G5 closure, 2026-12-17.** Repositories: development `SaadSatter/shadow_masque`, official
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

### 3. Post-Gold change inventory (`gold` to development `851241a`)

| Change | Class | Dev PR (merge) | Course PR |
| --- | --- | --- | --- |
| Controls panel | feature | #87 (`c19f500`, 2026-12-13) | #10 |
| End-of-duel popup | feature | #99 (`2841d2a`, 2026-12-14) | #21 |
| Tutorial (TUT-1, TUT-1-c1) | feature | #103 (`ff4bd4a`, 2026-12-15) | #23 |
| Baseline picker: Hunter, Skirmisher, Disarmer (BL3) | feature | #104 (`6b3f840`, 2026-12-15) | (with #24) |
| Spike-death fix (SPK-DEATH) | **corrective** | #105 (`f5b339b`, 2026-12-15) | #24 |
| AI picker, TR-4 Pressure and Tactics (AI3) | AI opponent addition | #106 (`24a0452`, 2026-12-16) | #25 |
| Browser-only page parity (WEB-PARITY) | feature | #107 (`851241a`, 2026-12-16) | #26 (`291978a`) |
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

- Development CI on `851241a`: run 49958823017, Python 3.11 and 3.12 each `4942 passed, 72 skipped, 49 xfailed`; Pages deploy run 49958823059 (site build `0378fa32`). Branch protection requires `pytest (Python 3.11)`, `pytest (Python 3.12)` and `smoke`.
- Official CI on `291978a`: run 49961055622 (fast subset, `579 passed, 21 skipped, 1 xfailed`).
- QA and Evaluation reports for the Tutorial, the baselines, the spike fix (QA only), the AI picker and the browser-page parity: `docs/final/RELEASE_NOTES_G5.md` section 7 (paths on `main`).
- The Controls panel (#87) and the end-of-duel popup (#99) had no independent QA or Evaluation report when they merged; their evidence then was CI run 49211981243 (push on `c19f500`) and 49436636849 (PR #99 run on head `a02058f`) and Saad's play-through. **New independent check, 2026-12-17, not historical QA:** `docs/final/orchestration/reports/G5-QA-UI-qa.md` (`fdbbf35`, ACCEPT WITH NOTES, reviewed `851241a`). Its notes: no historical QA exists; a live "You Won" was not produced (covered by unit tests only); the popup is a styled `div`; the browser script is not run by CI.
- CI on the final G5 documentation PR: **pending** (add the run link).

### 6. Corrective patch evidence (SPK-DEATH)

Defect: the scripted Default baseline died on spikes beside a guard (a guard's hit pushes it onto the spikes). Patch:
`web/spike_backed.py`, dev PR #105. Regression tests: `tests/test_spk_death_guard.py` (7 of 10 failed before the fix) and
`tests/test_runtime_spike_default.py`. QA: `docs/final/orchestration/reports/SPK-DEATH-qa.md` (0 spike deaths in 90 runs with the patch, 90 of 90 without).
Approval: Saad, 2026-12-15 (above). **The Evaluation Specialist gate was waived by Saad at the time and the waiver is kept as history**
(REVIEW_LOG row documented 2026-12-17). The fix ships in `g5-final`; no separate tag is created unless the course requires one.

### 7. Archive checklist (release evidence only; not represented as a graded requirement)

| Item | Where | State 2026-12-17 |
| --- | --- | --- |
| Runnable game archive | `shadow-masque-851241a-source.tar.gz` and `shadow-masque-web-0378fa32.zip`, built by `tools/release/build_archive.py` | built and checked, **not yet published**; SHA-256 in `docs/final/RELEASE_NOTES_G5.md` section 6 |
| Replay and installation instructions | `docs/final/G5_REPLAY_AND_INSTALL.md` | written; commands run from the archive |
| Deployed in-game agent configurations | `docs/final/RELEASE_NOTES_G5.md` section 3 (SHA-256 pins) | written |
| CI evidence | section 5 above | pending the run on the final PR |
| Deterministic fallback evidence | `docs/final/RELEASE_NOTES_G5.md` section 6; README fallback table | written |
| Post-Gold changelog | section 3 above; release notes section 2 | written |
| Corrective patch and regression tests | section 6 above | written |
| QA reports | release notes section 7 | on `g5/closure`; on `main` after merge |
| Gate decisions and approvals | sections 2 and 4 above | written |
| Final AAR | `docs/final/AAR.md` | pending |
| Final Playtest Log | `docs/final/playtest/FINAL_PLAYTEST_LOG.md` | pending |
| Tracker export | `tracker/` | pending |

### 8. Proposed G5 release identity

- Proposed tag `g5-final` on the **final submission commit** (the merge that adds the AAR, Final Playtest Log, tracker export and these
  documents), in both repositories. **Not created.**
- The **delivered game-code commit** is development `851241a60ed4f6a1af862d3fec2298d1116ca3f2`; official `game/` at `291978a` is byte-identical to it
  (2098 files each).
- `gold`, `gold-controls-panel` and `gold-end-screen` stay as they are.

---

## Notes for Saad before posting (not part of the comment)

1. Section 3 course PR numbers and the official tag ids `d6cb1ec`, `d6772d0` were verified by QA (G5-REL-qa). BL3 has no separate course PR: dev #104 and #105 are both in course #24.
2. Official tag commits `d6cb1ec` and `d6772d0` are short ids from the audit; expand them if you want the full ids.
3. The sentence in section 2 quotes your D4 words. Change it if you prefer to word the assumption yourself.
4. Fill the two `pending` items (final PR CI run; AAR, log, tracker paths) after the package merges.
5. The checklist format is ours. No syllabus text for the archive checklist was found (audit A, section 1), so it is labelled as release evidence.
