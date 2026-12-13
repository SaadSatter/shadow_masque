"""Reject image files at `git add` time (and, with --tracked, in the index and history of HEAD).

Why: evidence screenshots were committed twice (T43 and T44, decisions #201, #202), which failed
`tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` at Gate 3. That test sees
tracked .png/.pal/.dat/.bmp/.gif but not .jpg/.jpeg, and only runs with the full suite. This
check is fast, covers every image suffix in docs/final/orchestration/EVIDENCE_STORAGE.md, and
looks at staged additions, so a pre-commit hook can stop the file before it is committed.

Allowed images are exactly those the repository's own manifests list: assets/generated/MANIFEST.tsv
and assets/original/MANIFEST.tsv (the latter lists none in the public repository's tree).

    python3 tools/check_staged_images.py --staged     # pre-commit: staged additions/renames/copies
    python3 tools/check_staged_images.py --tracked    # CI: everything git tracks
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

IMAGE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".pal", ".dat")
MANIFESTS = (("assets/generated", "assets/generated/MANIFEST.tsv"),
             ("assets/original", "assets/original/MANIFEST.tsv"))


def manifest_allowed(root: Path) -> set[str]:
    """Repository-relative paths the manifests list (first column of each row)."""
    allowed: set[str] = set()
    for prefix, rel in MANIFESTS:
        path = root / rel
        if not path.is_file():
            continue
        for line in path.read_text().splitlines()[1:]:
            if line.strip():
                allowed.add(f"{prefix}/{line.split(chr(9))[0]}")
    return allowed


def _git_names(root: Path, *args: str) -> list[str]:
    out = subprocess.run(["git", *args, "-z"], cwd=root, capture_output=True, text=True,
                         check=True).stdout
    return [name for name in out.split("\0") if name]


def candidates(root: Path, mode: str) -> list[str]:
    if mode == "staged":
        # A = added, C = copied, R = renamed into a new path, M = a tracked file whose content changed.
        return _git_names(root, "diff", "--cached", "--name-only", "--diff-filter=ACRM")
    if mode == "tracked":
        return _git_names(root, "ls-files")
    raise ValueError(f"mode must be 'staged' or 'tracked', not {mode!r}")


def check(root: Path, mode: str = "staged", allowed: set[str] | None = None) -> list[str]:
    """Image paths that are not on the allowed list, sorted."""
    ok = manifest_allowed(root) if allowed is None else allowed
    return sorted(p for p in candidates(root, mode)
                  if p.lower().endswith(IMAGE_SUFFIXES) and p not in ok)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--staged", action="store_true")
    group.add_argument("--tracked", action="store_true")
    ap.add_argument("--root", default=".")
    ap.add_argument("--no-manifests", action="store_true",
                    help="allow nothing (used by tests on a scratch repository)")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve()
    bad = check(root, "staged" if args.staged else "tracked",
                allowed=set() if args.no_manifests else None)
    if bad:
        print("Image files must not be committed as evidence (decisions #201, #202):", file=sys.stderr)
        for p in bad:
            print(f"  {p}", file=sys.stderr)
        print("Keep them in ../shadow_masque_evidence_images/<TASK-ID>/ and commit a text note with the "
              "SHA-256 (docs/final/orchestration/EVIDENCE_STORAGE.md).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
