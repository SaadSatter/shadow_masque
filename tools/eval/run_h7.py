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
  * an unknown commit or a dirty tree (decision #64).
Every refusal is appended to `<ledger stem>.refusals.jsonl` beside the ledger.

THIS FILE GENERATES AND SEALS NOTHING. The tests run it on a synthetic file in a temp directory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from evaluation import h7_decision, spec, suite  # noqa: E402
from pop.versus_runner import VersusLimits  # noqa: E402

HELDOUT = ROOT / "evaluation" / "heldout"
DEFAULT_H7 = HELDOUT / "H7.json"
DEFAULT_MANIFEST = HELDOUT / "H7.manifest.json"
DEFAULT_LEDGER = HELDOUT / "h7_ledger.jsonl"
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
    return {"start": start_id, "subject_seat": seat, "result": result, "policy_errors": errors,
            "row_id": (row or {}).get("row_id")}


def run_h7(*, h7_path, manifest_path, ledger_path, out_dir, policy_key: str, policy_factory,
           seed_key: bytes, key_id: str, git: dict, trial_runner=suite.run_trial,
           seed: int = 0, decision_every: int = suite.DEFAULT_DECISION_EVERY) -> dict:
    ledger_path, out_dir = Path(ledger_path), Path(out_dir)
    info = {"policy_key": policy_key, "commit": git.get("commit")}
    try:
        h7_sha, pairs = verify_sealed(Path(h7_path), Path(manifest_path))
        info["h7_sha256"] = h7_sha
        check_policy(policy_factory())
        # The ledger before the tree, so a second run is told "already run", not "dirty".
        for line in _lines(ledger_path):
            if line.get("policy_key") == policy_key and line.get("h7_sha256") == h7_sha:
                raise H7Error(f"H7 already run for policy key {policy_key[:16]}... on this sealed "
                              f"file (run {line.get('run_id')}); one run per policy, no rerun")
        commit = git.get("commit")
        if not commit or commit == "unknown" or git.get("dirty") is not False:
            raise H7Error("an H7 run needs a known commit and a clean tree (decision #64); "
                          f"git says commit {commit!r}, dirty {git.get('dirty')!r}")
    except H7Error as exc:
        _append(refusals_path(ledger_path), {"status": "refused", "reason": str(exc),
                                             "refused_at_unix": int(time.time()), **info})
        raise

    run_id = suite.new_run_id() + "-h7"
    _append(ledger_path, {"status": "claimed", "run_id": run_id, "claimed_at_unix": int(time.time()),
                          **info})                                   # before the first game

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
              "commit": git["commit"], "dirty": git["dirty"], "seed": seed,
              "decision_every": decision_every, "timeout_s": TIMEOUT_S, "seed_key_id": key_id,
              "policy_configs": POLICY_CONFIG, "reference_config": REFERENCE_CONFIG,
              "decisions_in_force": suite.DECISIONS_IN_FORCE}
    report = {"header": header, "policy_games": policy_games, "reference_games": reference_games,
              "strata": strata, "trial_rows": trial_rows}
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "h7_results.json"
    path.write_text(json.dumps(report, indent=1, default=str) + "\n")    # the rows exist even if decide raises
    report["decision"] = h7_decision.decide(policy_games, reference_games, strata)
    path.write_text(json.dumps(report, indent=1, default=str) + "\n")
    return report


# ---------------------------------------------------------------------------- the command line
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--weights", required=True, help="the frozen candidate's weights file")
    p.add_argument("--sha256", required=True, help="its SHA-256 (also the ledger key)")
    p.add_argument("--seed-key-file", required=True)
    p.add_argument("--h7", default=str(DEFAULT_H7))
    p.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p.add_argument("--ledger", default=str(DEFAULT_LEDGER))
    p.add_argument("--out", help="output directory (default evaluation/runs/<run id>)")
    p.add_argument("--seed", type=int, default=0)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        factory = load_policy(Path(args.weights), args.sha256)
        key = suite.load_seed_key(args.seed_key_file)
    except (H7Error, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out) if args.out else ROOT / "evaluation" / "runs" / (suite.new_run_id() + "-h7")
    try:
        report = run_h7(h7_path=args.h7, manifest_path=args.manifest, ledger_path=args.ledger,
                        out_dir=out, policy_key=args.sha256, policy_factory=factory, seed_key=key,
                        key_id=suite.seed_key_id(key), git=suite.git_state(), seed=args.seed)
    except H7Error as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    d = report["decision"]
    print(f"H7 {d['outcome']} ({', '.join(d['reasons'])}): W{d['wins']} D{d['draws']} L{d['losses']} "
          f"aborted {d['aborted']}, score {d['score']}/16, "
          f"reference wins-minus-losses {d['reference']['wins_minus_losses']}")
    print(d["wording"])
    print(f"wrote {out / 'h7_results.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
