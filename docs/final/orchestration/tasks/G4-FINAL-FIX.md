# G4-FINAL-FIX — Tech Lead: documentation corrections from G4-FINAL-AUDIT (LOCAL ONLY, never push)

Authority: decision #339 (local commit 94162b4). Handoff to read first: `docs/final/orchestration/reports/G4-FINAL-AUDIT-requirements-auditor.md` at local commit d5b568e (branch `audit/G4-FINAL-AUDIT`). It holds the issues I-01 to I-57, each with path:line and proposed wording.

**Nothing may be pushed.** Every commit stays local. Both `gold` tags and the published release are frozen. Change no gameplay, runtime code, weights, thresholds, evaluation results or release artifacts.

## A. Dev repository: branch `docs/G4-FINAL-FIX`, from local `orch/G4-FINAL-AUDIT` (94162b4)
1. First merge local `origin/docs/G4-FINAL-DRAFTS` (badef58), so the drafts are included.
2. Apply every documentation issue the auditor lists, using its proposed wording or a more accurate version. This includes:
   - I-01 to I-07: dive-kick art resolved by PR #82, so it is no longer pending.
   - I-12: P02 added to `docs/final/playtest/LOG.md`. Saad approved this in #339 ("Incorporate P02 into the consolidated Playtest Log using my approved observations, interpretation, triage, and verified launch record"). Add it as a new dated version section. Copy his signed P02 observations and interpretation verbatim from `orchestration/PLAYTEST-P02-2026-12-11.md`, and the launch facts from `P02-LAUNCH-RECORD.md`. List what was not recorded as "not recorded". Keep internal QA verification (PT-DK, PT-6, RC4-THROW reports) explicitly separate from external playtest verification, which is "none; P03 not held". Do not change P01.
   - I-13 to I-16: the tracker and the Risk Register (`PROJECT_PLAN.md`) record the facts:
     - release PR #83 (merged 58b2561, CI run 49090498296);
     - hosting correction #333;
     - Pages at https://saadsatter.github.io/shadow_masque/;
     - dev `gold` → eb997e6 (CI run 49094967543) and the dev release;
     - official PR #7 → f5c2cc0 (CI runs 49096167836 and 49096658737) and official `gold`.
     Do not write a PPP. That is Saad's to write; mark it as his.
   - Check 4: every current description says TR-3 is the default trained rival, TR-2 is selectable, and WAIT (`source: fallback`) is the deterministic failed-decision fallback. Neither TR-2 nor the baseline is "the fallback". The "four-test" wording becomes seven tests (`8 passed`). If `agent-config.json` is changed, change only description strings, then run the one test that reads it and report the result line.
   - Check 5: status labels on signed documents (the packet, `SCOPE_LOCK`, the playtest kit, `REQUIREMENTS_CHECKLIST`) change from "draft" or "awaiting approval" to signed or approved, citing the decision. **Never change any signed wording itself.**
   - Check 7: every known placeholder gets its verified value. Cite where the official identity evidence lives (`gate/G4-OFFICIAL-ID-qa` c2c3490).
   - Check 10 items, and the `README.md` placeholders (I-17).
3. **Discussion post draft:**
   - Fix the claim about the root README.
   - Add the dev CI run on eb997e6 and the official push CI run.
   - Keep the eight headings. The announcement was not found, so add a line to Saad's checklist: "check the eight headings against the G4 announcement".
   - The recording link stays the only placeholder.
4. **Gold request draft:** do NOT edit the signed 6.6 hold text. Add a separate section, "Proposed hold-condition clarifications (for Saad's decision; his signed text above is unchanged)", using the auditor's proposals. It must make clear that the disclosed TR3-EVAL REJECT, shipped under exception #300, is not a hold, while new or undisclosed release-blocking failures stay holds. Update the hold 9 status once P02 is in the LOG.
5. **Do not write anything only Saad can write:** the T18 Student decision, the PPP, the Braintrust replies, or the recording. List them under "Saad's".
6. Preserve historical records as history. Add "superseded by …" markers where needed, but do not rewrite history.

## B. Official repository: proposed changes in a scratch clone only (push URL DISABLED)
1. Fresh clone at official main f5c2cc0. On a local branch `docs/g4-readme`, make:
   - root `README.md`: a G4 deliverables table with direct links at tag `gold` or `main` for every required deliverable, including P02 (its LOG section once added, otherwise the P02 record) and the R-C revision commits 83f0cad and 8a38361. Remove "no origin notes" and any other G2/G3-only claims, keeping the G2/G3 table as history.
   - The `agent-team/` corrections the auditor lists (I-35 and any other).
   - **`game/` stays byte-identical to dev `gold`.** Do not modify it. Doc fixes reach `game/` only through a later approved sync, which is a publication-plan question, not this task.
2. Run `python -m team validate` and `render` there and report the output. Commit locally only, and give the scratch path and the SHA.

## Output
- Report `docs/final/orchestration/reports/G4-FINAL-FIX-tech-lead.md`, committed LOCALLY on `docs/G4-FINAL-FIX`. It must contain every changed file:line with before and after, the evidence for each change, the issues not fixed and why, the remaining draft labels and placeholders with their reasons, and the official scratch clone's path, SHA and diffstat.
- Do not run the full suite. Do not push.

## Amendment 1 (after QA ed8418a, gate/G4-FINAL-FIX-qa)
On `docs/G4-FINAL-FIX`, local only:
- **F1:** in `WEB_BUILD.md:50-51,66`, the hosted `?play=ai` loads TR-3 (the default; `tools/web/build.py` `--rival tr3`; manifest weights 7723bcee…). Keep any TR-2 statement as dated history with a superseded marker.
- **F2:** `GDD.md:241` gets the same correction.
- **F3:** `G4_RECORDING_SCRIPT.md:33` gets the verified official coverage-map link at `gold`.
- **F4:** the #339 row now quotes Saad's item 2 verbatim (local commit on `orch/G4-FINAL-AUDIT`). Make sure `LOG.md:7,133` quote it exactly as that row does.
- **F5:**
  - Revert the QUESTIONNAIRE and OBSERVATION_TEMPLATE relabels. #126 does not name those files, and the kit is frozen.
  - Correct LOG section 11's "Sections 1 to 10 are unchanged" to match the revision table.
- **F6:**
  - "notes publishable": quote the consent line as recorded, without interpreting it.
  - Packet status: cite #324 and #325 precisely.

Change nothing else. Append an addendum to your report and commit locally. Never push.
