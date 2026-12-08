---
handoff_id: HO-PT-7-pickup-qa
task_id: PT-7-pickup
date: 2026-12-08
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-7-pickup-tech-lead.md@16b85ff (task/PT-7-pickup; work da43b68, engine e38c39c)
source_branch: gate/PT-7-pickup-qa
source_commit: see branch head
reviewed_commit: 16b85ff
verdict: ACCEPT
scope: pickup breaks disguise (decision #277, R-V21)
next_action: Gate 2 (hidden information) then Gate 3
student_decision_required: no
---

# PT-7-pickup: QA report

Verdict: ACCEPT. No findings of any severity.

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| `_pickup` clears disguise like DRAW, timing | yes | One-line diff `pop/versus.py:454`. My frame-by-frame parity test (both seats) shows the `disguised` flag and the other seat's figure kinds equal to DRAW at every frame; passes at 16b85ff, fails at dab7c21 (3 of 7 fail there, as it should). |
| Other seat sees only what R-V21/R-V18 allow | yes | Other seat's figure `kind` flips guard -> rival same as for DRAW; no new observation key (TL test and mine); deterministic same-seed trace identical. |
| Roll still applies to a drawn disguised rival | yes | `_contacts` untouched (diff); TL's replaced test sets the state directly and passes. |
| No other engine change | yes | `git diff --name-only dab7c21..16b85ff`: RULE_SOURCE_MAP, TL report, `pop/versus.py` (1 line), 3 tests. Nothing under agents/, render/, server/, web/. |
| Changed assertions documented | yes | Docstrings marked CHANGED; xfail replaced; listed in TL report. Reachability change (pickup no longer yields drawn disguised) is the intended #277 effect. |
| VERSUS_REPIN re-pin with history | yes | `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py`: e94b5d0 -> e38c39c, history comment; both pass in the full run. |
| DOWN with no sword on the cell keeps the disguise | yes | My test (negative control; passes at base too). |

## Tests run (uv, `uv run --all-extras pytest -q -p no:cacheprovider -rf`, clean tree at 16b85ff, run once)
Full suite: 4133 passed, 0 failed, 65 skipped, 41 xfailed, 10 warnings (583 s). (My test file was added after collection, so it is not in this count.)
My file: `tests/test_pt7_pickup_qa.py`: 7 passed at 16b85ff; 3 passed-as-expected-failures at dab7c21 (parity x2, interrupted pickup), 4 pass at both.

## The t14 bridge test, same environment comparison
`tests/test_gate_t14_qa_bridge.py::test_human_on_seat_b_uses_seat_b_keys_only`:
- uv env (`--all-extras`) at dab7c21: file skipped (no `yaml`). At 16b85ff: skipped, same reason. So 0 failures under uv, matching QA2.
- anaconda python3 at dab7c21: 1 failed, 17 passed. At 16b85ff: 1 failed, 17 passed. Identical; pre-existing, not caused by this change. The TL's failure was an environment difference (yaml present), and the uv suite hides it by skipping.
The 19 failures in earlier `full1.txt` did not reproduce under uv at the candidate.

## Not checked
- The t14 failure's cause (out of scope, pre-existing).
- Full suite at dab7c21 (not needed: the candidate has 0 failures).
- Baseline bots picking up swords while disguised (TL's open question): the full suite shows no regression; no behavioural evaluation was run (Evaluation Specialist's gate).
- Gate 2 judgement is for the orchestrator; I saw no hidden-information leak (no new fields).
