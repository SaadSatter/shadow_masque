---
handoff_id: HO-T40-qa
task_id: T40
date: 2026-11-30 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/T40-tech-lead.md@c2ba376
source_branch: gate/T40-qa
source_commit: see the commit that adds this file
reviewed_commit: c2ba3762fe176352e19afb47550b5e4a07502f6f (task/T40 code at 48b1b6d)
verdict: ACCEPT
---

# T40: QA report (Gate 1)

Status: done. No production code or existing test changed; no tests added (the
existing image test plus a scratch mutation covers the brief).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Outside copies match committed blobs (SHA-256) | yes | `shasum -a 256` of the five files in `shadow_masque_evidence/T38-qa-evidence/` equals `git show 3436466:<path> \| shasum -a 256` for each, and equals MANIFEST.md: local-2p 13fa70bb..., local-vsai-limit 03874ea5..., online-A-limit d5ff5e2f..., online-A 3707956a..., online-B 6d618e57.... Sizes 48022/42761/40995/40396/40100 match the MANIFEST. I only read and hashed the folder. |
| 2 | MANIFEST complete, recovery works | yes | Lists name, bytes, SHA, added commit 3436466, removed commit cea7429 (resolves: `git cat-file -t` = commit; its tree holds only MANIFEST.md and the two JSON files), outside path, recovery command. `git show 3436466:<dir>/<name>` returned bytes with the listed hash for all five. |
| 3 | Image test unedited and passing | yes | `git diff --name-only 328a753 c2ba376 -- tests` is empty. Passes on the tree. |
| 3b | Mutation: stray PNG makes it fail | yes | Scratch tree (git archive of c2ba376, own `git init`, outside the repo): test passes; after adding one PNG and `git add`, it fails with the AssertionError at test_frontend.py:238. |
| 4 | README diff controls-only and accurate | yes | +4 lines (one paragraph) only. Code: `play.py:94 RIG_KEYS = {"A": "e", "B": ";"}`; `play.py:124` RIG key sends "RIG" (same as an AI seat); `pop/versus.py:87 TRAPS_PER_RIVAL = 4`; VERSUS_SPEC.md:87 gives standing, free, plain floor ahead; linked file exists. |
| 5 | reports/T38-qa.md unedited | yes | `git diff 3436466 c2ba376 -- reports/T38-qa.md` is empty. JSON files still tracked. |
| 6 | Scope | yes | `git diff --name-status 328a753..c2ba376`: README.md, MANIFEST.md added, five PNG deletes, T40-tech-lead.md. Nothing else. |
| 7 | Full suite, clean committed tree | yes | Run on clean tree at c2ba376: `2526 passed, 33 skipped, 6 xfailed, 2 warnings in 582.88s (0:09:42)`, 0 failures. Skips include test_web_build.py:122 (PIL missing). |

## Findings
None reproduced.

Minor, unverified: the README says the key works "against an AI" and in
`--versus`; I confirmed this from code (`play.py:163`, `RIG_KEYS` mapping for
`ai`) but did not launch the pygame window.

## Not checked
Live play with the trap key (no display session); CI workflows (no change in diff).
Concurrent suites from other agents ran on the machine during my run (timing only).

## Student decision required
none
