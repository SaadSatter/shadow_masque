---
handoff_id: HO-PT-1R-ML-ml-agent
task_id: PT-1R-ML
date: 2026-12-06 ET
from: ml-agent
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1R-ML.md@25c8f6e; docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@25c8f6e; docs/final/orchestration/reports/PT-1-tech-lead.md@815e6bf
source_branch: ml/PT-1R-ML
source_commit: b3f84ac
reviewed_commit: n/a
verdict: n/a
scope: read-only TR-2 / H7 impact of a human-only full-viewport view
next_action: orchestrator takes the assessment to Saad with the PT-1R-A options
student_decision_required: yes
---

# PT-1R-ML: ml-agent report

Status: done (analysis only; no training, no weights, no heldout, no run_h7).

## Work completed
Read the sight, window, observe, encoder, bridge and draw-list code at b3f84ac, measured the window-versus-figure-sight geometry on the six-room arena, and assessed TR-2, H7 and claims.

## Findings

### 1. Can TR-2 stay byte-identical? Yes, if the change is human-seat-only and defaults are untouched
- The AI path consumes only `episode.observe(seat)` and `legal_actions(seat)`: `web/bridge.py:311` (`self.rival(ep.observe(seat), ep.legal_actions(seat))`). `agents/rl/*` imports only `agents.macros` and its own encoder (no `render`, `web`, `server`). The one `web.bridge` import is `agents/modes.py:152`, the `SeatControllerRival` adapter, which passes the seat observation through unchanged.
- The human's draw payload is derived from the same `obs` (`web/bridge.py:324-325`, `render/draw_list.py` reads `obs["figures"]`). The renderer holds no other source of figures, so it cannot show a figure that `observe` omitted. So a "full viewport" cannot be render-only: figures beyond figure sight never reach the human's `obs`. It needs an engine-side change to what `observe(duel, human_seat)` returns (`pop/versus.py:1240`, `:1261`, `:1271`, `:1284`, `:1296` all gate on `sees_figure`).
- Therefore observation/encoder/legal-actions/weights stay byte-identical only if the wider sight is a per-seat option that defaults to R-V43 and is enabled only for a human seat. Anything that widens `RIVAL_SIGHT_COLS/ROWS` or `sees_figure` globally (the Tech Lead's O3) changes the AI observation and needs CQ-1, re-evaluation and probably retraining. This is a requirement on the Tech Lead's implementation, not something I verified in code (nothing was implemented).
- Not verified: `sees_figure` is also called for derived outputs (`:163-178` bodies and landing cells, `:917` settle, `:1211` motion). A human-only widening must decide, for each, whether the human's view of it widens too. Those are outputs the human receives; if any of them feeds the other seat's observation or the engine's own decisions the AI path would shift.

### 2. Asymmetry, measured on the arena (30x6 world, window 10x3, 150 floor-addressable cells)
Window: 4 columns left of the rival, 5 right, 3 rows. Figure sight: 4 columns either way, 1 row either way. Extra cells inside the window that the human could see and the AI cannot (own cell included in both):

| Observer position | Cells in window | AI figure sight | Extra for human | Share of observer cells |
| --- | --- | --- | --- | --- |
| Middle row, unclamped | 30 | 27 | 3 (the whole fifth column to the right) | 68 of 150 |
| Top or bottom row, unclamped | 30 | 18 | 12 (3 right column + 9 in the far row) | 34 of 150 |
| Window clamped at a world edge (near a wall) | 30 | 10 to 24 | 6 to 20 (6 to 15 by column) | 48 of 150 |

So the typical case is one extra column on the right (a rival 5 cells away, to the right only; to the left the window and sight coincide at 4) and, when standing on the top or bottom row, an extra row and a half-room. Near a wall, where Saad rejected the shaded design, the window clamps and the human sees up to 20 extra cells (about 2/3 of the screen), for example 10 of 30 cells covered by AI sight at the extreme. This is a geometry count, not a game-outcome measurement.

Asymmetry direction: the human sees the AI at distance 5 and in far rows; the AI never sees the human there. The existing rule is deliberately mutual (#155, tests `test_t28_fix1_sight.py`, `test_t28_qa_probes.py`), so human-only widening breaks the mutual invariant those tests pin.

### 3. Expected effects (reasoned, not measured)
- Stealth: the human gets free lookahead (one column right, and vertical flanks when on an end row) that the AI lacks, so the human can stalk, time a disguise swap or a sword throw while unobserved. Direction: favours the human.
- Disguise (R-V25): the 4-column limit was chosen so a disguised rival and a guard look alike at every distance. A human who sees all of the window sees both at distance 5 and in far rows; whether they look alike depends on art and behaviour. A disguised AI could be tracked by its motion where it previously was not drawn. A disguised human is still seen by the AI only inside 4 columns and 1 row. Needs the Tech Lead/Evaluation Specialist to re-check R-V25 masking for the wider human range.
- Balance versus TR-2 and the baseline: TR-2 was trained and sealed with mutual sight and cannot adapt to an opponent that sees more; I expect human win rate against the AI to rise relative to the mutual rule. This is a prediction, I made no run. Same direction against the scripted baseline.
- TR-2 inputs stay in distribution (its observation is unchanged); the human's behaviour distribution is what changes, which TR-2 never trained against under any sight asymmetry.

### 4. H7
H7 is AI versus baseline-4 with no human seat, played through `observe(seat)` with the default sight. It is unaffected if (a) the per-seat option defaults to R-V43 and nothing in the runner, `tools/rl` or `evaluation/` enables it, and (b) a test pins that an AI seat's observation is identical with and without the human option present. I did not run or read H7 or `evaluation/heldout/**`. The sealed TR-2 evidence is valid for the mutual rule only.

### 5. Disclosures needed
- Any playtest, demo, or report of human-versus-AI results (including Saad's playtests) must state that the human saw the full window while the AI saw R-V43 range; they must not be pooled with, or compared to, H7 or mutual-sight results.
- The RL policy document and requirements/evidence index must state that sealed TR-2 results hold for mutual sight only.
- R-V43/R-V25 rows in `docs/RULE_SOURCE_MAP.md` and the GDD hidden-information statement change from "mutual" to "asymmetric by seat type" (AGENTS.md requires a RULE_SOURCE_MAP row and a failing test first).
- Online human-versus-human: both humans must get the same viewport or the mutual rule becomes seat-dependent in a way the online boundary tests (`test_online_boundary.py`) must cover; the server still sends only the seat's own observation.

## Alternative that keeps all of it unchanged
If Saad's complaint is the shaded region near walls, a render-only presentation change (no per-seat sight, no wider figures) keeps TR-2, H7 and mutual sight untouched, but a rival at distance 5 on lit floor would still be invisible, which is the original PT-1 tension. Choosing between the two is Saad's decision; PT-1R-A presumably covers it.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | AI path never consumes render/web payloads | yes | `web/bridge.py:311`, import grep of `agents/rl` |
| 2 | Byte-identical conditions | yes, conditional | section 1 |
| 3 | Quantified asymmetry | yes | section 2 (computed with `pop.window.view_around` over the six-room arena) |
| 4 | Stealth, disguise, balance effects | reasoned, unmeasured | section 3 |
| 5 | H7 affected? | no if defaults hold | section 4 |
| 6 | Disclosures | yes | section 5 |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_rl_encoder.py tests/test_t28_leaks.py tests/test_t28prep_h7_rule.py
38 passed in 0.80s
```
Targeted only, as instructed; the full suite was not run (no code changed).

## Known limitations
Geometry count only on the arena start layout's cells (150 addressable cells, uniform weight, no occupancy weighting). No gameplay, no AI runs, no screenshot of Saad's rejection (not attached). Derived `sees_figure` uses not traced.

## Unresolved findings
None blocking.

## Requested next action
Orchestrator: include sections 1, 2 and 5 in the PT-1R decision for Saad. If the human-only option is chosen, Gate 2 (Evaluation Specialist) applies because it touches the seat observation boundary.

## Student decision required
Whether the human may see more than the AI (asymmetric sight, with the disclosures above) or whether sight stays mutual and only the presentation changes. Not answered here.
