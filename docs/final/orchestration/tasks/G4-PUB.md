# G4-PUB — Tech Lead: final documentation PRs, dev and official (controlled Option B)

Decision #341, with #340 and #339. Base the work on `docs/G4-FINAL-FIX` @ 957b07d (QA ACCEPT, `gate/G4-FINAL-FIX-qa` 595c9ab) and dev main @ c22dd4b.

**Frozen:**
- dev tag `gold` (eb997e601fb676e5cc77caccb87e4e5129586c1c) and official tag `gold` (f5c2cc064372c4e64ae502b97bb06498396e8bf8);
- the published release and its assets;
- all runtime code, assets, weights and evaluation results.

**Never move a tag, merge, or force-push.** Pushing branches and opening the two PRs is authorized (#27, #28, #341). Merging is Saad's decision.

## 1. Allowlist (write it first)
Create `docs/final/G4_DOC_ALLOWLIST.md` with:
- **Allowed path patterns:**
  - `docs/final/**/*.md`;
  - `README.md`;
  - `agent-config.json` (descriptive fields only);
  - in the official repository, also the root `README.md` and `agent-team/**`, plus `game/` copies of the allowed dev paths.
- **Explicitly forbidden** (list each): `pop/ agents/ render/ server/ web/ tools/ tests/ evaluation/ assets/ play.py sm_playtest.py .github/ pyproject.toml uv.lock` and any weights or `*.npz`/`*.json` under `agents/`. List anything else that is runtime or artifact.

Then verify every changed path in both PRs against the list. Use a scratch script, not a committed one. Report the per-file result.

## 2. Dev PR: `docs/G4-PUB` → dev `main`
1. Branch from 957b07d and merge `origin/main` (c22dd4b) into it.
2. **Discussion post:** reorganize `G4_DISCUSSION_POST.md` into exactly these eight categories, in this order, with these titles (Saad, #341):
   1. Recording.
   2. Official repository and gold tag, with README deliverable index.
   3. Deployed browser link, how to play, and local release instructions.
   4. Final GDD and Configuration Document, including the agent extension manifest and coverage map.
   5. Handoffs, origin notes and the evidence-driven agent revision commit.
   6. Evaluation harness and results, including CI and live evaluation records.
   7. Updated Playtest Log, revised encounter, release triage and verification evidence.
   8. Tracker, updated Risk Register and accepted defects.

   Remove the "check against the announcement" note, because Saad gave the list.
   - Link corrected documentation on **official `main`**.
   - Link the playable release on the **frozen `gold` tag** and the dev release.
   - Add one short paragraph explaining that difference.
   - Category 6, live evaluation: state plainly that no live-model or paid evaluation was run.
   - Category 7: no revised-encounter finding was linked to a change by an external player; P02 requested no change. No external fix verification; P03 not held.
   - Keep every disclosure. The recording link stays the only placeholder.
3. **Gold request draft:** replace the "proposed clarifications" section with a statement that decision #340 (quote it) clarifies holds 3 and 4. The signed 6.6 text stays byte-unchanged.
4. **Identity, in `RELEASE_ALIGNMENT.md`:** add a section that states three separate facts:
   - (a) the exact identity of the frozen Gold build: the original check is unchanged, and it prints ALIGNED at `gold`;
   - (b) runtime and artifact equivalence of later documentation-only commits: `git diff --name-only gold <main>` touches only allowlisted paths, and the build manifest and game.zip are unchanged. Give the command;
   - (c) the documentation differences from `gold` to `main`: the command and a summary.

   Never claim that `game/` or the tree is byte-identical to `gold` after this change.
5. **`README.md`:** propose concise wording on how official `main`, official `gold`, dev `gold` and the deployed build relate.
6. Push and open the PR into dev `main`, with the allowlist result in the description and "merge needs Saad" stated.

## 3. Official PR: `docs/g4-final` → official `main` (base f5c2cc0)
1. Start from the scratch clone at `/private/tmp/claude-501/s/308183572737/scratchpad/official-fix` (f889495: root README, `agent-team/`), or a fresh clone with those changes. **Fix the push URL** for this one branch only, and push only that branch.
2. Copy into `game/` only the allowlisted documentation files from the dev PR head, the ones that differ from `gold`. Nothing else in `game/` may change: verify with `git diff --name-only f5c2cc0 HEAD -- game` against the allowlist.
3. Root `README.md`:
   - the G4 deliverable index links corrected documentation on `main` and the playable build on `gold`;
   - add the same relationship paragraph as the dev README;
   - state that `game/` equals dev `gold` for all runtime and artifact files and differs only in the listed documentation files.
4. Run `python -m team validate` and `render`, and report the output.
5. Run the identity check in its three parts on the PR head. Part (a) is unchanged at official `gold`; parts (b) and (c) as above.
6. Push the branch and open a PR into official `main`, citing #341, with the allowlist result and "merge needs Saad". Post no other comments.

## Output
Commit and push `docs/final/orchestration/reports/G4-PUB-tech-lead.md` on `docs/G4-PUB` (it may live in the dev PR). It must include:
- both PR URLs and head SHAs;
- the allowlist verification for every file;
- the diff summaries;
- the validate and render output;
- the identity outputs (a), (b) and (c).

Do not run the full suite; CI on the PRs is the evidence. Do not touch the main checkout's working tree.

## Amendment 1 (after QA 9852b72 and audit b7b5cee)
Apply on both PRs, keep within the allowlist, and keep the dev and official copies identical:
1. **QA F1.** In `G4_GOLD_REQUEST_DRAFT.md`, quote packet 6.6 **verbatim**, including the intro and holds 1 and 2 in full. Check it with QA's command (`sed -n '/^### 6.6/,/^### 7/p'` at `gold`). Use no "as written" or "byte-unchanged" label unless it is true.
2. **QA F2.** Category 1's title becomes exactly "Recording." (#341). Put the 3-to-5-minute note on a separate line.
3. **Auditor contradictions.**
   - `REQUIREMENTS_CHECKLIST.md:43,44` and `EVIDENCE_INDEX.md:8`: update the stale "not started" and 2026-11-16 statuses to the current verified status, or mark them superseded with a pointer to the dated banner.
4. **CI policy statement.** In the README relationship section, or in `RELEASE_ALIGNMENT.md`, and in the tracker, add one line stating:
   - dev `main` has no protection or rulesets;
   - official `main` has a ruleset with only `deletion` and `non_fast_forward`;
   - passing CI before a merge is a documented manual policy, not technically enforced.
5. **Main has moved.** Merge `origin/main` into `docs/G4-PUB`. It now carries orchestration records only, including the `evidence-artifacts.tsv` line for QA's screenshot.

Then re-run the allowlist check and validate/render, push both branches (never force-push), and add an addendum to your report.

## Amendment 2 (decision #343)
1. Take the draft note from `drafts/G4-T43` @ d754d23 (`drafts/official/agent-team-handoffs-2026-12-13-tech-to-qa-T43.md`). Fill its Student decision field with two quotations, each copied **verbatim** from #343 / packet 3.2 and each labelled:
   - **"Retrospective, written 2026-12-12, signed 2026-12-13 (#325)":** the packet section 3.2 H1 paragraph, starting "H1 is the first handoff of the chain I chose in decision #218 …";
   - **"Retrospective Student decision, 2026-12-13 (#343)":** Saad's sentence in #343, starting "I accept the Tech Lead's implementation …".

   State plainly that neither is a decision recorded on 2026-12-02. Keep the contemporaneous evidence section separate.
2. **Official PR #8 (`docs/g4-final`):** add the note as `agent-team/handoffs/2026-12-13-tech-to-qa-T43.md`. Run `python -m team validate` and `render`, and commit the regenerated files (team.json, board.html) together with the note. `agent-team/**` is allowlisted. Push without force.
3. **Dev PR #85 (`docs/G4-PUB`, now at 3aca445, so fetch it first):**
   - add the same note under `docs/final/orchestration/drafts/official/`;
   - copy `drafts/G4-T43`'s `T43-H1-DECISION-DRAFT.md`, with a status line pointing to #343;
   - add the G4-T43-HANDOFF report;
   - keep the official `game/` copy of these files identical to dev.
4. Re-run the allowlist check on both heads (the only non-documentation path stays `tests/test_TR3_WIRE.py`), plus validate and render. Push, and append Addendum 2 to your report.
