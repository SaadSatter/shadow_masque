# G4-FINAL-FIX-qa — QA (Gate 1): final G4 documentation corrections (LOCAL ONLY, never push)

Decision #339. Read these first:
- the auditor handoff, local commit d5b568e (`audit/G4-FINAL-AUDIT`);
- the Tech Lead handoff, local commit 11df5c2 (`docs/G4-FINAL-FIX`, work commit 6d4fd96).

Reviewed:
- dev `docs/G4-FINAL-FIX` @ 11df5c2, against `badef58` and against `gold`;
- the official scratch clone `/private/tmp/claude-501/s/308183572737/scratchpad/official-fix`, branch `docs/g4-readme` @ f889495, against f5c2cc0.

## Verify
1. **Scope.** Only `docs/final/**`, `README.md` and `agent-config.json` change in dev. The official clone changes only the root `README.md` and `agent-team/` files, and `game/` is byte-identical to dev `gold`. No runtime code, weights, thresholds, evaluation results or artifacts change. Neither tag moved, and nothing was pushed: compare `git ls-remote` with the local branches.
2. **No invention.** Each of the auditor's issues is either fixed with evidence or listed as not fixed with a reason. Spot-check at least 15 changed lines against their cited evidence, and every line that states a commit, CI run, hash or URL. Re-query GitHub with `gh` for the CI run ids, release, tags and PRs.
3. **P02 in `LOG.md` v1.1.**
   - Every quoted passage must be verbatim from `orchestration/PLAYTEST-P02-2026-12-11.md`. Check it yourself.
   - No observation, consent detail or session fact may be invented.
   - P01 must be unchanged.
   - Internal QA verification must never be described as external verification.
4. **Signed text.** No signed sentence changed (T1 to T4, P02 text, 6.5 and 6.6 holds). Status relabels cite the right decision.
   - The T18 handoff "Draft." header was removed in the official clone. Confirm that this does not make the handoff's empty Student decision look written or signed. If it does, report it.
5. **`agent-config.json`.** The Tech Lead added two `agent_team` entries, which is more than description strings. Check whether they are accurate. Check whether any runtime path, game process or evaluation reads them. Run `tests/test_orchestration_config.py`. Give your recommendation: keep or revert.
6. **Consistency.** No current statement anywhere contradicts "TR-3 default, TR-2 selectable, WAIT fallback". No current document marks dive-kick art as pending. No placeholder remains except the ones listed as legitimate.
7. **Drafts.**
   - The post has no verification session as a link or activity, and the recording is its only placeholder.
   - The Gold request's signed holds are unchanged, and the clarifications are clearly separate and marked as proposals.
   - Nothing implies Gold was awarded.
8. **Official clone.** Every link in the README deliverables table resolves via `gh api` (contents or commits) at the stated ref. Run `team validate` and `render` and report the output.

Do not run the full suite. Change nothing except your report.

## Output
Commit `docs/final/orchestration/reports/G4-FINAL-FIX-qa.md` LOCALLY on branch `gate/G4-FINAL-FIX-qa`, created from 11df5c2, with your verdict and findings (severity, path:line, evidence). Never push.
