---
handoff_id: HO-PT-6-impl-qa
task_id: PT-6-impl-qa
from: qa
to: orchestrator
consumed: docs/final/orchestration/reports/INT-PT6-merge-tech-lead.md@706c125; docs/final/orchestration/reports/PT-6-impl-tech-lead.md@83e8821 (incl. r2)
reviewed_commit: 706c125 (code d00e271, merge f6d20e6)
source_commit: gate/PT-6-impl-qa head (tests + this report)
verdict: ACCEPT WITH NOTES
---

# PT-6-impl QA (Gate 1)

## Verdict
ACCEPT WITH NOTES. No blocker or major finding reproduced.

## Suite counts (kept separate)
Full suite, once, clean tree at 706c125, `uv run --all-extras pytest -q -p no:cacheprovider -rfE`:
`4050 passed, 61 skipped, 38 xfailed, 10 warnings in 902.28s`
passed 4050, skipped 61 (35 pre-existing + 26 history ids), xfailed 38 (12 + 26 pending counterparts, never counted as passes), excluded 0, failed 0, errors 0. Identical to the Tech Lead's count.
My added file `tests/test_pt6_impl_qa.py` was created after collection, so it is NOT in those numbers: run alone, 21 passed.
`uv run --all-extras python tests/run_pre_pt6_history.py`: 26 passed in 16.49s (at 254aab7).

## Acceptance criteria -> evidence
| Criterion | Met | Evidence |
| --- | --- | --- |
| Spike rule: every route, sprung or not, any hearts; airborne survives; guards immune and spring; downed body not pushed; legal-but-lethal executable; spawn legality | Met | Code read of `Duel._spike_check`, `_guard_near_cells`, `_hit` (versus.py). TL tests in test_pt6_impl.py / test_pt6_spikes_qa.py pass. My probes: guard-hit push (`Duel._hit`) onto spikes at 1 and 3 hearts, timers 0 and 9, both seats, both directions (at 1 heart the hit kills first, dead either way; at 3 hearts `died:spikes` on the spike cell); downed body next to spikes survives a hit; STEP_RIGHT and RIGHT legal toward spikes. |
| PT-4, PT-5 survive | Met | Their QA files are in the full suite (passed); `git diff f6d20e6 706c125 -- pop agents evaluation` empty; versus.py diff vs 254aab7 shows the PT-4 throw hunks and PT-6 hunks only. |
| Byte identity vs 9b551c8 | Met | `git diff --stat 9b551c8 706c125 -- agents/baseline.py agents/macros.py agents/versus_baseline.py agents/rl` empty; weights blobs 38b203ce and 8963f03b equal at both commits. |
| 26 history skips | Met | The 26 test files' bars are absent from `git diff 254aab7 706c125 --stat` (test_versus_baseline, gate_t05 x3, t43_qa, t44c1_recovery untouched; t44c1_qa only the repin); skip list and reasons in tests/conftest.py; history runner 26 passed; 26 counterparts are xfail(run=False). |
| Bot resolution | Met | make_scripted resolves `-spk1` names through `agents.spike_aware.FACTORIES`, unknown names raise, describe() records version `spk1` and `bot_module`. spike_aware.py reviewed: the only override is `_enter` returning DEAD for step/climb onto SPIKES; `__class__` swap guarded by an exact-type check. |
| Changed existing assertions are D4-kind or direct contradiction | Met | The visible changes in the diff are the PT-4 throw edits (#266 D4), repins, the B4 skip and the regenerated goldens, all documented in the Tech Lead report table. |
| Hidden info | Met | Only `pop/versus.py` changed under pop/server/web/render; no `observe`/`legal_actions` code touched; observation key list unchanged (TL test plus my test); legal list identical with or without spikes ahead (apart from RIG, pre-existing and tile-dependent). |
| One full suite | Met | See counts above. |

## Findings
No reproduced findings.
Notes (not defects):
1. [minor, unverified-in-scope] `_spike_check` tests `posture == "standing"` and not `_airborne`; a body in any other posture (hanging, falling) is not tested. Falling landings were exercised by TL tests; I did not build a route that leaves a grounded rival non-standing on a spike cell and found none.
2. [minor] TL known gaps stand: model prompt `rules="versus"` has no caller; GDD/PT-9 text still says careful steps are safe; row ids R-V-PT6a-d are placeholders; pin f6d20e6 requires that the branch is never squashed or rebased.
3. [minor] My `test_a_standing_jump_that_lands_on_a_spike_cell_kills` asserts only a weak property (a flip from col 1 does not end alive on the spike cell); it does not show that a hop landing is lethal.

## Not checked
Browser build and Playwright; paid calls; bot win-rate quality (counterparts deliberately unmeasured, #270); Gate 2 (Evaluation Specialist) scope.
