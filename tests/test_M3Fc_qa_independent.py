"""M3-F-c Gate 1 (QA): sealed defaults, flag enablement, start-slot rename."""
from dataclasses import asdict
from tools.rl import diagnostics as diag, train


def test_sealed_defaults_cli_and_config():
    assert (train.TrainConfig().broad_eval_every, train.TrainConfig().broad_eval_seeds) == (0, 2)
    a = train.build_parser().parse_args([])
    assert (a.broad_eval_every, a.broad_eval_seeds) == (0, 2)
    c = train.config_from_args(a)
    assert (c.broad_eval_every, c.broad_eval_seeds) == (0, 2)


def test_flags_enable_one_seed_check():
    a = train.build_parser().parse_args(["--broad-eval-every", "25", "--broad-eval-seeds", "1"])
    c = train.config_from_args(a)
    assert (c.broad_eval_every, c.broad_eval_seeds) == (25, 1)
    assert asdict(c)["opponent_mix"] == ()


def test_duplicate_label_uses_slot_key():
    recs = [{"pair": 0, "seat": "A", "slot": "first"}, {"pair": 0, "seat": "A", "slot": "second"}]
    assert diag.duplicate_label(recs)["distinct_combos"] == 2
