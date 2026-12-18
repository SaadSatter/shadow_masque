# Engine change after the TR-3 freeze (2026-12-17)

Dated 2026-12-17. After the TR-3 freeze (engine 888172a), `pop/versus.py` changed by Saad's
decision #347 ("direction should matter", branch task/SWEEP-FACE, engine commit 82af510): a
low-stance block of a sweep now requires facing the sweeper. Re-pin approved in #349 and #350.

What did not change: no result row, the control file `tr2_control_rc4.jsonl` (sha256
846b67a4...), the thresholds, or the `engine_commit` field (888172a), which labels the engine the
rows were measured on. Only the `pop/versus.py` code-hash entry in `PROTOCOL_MANIFEST.json` (and
its `.sha256`) was regenerated.

The frozen results still reproduce as stored data: `tests/test_TR3_FINAL.py::test_the_manifest_pins_the_rc4_control_and_its_identity`
and `::test_the_nine_thresholds_are_the_frozen_values` pass. This is a check of the stored rows, not
a re-run of TR-3 on the new engine; behaviour under the new sweep rule is a Gate 2 question.
