# TR3-LAUNCH-qa — Gate 1 on the TR-3 training commit (QA)
Candidate: ml/TR3-D6 @ 70c991a (code b7edb92). Consume: reports/TR3-D6-ml-agent.md @ b4ba9a0, reports/TR3-D6-r2-ml-agent.md @ 70c991a, reports/LURK-FINAL-qa.md @ 99a3090. Decisions #264.6, #284, #286, #287.
1. Full suite once on a clean tree with uv --all-extras (the implementer's last full run had 3 self-introduced failures, fixed but not re-run). Counts separated; 0 unexpected failures required.
2. Changed existing tests: the 4 training-lock tests and the 3 lurk assertions — each old → new matches the approved change and keeps intent; not weaker (probe: a change to agents/rl/** or ppo.py still fails).
3. Diffs vs 25f7f06: agents/rl/**, tools/rl/ppo.py, diagnostics.py, provenance.py, pop/**, agents/macros.py, encoder and the five bot files byte-identical; only env.py, train.py, train_tr3.py, snapshot_gate.py (+lurk bot + tests + docs) changed.
4. TR-2 compatibility: reproduce the opponent-kind hash 263aff7a70bd05c0 and first-update rollout hash 30e5bb0966f9df96 independently on 25f7f06 and on the candidate.
5. Snapshot gate (#286/#287): each check rejects a crafted bad snapshot (NaN weight, wrong shape, bad logits); rejection logs opponent_invalid_fallback, never opponent_redistributed; stop rule N=2 / K=15 raises TrainingError and exports no weights; pre-snapshot redistribution percentages 26.67/20/26.67/26.67. Use only tiny stub runs that existing tests already use; no real training run.
6. The exact D6 command parses (--help / dry config build only) and resolves all five opponent names; no lurk/spk aliasing.
Commit reports/TR3-LAUNCH-qa.md on gate/TR3-LAUNCH-qa with consumed line; push.
