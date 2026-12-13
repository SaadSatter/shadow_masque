<!-- Saad's own words, 2026-12-13, pasted in the orchestrator session and committed verbatim by the orchestrator. Agents must not edit this file. -->
# Decision #340: G4 publication plan, controlled Option B (Saad, 2026-12-13)

I accept the final documentation audit and the independent QA results.

I approve the documentation corrections, subject to the following modifications to the publication plan.

### 1. Official repository documentation

I prefer a controlled version of Option B.

The assignment explicitly states that the graded version is the last push to official main before the deadline. Therefore, I want the corrected GDD, Configuration Document, agent manifest, consolidated Playtest Log, tracker, Risk Register, and other required deliverables available directly in the official course repository.

Do not leave the corrected authoritative documentation exclusively in the development repository.

Both existing gold tags must remain unchanged:
- Development gold: eb997e601fb676e5cc77caccb87e4e5129586c1c.
- Official gold: f5c2cc064372c4e64ae502b97bb06498396e8bf8.

The playable Gold build, runtime code, assets, weights, evaluation results and published release archives must remain unchanged.

Prepare an explicit documentation-only allowlist. Verify every changed file against it.

Distinguish:
- Exact identity of the frozen Gold build.
- Runtime and artifact equivalence of subsequent documentation-only commits.
- Documentation differences between gold and current main.

Do not weaken the original identity check or falsely report that game/ remains byte-identical after documentation changes.

### 2. Discussion post headings

The exact eight categories from the assignment announcement are:

1. Recording.
2. Official repository and gold tag, with README deliverable index.
3. Deployed browser link, how to play, and local release instructions.
4. Final GDD and Configuration Document, including the agent extension manifest and coverage map.
5. Handoffs, origin notes and the evidence-driven agent revision commit.
6. Evaluation harness and results, including CI and live evaluation records.
7. Updated Playtest Log, revised encounter, release triage and verification evidence.
8. Tracker, updated Risk Register and accepted defects.

Reorganize the discussion post to match these exactly. Link corrected documentation on the official main and the playable release through the frozen gold tag. Clearly explain this distinction.

### 3. Remaining student decisions

I approve the clarification that the previously disclosed TR3-EVAL REJECT under decision #300 is an accepted exception, not a new Hold condition. Any new or undisclosed release-blocking failure remains a Hold condition.

Preserve the original signed wording and record this clarification as a new dated decision.

For T18, provide the original handoff, its evidence and a proposed Student decision for my review. Determine whether T18 is required for G4 given the completed T43 chain. Do not sign anything on my behalf.

Draft the outstanding G4 weekly progress reports from actual dated records for my approval. Do not invent progress, problems, plans or personal reflections.

### 4. Final release checks

Check whether CI is enforced as a required merge condition in the development repository. If official settings remain inaccessible, disclose that limitation and distinguish technical enforcement from our documented manual merge policy.

Perform a clean extraction and launch smoke check of the published game.zip without modifying the archive.

Review the compliance matrix again. A requirement with genuinely missing evidence must remain partial or unmet, even when that absence is accurately documented.

### 5. Publication

Prepare the final development documentation PR and official documentation PR.

Before merging, provide:
- Exact file allowlist and diff summaries.
- Confirmation of unchanged runtime code, assets, model weights, evaluation results and release artifacts.
- Independent QA approval.
- Course validator and render results.
- CI results.
- Proposed final README wording explaining the relationship between official main, official gold, development gold and the deployed build.
- Final G4 compliance matrix.
- Remaining Student decisions and submission tasks.

Do not move tags, overwrite release assets, perform additional training, run paid evaluations, or change gameplay.

Stop for my approval before merging either PR.
