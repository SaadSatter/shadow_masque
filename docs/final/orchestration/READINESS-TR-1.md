# Training readiness package: first improved training run (TR-1)

Orchestrator, session cb3e2471, 2026-12-03. **For Saad's approval. Training is not authorised by this document** (#197, #204, #205).

## 1. Frozen code

| Item | Value |
| --- | --- |
| Run commit `C` | `experiment/scroll` **03ead03f4a9d267d2037b72a09c7d9b6f2982d4a** |
| Contents | integration of PRs #24, #32, #36, #34 (852d1d7), #39 M3-F, #40 E1-I, #42 M4-FA, #43 M5 |
| Full suite on `C`'s tree | `uv run --all-extras pytest -q`: **3281 passed, 33 skipped, 6 xfailed, 21 warnings in 509.52s** (run on the trial merge whose tree is byte-identical to `C`, verified by `git diff --quiet`) |
| Spec evidence commit | TR-1 measured at local merge c1f7389; `git diff c1f7389 03ead03 -- tools/rl agents/rl` is **empty** |
| Clean run checkout | separate worktree `../sm-run-03ead03`, detached at `C`; `git status --short` **empty** at 2026-12-03T19:36:54Z. The main checkout holds Saad's uncommitted Cloudflare edits and is **not** used for the run |
| Sealed artifacts | `evaluation/heldout/**` identical at `aa2c0dd` and `C`; original seal `aa2c0dd` and H7 untouched |

## 2. Exact command (run from `../sm-run-03ead03`)

```
uv run --frozen --extra play --extra train python -m tools.rl.train --out tools/rl/logs/scroll-run-2 --seed 0 --seconds 5100 --workers 2 --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50 --broad-eval-every 25 --broad-eval-seeds 1
```

| Setting | Value | Status |
| --- | --- | --- |
| Seed | 0 | approved (#183) |
| Workers | 2 | approved (#197) |
| Runtime cap | 5,100 s (cap checked between updates; expected end 5,130–5,200 s vs course limit 5,400 s) | approved (#183); **confirm** it stands with the broad check on |
| Output folder | `tools/rl/logs/scroll-run-2` (untracked, not git-ignored; never committed) | **proposal** |
| Opponent mix | 25 % baseline-4, 15 % disguise, 10 % weapon, 50 % self-play; baseline-4 substituted for self-play until the first snapshot (update 6) | approved (#204) |
| Broad greedy check | every 25 updates, one fixed dev seed | approved (#203) |
| All other settings | sealed `TrainConfig` defaults (listed in the spec) | sealed |

## 3. Expected throughput (measured, no optimiser steps)

About 1.0 s per update before the optimiser plus 0.11 s amortised broad check (two workers, untrained learner, short games): **at most ~4,600 updates**. With run 1's rate (3.06 s) ~1,500–1,620; with M3's estimate (7 s) ~660–710. Every case clears the 100-update floor. The optimiser cost was not measured. The real figure comes from the run's `elapsed_s`. Expected resource use: two worker processes on this machine, output tens of MB under the run folder.

## 4. Floor, validation and candidate rules

- **Integrity and floor (approved, #183; `python -m tools.rl.completion tools/rl/logs/scroll-run-2`):** stop reason `time_cap`/`max_iters`; zero policy errors; weights exported; final check not failed; all numbers finite; ≥100 updates; ≥50,000 macro decisions; mean `train_win_rate_vs_baseline` over the last 20 updates > first 20. A crash, error, failed check or missed floor is a result, not a retry; a second run needs a new decision.
- **Caveat:** the learning-signal sample shifts (≈75 % baseline-4 games in updates 1–5, ≈25 % after). The criterion stays; the report shows the fixed-opponent greedy series beside it, labelled diagnostic.
- **Development validation (no H7):** M3 diagnostics per update and per broad pass; stalemate = `draw:time_up`, aborts separate; E1-revised tables on tuning and validation scenarios. The final 128-duel check is a smoke check on training starts and is **not comparable** with run 1's 120/128.
- **Candidate selection and export:** last weights exported; no checkpoint chosen by any score; one candidate (this run's weights SHA-256); nothing written to `agents/rl/weights/**`; replacing the shipped policy is a separate decision.
- **H7:** not consulted. Reserved for one final frozen candidate, one claim, greedy only; a new freeze naming the candidate commit is required before any claim.
- **Training summary (#204):** requested mix, actual counts and frequencies, substituted count, first usable snapshot, per-opponent performance aggregated over ≥10 updates. These are in `config.json` and `log.jsonl`. The optional reporter script was not built (#205), so the orchestrator assembles the summary from the logs by hand.

## 5. Accepted work and verdicts

| Line | Gate 1 (QA) | Gate 2 (Evaluation Specialist) | Gate 3 |
| --- | --- | --- | --- |
| Integration of #24, #32, #36, #34 | INTEG-check ACCEPT (3713793) | n/a | suite 2982 passed |
| H7 incident | — | — | CONFINED; H7 retained (`INCIDENT-H7-2026-12-03.md`) |
| E1-I (+c1, c2, T2) | ACCEPT WITH NOTES (eb09cb4, 856dc76, 8ac4e43, 4afa9ec) | ACCEPT WITH NOTES (64dd109, 7d062d6) | closed, merged #40 |
| M3-F (+c) | ACCEPT WITH NOTES (a7eb1b1, 9f41b56) | ACCEPT WITH NOTES (37ea1fb) | closed, merged #39 |
| M4-T, M4-FA (+c1, c2) | ACCEPT WITH NOTES / ACCEPT (242ad54, d559ca6, e09a88b) | ACCEPT WITH NOTES (608d4cd, 41c21fc) | closed, merged #42 |
| M5 | ACCEPT WITH NOTES (282859b) | ACCEPT WITH NOTES (53f83f6) | closed, merged #43 |
| TR-1 spec (r1) | — | ACCEPT WITH NOTES (7fda35f) | closed (f970bfe) |
| TR-X protocol (r1) | — | separate-reviewer ACCEPT WITH NOTES (d7061a5) | closed (769e06c); scope Option 1 (#205) |

All workers ran `claude-sonnet-5-5` (transcript metadata, `verify_models.py`).

## 6. Provenance and rollback

- **Before the run:** record `git rev-parse HEAD` (= `C`) and an empty `git status --short` in the run worktree, with the time. **After the run:** record `config.json`, `summary.json`, `log.jsonl`, stdout, start/end time, exit code, weights SHA-256, the command line, and `git status --short` showing nothing staged or committed under `tools/rl/logs/`. No source edit between freeze and run end.
- **Rollback:** the run writes only under `tools/rl/logs/scroll-run-2`, so rollback means moving that folder aside. The shipped `agents/rl/weights/ppo-run-1.json`, the seal `aa2c0dd` and H7 are untouched. To abort mid-run, interrupt the process; no weights are exported.

## 7. After training (not part of this approval)

- Re-measure specialist divergence on the trained checkpoint (exploratory, #204).
- Greedy-vs-sampled experiment: Option 1, 1,584 games, using the TR-XR runner (in progress, not a prerequisite). It needs its own execution package and approval.

## 8. Decisions requested

1. Approve the run as specified in sections 1–2.
2. Output folder name `scroll-run-2`.
3. Keep `--seconds 5100` (recommended by ML Agent and reviewer) or set another cap.
4. Approve the three non-gating report sections: mix fidelity, a no-regression comparison with the sealed run-1 policy under E1 conditions, and the stalemate share at the first and last broad check.
