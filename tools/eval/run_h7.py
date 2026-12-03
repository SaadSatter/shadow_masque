"""The post-seal H7 run (decision #182; docs/final/evaluation/PROTOCOL.md 3.3; Gate 2 notes N3, N4).

    python3 tools/eval/run_h7.py --weights W.json --sha256 HEX --seed-key-file KEY

ONE call plays, on the sealed H7 file: the policy against baseline-4 (path margin 1) on the 16
games (8 starts, the policy in seat A and then in seat B), and the baseline-4 reference on the
same 16 games (baseline against itself, results read from the seat the policy takes). It hands
the 16 + 16 rows to `evaluation.h7_decision.decide`, unchanged, and writes per-game rows, the
decision and the strata. It does not decide anything itself.

Refuses, before any game and without using the run:
  * a sealed file whose SHA-256 differs from the manifest (`H7.manifest.json`, written at the
    seal: `{"file": ..., "sha256": ...}`), or a file that is not 8 starts with no forced seat;
  * a policy that is not a policy seat or whose net has `encoder_valid = False` (trained on an
    older encoder; Gate 2 N3);
  * a second run for the same (policy key, sealed file): the ledger line is written BEFORE the
    first game, so an aborted run still used its claim, and no rerun changes an outcome (3.3);
  * an unknown commit or a dirty tree (decision #64);
  * a HEAD that differs from the frozen commit (`evaluation/heldout/H7.frozen_commit`, written at
    the seal) by anything but the sealed data files, the ledgers, that file and the two seal-commit
    test files (T41-fix4 F2).
E1-I (decision #202, D3, D6): H7 is played against baseline-4 only (`opponent` is checked and any
other name is refused), and ONE H7 claim is allowed per sealed file, for any weights hash: a second
claim is refused unless an owner-authorisation token file is present (`H7.second_claim_authorisation.json`
at the repository root, untracked), and the refusal says that the earlier result must be disclosed with
any later claim. The reference is reported as a "symmetry reference"; the decision rule is untouched.
E1-I-T2 (decision #203): that token must name the candidate's weights SHA-256 and the sealed file's
SHA-256, cite a recorded decision id, and is single use: the claim line carries its digest and the
file is moved aside in the same step (put back if the line cannot be written). No claim is
authorised now. The ledger key is the lower-case SHA-256 the loader computes from the weights bytes, never the
operator's string, so an upper-case copy of the hash is the same policy (F1).
Every refusal is appended to `<ledger stem>.refusals.jsonl` beside the ledger.

The real run uses the defaults for --h7, --manifest and --ledger (so does T42); any other value is
refused unless --test-paths is given, which exists for the tests and skips the frozen-commit check
unless --frozen-commit-file is also given.

THIS FILE GENERATES AND SEALS NOTHING. The tests run it on a synthetic file in a temp directory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from agents.rl.policy import file_sha256  # noqa: E402
from evaluation import controllers, e1_reporting, h7_decision, spec, suite  # noqa: E402
from pop.versus_runner import VersusLimits  # noqa: E402

HELDOUT = ROOT / "evaluation" / "heldout"
DEFAULT_H7 = HELDOUT / "H7.json"
DEFAULT_MANIFEST = HELDOUT / "H7.manifest.json"
DEFAULT_LEDGER = HELDOUT / "h7_ledger.jsonl"
FROZEN_REL = "evaluation/heldout/H7.frozen_commit"
DEFAULT_FROZEN = ROOT / FROZEN_REL
# D6: the owner's written authorisation for a second claim on one sealed file. Outside evaluation/ and
# tools/eval/ and untracked, so it neither dirties the tree (decision #64) nor joins the frozen diff.
DEFAULT_OWNER_TOKEN = ROOT / "H7.second_claim_authorisation.json"
TOKEN_FIELDS = ("authorised_by", "date", "disclosure")
SYMMETRY_TEXT = ("The reference is baseline-4 played against itself, read from the seat the policy takes. "
                 "It is one game seen from both sides (a win from seat A is a loss from seat B), so its "
                 "wins minus losses is 0 by construction; it is a symmetry reference, not a matched "
                 "measurement of start difficulty.")
# What may differ between the frozen commit and the run commit: the sealed data files, the ledgers,
# the frozen-commit file and the two existing tests that assert the data files are absent (Gate 2 F3).
SEAL_DATA_FILES = ("evaluation/heldout/H7.json", "evaluation/heldout/H7.manifest.json",
                   "evaluation/scenarios/validation_b.json")
SEAL_TEST_FILES = ("tests/test_t28prep_h7_rule.py", "tests/test_t41_fix3.py")
POLICY_CONFIG = {"A": "MvS", "B": "SvM"}      # the policy in seat A, then in seat B (#181)
REFERENCE_CONFIG = "SvS"                      # baseline-4 against itself
TIMEOUT_S = 5.0                               # decision #24


class H7Error(RuntimeError):
    """A refusal. Raised before any game is played."""


# ---------------------------------------------------------------------------- the sealed file
def verify_sealed(h7_path: Path, manifest_path: Path) -> tuple[str, list]:
    """(the file's SHA-256, [(scenario, start), ...]) or H7Error. The hash is checked against the
    manifest before the file is parsed."""
    try:
        want = json.loads(Path(manifest_path).read_text())["sha256"]
        data = Path(h7_path).read_bytes()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise H7Error(f"the sealed H7 file or its manifest is unreadable ({exc!r}); do not run") from exc
    got = hashlib.sha256(data).hexdigest()
    if got != want:
        raise H7Error(f"H7 file hash mismatch: manifest {want}, file {got}. The sealed set was edited.")
    try:
        scenarios = spec.parse_scenarios(json.loads(data), "heldout")
    except (spec.SpecError, ValueError, KeyError) as exc:
        raise H7Error(f"the sealed H7 file does not parse: {exc}") from exc
    pairs = [(sc, st) for sc in scenarios.values() for st in sc.starts]
    if len(pairs) != h7_decision.N_STARTS:
        raise H7Error(f"need {h7_decision.N_STARTS} starts, the file has {len(pairs)}")
    forced = [st.id for _, st in pairs if st.other_controller is not None]
    if forced:
        raise H7Error(f"other_controller must be unset on every H7 start (both seats are the "
                      f"controllers under test): {forced}")
    return got, pairs


# ---------------------------------------------------------------------------- the frozen commit
def allowed_after_seal() -> frozenset:
    return frozenset(SEAL_DATA_FILES + SEAL_TEST_FILES + tuple(suite.LEDGER_FILES) + (FROZEN_REL,))


def check_frozen(frozen_path, repo_root) -> str:
    """The frozen commit named by the committed file, if HEAD differs from it only by allowed
    files; else H7Error."""
    frozen_path, repo_root = Path(frozen_path), Path(repo_root)

    def git(*args):
        done = subprocess.run(["git", *args], cwd=repo_root, capture_output=True, text=True, timeout=30)
        if done.returncode != 0:
            raise H7Error(f"git {' '.join(args)} failed: {done.stderr.strip()}")
        return done.stdout

    try:
        frozen = frozen_path.read_text().strip().lower()
    except OSError as exc:
        raise H7Error(f"no frozen commit file ({frozen_path}): the seal did not write it ({exc!r})") from exc
    if len(frozen) != 40 or any(c not in "0123456789abcdef" for c in frozen):
        raise H7Error(f"the frozen commit file does not hold a 40-hex commit: {frozen!r}")
    try:
        git("cat-file", "-e", frozen + "^{commit}")
        git("merge-base", "--is-ancestor", frozen, "HEAD")
    except (H7Error, OSError, subprocess.SubprocessError) as exc:
        raise H7Error(f"the frozen commit {frozen[:12]} is unknown or not an ancestor of HEAD ({exc})") from exc
    changed = [n for n in git("diff", "--name-only", "--no-renames", f"{frozen}..HEAD").splitlines() if n]
    extra = sorted(set(changed) - allowed_after_seal())
    if extra:
        raise H7Error(f"HEAD differs from the frozen commit {frozen[:12]} outside the sealed data, "
                      f"ledgers and seal tests: {', '.join(extra)}")
    return frozen


def stratum_of(start) -> str:
    """'ground' only when both rivals start on the ground floor (room row 2), else 'ledge'."""
    return h7_decision.start_stratum(tuple("ground" if start.rivals[s][1] == 2 else "ledge"
                                           for s in "AB"))


# ---------------------------------------------------------------------------- the policy
def check_policy(ctrl) -> None:
    if getattr(ctrl, "kind", None) != "policy":
        raise H7Error("the H7 subject must be a policy seat (kind 'policy')")
    net = getattr(getattr(ctrl, "policy_macro", None), "net", None)
    if net is None or getattr(net, "encoder_valid", False) is not True:
        raise H7Error("the policy's net is not valid for this encoder (encoder_valid is not True): "
                      "it was trained on an older encoder, so no H7 run is allowed (Gate 2 N3)")


def load_policy(weights: Path, sha256: str):
    """A factory of fresh policy seats from a weights file, hash checked. Refuses a net whose
    `encoder_valid` is False (the old shipped weights)."""
    from agents.rl.policy import WeightsError, make_rl_rival
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")          # the refusal below says it, once
            probe = make_rl_rival(weights, sha256)
    except (WeightsError, OSError, ValueError) as exc:
        raise H7Error(f"cannot load the weights: {exc}") from exc
    check_policy(probe)

    def factory():
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ctrl = make_rl_rival(weights, sha256)
        ctrl.weights_sha256 = sha256
        ctrl.version = "h7-candidate"
        return ctrl
    return factory


# ---------------------------------------------------------------------------- the ledger
def _lines(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")


def refusals_path(ledger: Path) -> Path:
    return ledger.with_name(ledger.stem + ".refusals.jsonl")


def read_owner_token(path) -> dict | None:
    """The token if the file holds a JSON object with non-empty string `authorised_by`, `date` and
    `disclosure`; else None (a missing, empty or incomplete file never counts)."""
    try:
        raw = Path(path).read_bytes()
        data = json.loads(raw)
    except (OSError, ValueError, TypeError):
        return None
    if not isinstance(data, dict) or not all(isinstance(data.get(k), str) and data[k].strip()
                                             for k in TOKEN_FIELDS):
        return None
    return {**{k: data[k] for k in TOKEN_FIELDS}, "sha256": hashlib.sha256(raw).hexdigest()}


# ---------------------------------------------------------------------------- second-claim token (E1-I-T2, #203)
def _hex64(value) -> str | None:
    if not isinstance(value, str):
        return None
    v = value.strip().lower()
    return v if len(v) == 64 and all(c in "0123456789abcdef" for c in v) else None


def _decision_id(value) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return None
    v = str(value).strip().lstrip("#").strip()
    return v if v.isdigit() else None


def decision_recorded(decision_id: str, files=None) -> bool:
    """True if a decision row `| <id> |` is in one of the decision records (default
    docs/final/orchestration/DECISIONS-*.md)."""
    paths = (sorted((ROOT / "docs" / "final" / "orchestration").glob("DECISIONS-*.md"))
             if files is None else [Path(f) for f in files])
    pattern = re.compile(rf"^\|\s*{re.escape(str(decision_id))}\s*\|", re.MULTILINE)
    for path in paths:
        try:
            if pattern.search(path.read_text()):
                return True
        except OSError:
            continue
    return False


def _second_claim_refusal(why: str, earlier: list) -> H7Error:
    prior = "; ".join(f"run {e.get('run_id')}, policy {str(e.get('policy_key'))[:16]}" for e in earlier)
    return H7Error(f"H7 second claim refused: {why}. This sealed file already carries a claim ({prior}). "
                   "One H7 claim for one final frozen candidate (D6); a later claim needs the owner's "
                   "single-use token file naming the candidate's weights SHA-256, the sealed artifact's "
                   "SHA-256 and a recorded decision id, and any later claim must disclose the earlier "
                   "result alongside it")


def check_second_claim_token(path, *, policy_key: str, sealed_sha256: str, ledger_lines: list,
                             earlier: list, decision_files=None) -> dict:
    """The validated token (with its digest) or H7Error. Reads the token only; consumes nothing."""
    try:
        raw = Path(path).read_bytes()
        data = json.loads(raw)
    except (OSError, ValueError, TypeError):
        raise _second_claim_refusal("no readable second-claim authorisation token", earlier) from None
    digest = hashlib.sha256(raw).hexdigest()
    used = [x for x in ledger_lines if isinstance(x.get("owner_token"), dict)
            and x["owner_token"].get("sha256") == digest]
    if used:
        raise _second_claim_refusal(f"this token was already used (run {used[0].get('run_id')})", earlier)
    if not isinstance(data, dict):
        raise _second_claim_refusal("the token is not a JSON object", earlier)
    bad = [k for k in TOKEN_FIELDS if not (isinstance(data.get(k), str) and data[k].strip())]
    weights, sealed, decision = (_hex64(data.get("weights_sha256")), _hex64(data.get("sealed_sha256")),
                                 _decision_id(data.get("decision_id")))
    bad += [k for k, v in (("weights_sha256", weights), ("sealed_sha256", sealed),
                           ("decision_id", decision)) if v is None]
    if bad:
        raise _second_claim_refusal(f"the token is missing or has invalid fields: {', '.join(bad)}", earlier)
    if weights != policy_key:
        raise _second_claim_refusal("the token names other weights than the candidate "
                                    f"(token weights {weights[:16]}..., candidate {policy_key[:16]}...)", earlier)
    if sealed != sealed_sha256:
        raise _second_claim_refusal("the token names another sealed artifact "
                                    f"(token {sealed[:16]}..., this file {sealed_sha256[:16]}...)", earlier)
    if not decision_recorded(decision, decision_files):
        raise _second_claim_refusal(f"decision {decision} is not recorded in the decision files", earlier)
    return {**{k: data[k] for k in TOKEN_FIELDS}, "weights_sha256": weights, "sealed_sha256": sealed,
            "decision_id": decision, "sha256": digest}


def consume_token(path, digest: str) -> Path:
    """Atomically move the token out of use (os.replace: one racer wins) and check it is the file that
    was validated. Returns the consumed path."""
    path = Path(path)
    consumed = path.with_name(f"{path.name}.consumed-{digest[:16]}")
    os.replace(path, consumed)
    if hashlib.sha256(consumed.read_bytes()).hexdigest() != digest:
        os.replace(consumed, path)
        raise H7Error("H7 second claim refused: the token file changed after it was checked")
    return consumed


# ---------------------------------------------------------------------------- the run
def _game(start_id: str, seat: str, row: dict | None, policy: bool) -> dict:
    """One decision row: the result seen from `seat`; anything that is not a finished win, draw or
    loss is 'aborted' (and so FAILs the policy run, as the rule says)."""
    result = None
    if row is not None and not row.get("aborted") and "outcome" in row:
        result = row["outcome"].get(f"result_{seat}")
    if result not in ("win", "draw", "loss"):
        result = "aborted"
    errors = 0
    if policy and row is not None:
        errors = int(((row.get("seats") or {}).get(seat) or {}).get("policy_errors") or 0)
    reason = ((row or {}).get("outcome") or {}).get("reason")      # reporting only (D7)
    return {"start": start_id, "subject_seat": seat, "result": result, "policy_errors": errors,
            "row_id": (row or {}).get("row_id"), "reason": reason}


def run_h7(*, h7_path, manifest_path, ledger_path, out_dir, policy_key: str, policy_factory,
           seed_key: bytes, key_id: str, git: dict, trial_runner=suite.run_trial,
           seed: int = 0, decision_every: int = suite.DEFAULT_DECISION_EVERY,
           frozen_commit_path=None, repo_root=ROOT, opponent: str = controllers.H7_OPPONENT,
           owner_token_path=None, guard_ledger_path=None, guard_frozen_path=None,
           second_claim_token_path=None, decision_files=None) -> dict:
    ledger_path, out_dir = Path(ledger_path), Path(out_dir)
    policy_key = str(policy_key).strip().lower()      # one canonical key (F1)
    info = {"policy_key": policy_key, "commit": git.get("commit")}
    extra: dict = {}
    try:
        try:
            controllers.check_h7_opponent(opponent)          # D3: baseline-4 only
        except controllers.H7OpponentError as exc:
            raise H7Error(f"{exc}: baseline-4 only") from exc
        h7_sha, pairs = verify_sealed(Path(h7_path), Path(manifest_path))
        info["h7_sha256"] = h7_sha
        check_policy(policy_factory())
        # The ledger before the tree, so a second run is told "already run", not "dirty".
        # N4: a test ledger must not hide the real one. `guard_ledger_path` is a second ledger read
        # for claims on this sealed file and written with every claim; `guard_frozen_path` is a
        # frozen-commit file checked even when `frozen_commit_path` is None.
        guard_ledger = (Path(guard_ledger_path) if guard_ledger_path is not None
                        and Path(guard_ledger_path).resolve() != ledger_path.resolve() else None)
        all_lines = _lines(ledger_path) + (_lines(guard_ledger) if guard_ledger else [])
        for line in all_lines:
            if line.get("policy_key") == policy_key and line.get("h7_sha256") == h7_sha:
                raise H7Error(f"H7 already run for policy key {policy_key[:16]}... on this sealed "
                              f"file (run {line.get('run_id')}); one run per policy, no rerun")
        earlier = [line for line in all_lines
                   if line.get("h7_sha256") == h7_sha and line.get("status") == "claimed"]
        token_file = None
        if earlier and owner_token_path is None:             # D6 + E1-I-T2 (#203): the strict token
            token_file = Path(second_claim_token_path if second_claim_token_path is not None
                              else DEFAULT_OWNER_TOKEN)
            token = check_second_claim_token(token_file, policy_key=policy_key, sealed_sha256=h7_sha,
                                             ledger_lines=all_lines, earlier=earlier,
                                             decision_files=decision_files)
            extra = {"second_claim": True, "earlier_runs": [e.get("run_id") for e in earlier],
                     "owner_token": token}
        elif earlier:        # legacy three-field token: only for a caller that passes owner_token_path
            token = read_owner_token(owner_token_path)
            if token is None:
                prior = "; ".join(f"run {e.get('run_id')}, policy {str(e.get('policy_key'))[:16]}"
                                  for e in earlier)
                raise H7Error("H7 second claim refused: this sealed file already carries a claim "
                              f"({prior}). One H7 claim for one final frozen candidate (D6); a later "
                              "claim needs the owner's authorisation token file, and any later claim "
                              "must disclose the earlier result alongside it")
            extra = {"second_claim": True, "earlier_runs": [e.get("run_id") for e in earlier],
                     "owner_token": token}
        commit = git.get("commit")
        if not commit or commit == "unknown" or git.get("dirty") is not False:
            raise H7Error("an H7 run needs a known commit and a clean tree (decision #64); "
                          f"git says commit {commit!r}, dirty {git.get('dirty')!r}")
        if frozen_commit_path is not None:
            info["frozen_commit"] = check_frozen(frozen_commit_path, repo_root)
        if guard_frozen_path is not None and (
                frozen_commit_path is None or Path(guard_frozen_path).resolve() != Path(frozen_commit_path).resolve()):
            # QA-F1: the real frozen check always applies to the sealed file, in addition to any other
            info["frozen_commit"] = check_frozen(guard_frozen_path, repo_root)
    except H7Error as exc:
        _append(refusals_path(ledger_path), {"status": "refused", "reason": str(exc),
                                             "refused_at_unix": int(time.time()), **info})
        raise

    run_id = suite.new_run_id() + "-h7"
    # The token is taken out of use and the claim line (which carries its digest) is written as one
    # step: if the line cannot be written, the token is put back (E1-I-T2). The ledger is append-only,
    # so the original claim stays.
    consumed = None
    if token_file is not None:
        try:
            consumed = consume_token(token_file, extra["owner_token"]["sha256"])
        except (OSError, H7Error) as exc:
            _append(refusals_path(ledger_path), {"status": "refused", "reason": f"token not consumable: {exc}",
                                                 "refused_at_unix": int(time.time()), **info})
            raise H7Error(f"H7 second claim refused: the token could not be consumed ({exc})") from exc
    try:
        _append(ledger_path, {"status": "claimed", "run_id": run_id, "claimed_at_unix": int(time.time()),
                              **info, **extra})                               # before the first game
        if guard_ledger is not None:
            _append(guard_ledger, {"status": "claimed", "run_id": run_id, "claimed_at_unix": int(time.time()),
                                   **info, **extra})
    except BaseException:
        if consumed is not None:
            os.replace(consumed, token_file)
        raise

    limits = VersusLimits(timeout_s=TIMEOUT_S)
    trial_rows: list[dict] = []
    policy_games: list[dict] = []
    reference_games: list[dict] = []
    strata: dict[str, str] = {}

    def play(scenario, start, config, n):
        trial = suite.Trial(scenario, start.id, config, n, seed, policy_factory=policy_factory)
        try:
            row = trial_runner(trial, out_dir, seed_key=seed_key, key_id=key_id, run_id=run_id,
                               git=git, dry_run=False, decision_every=decision_every, limits=limits)
        except Exception as exc:  # noqa: BLE001 - a crashed game is an aborted row, never dropped
            row = {"row_id": trial.row_id, "start_id": start.id, "config": config, "aborted": True,
                   "abort_reason": "exception", "error": f"{type(exc).__name__}: {exc}"}
        trial_rows.append(row)
        return row

    for scenario, start in pairs:
        strata[start.id] = stratum_of(start)
        for n, seat in enumerate("AB"):
            policy_games.append(_game(start.id, seat, play(scenario, start, POLICY_CONFIG[seat], 0),
                                      policy=True))
            reference_games.append(_game(start.id, seat, play(scenario, start, REFERENCE_CONFIG, n),
                                         policy=False))

    header = {"run_id": run_id, "h7_sha256": h7_sha, "policy_key": policy_key,
              "commit": git["commit"],
              "frozen_commit": info.get("frozen_commit"), "dirty": git["dirty"], "seed": seed,
              "decision_every": decision_every, "timeout_s": TIMEOUT_S, "seed_key_id": key_id,
              "policy_configs": POLICY_CONFIG, "reference_config": REFERENCE_CONFIG,
              "decisions_in_force": suite.DECISIONS_IN_FORCE, "reference_label": e1_reporting.REFERENCE_LABEL,
              "opponent": opponent}
    report = {"header": header, "policy_games": policy_games, "reference_games": reference_games,
              "strata": strata, "trial_rows": trial_rows,
              "symmetry_reference": {"label": "symmetry reference (baseline-4 against itself)",
                                     "text": SYMMETRY_TEXT}}
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "h7_results.json"
    path.write_text(json.dumps(report, indent=1, default=str) + "\n")    # the rows exist even if decide raises
    report["decision"] = h7_decision.decide(policy_games, reference_games, strata)
    # The E1-D2 supplement sits beside the sealed decision and decides nothing; computed after it.
    report["supplement"] = e1_reporting.h7_supplement(policy_games, reference_games)
    path.write_text(json.dumps(report, indent=1, default=str) + "\n")
    return report


# ---------------------------------------------------------------------------- the command line
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--weights", required=True, help="the frozen candidate's weights file")
    p.add_argument("--sha256", required=True, help="its SHA-256, checked against the file (the ledger key is the "
                                                   "hash computed from the file's bytes)")
    p.add_argument("--seed-key-file", required=True)
    p.add_argument("--h7", default=str(DEFAULT_H7))
    p.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    p.add_argument("--out", help="output directory (default evaluation/runs/<run id>)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--frozen-commit-file", default=None, help="tests only (needs --test-paths)")
    p.add_argument("--test-paths", action="store_true",
                   help="allow non-default --h7/--manifest/--ledger (tests only; the real run and "
                        "T42 use the defaults)")
    return p


def non_default_paths(args) -> list[str]:
    pairs = {"--h7": (args.h7, DEFAULT_H7), "--manifest": (args.manifest, DEFAULT_MANIFEST),
             "--ledger": (args.ledger, DEFAULT_LEDGER)}
    if args.frozen_commit_file is not None:
        pairs["--frozen-commit-file"] = (args.frozen_commit_file, DEFAULT_FROZEN)
    return [flag for flag, (got, want) in pairs.items() if Path(got).resolve() != Path(want).resolve()]


def is_real_sealed(h7_path) -> bool:
    """True if `h7_path` is the real sealed file by path or by SHA-256 (the real file's bytes, or the
    hash the real manifest records). A byte copy elsewhere is the same sealed set (D6 keys on the hash)."""
    try:
        if Path(h7_path).resolve() == Path(DEFAULT_H7).resolve():
            return True
    except OSError:
        pass
    try:
        got = hashlib.sha256(Path(h7_path).read_bytes()).hexdigest()
    except OSError:
        return False
    known = []
    try:
        known.append(hashlib.sha256(Path(DEFAULT_H7).read_bytes()).hexdigest())
    except OSError:
        pass
    try:
        known.append(str(json.loads(Path(DEFAULT_MANIFEST).read_text())["sha256"]))
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return got in known


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    bad = non_default_paths(args)
    if bad and not args.test_paths:
        print(f"error: {', '.join(bad)} differ from the defaults; the real run uses the defaults "
              f"(--test-paths is for tests only)", file=sys.stderr)
        return 2
    try:
        factory = load_policy(Path(args.weights), args.sha256)
        policy_key = file_sha256(args.weights)    # the loader has just checked it equals --sha256
        key = suite.load_seed_key(args.seed_key_file)
    except (H7Error, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    # N4/QA-F1/QA-F2: the guards follow the sealed file's bytes, not its path. A file whose SHA-256 is the
    # real sealed hash (the real file's, or the real manifest's recorded hash) always gets the real
    # ledger and the real frozen-commit check, whatever --h7, --ledger, --manifest or
    # --frozen-commit-file say.
    real_sealed = is_real_sealed(args.h7)
    # A custom --frozen-commit-file is honoured only for a file that is not the sealed set; for the
    # sealed set run_h7 checks DEFAULT_FROZEN through `guard_frozen_path` (QA-F1).
    custom = Path(args.frozen_commit_file) if args.frozen_commit_file and not real_sealed else None
    # skipped only for a test run on non-default paths
    frozen_path = custom if custom else None if (args.test_paths and bad) else DEFAULT_FROZEN
    guard = ({"guard_ledger_path": DEFAULT_LEDGER, "guard_frozen_path": DEFAULT_FROZEN}
             if args.test_paths and real_sealed else {})
    out = Path(args.out) if args.out else ROOT / "evaluation" / "runs" / (suite.new_run_id() + "-h7")
    try:
        report = run_h7(h7_path=args.h7, manifest_path=args.manifest, ledger_path=args.ledger,
                        out_dir=out, policy_key=policy_key, policy_factory=factory, seed_key=key,
                        key_id=suite.seed_key_id(key), git=suite.git_state(), seed=args.seed,
                        frozen_commit_path=frozen_path, **guard)
    except H7Error as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    d = report["decision"]
    print(f"H7 {d['outcome']} ({', '.join(d['reasons'])}): W{d['wins']} D{d['draws']} L{d['losses']} "
          f"aborted {d['aborted']}, score {d['score']}/16, "
          f"symmetry reference wins-minus-losses {d['reference']['wins_minus_losses']}")
    print(d["wording"])
    print(f"wrote {out / 'h7_results.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
