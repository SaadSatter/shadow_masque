---
handoff_id: HO-E1-I-tech-lead
task_id: E1-I
date: 2026-12-03 (ET)
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/E1-I.md@1efcf8c ; docs/final/orchestration/proposals/E1-revised.md@f05a7ab ; docs/final/orchestration/reports/E1-P-eval.md@f05a7ab ; docs/final/orchestration/DECISIONS-2026-11-28.md@1efcf8c (decision #202)
source_branch: task/E1-I
source_commit: bb1bed3 (base experiment/scroll 852d1d7; failing tests first at 6ba6453)
reviewed_commit: n/a
verdict: n/a
scope: implement the approved revised E1 protocol (D1 to D7 with #202 qualifications): new protocol document, BL-4, D6 one-claim guard, symmetry-reference wording, reporting helpers, R2/R3 generators (unrun)
acceptance_criteria: brief items 1 to 6 (table below)
tests_and_evidence: see "Tests run"
findings_and_limitations: see "Known limitations"; one existing test is superseded by D6 (below)
next_action: QA, then Evaluation Specialist (Gate 2), then Gate 3
student_decision_required: no
---

# E1-I: tech-lead report

Status: done, with one open item for the orchestrator (a superseded existing test).

## Work completed
Read the proposal and the E1-P report at `f05a7ab` and decision #202 first, and recorded them in the
header above and in section 0 of the new document. Wrote the failing tests first (`6ba6453`), then the
code (`bb1bed3`). No H7 file, ledger or `evaluation/heldout/**` content was opened and `run_h7` was never
run against H7: every guard test uses a synthetic sealed file in `tmp_path`. The seal is protected by a
test that compares git blob ids (names only, no content) of `PROTOCOL.md`, `h7_decision.py`,
`stats.py` and every `evaluation/heldout/H7*` and ledger file at HEAD against `aa2c0dd`.

## Paths
Created: `docs/final/evaluation/PROTOCOL-E1-revised.md`, `evaluation/e1_reporting.py`,
`evaluation/e1_variants.py`, `tests/test_e1_i_h7.py`, `tests/test_e1_i_reporting.py`,
`tests/test_e1_i_variants.py`, `tests/test_e1_i_docs.py`, this report.
Changed: `evaluation/controllers.py`, `tools/eval/run_h7.py` (both approved by #202).
Not touched: any existing test, `PROTOCOL.md`, `h7_decision.py`, `stats.py`, anything under `pop/`, `agents/`, `agents/rl/`, `tools/rl/`.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New document with E1-1, E1-2, section 3 supplement, D1 to D7 and the qualifications; provenance section (separate line from `aa2c0dd`, nothing overwritten); 62 % wording corrected to "measured on V7", H7 rate computed from H7's own reference games at the final evaluation only | Met | `PROTOCOL-E1-revised.md` sections 0 to 8; `tests/test_e1_i_docs.py` (7 tests) |
| 2 | BL-4: `baseline-disguise` and `baseline-weapon` registered in `evaluation/controllers.py` for dev and validation, refused for H7 | Met | `make_scripted`, `SPECIALISTS`, `check_dev_opponent`, `check_h7_opponent`; `run_h7(opponent=...)` refuses before the claim; tests in `test_e1_i_h7.py` |
| 3 | D6 guard: second claim on the same sealed file refused for any weights SHA unless an owner token file is present; refusal requires disclosure of the earlier result; failing tests first | Met | `run_h7`, `read_owner_token`, `DEFAULT_OWNER_TOKEN`; the D6 tests in `test_e1_i_h7.py` (token missing, empty, malformed, incomplete; same key; other file; refusal recorded; claim line records `second_claim`, `earlier_runs`, token) |
| 4 | "symmetry reference" wording in the H7 report output only; sealed `decide` unchanged | Met | `header.reference_label`, `symmetry_reference` block, printed line; test that `decide` on the saved rows equals the saved decision; blob-id test on `h7_decision.py` |
| 5 | Reporting helpers for D1/D2/D7, exact interval, sign test, on synthetic rows | Met | `evaluation/e1_reporting.py`; 22 tests including Clopper-Pearson reference values, the proposal's sign-test p values (1/256, 9/256, 37/256, 93/256) and its Wilson table value (4 of 8 gives 0.22 to 0.78) |
| 6 | R2 jitter generator with a fail-closed keep-out check run before any variant; R3 noise wrapper e = 0.05 with a fixed seed; unrun except in tests | Met | `evaluation/e1_variants.py`; 21 tests |

## Design notes
- **D6.** Ledger lines with `status: "claimed"` and the same `h7_sha256` count as earlier claims whatever the key. The same key still gets the old "already run" message (checked first, a token never overrides it). The token is a JSON file at `H7.second_claim_authorisation.json` in the repository root: outside `evaluation/` and `tools/eval/` and untracked, so it neither dirties the tree under decision #64 nor joins the frozen diff. It needs non-empty `authorised_by`, `date`, `disclosure`; its SHA-256 goes into the claim line.
- **BL-4.** The specialists run through `build("scripted", name=...)`, so the suite's existing `S` configurations are unchanged; nothing in `suite.py` selects a specialist yet (no scenario file or config letter names one). `describe` gives them a `source:` version hash that includes their own source file.
- **H7 opponent.** `run_h7` gained `opponent` (default baseline-4) purely as a refusal point; the H7 games still use the sealed `MvS`/`SvM`/`SvS` configs.
- **Supplement.** `report["supplement"]` is computed after `decide` and written beside it; it decides nothing. `_game` rows gain a `reason` field (the runner's outcome reason) so `draw:time_up` is counted without guessing. `decide` ignores extra keys.
- **Jitter keep-out.** The generator cannot read H7. The caller must pass S2, used and H7 cells as three non-empty sets of room cells; an empty or absent set raises `JitterError`. A rejected variant is listed with its reason, never silently dropped, and `verify_variants` re-checks every emitted start. The #165 separation (9 world columns) and guard (5 columns) rules are re-applied; a jittered cell that leaves its room, is not floor, or sits in any keep-out is rejected.
- **Noise.** e is a module constant; passing another value raises. The inner controller is always consulted first; the noise stream uses two draws per decision so it is fixed by the seed. `noise_seed(seed_key, row_id, seat)` derives the seed. The wrapper sees only `decide(observation, legal)`.

## Tests run
Targeted only; the full suite was not run (the orchestrator holds that slot). Command prefix `uv run --extra train --extra play pytest -q`.
```
tests/test_e1_i_h7.py tests/test_e1_i_reporting.py tests/test_e1_i_variants.py tests/test_e1_i_docs.py
76 passed in 0.34s

tests/test_t41_fix2_run_h7.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_t41_fix5.py tests/test_t41_h7_decision.py tests/test_t41_qa.py tests/test_t41_fix3.py tests/test_t28prep_h7_rule.py tests/test_eval_registry.py tests/test_eval_suite.py tests/test_architecture.py tests/test_eval_t08fix1_ledger.py tests/test_frozen_suite.py
1 failed, 210 passed, 1 warning in 7.05s
```
The one failure is `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run` (below). Failing tests were committed first (`6ba6453`); before the code, `test_a_second_claim_with_another_weights_hash_is_refused` failed as expected. An earlier run of `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` failed only because the tree was dirty before my commit; it passed after the commit.

## Findings
- **[major, needs an owner decision] `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run` is superseded by D6.** It asserts that a second claim for a different weights hash on the same sealed file succeeds; D6 (decision #202) requires the opposite. The brief forbids editing existing tests, so I left it red. It needs either an edit by someone authorised to change an existing test (replace it with the opposite assertion, which `test_e1_i_h7.py::test_a_second_claim_with_another_weights_hash_is_refused` already covers) or a recorded waiver. The full suite will show this one failure until then. Reproduce: `uv run --extra train --extra play pytest -q tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run`.
- No other regression found in the targeted set.

## Known limitations
- `tools/eval/run_h7.py` and `evaluation/controllers.py` now differ from the frozen commit outside the files `allowed_after_seal()` permits (that set is asserted exactly by an existing test, so I did not extend it). A real H7 run will therefore be refused by the frozen-commit check until a new freeze names a commit that contains this code. This is the "new seal line" the document describes; the new freeze is not done here and needs the Evaluation Specialist and Saad.
- The disguise and weapon specialists are registered but nothing in `suite.py` or any scenario file selects them; wiring them into a dev/validation run is later work.
- The jitter generator has no real inputs: nothing builds S2, used or H7 cell sets, and the real H7 cells can be read only by an authorised step. It was run on a synthetic start only.
- A second claim that the token allows still needs the human disclosure; the code records the token but cannot check that the disclosure was made.
- The cluster Wilson uses the stats.wilson function with fractional successes; it is labelled approximate, as required.
- Reporting helpers are tested on synthetic rows only; no real result file was fed to them.
- Full suite not run.

## Unresolved findings
The superseded test above.

## Requested next action
Commit to review: bb1bed3 on task/E1-I
What changed: a new protocol document (`PROTOCOL-E1-revised.md`); `run_h7` refuses a second claim on one sealed file for any weights hash without an owner token, refuses any opponent but baseline-4, reports "symmetry reference" and a supplement beside the unchanged decision; `controllers.py` registers the two specialists for dev and validation and refuses them for H7; new `e1_reporting.py` and `e1_variants.py` (reporting tables, exact interval, sign test; fail-closed jitter generator; fixed-e noise wrapper), none run on real data.
How to check it: `uv run --extra train --extra play pytest -q tests/test_e1_i_h7.py tests/test_e1_i_reporting.py tests/test_e1_i_variants.py tests/test_e1_i_docs.py` (76 pass); then the regression set above, expecting only the superseded test to fail; read `PROTOCOL-E1-revised.md` against decision #202 and the proposal sections 1 to 8; confirm `git diff --name-only 852d1d7..HEAD` lists only the paths above.
What I am unsure about: whether the owner token location and format suit Saad; whether the superseded test should be edited or waived; whether `reason` should be added to `_game` rows given the sealed row shape (it is an extra key `decide` ignores); whether the jitter rules (floor, same room, #165) match what the Evaluation Specialist wants for a real R2 file.
Touches the knowledge boundary or AI seat: no (no observation, action, legal list, macro or seat change). Gate 2 applies: yes, by the evaluation rule (baseline registration, evaluation harness, replay and held-out discipline, scenario generator), not because of a seat change.

## Student decision required
None. Open for the orchestrator, not Saad's voice: the disposition of the superseded test, and the new freeze before any real H7 run.
