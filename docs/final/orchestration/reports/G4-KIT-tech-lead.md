---
handoff_id: HO-G4-KIT-tech-lead
task_id: G4-KIT
date: 2026-12-12 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/G4-KIT.md@c60ab15
source_branch: release/G4-kit
source_commit: base f9fc812 (origin/release/G4-docs); work commit is the one this report is committed after
reviewed_commit: n/a
verdict: n/a
scope: documentation only (verification protocol, recording script, discussion post, README G4 links)
next_action: QA checks every cited commit, test name and path; orchestrator reconciles [after merge] and placeholder links
student_decision_required: yes (wording of the recording and post, the one added consent sentence, and which eight-link grouping)
---

# G4-KIT: tech-lead report

Status: done

## Work completed
- `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`: a 20-minute template with build-identity check (commit, weights SHA, manifest build), consent line, and checks V1 dive-kick input, V2 lethal spikes, V3 sword throw incl. the killing throw, V4 guards, V5 one TR-3 duel. Each has setup, steps, expected result citing the fix commit or test, and observation fields (observations before interpretation).
- `docs/final/G4_RECORDING_SCRIPT.md`: 8 shots, 4:45 total, each with window, command or file, timing; covers every item the brief lists.
- `docs/final/G4_DISCUSSION_POST.md`: post text with eight links, placeholders where unverified, a pre-post checklist.
- `README.md`: new "G4 deliverables (links)" section, relative links, **[after merge]** on files not in this tree.

## Paths
Created: the three docs above and this report. Changed: `README.md` (one inserted section; the brief names it).
`git diff --name-only f9fc812..HEAD` lists only these five files.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Protocol: dive kick (keys/WASD+F), spikes, throw timing, guards, TR-3 duel; setup, steps, expected with fix/test, fields, consent, build identity | yes | the file; test names grepped in `tests/test_pt_dk_fix.py`, `test_rc4_dk.py`, `test_pt6_impl.py`, `test_rc4_throw_r1.py`, `test_rc4_throw_fix_c2.py` |
| 2 | Recording script 3-5 min, windows/commands/files/timings, all topics | yes | shot table totals 4:45; fallback command copied from README |
| 3 | Post with eight links from the GDF reader via gh, placeholders | yes, with a caveat | see Findings 1 |
| 4 | README G4 section, relative links, post-merge marked | yes | `git diff` of README |
| 5 | No fabricated links | yes | official URLs used only where `gh api` returned the path (939a445); all others `<LINK: ..., unverified>` |

## Tests run
```
uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider tests/test_docs_pt9_sync.py tests/test_pt2_doc_qa.py tests/test_t41_docs.py tests/test_t41_fix2_docs.py tests/test_e1_i_docs.py tests/test_eval_t08fix1_docs.py tests/test_orchestration_config.py
53 passed in 2.97s
```
Full suite not run (brief: other agents run timing-sensitive suites).

## Findings
1. [minor] The course's own list of eight G4 post links was not found (gdf.md "Gate 4 evidence" gives about ten items; the G2/G3 post had six, #142). The eight are my grouping, marked INFERRED in the post. Saad should compare with the announcement.
2. [minor] The protocol's V3 killing-throw check may not occur naturally in 20 minutes; the protocol says to record "no killing throw reached" and offers a two-person option, never coaching (#300).
3. [minor] The protocol adds one consent sentence; `PROTOCOL.md` is frozen (#126), so it is a new version needing Saad.
4. [cosmetic] README links to `DECISION-292/293`, `TR3-EVAL.md` and the P02 record are not in this tree; marked **[after merge]**. The README edit is a README change; the brief orders it.
5. Not verified: no session, no recording, no run of the commands in the script on a Gold commit; the keys came from `play.py` `VERSUS_KEYS` and `web/keys.js` text, not from play.

## Known limitations
Placeholders remain by design: gold tag, CI run, recording, release assets, T43 and R-C official links, session record.

## Unresolved findings
None blocking.

## Requested next action
QA reads the four docs at the work commit on `release/G4-kit` and checks cited shas and test names exist.

Commit to review: see the final message (work commit) on release/G4-kit
What changed: new docs only plus a README link section; no code, tests or numbers
How to check it: the pytest line above; `git diff --name-only f9fc812..HEAD`; open each relative README link
What I am unsure about: Findings 1 to 3
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply)

## Student decision required
Saad rewrites the "say" lines and approves the consent sentence and the eight-link grouping. Not answered here.
