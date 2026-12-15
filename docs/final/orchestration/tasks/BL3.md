# BL3: three selectable baseline rivals

Branch: task/TUT-1 (Saad, 2026-12-15: all course development stays on this branch).
Gates: QA, Evaluation Specialist (baselines are in Gate 2 scope), then orchestrator.

Saad's request (2026-12-15, quoted): "we need to add a mode of baselines, 3 baselines that are very
capable. One that prioritizes finding the opponent, and combat. One that is avoidance based and avoids
combat by throwing swords, then running around to get the sword. One that prioritizes disarming first
and then attack. When someone clicks baseline, they should be able to choose between the 3"

Build three scripted controllers:
1. **Hunter**: seeks the opponent across rooms and presses combat.
2. **Skirmisher**: avoids melee, throws its sword, then retrieves it and repeats.
3. **Disarmer**: goes for a disarm first, then attacks.

Each must be very capable. Reuse the existing aware layers (spike, lunge, hold, protected and so on).
In the web build, clicking Baseline opens a choice of the three. The server builds the chosen controller
for seat B, and the client sends only the choice id from a fixed allow-list.

Constraints:
- The same macros and legal actions apply, and each controller sees only its own seat's observation (no hidden info).
- Every controller is deterministic.
- The default `baseline` used by the evaluation and the frozen TR-3 protocol must not change. Check the
  pinned hash tests (TR3_WIRE/FINAL) before you touch `agents/`. If adding files there breaks a pin, stop and report.
- Make no rule or tuning change.
- Write tests first. Include a seat-swapped scripted comparison showing each new baseline beats or is
  competitive with the current baseline, run on tuning scenarios only (never held-out H6/H7).
- Run the full suite on a clean tree with `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`.
- Commit `docs/final/orchestration/reports/BL3-tech-lead.md`. Push with no force.
