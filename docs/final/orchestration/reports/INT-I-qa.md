---
handoff_id: HO-INT-I-qa
task_id: INT-I
date: 2026-12-05 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/INT-I-tech-lead.md@84842a8 (task/INT-I)
reviewed_commit: 84842a8eae427257e9867f59caff8cec671b69f7
source_commit: gate/INT-I-qa head (this commit: tests/test_qa_int_i_probes.py and this report)
verdict: ACCEPT WITH NOTES
scope: Gate 1 for INT-I (TR-2 pinned as playable rival, three front ends, empty-legal hunk, tests)
next_action: Gate 2 (AI seat touched), then orchestrator Gate 3; Saad decides the existing-test commit and the hunk
student_decision_required: yes (b980773 existing-test edits; keep or drop the empty-legal hunk)
---

# INT-I: QA report (Gate 1)

Verdict: ACCEPT WITH NOTES. No blocker or major finding reproduced.

## Full suite (once, at 84842a8 plus my one new test file; load average about 3 at start, another session's pytest ran concurrently)

```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider -rs
3456 passed, 34 skipped, 7 xfailed, 10 warnings in 908.67s (0:15:08)
```
`pytest --collect-only`: 3503 tests collected. 3456 passed includes my 8 new tests. Nothing failed, so the seven edited existing tests pass; their approval is still Saad's.

## Test-count discrepancy (INT-P 3441/34 vs TR-2-I 3448/33): cause
Skip reasons here (34): `anthropic` not importable (tests/test_provider_sdk.py:13, a module-level `importorskip`), `PIL`, `yaml`, 2 images not bundled, 6 original Level 1 not fetched, 8 "T28 line" pinned-trace/ppo-run-1 skips, 4 runtime skips ("guard walked", "deflected"). The difference is exactly explained by the `anthropic` package (the `model` extra) being installed in the TR-2-I environment and not in the INT-P one: a missing module makes the whole file one skip (1 skipped, 0 passed, 1 collected); with it, the file's 7 tests run. That gives +7 passed, -1 skipped, +6 collected, matching 3448+33 vs 3441+34 (totals 3488 vs 3482). Inferred from the arithmetic and from the skip list in my run (anthropic missing, same 34 count as INT-P); I did not install it to confirm (no dependency changes). CI (`.github/workflows/ci.yml`) installs `--extra train --extra online` only, so it has neither `play` nor `model`; expect its counts to differ from both.

## Acceptance criteria to evidence
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | Weights pinned by SHA, SHIPPED_* untouched, greedy, RIG_TRAP masked | yes | `shasum -a 256` of ppo-scroll-run-3.json = 254690a8...6ebab, 428,208 bytes; ppo-run-1 still 80e4a110...; `tests/test_int_i_pin.py` passes in the full suite |
| 2 | Three front ends use the pin via agents/modes.py and refuse a wrong hash | yes | diff: `verify_shipped` delegates to `verify_rival`; `RL_FILES` bundles only TR-2; refusal tests pass; server code untouched |
| 3 | New tests (E3 parity, E4 leak, hashes), red first | yes (red run not re-run by me) | tests present and passing; red claim (10 failed/4 passed at 77fc8e9) not reproduced |
| 4 | Mode validation, labelled | yes | my own re-launches below |
| 5 | Rollback plan with commands | not executed | file present (proposals/INT-I-rollback.md); I read it only, ran none of its commands |
| 6 | Play instructions verified by launching | yes | pygame dummy and web launched by me |
| 7 | Full suite, scope in paths | yes | line above; `git diff --name-only d046f33..84842a8` lists only brief paths plus the seven labelled existing tests and the TL report |

## Checks I ran
- ModeRival._answer hunk vs VersusRunner: the runner asks only `asking = [seats with a non-empty legal list]` (pop/versus_runner.py:340). The hunk returns None for an empty list after the cadence counter advances, which matches the runner's cadence (`frame % decision_every`) and does not log a fallback. My tests: empty list never reaches the controller and is no fallback; non-legal answer is still a logged fallback; the empty-legal state does occur for seat B in the seed-0 720-frame duel (so the hunk is exercised, not vacuous).
- E3 parity beyond the TL's one start: game path vs runner path inputs and final snapshot identical for seeds 1 and 7 (baseline in A, TR-2 in B, 900 frames) and for seed 3 with TR-2 in both seats. All pass, each non-vacuous (asserted that the seat acted).
- Determinism: same seed twice gives identical game input logs.
- E4: blind (`neutral=True`) and normal server matches: label only ("Rival" or "AI Model (trained)"); no hash, path, "scroll-run", "ppo-", RIG_TRAP or seed key in 200 to 300 ticks of messages (TL's test plus mine).
- pygame dummy: `play.py --mode ai --scale 2` exited 0, screenshot shows HUD "you (A) vs AI Model (trained) hearts 3".
- Web: built to scratch dir, manifest `weights_sha256` = 254690a8..., game.zip contains only `weights/ppo-scroll-run-3.json`; served on 8431, Playwright (Chromium, `tools/web/smoke.cjs` copy set to `ai`): frames 2 to 29, human moved, no console error; screenshot shows label "AI Model (trained)". Needs the CDN (internet). Server stopped, port verified free.
- Online server: `python -m server --rival ai --port 8433` started, HTTP 200, stopped, port free. (Message content is covered by the E4 tests, not a live socket by me.)

## Findings (none blocker or major)
- [minor, reproduced by reading] Stale text: `docs/final/GAME_MODES.md` ai row, `docs/final/WEB_BUILD.md`, CONFIGURATION.md and GDD still name ppo-run-1 (TL reported the same).
- [minor, observation] `tests/conftest.py` `PINNED_T22` skips (counted in the 34) name exactly the empty-legal divergence the hunk now fixes (e.g. tests/test_eval_T22_parity.py:68). I did not un-skip them (existing tests); they may now be passable and the skip reason may be obsolete. Unverified.
- [minor] E3 8-row expected-hash fixture and the 80-row determinism check from the proposal are not built (TL disclosed); parity here rests on 1 start for the TL plus my 3 seeds on the same arena start only.
- [note] The hunk changes in-game AI behaviour in no-legal-input frames; it is AI-seat plumbing and needs Saad's keep/drop decision. The existing-test commit b980773 is not approved; I reviewed it only for scope.
- [note] Hosted build ships weights and their hash to the browser by design (E4 holds for the server only).

## Not checked
Rollback commands; red-first run; real cocoa window and human play; Firefox/Safari; multi-room server load and the 0.04 s budget; live websocket content (relied on Match-level tests); the `anthropic` hypothesis by installing it.
