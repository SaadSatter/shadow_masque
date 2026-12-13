---
handoff_id: HO-G4-DRAFTS-r2-tech-lead
task_id: G4-DRAFTS-r2
date: 2026-12-12
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-DRAFTS-r2.md@70a7171
source_branch: release/G4-drafts-r2
source_commit: b53dcd3
reviewed_commit: n/a
verdict: n/a
scope: revise the student-decision packet (r2), apply R-C to the two QA instruction files, add the staged-image check, prepare the official-push files
next_action: QA verifies the packet against #322, the verbatim texts, the R-C commits, the image check and the scratch validate/render output
student_decision_required: yes
---

# G4-DRAFTS-r2: tech-lead report

Status: done

## Work completed
Base `500e9d0` (`fix/G4-DRAFTS-c1`), branch `release/G4-drafts-r2`. Decision #322 was read in full on main (`DECISIONS-2026-11-28.md`, row 322).

1. **Packet r2** (`drafts/G4-SAAD-REVIEW-PACKET.md`): sign-off list at the top; T1 and T2 verbatim as "Why this agent" with a labelled, mine-not-his "Linked records" block (T41 and T20 primary, T18 supporting; ML-1 and ML-2); no delay or time-saved claims; T43 H1 to H4 split into "Recorded at the time (decision, date)" and "Retrospective (2026-12-12)", every inferred "read or did not read" sentence deleted, no invented approval; section 6.2 split into accepted defects, design choices, TR-2 limitations, evaluation limitations, resolved defects (dive-kick art #313; fallback double count #320/#321 "subject to integrated verification (G4-RC)"); 6.3 is T4 verbatim and "TR-2 passed earlier" is gone; 6.4 copies his P02 record sections 1 to 7 unchanged and marks every unrecorded particular "not recorded" (launch records I did find are cited by path and not attributed to P02); 6.5 is the Gold request from the instructor (Gate Approver) with `[G4-RC SHA — filled after integrated verification]`, split into technical blockers and assignment-evidence gaps; 6.6 holds split the same way.
2. **R-C applied** (commit `83f0cad`, dated 2026-12-12) to `.claude/agents/qa.md` and `docs/final/orchestration/agents/qa.md`; commit message carries T3 verbatim and cites 3286e3e, d984ab2, 76b18b8, cddd4db, 43fbab1, #201, #202, R-A, R-B.
3. **Pre-commit image check** (`c4e5e2b` failing test first, `8a38361` implementation). Finding: no hook existed; the existing test used `git ls-files` (which does include staged additions) but ignored `.jpg` and `.jpeg` and runs only inside the full suite. Added `tools/check_staged_images.py`, `tools/hooks/pre-commit`, a dev-CI step, and item 6 in `EVIDENCE_STORAGE.md`; `tests/test_staged_image_check.py` (new, 13 tests). No existing test edited.
4. **QA routing correction** (`184cca8`, separate): `docs/final/orchestration/agents/qa.md` lines 55-56 (now 64-65) said fixes go to the Tech Lead; now to the Bug Fix Agent via a defect handoff.
5. **Official-push preparation** (not pushed) in `drafts/official/`: `external-agents.md`, `other-roles-bi-release-lines.md`, both origin notes, `official-r2-from-939a445.patch` (qa.md line 135, other-roles, companion, notes, regenerated files), `VALIDATE-RENDER-OUTPUT.txt`.
6. **`drafts/PRODUCTION_AGENTS.md`**: four production agents with real responsibilities, plus a separate supporting-role inventory (Evaluation Specialist, Telemetry Analyst and others) with no credit claim.

## Paths
- `docs/final/orchestration/drafts/G4-SAAD-REVIEW-PACKET.md` (rewritten), `drafts/PRODUCTION_AGENTS.md` (new), `drafts/official/*` (new)
- `.claude/agents/qa.md`, `docs/final/orchestration/agents/qa.md` (R-C; `.claude/**` edit approved in #322 item 4)
- `tools/check_staged_images.py`, `tools/hooks/pre-commit`, `.github/workflows/ci.yml`, `docs/final/orchestration/EVIDENCE_STORAGE.md`, `tests/test_staged_image_check.py`
- this report

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Packet r2 applies #322 items 1 to 3, 10 to 13, 16; T1 to T4 unchanged | met | packet sections 2, 3, 6, 5.3; verbatim check below |
| 2 | R-C applied to both QA files, dated when applied, incidents cited, rationale T3; pre-commit/CI check rejects staged images | met | `83f0cad`; `8a38361`; `tests/test_staged_image_check.py` 13 passed; hook demo exit 1 on a staged `a.jpg` |
| 3 | Separate routing commit | met | `184cca8` |
| 4 | Official files prepared; validate and render run in a scratch clone; Bug Fix not misclassified | met | `drafts/official/VALIDATE-RENDER-OUTPUT.txt`; Bug Fix absent from the map by design |
| 5 | Sign-off list at the top | met | packet, "For Saad's final sign-off" |

Verbatim check (run, not eyeballed): a script pulled T1 to T4 from `SAAD-TEXTS-2026-12-12.md@70a7171` and asserted every paragraph appears unchanged in the packet (T3, T4 with a `> ` blockquote prefix), in the two origin notes (T1, T2), and that his P02 sections 1 to 7 appear unchanged. It passed.

## Validate and render (real output, scratch clone of the official repo at 939a445; nothing pushed)
```
before: python3 -m team validate -> floor: 2 agents and 0 origin notes; G4 needs 3 and 1 / agents=2 origin_notes=0
after:  python3 -m team validate -> agents=3 origin_notes=1   (exit 0, no warnings)
        python3 -m team render   -> .agents/skills/team-qa/SKILL.md, .agents/skills/team-tech/SKILL.md,
                                    .claude/agents/team-qa.md, .claude/agents/team-tech.md,
                                    agent-team/board.html, agent-team/coverage-map.md, agent-team/team.json (exit 0)
coverage map: bi -> agent game/.claude/agents/ml-agent.md; release -> student; qa -> revised;
              "Agents: 3 of 3 by G4. Origin notes: 1 of 1 by G4."
```
Without the "Linked records" block the ML note gives `Why this agent needs at least two links` (his T2 has no links). The scratch run needed `game/.claude/agents/ml-agent.md` copied in; the root path `.claude/agents/ml-agent.md` used in r1 would warn in the official layout, so the `bi` line now uses `game/.claude/agents/ml-agent.md`.

## Tests run
```
uv run --frozen --extra train --extra online pytest -q
2325 passed, 48 skipped, 5 xfailed, 2 warnings in 453.58s (0:07:33)
```
(An earlier `uv run pytest -q` without the extras failed at collection on missing `numpy`; CI and the official README use the extras, so the result above is the one that counts.) `uv run --frozen pytest -q tests/test_staged_image_check.py tests/test_frontend.py` earlier: `64 passed, 3 skipped`.

Scope check: `git diff --name-only 500e9d0..HEAD` lists only the paths in "Paths" above.

## Findings
No defects found in my own work that I know of. Judgement calls Saad or QA should look at:
- The "Linked records" block inside "Why this agent" is my addition so the course tool counts links; his text is unchanged above it. Strike it if he wants his text alone (validate then warns).
- T4 mentions "improvements in combat and environmental interactions"; #300's rationale lists win rate, sword combat, spike avoidance and guard interactions. I did not reconcile or edit it.
- Local P02 launch records exist (`sm-play-rc4-tr3`, two telemetry duels dated 2026-12-11) but both duels are human losses, whereas his record says P02 won; I did not attribute them to P02.
- The R-C hook is local (`git config core.hooksPath tools/hooks`); CI runs only `--tracked`.

## Known limitations
- Nothing was pushed to the official repository, merged, tagged or deployed. The patch assumes the approved push also brings the scroll build's `game/` files.
- `docs/final/orchestration/drafts/G4-RC-qa-image-rule.diff` and the status addendum on main (`G4-SAAD-REVIEW-PACKET-STATUS.md`) are now partly superseded; I left them untouched.
- I did not re-check the "Gap" column of packet 6.1 against G4-DOCS or G4-RC.

## Unresolved findings
None of my own.

## Requested next action
Commit to review: b53dcd3 on release/G4-drafts-r2
What changed: packet r2 and companion drafts with Saad's four texts verbatim; R-C applied to both QA instruction files; staged-image check; QA routing fix; official-push files validated in a scratch clone.
How to check it: `git log --oneline 500e9d0..HEAD`; compare T1 to T4 with `SAAD-TEXTS-2026-12-12.md@70a7171`; `uv run --frozen pytest -q tests/test_staged_image_check.py`; `git config core.hooksPath tools/hooks` then try `git add x.jpg && git commit`; apply `drafts/official/official-r2-from-939a445.patch` to a clone of the official repo at 939a445 and run `python3 -m team validate` and `render`.
What I am unsure about: the Linked-records block; whether T3 should also be the course revision record; whether the P02 mapping should cite local, uncommitted launch records at all.
Touches the knowledge boundary or AI seat: no (documentation, agent-instruction files and a repository-hygiene check only; Gate 2 does not apply).

## Student decision required
Sign-off on every first-person section listed at the top of the packet; the one official push, merge, tag and deploy remain held (#322 item 14). Not answered here.
