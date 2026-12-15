# SPK-DEATH: the playable spike-aware baseline dies almost immediately (defect, Bug Fix)

Gates: QA, Evaluation Specialist (baseline change), then orchestrator.
Branch: fix/SPK-DEATH = origin/main ff4bd4a + Saad's commit 94083ec ("Use spike-aware baseline for
playable modes", cherry-picked; the doc conflicts in EVIDENCE_INDEX.md and GAME_MODES.md were resolved by taking that commit's side).

Reported by Saad (2026-12-15, quoted): "There is an issue or bug with the existing baseline, it dies almost
immediately by being pushed into spikes when fighting the guard". After he played the spike-aware build: "Yes the spike aware is still dying immediately".

Observed: the online server (`python -m server --lan --port 8766`, mode Baseline, so `baseline-4-spk1` via
web/bridge.py:238), seed 0. Trace: evidence/SPK-DEATH/duel-VEPF-001-seed0.json, outcome `won:A` at
frame 87. Seat B's macros: RUN_JUMP_LEFT, LEFT..., JUMP_LEFT, ..., RUN_JUMP_RIGHT, LEFT, DRAW. Seat A barely acted.
Expected: the baseline does not die to spikes or a guard push in the opening seconds. It engages the guard away
from spikes, or avoids it.

Do:
1. Reproduce from the trace: replay seed 0 with these inputs and confirm B's death and its cause (spike, guard push or fall).
2. Find the root cause in the baseline controller stack (spike-aware layer, guard handling). Then add a
   regression test (B survives the opening against the guard on seed 0, and on a few more seeds) that fails first.
3. Make a targeted fix in the controller only. Make no change to rules, tuning, pop/, the default
   evaluation `baseline` factory, or the TR-3 pins.
4. Run the full suite on a clean tree (`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`).
   Commit reports/SPK-DEATH-bugfix.md and push fix/SPK-DEATH with no force.
