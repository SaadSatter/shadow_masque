"""TR-2-V: the figure script on small synthetic rows (no run folders, no engine)."""
import pytest

from tools.rl.analysis import tr2v_figures as f


def row(block, start, seat, opp, result, sighted=True, gid=None):
    return {"block": block, "start": start, "seat": seat, "opp": opp, "result": result,
            "sighted": sighted, "frames": 100, "first_sight": 10,
            "gid": gid or "%s/%s/%s/%s" % (block, start, seat, opp)}


def test_wdl_and_block_summary_split_draws_by_sighting():
    rows = [row("greedy-wait", "s1", "A", "wait", "draw", sighted=True),
            row("greedy-wait", "s1", "B", "wait", "draw", sighted=False),
            row("greedy-wait", "s2", "A", "wait", "win")]
    s = f.block_summary(rows)["greedy-wait/wait"]
    assert (s["win"], s["draw"], s["loss"], s["n"]) == (1, 2, 0, 3)
    assert (s["draw_sighted"], s["draw_never_sighted"]) == (1, 1)


def test_regressions_lists_only_conditions_that_got_worse():
    t1 = [row("greedy-b4", "s1", "A", "b4", "draw"), row("greedy-b4", "s2", "A", "b4", "win"),
          row("greedy-b4", "s3", "A", "b4", "win")]
    t2 = [row("greedy-b4", "s1", "A", "b4", "win"), row("greedy-b4", "s2", "A", "b4", "loss"),
          row("greedy-b4", "s3", "A", "b4", "win")]
    reg = f.regressions(t1, t2)
    assert [(r["start"], r["d_draw"], r["d_loss"]) for r in reg] == [("s2", 0, 1)]


def test_regressions_rejects_unmatched_sets():
    with pytest.raises(ValueError):
        f.regressions([row("greedy-b4", "s1", "A", "b4", "win")],
                      [row("greedy-b4", "s2", "A", "b4", "win")])


def game(update, kind, seat, outcome, pair="p1"):
    return {"update": update, "opponent_kind": kind, "learner_seat": seat,
            "outcome": outcome, "pair_id": pair}


def test_training_tables_learner_perspective_and_windows():
    games = [game(1, "snapshot", "A", "draw:time_up"), game(501, "snapshot", "B", "won:B"),
             game(2, "baseline", "A", "won:B"), game(3, "baseline", "B", "won:B")]
    t = f.training_tables(games)
    assert t["by_opponent"]["baseline"]["loss"] == 1 and t["by_opponent"]["baseline"]["win"] == 1
    assert t["by_opponent"]["snapshot"]["draw"] == 1
    assert t["selfplay_by_500_updates"]["1-500"]["draw"] == 1
    assert t["selfplay_by_500_updates"]["501-1000"]["win"] == 1
    assert t["by_opponent_seat"]["snapshot/B"]["win"] == 1
