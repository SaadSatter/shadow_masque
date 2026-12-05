"""TR-2-V: facts the H7 freeze plan relies on (Gate 2 E1, E6). Reads code only.

No H7 file is opened, no game is played: `allowed_after_seal` is a constant set
and `FROZEN_REL` is a path string.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run_h7():
    spec = importlib.util.spec_from_file_location("run_h7_for_tr2v", ROOT / "tools" / "eval" / "run_h7.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_refreeze_commit_may_change_only_the_frozen_commit_pointer_among_these_files():
    run_h7 = _run_h7()
    allowed = run_h7.allowed_after_seal()
    assert run_h7.FROZEN_REL in allowed
    # E1: the amended blob test cannot ride in the re-freeze commit F; it must be in the candidate C.
    assert "tests/test_e1_i_docs.py" not in allowed


def test_frozen_check_refuses_changes_to_the_run_script_and_the_decision_code():
    allowed = _run_h7().allowed_after_seal()
    for path in ("tools/eval/run_h7.py", "evaluation/h7_decision.py", "evaluation/stats.py"):
        assert path not in allowed, path


def test_evaluator_dirs_make_untracked_files_dirty_ledgers_never_do():
    from evaluation import suite
    # untracked file under an evaluator directory => dirty (decision #64)
    assert suite._dirty("?? evaluation/new_file.py\0") is True
    assert suite._dirty("?? tools/eval/new_file.py\0") is True
    # untracked file elsewhere (a key outside the checkout is not listed at all) => clean
    assert suite._dirty("?? notes.txt\0") is False
    # the ledger files the run itself writes never count
    assert suite._dirty(" M evaluation/heldout/h7_ledger.jsonl\0") is False
