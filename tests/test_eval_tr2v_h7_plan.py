"""TR-2-V Gate 2 (evaluation specialist): arithmetic of the sealed H7 rule and the freeze procedure.

Synthetic rows and a throwaway git repository only. No H7, H6 or held-out file is opened, no game
is played, run_h7 is never run.
"""
import importlib.util
import subprocess
from pathlib import Path

import pytest

from evaluation import h7_decision as hd
from evaluation.stats import wilson

ROOT = Path(__file__).resolve().parent.parent


def _run_h7():
    spec = importlib.util.spec_from_file_location("run_h7_for_eval_tr2v", ROOT / "tools" / "eval" / "run_h7.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


STARTS = [f"s{i}" for i in range(8)]


def _rows(results):
    assert len(results) == 16
    return [{"start": STARTS[i // 2], "subject_seat": "AB"[i % 2], "result": r, "policy_errors": 0}
            for i, r in enumerate(results)]


def _mirror_reference():
    """Symmetric reference: baseline-4 vs itself, one game seen from both seats, so the seat-B
    result of a start is the mirror of its seat-A result."""
    flip = {"win": "loss", "loss": "win", "draw": "draw"}
    out = []
    for i in range(8):
        x = ["win", "draw", "loss"][i % 3]
        out += [x, flip[x]]
    return _rows(out)


def _decide(w, d, l, errors=0):
    pol = _rows(["win"] * w + ["draw"] * d + ["loss"] * l)
    pol[0]["policy_errors"] = errors
    return hd.decide(pol, _mirror_reference())


def test_symmetric_reference_has_wins_minus_losses_zero_so_rule_reads_at_least_zero():
    assert hd.tally(_mirror_reference())["wins_minus_losses"] == 0
    assert _decide(4, 8, 4)["accept_checks"]["wins_minus_losses_ok"] is True      # 0 >= 0
    assert _decide(4, 7, 5)["accept_checks"]["wins_minus_losses_ok"] is False     # -1 < 0


def test_accept_boundary_is_score_7_5_wins_4_and_not_behind():
    assert wilson(7.0, 16)[0] < hd.ACCEPT_LOWER_AT_LEAST <= wilson(7.5, 16)[0]
    assert _decide(4, 8, 4)["outcome"] == "ACCEPT"              # score 8, W-L 0
    assert _decide(8, 0, 8)["outcome"] == "ACCEPT"              # score 8
    assert _decide(3, 10, 3)["outcome"] == "INCONCLUSIVE"       # only 3 wins (#185)
    assert _decide(0, 16, 0)["outcome"] == "INCONCLUSIVE"       # draws only never ACCEPTs
    assert _decide(4, 6, 6)["outcome"] == "INCONCLUSIVE"        # score 7, lower bound 0.231
    assert _decide(4, 7, 5)["outcome"] == "INCONCLUSIVE"        # W-L -1, behind the symmetry reference


def test_fail_boundary_is_score_4_upper_bound_below_half():
    assert wilson(4.0, 16)[1] < hd.FAIL_UPPER_BELOW <= wilson(4.5, 16)[1]
    assert _decide(4, 0, 12)["outcome"] == "FAIL"               # score 4
    assert _decide(3, 3, 10)["score"] == 4.5
    assert _decide(3, 3, 10)["outcome"] == "INCONCLUSIVE"       # score 4.5 is not FAIL


def test_any_policy_error_or_aborted_game_fails_even_with_a_perfect_score():
    assert _decide(16, 0, 0, errors=1)["outcome"] == "FAIL"
    pol = _rows(["win"] * 15 + ["aborted"])
    assert hd.decide(pol, _mirror_reference())["outcome"] == "FAIL"


def test_reference_must_be_the_same_sixteen_games():
    pol = _rows(["win"] * 8 + ["draw"] * 8)
    ref = _mirror_reference()
    ref[0]["start"] = "other"
    with pytest.raises(hd.ProtocolError):
        hd.decide(pol, ref)


def _git(cwd, *a):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
           "HOME": str(cwd)}
    return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True, env=env).stdout.strip()


def _repo(tmp_path):
    _git(tmp_path, "init", "-q")
    for rel, txt in (("evaluation/heldout/H7.frozen_commit", "0" * 40 + "\n"), ("tests/test_e1_i_docs.py", "a\n"),
                     ("tools/eval/run_h7.py", "r\n")):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt)
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "C")
    return _git(tmp_path, "rev-parse", "HEAD")


def test_freeze_commit_changing_only_the_pointer_passes_check_frozen(tmp_path):
    run_h7 = _run_h7()
    c = _repo(tmp_path)
    ptr = tmp_path / run_h7.FROZEN_REL
    ptr.write_text(c + "\n")
    _git(tmp_path, "commit", "-qam", "F")
    assert _git(tmp_path, "diff", "--name-only", c, "HEAD").splitlines() == [run_h7.FROZEN_REL]
    assert run_h7.check_frozen(ptr, tmp_path) == c


@pytest.mark.parametrize("rel", ["tests/test_e1_i_docs.py", "tools/eval/run_h7.py",
                                 "docs/final/orchestration/STATUS.md"])
def test_any_other_change_between_c_and_head_is_refused(tmp_path, rel):
    """E1 (the test amendment must be in C) and E6 (documents after F also refuse)."""
    run_h7 = _run_h7()
    c = _repo(tmp_path)
    ptr = tmp_path / run_h7.FROZEN_REL
    ptr.write_text(c + "\n")
    target = tmp_path / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("changed\n")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "F+")
    with pytest.raises(run_h7.H7Error) as e:
        run_h7.check_frozen(ptr, tmp_path)
    assert rel in str(e.value)


def test_pointer_naming_a_non_ancestor_or_short_hash_is_refused(tmp_path):
    run_h7 = _run_h7()
    _repo(tmp_path)
    ptr = tmp_path / run_h7.FROZEN_REL
    for bad in ("abc123", "f" * 40):
        ptr.write_text(bad + "\n")
        with pytest.raises(run_h7.H7Error):
            run_h7.check_frozen(ptr, tmp_path)


def test_the_pointer_file_is_matched_by_the_seal_blob_test_selector():
    """test_e1_i_docs selects paths whose name starts with H7; the pointer qualifies, so after F the
    unamended blob test fails (the reason for the E1 amendment)."""
    assert Path(_run_h7().FROZEN_REL).name.startswith("H7")
