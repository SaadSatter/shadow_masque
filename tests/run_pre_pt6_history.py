"""Reproduce the 26 historical-bot tests at their historical engine commit (#271).

    uv run python tests/run_pre_pt6_history.py [commit]      # default: conftest.PRE_PT6_ENGINE (254aab7)

Checks out the commit in a temporary detached worktree, runs the 26 node ids there with that commit's own
(unskipped) tests, prints the pytest result line and removes the worktree. They must all pass there.
Not a pytest module (the name does not start with test_)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import conftest  # noqa: E402


def _git(*args: str) -> None:
    subprocess.run(["git", *args], cwd=ROOT, check=True)


def main(commit: str) -> int:
    tmp = Path(tempfile.mkdtemp(prefix="pre_pt6_")) / "wt"
    _git("worktree", "add", "--detach", str(tmp), commit)
    try:
        ids = sorted(conftest.PRE_PT6_HISTORY)
        return subprocess.run(["uv", "run", "--all-extras", "pytest", "-q", "-p", "no:cacheprovider", *ids],
                              cwd=tmp).returncode
    finally:
        _git("worktree", "remove", "--force", str(tmp))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else conftest.PRE_PT6_ENGINE))
