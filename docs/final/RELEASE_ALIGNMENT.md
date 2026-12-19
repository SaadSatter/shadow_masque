# Release alignment plan (G4)

> **Historical (G4).** This plan is the G4 record. Since 2026-12-18 the current release is `g5-final-v2` (superseding `g5-final`); see [`RELEASE_NOTES_G5.md`](RELEASE_NOTES_G5.md). "Current candidate" below means the 2026-12-14 G4 state.

Dated 2026-12-12 (task G4-DOCS; decisions #305, #306, #308). **Current candidate (2026-12-14, later the same day): `gold-end-screen`, next section; `gold-controls-panel` before it.** Deadline: G4 recording Mon 2026-12-14 23:59 (#215).

**Purpose.** Today five places claim to be "the game" and none of them is the build Saad approved
(G4-AUDIT-2 section 5.8 and section 7). This plan makes all five name **one commit**:

| Place | State on 2026-12-12 (observed, read-only) | Must become |
| --- | --- | --- |
| Official repo `columbia-university-ai-games/final-saadsatter`, `game/` | G2/G3 snapshot of dev `main` a1d6e64; head 939a445 (2026-12-05, the professor's tool PR); 0 tags, 0 releases | A byte copy of the gold commit |
| Gold tag and release | none in either repository | One annotated tag on the gold commit, with a release note |
| Pages and browser build | `pages.yml` builds `main` on every push, so the page is whatever `main` holds: the G2/G3 build | The page built from the gold commit |
| Release archive | none | `game.zip`, a source archive and `SHA256SUMS`, attached to the release |
| README and local instructions | scroll README names TR-2 as default (observed 2026-12-12, before TR3-DEFAULT); the P02 build report says a page built without `--rival tr3` plays TR-2 | Instructions that run the gold commit's rival |

**What "one commit" means here.** A file cannot name the commit that contains it, so identity lives in four values
that are printed together in the release note and checked against each other:

1. `D`: the gold commit SHA on dev `main` (the merge commit that carries scroll, TR3-DEFAULT and the G4 docs).
2. The web **build hash**: `manifest.json` `build`, computed from every web file's SHA-256 by `tools/web/build.py`.
   The build is reproducible: two builds of f3fe8e1 in this task gave the same `manifest.json` (SHA-256
   `84aa0888e5ee6d9677f5814345f3f9f666a2dcd8947d174dd0f16210fbd97d0e`, build `7352927a`) and the same `game.zip`
   (SHA-256 `49727bb604bfa19c06cae0249e965576ebf3d967832ae70bbe8c948377ca836c`). Those are f3fe8e1 with TR-2 as
   the default (history, superseded by the `release/G4-RC` values in the section "G4-RC identity record" below).
3. The `game.zip` SHA-256.
4. The weights SHA-256 the build loads: `manifest.json` `weights_sha256`. For the gold build it must equal the TR-3
   hash `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (the default build, `tools/web/build.py:141,191`).

Owner key: **A** = an agent does it (named); **S** = Saad does it. Steps marked **APPROVAL** need Saad's explicit approval
under decision #305 ("Not without explicit approval: merge to main, official push, gold tag, production deploy, paid
evaluation, declaring Gold approved, converting drafts into Student decisions"). Nothing below was done yet on 2026-12-12; see "Outcome 2026-12-13" at the end of this file for what happened to each step.


## Gold candidate: gold-end-screen (2026-12-14)

Saad chose this build as the G4 Gold candidate on 2026-12-14. It is `gold-controls-panel` plus an end-of-duel popup (You Won, You Lost or Draw) with equal-size Rematch and Main menu buttons, on the online and hosted pages (PR #99); gameplay, AI, TR-3 weights, `game.zip` and evaluation configuration are unchanged.

| Item | Value |
| --- | --- |
| Development commit and tag | `2841d2a9f79fac4a93847b04fe07434448648bba`, annotated tag `gold-end-screen` (PR #99 merge) |
| Release | https://github.com/SaadSatter/shadow_masque/releases/tag/gold-end-screen |
| Web build | `37566ffd`; `manifest.json` SHA-256 `fe8d96e21eb0b41449c2aa6004db655402745d440ef554f486b7defdb6c922ca` |
| `game.zip` SHA-256 | `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` (unchanged) |
| Web build archive | `shadow-masque-end-screen-web-37566ffd.zip`, SHA-256 `d8b2e4eaa30e8ec9e213661f171a93f42e33b7b3932c7f174190655df13bee00` |
| Source archive | `shadow-masque-gold-end-screen-source.tar.gz` (`git archive` of the tag commit), SHA-256 `ccf2a99e994dccd9341c85d92db315b666f08058150cbcdcd148a95664e27538` |
| TR-3 weights SHA-256 | `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` (unchanged) |
| Full suite | https://github.com/SaadSatter/shadow_masque/actions/runs/49436636849: Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed |
| Runtime change from `gold-controls-panel` | `web/ui.js`, `web/online.js`, `web/main.js`, `web/ui.test.js` only |
| Official repository | `game/` synced from the tag commit; official tag `gold-end-screen` on the sync merge commit |

**Identity check: ALIGNED (2026-12-14).** A clean build of `2841d2a` gave web build `37566ffd`, and the hosted https://saadsatter.github.io/shadow_masque/ `manifest.json` is byte-identical to it.

The P03 and P04 playtests and the TR-3 evaluation used `gold-controls-panel` or earlier builds. The end screen changes no gameplay or AI, so their findings apply unchanged.

## Successor Gold candidate `gold-controls-panel` (2026-12-14, Saad's Option B)

Saad chose the Controls-panel build as the successor G4 Gold candidate (2026-12-14). The original `gold` tags (development `eb997e6`, official `f5c2cc0`) and their release files are unchanged and kept as history. The instructor has not approved Gold.

| Item | Value |
| --- | --- |
| Development commit | `c19f5004f76c183b127e99c331769c67a5fbc2c2` (merge of PR #87), tag `gold-controls-panel` (tag object `a6dce1a`) |
| Development release | https://github.com/SaadSatter/shadow_masque/releases/tag/gold-controls-panel |
| Web build | `1023d542` (`manifest.json` SHA-256 `420ae225c95ff28e2e03cebfb26ee21ff4a9de2ed3b79f0e60c7ed1a2fd74082`) |
| `game.zip` (engine and AI bundle) | `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67`, identical to the original Gold |
| Web build archive | `shadow-masque-controls-web-1023d542.zip`, SHA-256 `7af8a72db8dabed5f79170ffb7905157ceca95105bc025675365d8461e392721` |
| Source archive | `shadow-masque-gold-controls-panel-source.tar.gz`, SHA-256 `ea3b4b755262cfb06e729980f4d365199b29a7621e4c9bcb93d31b0f68ccb4ad` |
| TR-3 weights | `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab`, unchanged |
| Full suite on the exact commit | CI run https://github.com/SaadSatter/shadow_masque/actions/runs/49211981243 (push on `c19f500`): Python 3.11 and 3.12, each 4746 passed, 72 skipped, 49 xfailed |
| Pages deploy | run 49211981290 on `c19f500`, success |

**What changed against the original Gold (`eb997e6..c19f500`, files outside documentation):** `web/online.html`, `web/online.js`, `web/keys.js` (the Controls panel), `tests/test_online_controls_panel.py`, `tools/web/controls-smoke.cjs`, the one approved line in `tests/test_TR3_WIRE.py` (#342) and descriptive fields of `agent-config.json`. No file changed under `pop/`, `agents/`, `server/`, `rival_weights/`, `evaluation/` or `tools/rl/`: gameplay mechanics, AI behavior, weights, evaluation configuration and server protocols are unchanged.

**The six failures in PR #87's local run.** Three needed the optional `pygame` extra and passed once it was installed; three were the clean-tree evaluation guard, which fails on a working tree with uncommitted files and passed on the committed implementation. The CI run above, on a clean checkout of `c19f500`, has no failures.

**Build-identity check, 2026-12-14** (the commands in "Build-identity check" above, run in a clean worktree at `c19f500` with `SM_RIVAL` unset):

- local build `1023d542`, `manifest.json` and `game.zip` byte-identical to the release assets; the unpacked web archive equals the local build (`diff -rq` empty);
- hosted https://saadsatter.github.io/shadow_masque/ `manifest.json` byte-identical to the release (build `1023d542`); hosted `game.zip` `c5e16318…`;
- `sm_playtest.install()` returns `tr3`, local weights `7723bcee…7ab`;
- the source archive equals `git archive c19f500` (`diff -rq` empty); all four assets match `SHA256SUMS`.

Result: **ALIGNED.**

External verification: P03 (2026-12-13) played this build; see `playtest/LOG.md` section 12.

## Steps

| # | Step | Owner | Approval | Done when |
| --- | --- | --- | --- | --- |
| 1 | TR3-DEFAULT on `task/TR3-DEFAULT`: TR-3 the default for `play.py`, `python -m server --rival ai` and `tools/web/build.py`; TR-2 selectable; forced-error test; new manifest hash recorded | A: tech-lead, then QA, Evaluation Specialist (Gate 2), orchestrator (Gate 3) | none to build; Saad accepts at Gate 3 | Gate 3 closed; the report lists the tests that still pin TR-2 as default (existing-test edits need Saad) |
| 2 | Merge TR3-DEFAULT and the G4-DOCS branch `release/G4-docs` into `experiment/scroll` | S merges; A prepares the PRs | **APPROVAL: merge** | `git rev-parse origin/experiment/scroll` is the new tip `T` |
| 3 | Marker sweep: remove the two dependency markers (on TR3-DEFAULT, on cloudflare-default) from the docs and README and make each sentence plain. **Done on `release/G4-RC` (G4-RC).** | A: tech-lead | none (docs only) | `git grep -n '\[depends on \(TR3-DEFAULT\|cloudflare-default\)\]' -- README.md docs/final agent-config.json ':!docs/final/orchestration'` prints nothing |
| 4 | Land the Cloudflare default (`task/cloudflare-default` 70ed1e2: `python -m server` opens a public tunnel, `--lan` keeps LAN). Decision #304 says it is merged to `main`; in this worktree `git branch -a --contains 70ed1e2` lists only `task/cloudflare-default`, so this plan treats it as **not merged** until `git branch -r --contains 70ed1e2` shows `origin/main`. Its README and `ONLINE_PLAY.md` edits overlap the G4-DOCS README launch block; resolve in the merge | S (merge) / A (conflict resolution) | **APPROVAL: merge** | `git merge-base --is-ancestor 70ed1e2 <T>` exits 0 |
| 5 | Open the PR `experiment/scroll` into dev `main` (decision #306 route). Scroll is **not** a descendant of `main` (`git merge-base --is-ancestor f3fe8e1 main` is false) and `main` has orchestration records, session records and the ARCH-2 agent files that scroll lacks, so expect conflicts in docs; resolve with a merge commit, never a squash, and keep both sides' records | A: orchestrator prepares; S merges | **APPROVAL: merge** | dev CI (`ci.yml`, Python 3.11 and 3.12, full suite) is green on the PR head; `D` = the merge commit on `main` |
| 6 | **Pages deploys by itself on that push** (`.github/workflows/pages.yml`: push to `main`, then `tools/web/build.py`, then `actions/deploy-pages`). So step 5 is also the production deploy. Saad approves both together, or says to hold the merge until the recording has been taken from a local build | S | **APPROVAL: production deploy** (same act as step 5) | the Pages run for `D` is green; record its run id |
| 7 | Build-identity check (below) on `D`: local build, the Pages `manifest.json` and the release note agree | A: tech-lead or QA | none | the check prints `ALIGNED` |
| 8 | Release archive prepared locally: `game.zip`, `shadow-masque-<tag>-source.tar.gz` (`git archive`), `SHA256SUMS`, and a release note with `D`, build hash, `game.zip` SHA-256, weights SHA-256, the full-suite result line, the fallback demonstration command and result, the accepted defects (time-ups, humans' wider view, no H7, no live-model trial, unmeasured browser latency) and the TR-3 C1/C5 exception sentence | A: orchestrator | none to prepare | files exist; hashes recomputed twice are equal |
| 9 | Annotated gold tag on `D` (name chosen by Saad) and the GitHub release with those assets | S | **APPROVAL: gold tag, publish** | `git rev-parse <tag>^{commit}` equals `D`; `gh release view <tag>` lists the assets |
| 10 | Scratch-clone dry run of the official repo: copy `D` into `game/` of a scratch clone, run `python -m team validate` and `render`, run the official fast CI subset locally | A: tech-lead and auditor | none (scratch only) | validate and render report no error (the G4 team-tool checks are warnings until 2026-12-16 and errors from 2026-12-17, #215) |
| 11 | The one approved official push: PR into `final-saadsatter` `main` with `game/` equal to `D`, keeping the official template (#104); then the same tag on the official repo (the Gold milestone says to preserve the approved tag) | S | **APPROVAL: official push, official tag** | `gh api repos/columbia-university-ai-games/final-saadsatter/commits/main --jq .sha` is the pushed commit; official "Final" workflow (`.github/workflows/final.yml`) green; record the run id |
| 12 | Official identity check (below) | A: QA | none | prints `ALIGNED` for the official copy |
| 13 | Gate decisions issue #1 in the official repository: post or confirm the Gold decision text; recording and Braintrust replies | S | **APPROVAL: declaring Gold approved** | issue comment id recorded |

If step 11 is not done, the fallback is the existing official snapshot 939a445 (G2/G3), not a mix: do not push part of the
G4 build. To undo step 5 after the deploy, revert the merge commit on `main` (the next Pages run redeploys the previous
build) or re-run the workflow from the previous good SHA with `workflow_dispatch`.

## Build-identity check

Run from a clean checkout of `D` (or of the tag), with the release note's values in `EXPECT_*`:

```sh
set -eu
EXPECT_COMMIT=<D>                                   # from the release note
EXPECT_WEIGHTS=7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
test "$(git rev-parse HEAD)" = "$EXPECT_COMMIT"
test -z "$(git status --porcelain)"                 # a clean tree
OUT=$(mktemp -d)
uv run --frozen python tools/web/build.py --out "$OUT" > "$OUT.log"
python3 - "$OUT" "$EXPECT_WEIGHTS" <<'PY'
import hashlib, json, sys
out, want = sys.argv[1], sys.argv[2]
m = json.load(open(out + "/manifest.json"))
zip_sha = hashlib.sha256(open(out + "/game.zip", "rb").read()).hexdigest()
print("build", m["build"], "game.zip", zip_sha, "weights", m["weights_sha256"])
assert m["weights_sha256"] == want, "the page loads a different rival"
PY
# the hosted page serves the same build (decision #333: the working Pages URL, no custom domain):
PAGES_URL=https://saadsatter.github.io/shadow_masque
curl -fsS "$PAGES_URL/manifest.json" | python3 -c 'import json,sys; print("hosted build", json.load(sys.stdin)["build"])'
# the rival the page offers is the one the local game loads:
uv run --frozen python -c "import sm_playtest; sm_playtest.install(); from agents import modes; print('local weights', modes.verify_shipped())"
echo ALIGNED   # only reached if every line above succeeded and the printed values equal the release note
```

The three printed build values (local build hash, hosted build hash, release-note build hash) must be equal, the two
`game.zip` hashes (local and release asset) must be equal, and both weights values must equal `EXPECT_WEIGHTS`.
For the official copy (step 12) run the same block inside the official clone's `game/`, after:

```sh
diff -rq --exclude=.git --exclude=.venv --exclude=__pycache__ <dev checkout at the tag> <official clone>/game
```

which must print nothing, or only the differences the release note lists (the official template's own files live
outside `game/`).

## Instructions that must name the same build

After step 9, `README.md` (launch and replay block), `docs/final/GAME_MODES.md`, `docs/final/ONLINE_PLAY.md` and the
official root README must send the reader to the tag and the release note for the build identity, and must not hard-code a
commit SHA of their own tree. Their launch lines are the ones already in the root README: `play.py` (menu), `python -m
server` (online), `tools/web/build.py` (page). After TR3-DEFAULT none of them needs `SM_RIVAL` or `--rival` to get
the gold rival (`sm_playtest.py:31`).

## Open facts this plan cannot settle

- The hosted page is served at `https://saadsatter.github.io/shadow_masque/` (decision #333). The identity check uses
  that URL.
- Whether `task/cloudflare-default` is on `main` (step 4).
- Browser (Pyodide) latency and a two-machine online duel are unmeasured; the release note says so.
- The course schedule and any grader-side requirement not in the repository.

**Note, 2026-12-13 (G4-URL, decision #333).** The custom domain `shadowmasque.com` was never registered (NXDOMAIN at
8.8.8.8, whois "No match"). It was removed by decision #333 as a hosting configuration correction (`CNAME` deleted in
`96512eb`). No change was made to the game.

## G4-RC identity record (release candidate `release/G4-RC`, task G4-RC, 2026-12-12)

Verified on `release/G4-RC` commit `374d9111915f3552ceabe3966071fffc235840b7` (the head commit of the branch is in
`orchestration/reports/G4-RC-tech-lead.md`; commits after 374d911 change only documents, evidence text and the report). Two builds each,
`uv run --frozen python tools/web/build.py` and `python3 tools/web/build.py`, gave identical directories (the same values were also found on earlier
RC commits 41c6839 and 51635df):

| Build | `manifest.json` `build` | `weights_sha256` | `game.zip` SHA-256 | `manifest.json` SHA-256 |
| --- | --- | --- | --- | --- |
| Default (TR-3), what `pages.yml` builds | `140aa513` | `7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab` | `c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` | `8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7` |
| `--rival tr2` (rollback) | `9e5bdf8b` | `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` | `5d62aed9f712a6c4be75df0444bbe2180b04fb299d4fa231894b280d631edd2a` | `30025cde79a9e8bd49ed244fe2a1c2427177c3adf0a69269838fd448b2dc66f1` |

The local game loads the same rival: `uv run --frozen python -c "import sm_playtest; print(sm_playtest.install())"` prints `tr3`, and
`modes.verify_shipped()` after it prints the TR-3 hash. **`modes.verify_shipped()` alone, without `install()`, prints the TR-2 hash**
(the pin is moved by `install()`); the identity-check block above now calls `install()` first. These values are for the RC; the Gold values
are those of the commit `D` that Saad merges. Rebuild and compare on `D`.

*Added 2026-12-13 (G4-FINAL-FIX):* the RC values above equal the Gold values, verified on 2026-12-13 against the release assets (`game.zip` SHA-256 `c5e16318...ba67`) and the live manifest (`build` `140aa513`, `weights_sha256` `7723bcee...f0de7ab`), as recorded in the G4-FINAL-AUDIT report (read-only checks). The framing "for the RC" is historical.

## Outcome 2026-12-13 (added by G4-FINAL-FIX, decision #339)

The plan above is kept as written. This table records what happened to each step, from the decisions and the audit's live read-only checks. Both `gold` tags are frozen (#338).

| Step | Outcome | Evidence |
| --- | --- | --- |
| 5 and 6: merge the release candidate into dev `main` | Done. PR #83 merged as 58b2561 (head b162b76), CI run 49090498296, 3.11 and 3.12 each 4745 passed, 72 skipped, 49 xfailed; Pages run 49092236830 success. Hosting correction #333 (no custom domain; page at https://saadsatter.github.io/shadow_masque/). PR #84 merged as eb997e6 | #332, #333, #334 |
| 7: build-identity check | ALIGNED (dev: STATUS.md at 57876c5; official copy: `gate/G4-OFFICIAL-ID-qa` c2c3490, report `G4-OFFICIAL-ID-qa.md`, verdict ACCEPT; neither file is inside tag `gold`). Live manifest `build` `140aa513`, weights `7723bcee...f0de7ab` | #334 (identity result accepted), #338 |
| 8 and 9: release archive and dev tag | Done. Annotated tag `gold` (object 579cd8f) on eb997e6; release with `game.zip` (SHA-256 `c5e16318...ba67`), `SHA256SUMS`, `shadow-masque-gold-source.tar.gz`; CI push run 49094967543 on eb997e6 (same result line) | #335 |
| 10: dry run | Done: preliminary official dry run accepted at 9a14172 (#336); final official dry-run results accepted in #337 | #336, #337 |
| 11: official push | Done. Official PR #7 merged as f5c2cc0 (merge commit); CI runs 49096167836 (PR) and 49096658737 (push), all steps success including the agent-team validate and render steps; official tag `gold` (object 02f224a); no GitHub release object | #337 |
| 12: official identity check | ALIGNED | `gate/G4-OFFICIAL-ID-qa` c2c3490 |
| 13: Gold request and post | Not done. Saad's act: the Gold request and the discussion post are drafts, not posted; the recording is not made | #338 |

## Identity of the frozen Gold build, of later documentation-only commits, and of the documentation differences (added by G4-PUB, decisions #340 and #341)

Three separate facts. The original identity check above is **unchanged**; it was not weakened or edited. After this change `game/` and the tree are **not**
byte-identical to `gold`: the documentation files listed in `G4_DOC_ALLOWLIST.md` differ.

**(a) Exact identity of the frozen Gold build.** Run the "Build-identity check" above, unchanged, from a clean checkout of tag `gold`
(`eb997e601fb676e5cc77caccb87e4e5129586c1c`) with `EXPECT_COMMIT` set to that sha. Observed 2026-12-13 (G4-PUB, read-only; local build, Pages manifest and
weights compared):

```
build 140aa513 game.zip c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67 weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
hosted build 140aa513
local weights 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
ALIGNED
```

The check runs only at `gold`: its first assertion is `git rev-parse HEAD` equal to the `gold` sha, so on any later commit it stops by design.

**(b) Runtime and artifact equivalence of later documentation-only commits.** For a later commit `<main>` (the head of `main`, or of a documentation branch):

```sh
git diff --name-only gold <main>        # every path must match docs/final/G4_DOC_ALLOWLIST.md
# then build both and compare:
uv run --frozen python tools/web/build.py --out /tmp/out-gold   # in a clean checkout of gold
uv run --frozen python tools/web/build.py --out /tmp/out-main   # in a clean checkout of <main>
diff -rq /tmp/out-gold /tmp/out-main    # prints nothing
shasum -a 256 /tmp/out-gold/manifest.json /tmp/out-main/manifest.json /tmp/out-gold/game.zip /tmp/out-main/game.zip
```

Observed on the G4-PUB documentation branch (2026-12-13): every path from `git diff --name-only gold <head>` matched the allowlist (36 files at the time of the check;
the per-file result is in `orchestration/reports/G4-PUB-tech-lead.md`), the two builds produced identical directories (`diff -rq` empty, 77 files), `manifest.json` SHA-256
`8b66ca0867be8b6300bd0637654b4a0c9948e235526680ae127a202405265fe7` (`build` `140aa513`) and `game.zip` SHA-256
`c5e1631847139efb1be53c1410120dede76adc9368cc2a993ae29fd78538ba67` in both. This shows that the web build, its weights and the release archive are unchanged. It does not show
that the repository tree equals `gold`.

**(c) Documentation differences from `gold` to `main`.**

```sh
git diff --name-status gold <main>
git diff --stat gold <main>
```

Summary: the differences are Markdown documentation under `docs/final/` (the GDD, Configuration, Project plan, Tracker, Scope lock, Requirements checklist, Evidence index, WEB_BUILD,
GAME_MODES, this file, the discussion post, Gold-request draft and recording script, the Playtest Log version 1.1 with the P02 section, the verification protocol, and orchestration
records, decisions, task briefs and reports), the root `README.md`, descriptive strings and two added agent entries in `agent-config.json`, and one record index
`docs/final/orchestration/evidence-artifacts.tsv`. Nothing under `pop/`, `agents/`, `render/`, `server/`, `web/`, `tools/`, `tests/`, `evaluation/`, `assets/`, `rival_weights/`,
`.github/` or the lock files differs. The official repository's `game/` follows the same rule: it differs from `gold` only in the allowlisted documentation files copied from this branch.
