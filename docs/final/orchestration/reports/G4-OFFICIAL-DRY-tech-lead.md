---
handoff_id: HO-G4-OFFICIAL-DRY-tech-lead
task_id: G4-OFFICIAL-DRY
date: 2026-12-13
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/G4-OFFICIAL-DRY.md@ef58bec
source_branch: release/G4-OFFICIAL-DRY
verdict: n/a
scope: official repository dry run in a scratch clone (decision #334); nothing pushed to the official repository
next_action: QA reviews; re-run on the Gold commit D after the docs-only merge
student_decision_required: no
---

# G4-OFFICIAL-DRY: tech-lead report

Status: done. Gate 2 does not apply (no code change; docs and a summary file only).
Dev source: `origin/main` ef58beca786d0608545be172bc70f05fbdacbcf3 (not the Gold commit D; D follows a docs-only merge, so re-run on D).
Official base: `columbia-university-ai-games/final-saadsatter` main **939a445993ad9b93fbcf16fef6307cab676a013a**.
Scratch clone (outside the repo, in the session scratchpad): push URL set to `DISABLED` (`git remote -v` shows `origin DISABLED (push)`). Only a local scratch commit 899100d was made there. No push, PR, tag or comment on the official repo.

## Commands and output
1. `gh repo clone columbia-university-ai-games/final-saadsatter off; git remote set-url --push origin DISABLED`.
2. Copy procedure: the G2/G3 snapshot is the whole dev tree with no exclusions (I compared official `game/` with dev a1d6e64: same file set, plus three later official-only records that dev main now has). So: `git rm -r game; mkdir game; git archive origin/main | tar -x -C game`.
3. `git apply --exclude='game/*' drafts/official/official-r2-from-939a445.patch`: applied cleanly (qa.md R-C, other-roles bi/release, external-agents.md, origin notes, handoffs, team.json). The patch's one `game/` hunk (`game/.claude/agents/ml-agent.md`) is byte-identical to the file dev main now carries, so it was not re-applied.
4. `python -m team validate` -> `agents=3 origin_notes=1`, exit 0, no warnings.
   `python -m team render` -> wrote 3 `.agents/.claude` pairs of skill files plus `agent-team/board.html`, `coverage-map.md`, `team.json`; exit 0. Re-rendering after a local commit left no diff (CI step "Generated files are committed": clean).
5. Official `final.yml` fast CI subset, run locally:
   - `python -m unittest discover -s tests -p "test_team_*.py"` -> `Ran 113 tests ... OK`. (One stderr line, "team.json is missing or has no rendered_on; run render once with --today", came from a temp-dir test fixture; the run is OK.)
   - `python -m team render --today from-team-json` -> exit 0; generated files clean.
   - `uv sync --frozen --extra train --extra online`, then the 37-file fast pytest subset in `game/`: **`580 passed, 20 skipped, 1 xfailed, 1 warning in 140.29s`** (warning: the TR-2/one-room weights UserWarning in test_eval_T22fix2_boundary, expected).
6. Identity:
   - `diff -rq --exclude=.git --exclude=.venv --exclude=__pycache__ <dev checkout> <clone>/game` -> only `.pytest_cache` (my own test run's artefact, removed afterwards); otherwise nothing.
   - Build-identity block on the clone's `game/` with `PAGES_URL=https://saadsatter.github.io/shadow_masque`:
     `build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
     `hosted build 140aa513 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
     `local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`
     The same build on the dev checkout gave identical values. **ALIGNED** (every assertion held; I did not run the block as one literal script, but ran each of its commands and compared the values by eye and by assert).
   - Which leg compares what: leg 1 (dev tree vs clone `game/`) is the byte identity; leg 2 (clone `game/` build vs the hosted dev Pages `manifest.json` at saadsatter.github.io/shadow_masque) is the build identity. The official repo hosts no Pages, so the hosted leg compares the dev site, and says the official `game/` builds to what dev serves. The EXPECT_COMMIT check does not apply to the clone (no dev commit there); the dev side was clean at ef58bec.
7. Patch summary: `docs/final/orchestration/drafts/official/G4-OFFICIAL-PATCH.md` (12 files outside `game/`, +126/-22; `game/`: 1089 added, 125 modified, 1 deleted).

## Discrepancies and notes
- `game/CNAME` is deleted by the copy: dev removed it in 96512eb (#333, serve at saadsatter.github.io/shadow_masque). Intentional upstream; QA should confirm the official PR may drop it.
- The hosted Pages build already equals 140aa513 today.
- Dev source is ef58bec, not D. After the docs-only merge, re-run steps 2 to 6 on D (the patch applies without change; docs-only changes under `game/docs` would alter the `diff -rq` leg but not the build hash unless web files change).
- The saved `VALIDATE-RENDER-OUTPUT.txt` matches this run's validate output.

## Student decision required
None here. Step 11 (official push, tag) still needs Saad.
