"""QA (TR-2-V gate 1): independent recomputation of the ML Agent's figures.

Written without importing tools.rl.analysis.tr2v_figures. Evidence tests skip
when the local run folders are absent (they live outside git). No held-out or
H6/H7 file is opened; only git blob hashes of the sealed code files are read.
"""
import collections
import glob
import gzip
import hashlib
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
B = Path("/Users/saadsatter/Classes/AI_Pract_Building_Games")
CMP = B / "sm-xp-runs" / "TR2-cmp"
RUN = B / "sm-run-88e9978" / "tools" / "rl" / "logs" / "scroll-run-3"
MANIFEST = B / "sm-xp-runs" / "scroll-run-3-snapshots-manifest.tsv"
REP = ROOT / "docs" / "final" / "orchestration" / "reports" / "tr2v"
WEIGHTS = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"

need_cmp = pytest.mark.skipif(not CMP.exists(), reason="local TR2-cmp rows absent")
need_run = pytest.mark.skipif(not RUN.exists(), reason="local scroll-run-3 absent")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def rows(arm):
    out = []
    for p in sorted(glob.glob(str(CMP / arm / "*.jsonl"))):
        out += [json.loads(x) for x in open(p) if x.strip()]
    return out


def wdl(rs):
    c = collections.Counter(r["result"] for r in rs)
    return c["win"], c["draw"], c["loss"]


@need_run
def test_weights_hash_and_inventory_hashes_all_match_disk():
    assert sha(RUN / "weights.json") == WEIGHTS
    assert (RUN / "weights.json").stat().st_size == 428208
    lines = [l.split("  ", 1) for l in (REP / "hashes.txt").read_text().splitlines() if l.strip()]
    assert len(lines) == 62
    bad = [p for h, p in lines if sha(B / p) != h]
    assert bad == []


@need_run
def test_all_3018_snapshots_match_manifest():
    if not MANIFEST.exists():
        pytest.skip("manifest absent")
    assert sha(MANIFEST) == "ee4eb32ecf1de682b2c1dc2622cf80a1a241045119047a369c84bc7f3dc1be75"
    ent = [l.rstrip("\n").split("\t") for l in MANIFEST.read_text().splitlines()[1:]]
    assert len(ent) == 3018
    bad = []
    snap = RUN / "snapshots"
    for f, osha, obytes, gsha, gbytes in ent:
        p = snap / (f + ".gz")
        if not p.exists() or sha(p) != gsha or p.stat().st_size != int(gbytes):
            bad.append(f)
            continue
        data = gzip.open(p).read()
        if hashlib.sha256(data).hexdigest() != osha or len(data) != int(obytes) or osha + ".json" != f:
            bad.append(f)
    assert bad == []
    assert len(list(snap.glob("*.gz"))) == 3018


@need_run
def test_training_wdl_by_opponent_from_games_jsonl():
    c = collections.defaultdict(collections.Counter)
    seat_draw = collections.defaultdict(collections.Counter)
    n = 0
    for line in open(RUN / "games.jsonl"):
        g = json.loads(line)
        n += 1
        kind = g["opponent_kind"]
        o = g["outcome"]
        if o.startswith("draw"):
            r = "draw"
        elif o == "won:" + g["learner_seat"]:
            r = "win"
        else:
            r = "loss"
        c[kind][r] += 1
        if kind == "snapshot" and r == "draw":
            seat_draw[g["learner_seat"]][r] += 1
    assert n == 48288
    exp = {"baseline": (11509, 82, 534), "baseline-disguise": (6931, 59, 267),
           "baseline-weapon": (4452, 42, 184), "baseline-lurk": (8928, 364, 460),
           "snapshot": (4442, 5471, 4563)}
    for k, v in exp.items():
        assert (c[k]["win"], c[k]["draw"], c[k]["loss"]) == v, k
    assert seat_draw["A"]["draw"] == 2780 and seat_draw["B"]["draw"] == 2691


@need_run
def test_committed_train_figures_json_matches_independent_counts():
    d = json.load(open(REP / "train_figures.json"))["by_opponent"]
    assert d["snapshot"]["draw"] == 5471 and d["snapshot"]["n"] == 14476
    assert abs(d["snapshot"]["draw_share"] - 5471 / 14476) < 1e-4


@need_cmp
def test_cmp_blocks_wdl_tr1_tr2():
    exp = {  # block -> (tr1, tr2), as in report 2.2
        "greedy-b4": ((73, 6, 1), (79, 0, 1)),
        "greedy-wait": ((10, 70, 0), (61, 19, 0)),
        "greedy-lurk": ((2, 78, 0), (68, 10, 2)),
        "sampled-lurk": ((53, 104, 3), (148, 7, 5)),
    }
    r1, r2 = rows("tr1"), rows("tr2")
    assert len(r1) + len(r2) == 4896
    for b, (e1, e2) in exp.items():
        assert wdl([r for r in r1 if r["block"] == b]) == e1, b
        assert wdl([r for r in r2 if r["block"] == b]) == e2, b
    for arm, e in (("tr1", (1464, 98, 38)), ("tr2", (1563, 2, 35))):
        rs = [r for r in rows(arm) if r["block"] in ("sampled-collateral", "sampled-problem") and r["opp"] == "b4"]
        assert len(rs) == 1600 and wdl(rs) == e, arm
    assert all(r["policy_errors"] == 0 for r in r1 + r2)
    assert all(r["fallbacks"] == {"A": 0, "B": 0} for r in r1 + r2)


@need_cmp
def test_criterion_3_problem_start_draws_and_cuts():
    # draws per start in sampled-problem, baseline-4 opponent, both seats pooled (40 games)
    for arm, p04f, p11l, v71 in (("tr1", 0.925, 0.625, 0.225), ("tr2", 0, 0, 0)):
        rs = [r for r in rows(arm) if r["block"] == "sampled-problem" and r["opp"] == "b4"]
        for start, rate in (("p04f", p04f), ("p11l", p11l), ("V7-1", v71)):
            sub = [r for r in rs if r["start"] == start]
            assert len(sub) == 40, (arm, start, len(sub))
            assert sum(r["result"] == "draw" for r in sub) / 40 == pytest.approx(rate)


@need_cmp
def test_criterion_4_greedy_losses_train_and_v7():
    rs = [r for r in rows("tr2") if r["block"] == "greedy-b4"]
    loss = [r for r in rs if r["result"] == "loss"]
    train = [r for r in rs if r["set"] == "train"]
    v7 = [r for r in rs if r["set"] != "train"]
    assert len(train) == 64 and len(v7) == 16
    assert sum(r["result"] == "loss" for r in train) == 0
    assert [(r["start"], r["seat"]) for r in loss if r["set"] != "train"] == [("V7-4", "A")]


@need_cmp
def test_criterion_1_wait_only_sightings_and_draw_split():
    t1 = [r for r in rows("tr1") if r["block"] == "greedy-wait"]
    t2 = [r for r in rows("tr2") if r["block"] == "greedy-wait"]
    assert sum(bool(r["sighted"]) for r in t1) == 2
    assert sum(bool(r["sighted"]) for r in t2) == 63
    d2 = [r for r in t2 if r["result"] == "draw"]
    assert len(d2) == 19 and sum(not r["sighted"] for r in d2) == 9
    # per-start improvement count: a start is improved if TR-2 has more wins than TR-1 over both seats
    def per(rs):
        c = collections.defaultdict(int)
        for r in rs:
            c[r["start"]] += r["result"] == "win"
        return c
    p1, p2 = per(t1), per(t2)
    assert sum(p2[s] > p1[s] for s in p2) >= 6
    assert not any(p2[s] < p1[s] for s in p2)  # 0 worsened


@need_cmp
def test_wait_lock_six_conditions_p08f_p10l_p15f():
    d = [(r["start"], r["seat"]) for r in rows("tr2") if r["block"] == "greedy-wait"
         and r["result"] == "draw" and r["sighted"]]
    for s in ("p08f", "p10l", "p15f"):
        assert (s, "A") in d and (s, "B") in d


@need_cmp
def test_committed_cmp_figures_json_regression_count_independent():
    fig = json.load(open(REP / "cmp_figures.json"))
    assert len(fig["regressions"]) == 28
    # independent: conditions with more draws or more losses in tr2 than tr1
    def cond(rs):
        d = collections.defaultdict(collections.Counter)
        for r in rs:
            d[(r["block"], r["start"], r["seat"], r["opp"])][r["result"]] += 1
        return d
    a, b = cond(rows("tr1")), cond(rows("tr2"))
    n = sum(1 for k in b if b[k]["draw"] > a[k]["draw"] or b[k]["loss"] > a[k]["loss"])
    assert n == 28


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def test_h7_freeze_facts_from_git_blobs():
    need = _git("cat-file", "-t", "aa2c0dd")
    if need.stdout.strip() != "commit":
        pytest.skip("seal commit not in clone")

    def blob(rev, path):
        out = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=ROOT, capture_output=True)
        return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else None

    assert blob("aa2c0dd", "evaluation/h7_decision.py") == "a02144ae433abdf494429ac8b606304bd387282e7460cc35e4e46fdd497d52b1"
    assert blob("aa2c0dd", "evaluation/stats.py") == "9ac0fb371449e8b4c2f42ed46dcced86157855769920b58fad3d8dd744be66d0"
    for p in ("evaluation/h7_decision.py", "evaluation/stats.py"):
        assert blob("HEAD", p) == blob("aa2c0dd", p), p
    assert blob("ad47780", "tools/eval/run_h7.py") == "ca5e9e836a79c84bc6c28e5d37ef34fc91cf2bc06eede77f9bb1ee0e607e2c8f"
    assert blob("HEAD", "tools/eval/run_h7.py") == blob("ad47780", "tools/eval/run_h7.py")
    assert blob("58b6115", "tools/eval/run_h7.py") != blob("HEAD", "tools/eval/run_h7.py")
    assert blob("58b6115", "tools/eval/run_h7.py").startswith("a517b506")
    assert blob("58b6115", "tools/eval/run_h7.py").endswith("db934")


@need_cmp
def test_criterion_5_only_p02f_has_ten_point_rise():
    def dl(arm):
        d, n = collections.Counter(), collections.Counter()
        for r in rows(arm):
            if r["block"] == "sampled-collateral" and r["opp"] == "b4":
                n[r["start"]] += 1
                d[r["start"]] += r["result"] != "win"
        return d, n
    d1, n1 = dl("tr1")
    d2, _ = dl("tr2")
    assert len(n1) == 36
    rise = {s: (d2[s] - d1[s]) / n1[s] * 100 for s in n1}
    assert [s for s, v in rise.items() if v >= 10] == ["p02f"]
    assert (d1["p02f"], d2["p02f"]) == (2, 9)


@need_cmp
def test_criterion_6_paired_wins_hearts_share_length():
    def wins(arm):
        return {r["gid"]: r for r in rows(arm)
                if r["block"].startswith("sampled") and r["opp"] == "b4" and r["result"] == "win"}
    w1, w2 = wins("tr1"), wins("tr2")
    com = [g for g in w1 if g in w2]
    assert len(com) == 1433

    def m(w, f):
        return sum(f(w[g]) for g in com) / len(com)
    h1, h2 = m(w1, lambda r: r["hearts_lost"]), m(w2, lambda r: r["hearts_lost"])
    s1, s2 = m(w1, lambda r: r["hearts_lost"] >= 2), m(w2, lambda r: r["hearts_lost"] >= 2)
    f1, f2 = m(w1, lambda r: r["frames"]), m(w2, lambda r: r["frames"])
    assert round(h1, 3) == 0.529 and round(h2, 3) == 0.537 and h2 - h1 < 0.15
    assert round(s1 * 100, 1) == 7.9 and round(s2 * 100, 1) == 8.5 and (s2 - s1) * 100 < 5
    assert round(f2 / f1, 3) == 0.681 and f2 / f1 <= 1.25
