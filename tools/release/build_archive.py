"""Build the G5 release archive for a delivered game-code commit. Standard library only.

    python3 tools/release/build_archive.py --commit 851241a --out /tmp/g5-release \
        --official https://github.com/columbia-university-ai-games/final-saadsatter.git

Steps (G5-REL, decisions #348 and #360):

1. `git archive` the commit into `shadow-masque-<short>-source.tar.gz` (a fixed prefix, so the bytes
   depend only on the commit).
2. Unpack that archive into a scratch folder and build the hosted page from the unpacked tree
   (`tools/web/build.py`, the same builder the Pages workflow runs), then zip the result with fixed
   timestamps into `shadow-masque-web-<build>.zip`. The page therefore comes from the archive's own
   contents, not from your working tree.
3. Write `SHA256SUMS` for both files and a `release.json` identity record.
4. Compare the archive's files with `game/` on the official repository's `main` (byte for byte,
   by SHA-256). With `--allow-doc-drift`, files under `docs/` and the root README may differ
   (the final submission commit adds documentation to both repositories) and are only listed; any
   difference elsewhere fails the run.

Nothing is tagged, published or uploaded. The script writes only under `--out` and scratch folders.
Exit status 0 means the archive was built and, if `--official` was given, the content check passed.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ZIP_TIME = (2026, 1, 1, 0, 0, 0)
DOC_PREFIXES = ("docs/", "README.md")


def run(*cmd: str, cwd: Path | None = None) -> str:
    return subprocess.run(cmd, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_hashes(root: Path) -> dict[str, str]:
    """Relative POSIX path -> SHA-256 for every regular file under root (symlinks by target text)."""
    out: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if ".git" in p.relative_to(root).parts:
            continue
        rel = p.relative_to(root).as_posix()
        if p.is_symlink():
            out[rel] = "symlink:" + hashlib.sha256(str(p.readlink()).encode()).hexdigest()
        elif p.is_file():
            out[rel] = sha256_file(p)
    return out


def make_source_archive(repo: Path, commit: str, out: Path, short: str) -> Path:
    """`git archive` piped through a fixed-header gzip (no file name, mtime 0): bytes depend on the commit only."""
    prefix = f"shadow-masque-{short}/"
    raw = subprocess.run(["git", "archive", "--format=tar", f"--prefix={prefix}", commit],
                         cwd=repo, check=True, capture_output=True).stdout
    path = out / f"shadow-masque-{short}-source.tar.gz"
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=9) as gz:
        gz.write(raw)
    path.write_bytes(buf.getvalue())
    return path


def build_web_zip(unpacked: Path, out: Path) -> tuple[Path, dict]:
    """Run the Pages builder inside the unpacked archive, then zip dist deterministically."""
    dist = unpacked / "web" / "dist"
    subprocess.run([sys.executable, "tools/web/build.py", "--out", str(dist)], cwd=unpacked,
                   check=True, capture_output=True, text=True)
    manifest = json.loads((dist / "manifest.json").read_text())
    path = out / f"shadow-masque-web-{manifest['build']}.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for p in sorted(dist.rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(p.relative_to(dist).as_posix(), date_time=ZIP_TIME)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, p.read_bytes())
    return path, manifest


def compare_to_official(archive_tree: dict[str, str], official_game: Path, allow_doc_drift: bool) -> dict:
    official = tree_hashes(official_game)
    only_archive = sorted(set(archive_tree) - set(official))
    only_official = sorted(set(official) - set(archive_tree))
    differ = sorted(p for p in set(archive_tree) & set(official) if archive_tree[p] != official[p])
    problems = only_archive + only_official + differ

    def is_doc(p: str) -> bool:
        return p.startswith(DOC_PREFIXES[0]) or p == DOC_PREFIXES[1]

    hard = [p for p in problems if not (allow_doc_drift and is_doc(p))]
    return {"archive_files": len(archive_tree), "official_game_files": len(official),
            "only_in_archive": only_archive, "only_in_official": only_official, "differ": differ,
            "tolerated_doc_differences": [p for p in problems if p not in hard], "unexpected": hard,
            "match": not hard}


def official_game_dir(source: str, scratch: Path) -> tuple[Path, str]:
    """A local checkout path, or a URL cloned shallowly (read only) into scratch. Returns game/ and the commit."""
    p = Path(source)
    if p.is_dir():
        repo = p
    else:
        repo = scratch / "official"
        subprocess.run(["git", "clone", "--quiet", "--depth", "1", "--branch", "main", source, str(repo)],
                       check=True, capture_output=True, text=True)
    return repo / "game", run("git", "rev-parse", "HEAD", cwd=repo)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--commit", required=True, help="the delivered game-code commit (for G5: 851241a)")
    ap.add_argument("--out", type=Path, required=True, help="empty or new output folder")
    ap.add_argument("--repo", type=Path, default=ROOT, help="the repository holding the commit")
    ap.add_argument("--official", help="official repository: a URL (shallow clone of main) or a checkout path")
    ap.add_argument("--allow-doc-drift", action="store_true",
                    help="docs/ and README.md may differ from the official game/; list them only")
    args = ap.parse_args(argv)

    commit = run("git", "rev-parse", "--verify", f"{args.commit}^{{commit}}", cwd=args.repo)
    short = commit[:7]
    args.out.mkdir(parents=True, exist_ok=True)
    if any(args.out.iterdir()):
        raise SystemExit(f"{args.out} is not empty")

    record: dict = {"delivered_game_code_commit": commit}
    with tempfile.TemporaryDirectory(prefix="sm-release-") as tmp:
        scratch = Path(tmp)
        src = make_source_archive(args.repo, commit, args.out, short)
        with tarfile.open(src) as tf:
            tf.extractall(scratch / "unpacked", filter="data")
        unpacked = scratch / "unpacked" / f"shadow-masque-{short}"
        archive_tree = tree_hashes(unpacked)
        web, manifest = build_web_zip(unpacked, args.out)
        record["web_build"] = manifest["build"]
        record["web_manifest_sha256"] = hashlib.sha256(
            (unpacked / "web" / "dist" / "manifest.json").read_bytes()).hexdigest()
        sums = [(sha256_file(f), f.name) for f in (src, web)]
        (args.out / "SHA256SUMS").write_text("".join(f"{d}  {n}\n" for d, n in sums))
        record["files"] = {n: d for d, n in sums}
        ok = True
        if args.official:
            game, official_commit = official_game_dir(args.official, scratch)
            check = compare_to_official(archive_tree, game, args.allow_doc_drift)
            check["official_main_commit"] = official_commit
            record["official_game_check"] = check
            ok = check["match"]
    (args.out / "release.json").write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print((args.out / "SHA256SUMS").read_text(), end="")
    print(f"web build {record['web_build']}; delivered commit {commit}")
    if args.official:
        c = record["official_game_check"]
        print(f"official main {c['official_main_commit']}: {c['archive_files']} archive files, "
              f"{c['official_game_files']} in game/, differ {len(c['differ'])}, "
              f"only-archive {len(c['only_in_archive'])}, only-official {len(c['only_in_official'])}, "
              f"tolerated doc differences {len(c['tolerated_doc_differences'])}: "
              f"{'MATCH' if ok else 'MISMATCH ' + str(c['unexpected'][:10])}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
