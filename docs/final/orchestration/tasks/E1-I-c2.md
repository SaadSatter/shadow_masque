# E1-I-c2: corrective cycle 2 (bug-fix → qa → Gate 3)

c1 accepted (gate/E1-I-c1-qa 856dc76) with two minor guard findings, sent here before any new freeze. Consume `reports/E1-I-c1-qa.md@856dc76`. Branch `fix/E1-I-c2` from 856dc76.
- **QA-F1:** with the real sealed `--h7`, `--test-paths --frozen-commit-file <any>` replaces the real frozen-commit check (`guard_frozen_path` is an `elif`). The real frozen check must always apply to the real sealed file.
- **QA-F2:** the guard is chosen by `--h7` path, not by the sealed file's SHA-256; a byte copy elsewhere escapes it. Key the guard on `h7_sha256` matching the sealed hash, as D6 does.
The two strict xfails in `tests/test_e1_i_c1_qa.py` must flip (QA removes the markers in re-check). Keep `tests/test_t41_fix5.py` expectations for genuinely synthetic files. Never open `evaluation/heldout/H7*` or the ledger (compare hashes via the manifest's recorded hash only through code under test with tmp stand-ins); never run run_h7 on H7. Do not edit existing tests. Targeted tests only. Report `reports/E1-I-c2-bug-fix.md` (v2 header).
