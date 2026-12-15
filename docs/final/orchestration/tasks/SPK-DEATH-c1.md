# SPK-DEATH-c1: name the playable baseline "Default"

Branch: fix/SPK-DEATH. Do this after Gate 1 QA on 0a5c152 has reported.
Gates: QA, Evaluation Specialist, then orchestrator.

Saad's decision (2026-12-15, quoted), answering whether the fixed playable baseline gets its own name:
"It can just be the called Default"

- The guard-wary playable baseline gets its own name and label, "Default", wherever players see or choose it
  (lobby, HUD and rival label, traces and telemetry rival name). Its controller name must no longer be `baseline-4-spk1`,
  because that name now means the TR-3 and evaluation opponent only.
- `baseline-4-spk1`, the evaluation `baseline` factory, agents/ and the TR-3 pins stay unchanged.
- Saad approves updating the assertions in tests/test_runtime_spike_default.py that pin the playable name and class
  to `baseline-4-spk1` / `SpikeAwareExecutor`. Change only those assertions to the new name.
- Run the full suite on a clean tree and commit a report.

## Saad's follow-up decisions (2026-12-15, answered in the orchestrator session)
- Q: may the 4 assertions that pin `baseline-4-spk1` change to the new name (test_t43_baseline_disguise,
  test_t44_baseline_weapon, test_gate_t13_qa_online, test_web_rival)? A: "Yes, edit them".
  The change is one line each, name only.
- Q: what should the lobby/HUD show? A: "Keep \"Baseline\"". Players still see "Baseline (scripted)";
  only the internal name becomes `default`. agents/modes.py and the tests that pin the label stay unchanged.
