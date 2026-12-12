---
handoff_id: HO-G4-KIT-qa
task_id: G4-KIT
date: 2026-12-12 ET
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/G4-KIT-tech-lead.md@8858436
reviewed_commit: 8858436b3e73dba276eb3bb19a7bf130a55355b5 (release/G4-kit)
source_commit: see the final message (gate/G4-KIT-qa head holding this report)
verdict: REJECT
scope: docs only; doc tests and cited tests, not the full suite
student_decision_required: no (the defect is a wrong command; Saad still owns wording, consent sentence and link grouping)
---

# G4-KIT: QA report (Gate 1)

Verdict: **REJECT** (one major finding, reproduced; everything else met). Load average at test time 16.8 (no timing-sensitive result reported).

## Findings

### QA-1 [major] The weights check printed in two places gives the TR-2 hash, never the TR-3 hash
- `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md` section 0.1 row 3 and `docs/final/G4_RECORDING_SCRIPT.md` "Before recording" row 1 say: `SM_RIVAL=tr3 uv run --frozen python -c "from agents import modes; print(modes.verify_shipped())"` must equal `7723bcee...de7ab`.
- Reproduced on 8858436: that command prints `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab` (TR-2). `SM_RIVAL` is read only by `sm_playtest.install()` (called from `play.py:610` and `server/__main__.py:120`), not by `agents.modes`. With `python -c "import sm_playtest; print(sm_playtest.install()); from agents import modes; print(modes.verify_shipped())"` and `SM_RIVAL=tr3` the output is `tr3` then `7723bcee...de7ab`.
- Expected vs actual: the build-identity step is written so that, run exactly as written, it always mismatches and the observer is told to "stop and say so". Fix: use the `install()` form above (or the form `RELEASE_ALIGNMENT.md` uses once TR3-DEFAULT lands), in both files.

### QA-2 [minor] Shot 8 is 0:10 for "read three or four holds and close with the commit and tag"
Arithmetic is right (4:45) but ten seconds will not carry the spoken text; shot 6 (0:50: CI, criteria table, exception in Saad's words) is also dense. The script's own rule 5 (cut shot 5, then 6) is the mitigation. Saad's dry run decides.

### QA-3 [note] Consent sentence, item (7)
The added sentence lives only in the new `VERIFICATION_PROTOCOL_G4.md`. `git diff f9fc812..8858436` does not touch `PROTOCOL.md` or `CONSENT.md`, so the frozen files (#126) are unchanged. The sentence is a change to the read-aloud consent for this session type, so it is a new version needing Saad's approval, as the file says. Not a defect.

### QA-4 [note] Tech Lead findings 1 to 3 agree with what I saw
The "eight links" grouping is marked INFERRED. V3's killing throw may not occur naturally; the protocol says to record "not reached" and not coach.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Key bindings in protocol and script match `play.py` VERSUS_KEYS and `web/keys.js` | yes | Seat A A/D/W/S/F/G/T, shift lshift; seat B arrows, `.` `/` `'`, rshift (play.py:86-91); E and `;` rig (play.py:95, keys.js RIG_CODE_TO_KEY). Protocol section 1 text matches; W+F throw and S+F sweep match the `versus_input` docstring. The script uses no key names |
| 2 | Every fix commit and test cited exists and covers the mechanic | yes | All shas resolve (23312f3, 66c3624, f6d20e6, a323cbd, ecc2b2a, d64250a, da00e71, 91aaa92, a518c71, ec1267c, f511ea5). Every cited test name exists by grep; ran them with the doc tests: `161 passed in 5.12s`. 23312f3 changes `play.py` air_attack plus `tests/test_pt_dk_fix.py`; ecc2b2a changes `server/match.py` plus `tests/test_rc4_throw_fix_c2.py`; `THROW_RELEASE=4`, `EPILOGUE_TICKS=10` in `pop/versus.py`. Spike columns 2 and 7 in room 2, one each in rooms 4 and 5: matches `pop/arena.py`. R-V52 and R-V53 exist in the rule map |
| 3 | Every shell command runs or is marked not runnable until the RC; run the fallback command | partly | Fallback command: `5 passed in 1.91s`. `play.py --playtest`, `server --rival/--neutral/--playtest` flags exist. The weights check does not give the expected value (QA-1). Commands needing TR3-DEFAULT are marked `[depends on TR3-DEFAULT]` |
| 4 | No fabricated link, result or playtest; official URLs resolve; TR-3 never called passing | yes | `gh api` read-only: official main is 939a445; GDD, CONFIGURATION, playtest/LOG, PROJECT_PLAN, TRACKER, game/README, coverage-map, handoffs (2 files), issue #1 ("Gate decisions", open) all resolve; `RELEASE_ALIGNMENT.md` and the protocol 404 and are marked as after the push. gdf.md exists. TR-3 text everywhere says failed C1 (146/256, 148) and C5 (186/704, 71); TR3-EVAL on `gate/TR3-EVAL` confirms those numbers and 7 PASS rows; the only "pass" statements are negations. No session or result is claimed |
| 5 | Script fits 3 to 5 minutes | yes | Shot lengths 15+105+25+25+35+50+20+10 s = 4:45; start times chain correctly (QA-2) |
| 6 | README links resolve or are marked [after merge] | yes | All relative links resolve except DECISION-292 and 293, which are marked **[after merge: `main`]** (both exist on `main` and `release/G4-gold`). Files named only in code spans (TR3-EVAL, P02 record, review packet) are marked after merge; they exist on the named branches |
| 7 | Whether the added consent sentence changes the frozen PROTOCOL.md (#126) | no change | QA-3 |

## Tests run
- `uv run --frozen --extra online --extra train --extra play pytest -q -p no:cacheprovider` on the seven doc tests plus the five cited test files: `161 passed in 5.12s`.
- The four fallback tests: `5 passed in 1.91s`.
- CI: `.github/workflows/ci.yml` runs Python 3.11 and 3.12 as the script says.
- I added no tests (docs-only task; the defect is a wrong command, reproduced above).

## Not checked
Full suite (brief). The `play.py` run itself, a session, a recording, Playwright (no browser change). The P02 record and the review packet contents (they are on other branches; only their existence was checked). That the packet sections 6.2, 6.5, 6.6 and "section 3" match the script's references.

## Requested next action
Bug Fix (docs only): correct the weights-check command in `VERIFICATION_PROTOCOL_G4.md` section 0.1 row 3 and `G4_RECORDING_SCRIPT.md` before-recording row 1 (QA-1). QA re-check is a read of two lines plus running the new command.
