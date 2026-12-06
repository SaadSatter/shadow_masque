---
handoff_id: HO-PT-2-DOC-evaluation-specialist
task_id: PT-2-DOC-eval
date: 2026-12-05
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-2-DOC-qa.md@d8a593e (gate/PT-2-DOC-qa)
reviewed_commit: d8a593e
verdict: ACCEPT WITH NOTES
---

# PT-2-DOC-eval: Gate 2 and H7 protocol confirmation (#234)

Scope: documents and code read only. No game run, no training, no `evaluation/heldout/**` file opened, `run_h7` not run, no scenario, scoring, criterion or single-claim text changed. Tests run: `tests/test_pt2_doc_qa.py tests/test_t41_h7_decision.py tests/test_e1_i_h7.py`, 46 passed.

## (1) Accuracy of PT2_IMPACT.md and H7 disclosures 7 to 9

Checked against `reports/PT-2-eval.md` (a488ea1): all match.

| Claim in the documents | Source | Result |
| --- | --- | --- |
| 19 of 408 changed (4.7%); 391/10/7 both ways | PT-2-ml, my F1 | matches |
| Re-check 147/10/3 both ways, 6 changed, all greedy-b4, 160 games per side | PT-2-eval table | matches |
| Wins 34 to 276 frames later; shipped rival attacker, baseline-4 flier | F1, F2 | matches |
| Rule: lunge misses from move frame 7, standing and running, guards unchanged, parry kept | `pop/versus.py` @ f1b3c13 (`_flier_clears_lunge`; the block branch is tested before it, so parry is kept; guards excluded by `isinstance(... Rival)`) | matches code |
| Claim no more than "no game changed result in 408 (ML) and 160 (re-check)"; flip-overs unmeasured; `FLIP_CLEAR_FROM` single constant; few start clusters; 5 replicates | F3, F4, F6 | matches |
| Unchanged aggregates do not show the six criteria hold; D2 qualifier (about 37.0 vs 38.5) preserved | comparability section | matches, not overclaimed |
| TR-1 checkpoint a6fac3c8 not in `agents/rl/weights` | PT-2-eval | matches |

No overclaim found. Disclosure 7 says the impact analysis was completed "before H7 execution", which is true, and says weights, observations and interface are unchanged, consistent with my boundary check.

Notes (minor, no action needed):
- N1. PT2_IMPACT says "a jumping rival"; the code and my report say "a rival whose flip is in flight" (`airborne_jump`). Same thing; the code term is the more exact one.
- N2. My PT-2-eval text said C must descend from 5df943e; the documents say f1b3c13. f1b3c13 is the code commit and is an ancestor of 5df943e (report only), so f1b3c13 is the correct and weaker-or-equal constraint. Use f1b3c13.
- N3. The documents correctly give no H7 number and no comparison across versions.

## (2) Does the sealed H7 protocol remain appropriate for the revised candidate? Yes, with one manual check.

Read: `evaluation/h7_decision.py`, `evaluation/stats.py`, `tools/eval/run_h7.py`, the H7 package. Hashes now equal the package values: `h7_decision.py` a02144ae...52b1, `stats.py` 9ac0fb37...d66d0; `git diff aa2c0dd HEAD` on both is empty.

- **Both arms at one commit C.** `run_h7.play` plays the 16 policy rows (`MvS`, `SvM`) and the 16 reference rows (`SvS`) in one process from one working tree, so R-V22a applies to both arms identically. The reference is played live at C, not read from stored pre-rule numbers; no stored old-rule reference enters the decision. Assumption holds.
- **Symmetry reference.** `SvS` rows for seat A and seat B use the same seed and the same two controllers (`n` only changes `row_id`), so they are the same deterministic game read from both sides. Wins minus losses is 0 by construction for any engine that is deterministic, which R-V22a is (no randomness, no seat term; the rule keys on `other.seat` only to read the flier's own move frame). The `SYMMETRY_TEXT` claim is therefore unaffected. R-V22a can change which game is played in the mirror (baseline-4 does flip) but not the symmetry.
- **Denominator 16.** `decide` scores only the 16 policy rows (`wilson(score, N_GAMES)`); `_validate` rejects anything but 8 starts in both seat orders; the reference must be the same 16 keys. The rule adds no row, removes none, and the game-length limit is unchanged. Denominator unaffected.
- **Thresholds** (FAIL upper < 0.5, ACCEPT lower >= 0.25, >= 4 wins, W-L >= reference). Set before the rule and not retuned. The rule is one-sided against the policy in development (it removes stabs the policy used to get on a flipping baseline-4), delayed wins by 34 to 276 frames and changed no result in 408 and 160 games. The bar is a deliberately loose "not collapsing" bar. Residual exposure: a delayed win could in principle become a draw at the 3,600-frame limit, which would lower score; this is unmeasured and small, and it is a property of the candidate under the new engine, which is exactly what H7 is meant to measure. Not an invalidation.
- **Single claim.** Unchanged and unaffected. The claim line is written before the first game; a crash consumes it. R-V22a gives no reason for a retry.
- **Does R-V22a invalidate any assumption?** One: the sealed pre-rule frame of mind that development numbers predict H7. That was never a protocol assumption; disclosure 7 already says development and H7 numbers are not comparable.
- **Gap (manual check, no code change).** `check_frozen` requires only that the frozen commit is an ancestor of HEAD and that the diff `frozen..HEAD` is within `allowed_after_seal()`. Nothing in code enforces that C descends from f1b3c13. The constraint rests on the frozen-commit record. Suggest Saad or the orchestrator confirm `git merge-base --is-ancestor f1b3c13 <C>` at element 1 and record the output. Cheap, read-only, and no protocol edit.
- **Not verified here:** the determinism of the two `SvS` replays under the new engine (package section 5 already lists it as an assumption). It follows from engine determinism (AGENTS.md) but I did not run it.

## (3) Targeted revalidation: not required; optional bounded proposal for Saad

Nothing requires revalidation before H7. If Saad wants the two unmeasured assumptions closed first, here is a bounded, development-starts-only proposal. Not run, needs Saad's go-ahead.

- Scope: `SvS` mirror determinism and symmetry under R-V22a, plus draw-at-limit exposure of the candidate.
- Games: 16 `SvS` games (the 8 `TUNING_STARTS`-based dev starts, both seat orders, same seed; check identical trace hashes and W-L = 0) plus 16 `MvS`/`SvM` games with the shipped weights on the same starts (count draws that end by the 3,600-frame limit). 32 games in total.
- Time cap: 5 minutes (development measurements ran at about 0.07 s per game, so seconds to a minute is expected). No training, no `evaluation/heldout/**`, no `run_h7`.
- Read-only and uses existing measurement tooling (`tools/rl/pt2ml_measure.py` pattern). Results would be development-only and labelled so, never H7 evidence.

## Gate 2 headings

Leak findings: none found. Probed: the f1b3c13 diff (engine state only, unreachable from `observe`), `run_h7` play loop and `h7_decision` inputs (results only), the H7 package text. No seat input changed.
Baseline fairness: unchanged. Same rule for both seats and for baseline-4 in the mirror.
Reward and training method: unchanged, not re-run. No checkpoint chosen by evaluation score.
Checkpoint reproducibility: unchanged; weights `254690a8...6ebab` per the package; not re-hashed here (no weights touched, documents-only task).
Train / held-out separation: no heldout file opened or read; `evaluation/**` unchanged by this task.
Evaluation validity and confounds: protocol remains valid at a C that descends from f1b3c13; confounds as disclosed (rule after development evidence, one seed, development starts, few start clusters, effective n between 8 and 16). Development and H7 numbers must not be compared.
Local inference performance: not measured (no inference code changed); no number claimed.
Replay and fallback: no replay or fallback code touched. T44 pre-rule replay loss accepted by Saad (#232) and stated in PT2_IMPACT. Fallback and abort handling in `run_h7` unchanged (aborted rows FAIL by the sealed rule).
Training-run readiness: not applicable (no training proposed). H7 is not ready until C exists, descends from f1b3c13, and Saad answers the open questions in the package (elements 1, 3, 4, 9, 13).

## Student decision required
Saad: (a) run the optional 32-game development revalidation above, or proceed without it; (b) whether to record the `merge-base --is-ancestor f1b3c13 C` output at element 1.
