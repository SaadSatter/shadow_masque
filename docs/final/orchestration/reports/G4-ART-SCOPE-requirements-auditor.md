---
handoff_id: HO-G4-ART-SCOPE-requirements-auditor
task_id: G4-ART-SCOPE
date: 2026-12-12 ET
from: requirements-auditor
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-ART-SCOPE.md@c60ab15
source_branch: audit/G4-ART-SCOPE
source_commit: c60ab15
reviewed_commit: n/a
verdict: n/a
scope: Is new dive-kick art required, or can the old strip ship as an accepted cosmetic defect (#311)?
next_action: Saad chooses between the options below; the orchestrator re-runs QA on RC4-DK-ART (qa2) if he picks new art
student_decision_required: yes
---

# G4-ART-SCOPE: requirements-auditor report

Status: done. Read-only; no tests run (per instruction). The brief names the file
`reports/G4-ART-SCOPE-auditor.md`; the role procedure names `...-requirements-auditor.md`. I used the
role-procedure name. Rename if the orchestrator prefers the brief's.

## Short answer
- No course requirement (FINAL_REQUIREMENTS, official `team/README.md`, official SCOPE_LOCK, Gate decisions issue) requires new dive-kick art.
- Saad's own decisions do: #288, #289 and #290-RC4.3 each say new PixelLab art. They were never withdrawn or downgraded.
- Reframe: the new art already exists and Saad accepted it (2026-12-12). It is on a branch, not on main.

## State of the art (what is done vs planned)
| Item | State | Evidence |
| --- | --- | --- |
| Old art on main | 6-frame strip, `assets/generated/rival/dive_kick.png`, last changed in fbcff5b | `git log` on the path at c60ab15 |
| New 4-frame strip | **Branch only**: `art/RC4-DK-ART` 769f5bc (author SaadSatter, "Saad accepted 2026-12-12"). Not on main | `git branch -a`; commit stat: png, sprites.json, ART_PROVENANCE.md, tools/art/rc4_dk_compose.py |
| Gate 1 on it | **REJECT** (F1 blocker): `assets/generated/MANIFEST.tsv` rows 29 and 47 stale, so `genart.pack_dir()` returns None and the whole desktop game draws placeholder shapes. Web unaffected. 8 of 9 new QA tests pass; targeted run 3 failed, 70 passed, 1 xfailed | `origin/gate/RC4-DK-ART-qa` af93fc3, `reports/RC4-DK-ART-qa.md` |
| Repair | `fix/RC4-DK-ART-c1` 2735527: manifest rows updated; targeted `73 passed, 1 xfailed`; full run `3 failed, 4650 passed` with the 3 failures attributed to a dirty-tree held-out guard (author's claim; not re-run clean). Main tip 0bda50b records "fix1 done; qa2 brief". I did not verify qa2 | `origin/fix/RC4-DK-ART-c1`, main 0bda50b |
| Gate 2 for art | Not required (art only; QA brief) | `tasks/RC4-DK-ART-qa.md` |
| Human look-check #290.3 ("show frames and animation before final approval") | Saad accepted the art 2026-12-12 per the commit message and the QA brief. No separate decision row quotes his acceptance; #304 only says the art is "Saad's own session" | commit 769f5bc; DECISIONS #304 |

## Evidence for reading A: new art is required
- #288 (Saad, 2026-12-08): "4. New art is needed".
- #289: "new PixelLab art for a genuine diagonal dive kick, attacking leg down and forward (credits approved)".
- #290-RC4.3: generate four 48x48 frames, "clearly resemble a diagonal diving kick rather than a roundhouse"; "Show me both the individual frames and the animation in motion before final approval".
- #290-RC4.5 and #289: independent QA and human playtest "before final approval". #289: "Do not start TR-3 training until these changes have passed their respective gates". TR-3 has since trained, and RC5 passed (#295) with the old strip, so the art was in practice not treated as a gate for TR-3.
- Saad's complaint was visual: "the player goes into a flipping motion and then stops midway and does a roundhouse kick" (PLAYTEST-RC4-2026-12-08.md issue 2). Part of that was state sequence (fixed by RC4-DK code); the roundhouse look is the old strip's own content, which the code fix could not change.
- RC4-DK QA noted the first kick frame may differ about 10 px in y from the last flip pose and "needs a look at real art"; RC4-DK Gate 2 left "art, animation and visible-pose coherence" outside its scope. So nobody has independently judged old-art coherence.

## Evidence for reading B: old art can ship as an accepted cosmetic defect
- Course scope: official SCOPE_LOCK has no art item. Art is only OQ-8 (our own PixelLab art, ART_PROVENANCE); G1 and G4 course items (FINAL_REQUIREMENTS lines 76-77) are playable end-to-end game, deployed AI, fallback, CI, replay, archived release. Official `team/README.md` shows an `art: not needed` example only. The Gate decisions issue has no course-staff comments to date (checked via gh, read-only).
- RC5 human playtest (Saad, 2026-12-09/10, #295): "PASSED ... No issues reported. Played with the old dive-kick strip", re-confirmed "It's approved" on re-open. Build d312a56 already draws the old strip one frame per tick from the flip pose.
- Mechanics do not depend on the art: the hit cell, reach (4 standing, 5 running), landing and knockdown are engine rules (#290.1), tested by RC4-DK QA and Gate 2 (1,980 scenarios per side, ACCEPT WITH NOTES). A kick costs no heart, only knockdown.
- Input guidance does not depend on the art: the hint "During a flip, press F to dive kick." (#255).
- The branch art has a real cost record: a REJECT on a manifest defect that would have put the desktop build into placeholder shapes. Fixed, but needs a re-gate and a clean full suite on the integrated RC.

## Player consequence (cited records only)
- Misleads input: no record says so. PT-DK QA/fix records (#252-#255, #260) are about keys, KICK legality and the hint, not the picture. No PT-DK or RC4 record reports that the art made a player press the wrong key.
- Misleads outcome: no record says so. The only art-related report is RC4 issue 2 (shape of the kick: roundhouse rather than dive), reported before RC4-DK. RC5, played with the old strip after RC4-DK, reported nothing. P02 external playtest (2026-12-11) has no dive-kick or art remark in the file I searched.
- Not shown anywhere: whether the old strip, now driven from the flip pose, still looks like a roundhouse on screen. No frame capture of the old strip under RC4-DK exists in the records I read (RC4-DK QA: "not seen"). I did not view it either.
- Also: Gate 2 found TR-2 and the bots never dodge or react to a flip, and AI cannot kick in the original runs, so the art has no effect on AI outcomes.

## Contradictions and gaps found
- #289 says TR-3 training waits for these gates; art (#290.3) was still open when TR-3 launched (#296) and RC5 passed on old art (REVIEW_LOG 2026-12-10: "Dive-kick art ... still not generated"). Not a course issue, but the record should say the art gate was waived or deferred; no decision row says that.
- DECISIONS #304 says the dive kick is "Saad's own session"; no row records his acceptance of the art. The only record is the commit message and the QA brief wording.
- Brief filename vs role-procedure filename (above).
- Base c60ab15 predates main tip 0bda50b (fix1 recorded). I used origin branches for newer facts and labelled them.

## Recommendation (for Saad; the orchestrator must not decide it)
Ship the new art, conditionally; fall back to the old strip only if the gate cannot be re-closed in time.
1. Course scoring does not require it, so nothing forces the choice. The deciding factor is Saad's own standing requirement (#288-#290) and his acceptance on 2026-12-12.
2. The art is already built and accepted; the remaining cost is bounded: QA re-run (qa2), one clean full suite on the integrated RC (needed anyway, #311), and a desktop smoke that generated art still loads (F1 class of failure).
3. If qa2 does not pass before the integrated RC is frozen, ship the old strip and record it as a known limitation: "dive-kick sprite is the earlier 6-frame strip (frames 1-4); the mechanics follow #290.1; the roundhouse look reported in RC4 issue 2 may remain". That is accurate to RC5 (#295 playtest passed on it), but it needs a one-line Saad decision, since #290.3 was not waived anywhere.
4. In either case: record Saad's acceptance of the new art as a dated decision row, and add the dive-kick look to the G4 external verification protocol as a question, not an assumption.

## Student decision required
Saad: (a) merge `art/RC4-DK-ART` plus fix1 into the RC after qa2 (recommended), or (b) ship the old strip and record it as an accepted cosmetic limitation. Not answered here.
