# INT-I: TR-2 playable side-scrolling candidate, mode validation, rollback (tech-lead → qa → evaluation-specialist → Gate 3; #213–#216)

handoff_id: HO-INT-I · Agent `tech-lead` · Branch `task/INT-I` from `ml/TR-2-I` d046f33 (PR #46 head; PR #46 is NOT merged and this task does not merge it).

Consume first: `proposals/INT-final-candidate.md` and `reports/INT-P-tech-lead.md` @ cea49cb (task/INT-P); `reports/INT-P-qa.md` @ 795147c; `reports/INT-P-evaluation-specialist.md` @ f1826a7 (E1–E8 are requirements of this task); `reports/CI-T-qa.md` @ 658699f; decisions #212–#216.

Do (proposal sections 3.2 and 8, Gate 2 E3–E7):
1. Pin the TR-2 weights (SHA-256 254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab, from the run folder named in RUN-scroll-run-3-record.md) as a second `RIVAL_*` pair under `agents/rl/weights/`, leaving the `SHIPPED_*` ppo-run-1 pair untouched; greedy only; `RIG_TRAP` stays masked (#191). Verify the copied file's SHA before and after.
2. All three front ends (pygame `play.py`, web build `tools/web/build.py`, online `server`) use the pinned pair through `agents/modes.py`; each refuses a wrong hash. Avoid editing `server/__main__.py` (Saad has uncommitted Cloudflare edits to it on main); if unavoidable, keep the change minimal and list it in the report as a merge-conflict risk.
3. New tests (failing first): rule-fixed parity start game-path vs runner-path for the TR-2 pair (E3); no client message ever contains the AI controller, weights path or SHA, including blind mode (E4); encoder.py and macros.py byte-identical (hash prefixes 635138f621e826e9, 70a664a12bcfe4d7).
4. Mode validation, each labelled with machine and load: pygame (dummy driver AND one real cocoa smoke where possible, convert_alpha check), browser build built and served locally (measure Pyodide per-decision latency if feasible, E5), online server on free ports (never 8000/8765; stop your servers afterwards). Record exactly what was run and seen; what you could not run is listed as not run.
5. Rollback plan, scripted (E7): order scripted baseline default → `git revert` → official build 1e24720/939a445; not ppo-run-1 (encoder-invalid on scroll). Write it in `docs/final/orchestration/proposals/INT-I-rollback.md` with exact commands.
6. A one-paragraph "how Saad plays against TR-2 now" (exact command for pygame and for the local browser build) at the top of the report.

Existing tests: do NOT edit them in the implementation commit. If the pin breaks existing tests, put each needed one-line edit in ONE separate, labelled commit at the branch tip ("INT-I: proposed existing-test edits (awaiting Saad)"), list each test and reason in the report. Saad approves or rejects that commit.

Permitted write paths: `agents/rl/weights/**`, `agents/rl/policy.py`, `agents/modes.py`, `tools/web/build.py`, `evaluation/controllers.py` (POLICY_VERSION), `agent-config.json`, new `tests/test_int_i_*.py`, `docs/final/RL_POLICY.md`, `docs/final/orchestration/proposals/INT-I-rollback.md`, `docs/final/orchestration/reports/INT-I-tech-lead.md`. Nothing under `pop/`; no rule, key-map or observation change.

Acceptance: weights pinned with SHA checks; three front ends load TR-2; the new tests pass; full suite run once with `uv run --extra train --extra online --extra play pytest -q` and the real line reported; `git diff --name-only d046f33..HEAD` within the paths above; play instructions verified by actually launching.
Gates: 1 (qa), 2 (evaluation-specialist: AI seat, hidden information), 3. Not approved here: PR #46 merge, any merge to experiment/scroll or main, existing-test edits, H7, training, official push.
