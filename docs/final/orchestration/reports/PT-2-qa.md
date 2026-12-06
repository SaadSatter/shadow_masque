---
handoff_id: HO-PT-2-qa
task_id: PT-2
date: 2026-12-05
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-2-tech-lead.md@06bf63a
source_branch: gate/PT-2-qa
source_commit: see git log (head of gate/PT-2-qa)
reviewed_commit: 06bf63a1ee060e6e308effbfd37ae6424d3fc8dc
verdict: ACCEPT WITH NOTES
scope: independent reproduction, root cause, option evaluation; targeted tests only (full suite not run)
next_action: orchestrator takes the options and the findings below to Saad; fix goes to a new task with ML Agent and Evaluation review
student_decision_required: yes
---

# PT-2: QA report

Verdict: ACCEPT WITH NOTES. The Tech Lead's investigation holds. No blocker or major finding against the deliverable (tests and report). The engine defect itself is a design-level major that Saad must decide.

## Checks run (load average 5.4 at start)
- `git diff --name-only 0c705c0..06bf63a`: only `tests/test_pt2_jump_over_opponent.py` and `reports/PT-2-tech-lead.md`. Scope met. `.github/` and `ci/` untouched.
- `uv run pytest -q tests/test_pt2_jump_over_opponent.py`: `15 failed, 7 passed`. All 15 fail on the intended assertions (hit mid-flight / jumper not crossed / N of 40 jumps hit). Counts reproduced.
- My file: `uv run pytest -q tests/test_qa_pt2_jump_over_opponent.py`: `8 passed, 12 xfailed`. Both files together: `15 failed, 15 passed, 12 xfailed`. The full suite was not run (targeted only, as instructed).
- Determinism: same inputs give an identical trace for both seats (test passes).

## Root cause: confirmed
- `pop/versus.py:1092-1140` `_contacts`: the lunge `active` branch yields `hit` unless `other.knocked_down` or the armed same-stance block applies. Only `sweep` reads `other._airborne` (line 1119). Confirmed by reading.
- `pop/versus.py:1064-1070` `_hit`: `cancel`, 1 heart, 12 invulnerable frames, `_push`. Confirmed.
- Take-off cell kept for the whole flip: confirmed by the control test and the R-V22 text.
- R-V22 / `VERSUS_SPEC.md` R-V22 ("kept by Saad, 2026-11-23") and `tests/test_flip_review.py:296` read as the Tech Lead describes.

## Independent reproduction (my own cases, base 06bf63a)
- Standing flip, both seats, delays 0 to 9: always hit and cancelled (matches).
- Running flip (`RUN_JUMP_RIGHT`, gap 2, unarmed jumper): delays 1 to 9 hit and cancelled (jumper back at col 2), delays 0 and 10 to 13 miss. Not covered by the Tech Lead. A running flip is airborne from its first frame, so there is no grounded window at all. Fix design must cover it (QA-PT2-1).
- Shipped opponents, seeds 2 to 5, gaps 1 and 2, jump starts 6..42 step 6, human unarmed: airborne hits occur for baseline and TR-2 in both seats (QA-PT2-5 xfail; the tests fail their assertions on the base, as intended).

## Findings
- [major, design, reproduced] `pop/versus.py:1092-1140`, `:1064`: a lunge active while the jumper is engine-airborne hits and cancels the flip. Repro: `uv run pytest -q tests/test_pt2_jump_over_opponent.py`. Expected (Saad): a timed jump crosses. Actual: hit. Same as the Tech Lead's finding.
- [major, design, reproduced] QA-PT2-1: the same for a running flip, which the Tech Lead did not test. `tests/test_qa_pt2_jump_over_opponent.py::test_running_flip_is_not_cancelled_by_a_lunge_active_while_airborne` (strict xfail, delays 3 to 8).
- [minor, reproduced] QA-PT2-3: block branch does not check airborne. An armed jumper whose stance equals the lunge height is never hit at any delay 0 to 9, including mid-flight (`test_armed_same_stance_jumper_blocks_a_lunge_even_in_flight`, passes today and records it). The jumper parries in the air and the attacker is pushed back. Decide if this is acceptable; it is the only way a lunge fails against a flier today.
- [major, design, reproduced] QA-PT2-4: an armed jumper in a different stance (low vs high lunge) is hit mid-flight like an unarmed one (strict xfail).
- [minor, unverified claim corrected] The Tech Lead says option A "breaks the guard test". It does not, as that test is written. I traced it: the guard's stab lands on move frame 6 (`_airborne` first True on frame 7), so a frame-7 window keeps `test_an_alert_guard_facing_the_jumper_stabs_it_mid_flip` green. Option A only removes guard stabs that land on frames 7 to 11. Evidence is the emulation below.

## Options A to E against "no unconditional invulnerability; legitimate airborne hits remain"
I emulated A and B with a scratch monkeypatch that hides an engine-airborne jumper from a lunge during `_contacts` (not committed, no production edit). Under it, 102 of 102 tests pass in `test_pt2_jump_over_opponent.py`, `test_flip_review.py`, `test_swordplay.py`, `test_flip.py`, `test_t19_flip.py`. So the 15 acceptance tests, the 7 controls, the guard test and the sweep tests are all consistent with a frame-7 airborne window. That shows A and B are small and compatible, not that they are right.
- A (rivals and guards, frame 7 on): smallest change, consistent with R-V11. Passes everything above. Keeps take-off hits (frames 1 to 6) and landing-frame hits. Does not cover the running flip problem differently: running flips are airborne from frame 1, so the window is nearly the whole flight, which approaches blanket invulnerability for a running jump over an adjacent rival at the running range (note for Saad).
- B (rivals only): same plus guard asymmetry; the guard test is unaffected either way, so B buys little over A unless Saad wants guard stabs on frames 7+ preserved.
- C (window choice): the real decision. Frame 7 start leaves 6 hittable frames of 12 for a standing flip. A visual start near frame 3 leaves a lunge timed well never landing, which edges toward what Saad rejected.
- D (geometric): the only option that is honest about "attack geometry and timing", but the largest change (new in-flight position, claims, renderer, observation timing). Defer unless A/C is judged too crude.
- E (hit without cancel): contradicts R-V06 push-back and the cancel rule everywhere else; not recommended.
Recommendation (not a decision): A or B with window start at engine frame 7, with running flips explicitly decided (QA-PT2-1).

## The 15 failing tests and the strict-xfail question
They assert a design Saad has not yet chosen (the window start, the guard question). Recommend: do not merge them red. On integration, mark them `xfail(strict=True, reason="PT-2 awaiting Saad's decision")` (the Tech Lead's own suggestion). Strict mode means whoever lands the fix must remove the marker. I did not edit the Tech Lead's file (QA never edits existing tests). Mine are already strict-xfail.

## Acceptance criteria to evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Independent reproduction, both seats, baseline and TR-2, own seeds | Yes | seeds 2 to 5 and running flip; `test_qa_pt2_*` |
| Confirm root cause (`_contacts` no airborne check; flip keeps take-off cell; `_hit` push-back) | Yes | "Root cause: confirmed" |
| Check R-V22 / VERSUS_SPEC and `test_flip_review.py:296` | Yes | read; test passes; Saad "kept" 2026-11-23; note on frame 6 |
| Armed-jumper block branch while airborne | Yes | QA-PT2-3 / QA-PT2-4 |
| Review the 15 failing tests; recommend strict-xfail | Yes | reproduced 15F/7P; recommendation above |
| Evaluate options A to E | Yes | section above, with emulation |
| Tests under `tests/test_qa_pt2_*.py` | Yes | `tests/test_qa_pt2_jump_over_opponent.py` |
| Report at `reports/PT-2-qa.md` | Yes | this file |

## Not checked
Full suite (targeted only); guards beyond the existing test; browser or pygame rendering and screenshots; whether TR-2 learned to exploit the flaw; timing of the sprite arc versus engine frames (taken from the Tech Lead). The emulation is a monkeypatch, not an engine change; a real fix may differ at the edges (for example the `blocked` effect type for sweeps).

## Student decision required
Same three questions as the Tech Lead, plus: (4) should running flips, airborne from frame 1, get the same window as standing flips; (5) is an in-air parry by an armed same-stance jumper acceptable.
