"""The evidence-image rule must stop an image at `git add` time, not only after it is
committed (decisions #201, #202, #322; docs/final/orchestration/EVIDENCE_STORAGE.md).

`tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` already fails the
suite on a tracked image, but it ignores .jpg/.jpeg and only runs with the whole suite.
`tools/check_staged_images.py` is the fast check a pre-commit hook and CI can run.
"""

import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools import check_staged_images as chk  # noqa: E402


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"})


@pytest.fixture()
def repo(tmp_path):
    _git(tmp_path, "init", "-q")
    (tmp_path / "README.md").write_text("x\n")
    _git(tmp_path, "add", "README.md")
    _git(tmp_path, "commit", "-q", "-m", "base")
    return tmp_path


@pytest.mark.parametrize("name", ["shot.png", "shot.jpg", "shot.JPEG", "a.gif", "a.bmp", "a.pal", "a.dat"])
def test_a_staged_image_addition_is_rejected_before_it_is_committed(repo, name):
    (repo / "evidence").mkdir()
    (repo / "evidence" / name).write_bytes(b"\x89not really")
    _git(repo, "add", f"evidence/{name}")
    assert chk.check(repo, mode="staged", allowed=set()) == [f"evidence/{name}"]


def test_an_unstaged_image_is_not_a_staged_addition(repo):
    (repo / "shot.png").write_bytes(b"x")
    assert chk.check(repo, mode="staged", allowed=set()) == []


def test_a_listed_image_is_allowed_and_text_is_ignored(repo):
    (repo / "assets").mkdir()
    (repo / "assets" / "ok.png").write_bytes(b"x")
    (repo / "notes.md").write_text("shot.png\n")
    _git(repo, "add", "assets/ok.png", "notes.md")
    assert chk.check(repo, mode="staged", allowed={"assets/ok.png"}) == []


def test_tracked_mode_finds_an_image_that_is_already_committed(repo):
    (repo / "old.jpg").write_bytes(b"x")
    _git(repo, "add", "old.jpg")
    _git(repo, "commit", "-q", "-m", "oops")
    assert chk.check(repo, mode="staged", allowed=set()) == []
    assert chk.check(repo, mode="tracked", allowed=set()) == ["old.jpg"]


def test_this_repository_passes_its_own_tracked_check():
    assert chk.check(ROOT, mode="tracked") == []


def test_the_pre_commit_hook_runs_the_staged_check():
    hook = ROOT / "tools" / "hooks" / "pre-commit"
    assert hook.is_file() and hook.stat().st_mode & stat.S_IXUSR
    assert "check_staged_images" in hook.read_text() and "--staged" in hook.read_text()


def test_the_command_line_exits_non_zero_on_a_staged_image(repo):
    (repo / "x.png").write_bytes(b"x")
    _git(repo, "add", "x.png")
    done = subprocess.run([sys.executable, str(ROOT / "tools" / "check_staged_images.py"),
                           "--staged", "--root", str(repo), "--no-manifests"],
                          capture_output=True, text=True)
    assert done.returncode == 1 and "x.png" in done.stdout + done.stderr
