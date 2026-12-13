# G4-OFFICIAL-ID-qa — QA: official identity check (packet step 12)

Decision #337. Official PR #7 has been merged into `columbia-university-ai-games/final-saadsatter` `main` as merge commit `M = f5c2cc064372c4e64ae502b97bb06498396e8bf8`. Its parents are 939a445 and 5092a46, and its tree is `ff9082f`.

## Verify (read-only on the official repository)
1. Make a fresh clone of the official repository into a scratch directory, and set its push URL to `DISABLED`. Check out `M` and confirm the tree is `ff9082f8a0413b778a6065a6d676a28ca8f03b19`.
2. Run `diff -rq` between `git archive` of dev tag `gold` (`eb997e601fb676e5cc77caccb87e4e5129586c1c`) and the clone's `game/`. The result must be empty.
3. Run the build-identity block from `RELEASE_ALIGNMENT.md` inside the clone's `game/`, with `SM_RIVAL` unset and `PAGES_URL=https://saadsatter.github.io/shadow_masque`. Expected values:
   - build `140aa513`;
   - game.zip `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`;
   - hosted build equal to the local build;
   - `install()` returns `tr3`;
   - TR-3 weights `7723bcee…f7ab`.

   It must print `ALIGNED`. The clone's `game/` is not its own git repository, so replace the commit and porcelain lines with checks that the clone is at `M` and has a clean tree.
4. Confirm that no `gold` tag exists yet on the official repository: `git ls-remote --tags origin gold`.

Make no push, tag, PR or comment. Do not run the full suite.

## Output
Commit and push `docs/final/orchestration/reports/G4-OFFICIAL-ID-qa.md` on dev branch `gate/G4-OFFICIAL-ID-qa`, with the exact output lines and your verdict.
