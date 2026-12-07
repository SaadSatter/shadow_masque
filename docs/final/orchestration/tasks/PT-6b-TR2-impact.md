# PT-6b-TR2-impact — how the shared planner spike fix would affect TR-2 (ML Agent, read-only)

Decisions #262, #264.2, #266 D1, #267 ("If the proposed shared movement fix affects TR-2, explain exactly how it changes its action selection, legal action mask or execution before implementing that portion." "Do not introduce hardcoded spike avoidance, policy overrides or AI-specific movement restrictions for TR-2." "A legal but dangerous movement onto spikes should remain executable and lethal for both human and AI rivals.").
Inputs: reports/PT-47-INV-tech-lead.md @ fe0a1d9 (§4 finding 1: agents/baseline.py RoomView._enter inherited by agents/macros.py FieldView, used by agents/modes.py:122).
Base: gate/PT-5-impl-eval @ 254aab7. Read-only analysis; no production or test change, no training, no H7, no --live, never open evaluation/heldout/**.

Answer exactly, with file:line evidence:
1. Where TR-2's chosen action flows through FieldView/_enter: does the planner affect (a) the policy's action selection, (b) the legal-action list/mask the seat or policy receives, (c) how a chosen macro is expanded into per-frame inputs?
2. If careful-step-onto-spikes is predicted `dead`, what concretely changes for TR-2 under each of (a)/(b)/(c)? Would any legal movement onto spikes become un-executable for TR-2? Would any macro be removed from or masked out of its options?
3. Design options that satisfy #267 (baselines/LLM prompt updated; TR-2 gets no restriction; spike moves stay executable and lethal), e.g. a planner flag used only by scripted baselines, versus fixing the predictor while leaving masking/expansion unchanged. For each: files touched, byte-pin impact, TR-2 behaviour change (none / which).
4. Recommendation.
Commit reports/PT-6b-TR2-impact.md on ml/PT-6b-TR2-impact with a consumed line; push.
