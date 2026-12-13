---
task: G4-OFFICIAL-ID-qa
role: qa
reviewed_commit: f5c2cc064372c4e64ae502b97bb06498396e8bf8 (official main, merge M)
consumed: brief docs/final/orchestration/tasks/G4-OFFICIAL-ID-qa.md @ ff8ea14
verdict: ACCEPT
---
# G4-OFFICIAL-ID-qa: official identity check (packet step 12)

Read-only on the official repository: fresh clone in scratch, push URL set to `DISABLED`. No push, tag, PR or comment. Full suite not run (per brief).

| # | Criterion | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Clone at M, tree ff9082f | met | `HEAD` f5c2cc064372c4e64ae502b97bb06498396e8bf8; tree ff9082f8a0413b778a6065a6d676a28ca8f03b19; parents 939a445993ad9b93fbcf16fef6307cab676a013a, 5092a463691126f72568ddc793dd984991b37752; push URL `DISABLED` |
| 2 | `git archive` of dev `gold` eb997e6 vs clone `game/` | met | `diff -rq` printed nothing, exit 0 |
| 3 | Identity block, `SM_RIVAL` unset | met | output lines below; `ALIGNED` |
| 4 | No `gold` tag on official | met | `git ls-remote --tags origin gold` printed nothing (all tags: none) |

Note: dev repo does have `gold` -> 579cd8f (annotated tag object; peels to eb997e6). That is the dev repo, not the official one.

## Exact output lines (identity block, run in clone `game/`)
```
clone at M
clean tree
build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
hosted build 140aa513
install tr3
local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
ALIGNED
```
Commit and porcelain lines were replaced by checks that the clone is at M (`git -C .. rev-parse HEAD`) and that its tree is clean (before and after the build: 0 porcelain lines).

## Findings
None.
