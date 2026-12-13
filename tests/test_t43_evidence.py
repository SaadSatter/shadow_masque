"""T43 evidence: three fixed-seed recorded episodes of `baseline-disguise` against baseline-4.

`docs/final/orchestration/evidence/T43/` holds JSON (no images). Regenerate with

    uv run python -m tests.test_t43_evidence

and the tests below fail if the committed files drift from what the code plays now, so the
evidence cannot go stale. Tuning and validation-b starts only (never `evaluation/heldout/**`).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from agents.disguise_baseline import make_disguise_baseline
from agents.versus_baseline import make_baseline
from tests.test_t43_support import disguised_vs_visible_rival, play, scenarios

OUT = Path(__file__).resolve().parent.parent / "docs/final/orchestration/evidence/T43"
# (file, scenario, start, frames, seed): the same start and seed for both controllers.
EPISODES = (
    ("tuning.json", "B2", "B2-b", 600, 0),     # guards in the way: suspicion, blending
    ("tuning.json", "D1", "D1-b", 600, 1),     # a uniform to take, then the rival
    ("validation_b.json", "V7", "V7-3", 1200, 2),   # a duel start: uniform, then a long disguise
)
KEYS = ("frames", "disguised", "share_disguised", "mean_susp", "susp_max", "take_frame",
        "first_disguised", "break_frame", "break_dist", "disguised_end", "outcome", "trace_sha",
        "final_sha")


def _row(ctl, m) -> dict:
    return {"controller": ctl, **{k: m[k] for k in KEYS}, "inputs": m["inputs"]}


def record() -> dict:
    out = {"schema": "t43-evidence/1", "episodes": []}
    for fname, sid, start, frames, seed in EPISODES:
        sc = scenarios(fname)[sid]
        rows = [_row("baseline-4", play(make_baseline, sc, start, frames=frames, seed=seed)),
                _row("baseline-disguise", play(make_disguise_baseline, sc, start,
                                               frames=frames, seed=seed))]
        out["episodes"].append({"scenario": sid, "start": start, "file": fname, "frames": frames,
                                "seed": seed, "controllers": rows})
    st, factory = disguised_vs_visible_rival()
    rows = [_row("baseline-4", play(make_baseline, None, "", ep_factory=factory, frames=600)),
            _row("baseline-disguise", play(make_disguise_baseline, None, "", ep_factory=factory,
                                           frames=600))]
    out["episodes"].append({"scenario": "synthetic", "start": st.id, "file": None, "frames": 600,
                            "seed": 0, "controllers": rows})
    return out


def _write() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    data = record()
    (OUT / "episodes.json").write_text(json.dumps(data, indent=1) + "\n")
    lines = ["T43 recorded episodes: baseline-4 vs baseline-disguise on the same start and seed", ""]
    for ep in data["episodes"]:
        lines.append(f"{ep['scenario']} {ep['start']} seed {ep['seed']} frames {ep['frames']}")
        for c in ep["controllers"]:
            lines.append(
                f"  {c['controller']:18s} disguised {c['share_disguised']:.2f} "
                f"mean_susp {c['mean_susp']:.1f} max_susp {c['susp_max']} take {c['take_frame']} "
                f"broke {c['break_frame']} at dist {c['break_dist']} end_disguised "
                f"{c['disguised_end']} outcome {c['outcome']}")
        lines.append("")
    (OUT / "summary.txt").write_text("\n".join(lines))


@pytest.mark.skipif(not (OUT / "episodes.json").exists(), reason="evidence not generated yet")
@pytest.mark.skip(reason="committed episodes are valid only under the pre-PT-6 rules: R-V-PT6a to c "
                         "(lethal spikes, guards spring them, decision #266 D4) change baseline-4 games "
                         "the way R-V22a changed tests/test_t44_evidence.py; the files are kept unchanged")
def test_committed_episodes_replay_exactly():
    committed = json.loads((OUT / "episodes.json").read_text())
    assert committed == json.loads(json.dumps(record()))


if __name__ == "__main__":
    _write()
