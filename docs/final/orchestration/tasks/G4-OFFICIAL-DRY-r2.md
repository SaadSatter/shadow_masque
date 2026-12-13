# G4-OFFICIAL-DRY-r2 — Tech Lead: final official dry run on `gold` (scratch only)

Decisions #334 and #336. Repeat `tasks/G4-OFFICIAL-DRY.md`, steps 1 to 7, with the dev source set to tag `gold` = `eb997e601fb676e5cc77caccb87e4e5129586c1c`, not origin/main. Start from your previous report on `release/G4-OFFICIAL-DRY` @ 9a14172. The same prohibitions apply: no push, PR, tag or comment on the official repository.

## Add to the report
- The official base SHA, and the proposed official commit: make it in the scratch clone and report its SHA. It stays local and is not pushed.
- `diff -rq` between `git archive gold` and the clone's `game/`, which must be empty.
- validate and render output, and the official fast-check result lines.
- The build-identity result, which must be ALIGNED, with the hashes.
- The full list of changes outside `game/`, with each file marked A, M or D. List any deletion or modification other than those expected from the drafts and `game/CNAME`.
- Confirm that signed statements (T1 to T4, P02), production-agent evidence (origin notes, handoffs, coverage map, R-C) and the evaluation disclosures (TR-3 REJECT and exception) are present unchanged in the proposed tree.
- Update `drafts/official/G4-OFFICIAL-PATCH.md` for `gold`.

## Output
Commit and push the report `docs/final/orchestration/reports/G4-OFFICIAL-DRY-r2-tech-lead.md` on `release/G4-OFFICIAL-DRY`.
