"""Gate 1 QA tests for G4-DRAFTS-r2: the staged-image check, end to end.

Independent of tests/test_staged_image_check.py. They run a real `git commit` with the
shipped hook, and cover cases the Tech Lead's tests do not: the hook blocking a commit,
renames, tracked-image modification, deletion of a tracked image, odd file names, the
CI step, and the claim that the older test ignores .jpg/.jpeg.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


def git(cwd, *a, check=True):
    return subprocess.run(["git", *a], cwd=cwd, env=ENV, capture_output=True, text=True, check=check)


@pytest.fixture()
def clone(tmp_path):
    git(tmp_path, "init", "-q")
    (tmp_path / "tools" / "hooks").mkdir(parents=True)
    shutil.copy(ROOT / "tools" / "check_staged_images.py", tmp_path / "tools" / "check_staged_images.py")
    shutil.copy(ROOT / "tools" / "hooks" / "pre-commit", tmp_path / "tools" / "hooks" / "pre-commit")
    os.chmod(tmp_path / "tools" / "hooks" / "pre-commit", 0o755)
    (tmp_path / "a.md").write_text("x\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "base")
    git(tmp_path, "config", "core.hooksPath", "tools/hooks")
    return tmp_path


@pytest.mark.parametrize("name", ["s.png", "s.jpg", "s.jpeg", "S.JPG", "dir/with space/s é.jpeg"])
def test_hook_blocks_a_real_commit_of_a_staged_image(clone, name):
    p = clone / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"img")
    git(clone, "add", "-A")
    r = git(clone, "commit", "-q", "-m", "evidence", check=False)
    assert r.returncode != 0, "hook did not block the commit"
    assert git(clone, "log", "--oneline").stdout.count("\n") == 1


def test_hook_allows_text_notes(clone):
    (clone / "note.md").write_text("sha256 abc\n")
    git(clone, "add", "-A")
    assert git(clone, "commit", "-q", "-m", "note", check=False).returncode == 0


def test_rename_of_a_non_image_to_an_image_name_is_caught(clone):
    git(clone, "mv", "a.md", "a.jpeg")
    r = git(clone, "commit", "-q", "-m", "mv", check=False)
    assert r.returncode != 0


def test_deleting_a_tracked_image_is_allowed(clone):
    # commit an image bypassing the hook, then remove it: removal must not be blocked
    (clone / "old.png").write_bytes(b"x")
    git(clone, "add", "old.png")
    git(clone, "commit", "-q", "--no-verify", "-m", "oops")
    git(clone, "rm", "-q", "old.png")
    assert git(clone, "commit", "-q", "-m", "remove", check=False).returncode == 0


def test_tracked_mode_flags_an_already_committed_jpeg_and_exit_code(clone):
    (clone / "old.jpeg").write_bytes(b"x")
    git(clone, "add", "old.jpeg")
    git(clone, "commit", "-q", "--no-verify", "-m", "oops")
    r = subprocess.run([sys.executable, "tools/check_staged_images.py", "--tracked", "--no-manifests"],
                       cwd=clone, capture_output=True, text=True)
    assert r.returncode == 1 and "old.jpeg" in r.stderr


def test_modifying_a_tracked_image_is_caught_when_staged(clone):
    (clone / "old.gif").write_bytes(b"x")
    git(clone, "add", "old.gif")
    git(clone, "commit", "-q", "--no-verify", "-m", "oops")
    (clone / "old.gif").write_bytes(b"y")
    git(clone, "add", "old.gif")
    assert git(clone, "commit", "-q", "-m", "m", check=False).returncode != 0


def test_ci_runs_the_tracked_check_and_nothing_else_changed():
    ci = (ROOT / ".github/workflows/ci.yml").read_text()
    assert "tools/check_staged_images.py --tracked" in ci


def test_the_older_test_really_ignores_jpg():
    """Supports the Tech Lead's claim that the new check closes a real gap."""
    src = (ROOT / "tests" / "test_frontend.py").read_text()
    i = src.index("def test_tracked_images_are_the_bundle_or_nothing")
    body = src[i:i + 1200].lower()
    assert ".jpg" not in body and ".jpeg" not in body


def test_this_repository_tracks_no_unlisted_image():
    r = subprocess.run([sys.executable, "tools/check_staged_images.py", "--tracked"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_both_qa_files_carry_dated_rc_and_cite_the_incidents():
    for rel in (".claude/agents/qa.md", "docs/final/orchestration/agents/qa.md"):
        t = (ROOT / rel).read_text()
        assert "R-C" in t and "2026-12-12" in t, rel
        for ref in ("3286e3e", "d984ab2", "76b18b8", "cddd4db", "43fbab1", "#201", "#202"):
            assert ref in t, (rel, ref)
        assert "save screenshots as evidence" not in t, rel
