# AI3: three selectable AI difficulty levels (Aggressive / Average / Easy)

Branch: training/tr4-five-opponent-rl @ 4349f05 (Saad's TR-4 work, committed unchanged at his request).
Worker: ML Agent. Gates: QA, Evaluation Specialist (Gate 2: new policies on the AI seat), then orchestrator.

Saad's request (2026-12-16, quoted): "Just like how baselines have different versions I want different AI
model versions to pick from. 1. Aggressive (TR-4 Pressure) 2. Average (TR-4 Tactics) 3. Easy TR-3 or TR-4"
Follow-up answers (2026-12-16): Easy = **TR-3**. "TR-4 Tactics uses three JSON files in rival_weights/:
tr4-run-1.json (base TR-4 policy for navigation), tr4-melee.json (learned close-combat policy),
tr4-throw.json (learned sword-throw policy). TR-4 Pressure uses tr4-pressure.json in place of tr4-melee.json."
Loaders: sm_tr4.py, sm_tactics.py, sm_pressure.py (Saad's).

Build:
- In the online lobby, clicking AI opens a choice of the three, like the BL3 baseline picker
  (server/baseline_trio.py, web/online.js). Labels: "Aggressive", "Average", "Easy". The client sends only a
  fixed choice id; anything else gets `bad_mode`. The server builds the chosen policy for seat B **per room**
  (today the AI rival is pinned once per process via sm_playtest/SM_RIVAL; keep that path working for the
  plain AI mode and for Easy).
- Every policy loads with a pinned SHA-256 of each weights file, pure-Python inference, the same 0.04 s
  budget, and labelled fallbacks (`"source": "fallback"`). Each policy uses only the seat's own observation.
- TR-3 weights, `agents/`, `pop/`, the frozen TR-3 pins and the evaluation set stay unchanged. If a pin blocks you,
  stop and report it, as BL3 did. Do not edit existing tests.
- Hosted Pages build: only include TR-4 weights if size and runtime allow. Otherwise the picker is
  online-server only, and you say so.
- No training, no H6/H7 runs, no performance claims. Saad's pasted results are his, not verified by us.
- Write tests first. Run the full suite on a clean tree (`uv run --extra train --extra online --extra play
  pytest -q -p no:cacheprovider`), wait for it to finish, then commit reports/AI3-ml-agent.md and push (no force).
