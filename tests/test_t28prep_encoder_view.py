"""T28-prep Step B, correction 5 (Gate 2 review item 7): the PPO encoder reads the window
position only from the seat's own `obs["view"]`, never from `owner`, the seed, `_duel`, or a
`GameState`.

STATUS, stated plainly: the encoder diff of proposal section 1 (`view_left` / `view_top`) is NOT
applied on this branch: it changes what the learner sees and needs Saad's approval under CQ-1.
So this test cannot fail on a `view` read that does not exist yet. It is written now so that it
holds today (no forbidden source anywhere in the encoder) and so that the moment the diff lands
it checks the one allowed read. It must pass before H7 is sealed (proposal 5.3).
"""

from __future__ import annotations

import ast
import copy
import inspect

from agents.rl import encoder as enc
from pop.versus import arena_episode

FORBIDDEN_KEYS = ("owner", "seed", "_duel", "rig_owner", "trap_owner", "identity")
FORBIDDEN_NAMES = ("GameState", "_duel", "Duel", "VersusEpisode", "owner")


def _tree():
    return ast.parse(inspect.getsource(enc))


def test_encoder_names_no_hidden_source():
    names = {n.id for n in ast.walk(_tree()) if isinstance(n, ast.Name)}
    attrs = {n.attr for n in ast.walk(_tree()) if isinstance(n, ast.Attribute)}
    assert not (names | attrs) & set(FORBIDDEN_NAMES)
    keys = {n.value for n in ast.walk(_tree()) if isinstance(n, ast.Constant)
            and isinstance(n.value, str)}
    assert not keys & set(FORBIDDEN_KEYS)


def test_any_read_of_view_is_a_subscript_of_obs_view_and_nothing_else():
    tree = _tree()
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and node.value == "view":
            parent = next(p for p in ast.walk(tree) for c in ast.iter_child_nodes(p) if c is node)
            assert isinstance(parent, ast.Subscript), "view may only be read as obs['view']"
            assert isinstance(parent.value, ast.Name) and parent.value.id == "obs"
        if isinstance(node, ast.Attribute) and node.attr == "view":
            raise AssertionError("never read a `.view` attribute of an engine object")


def test_features_do_not_change_when_forbidden_keys_are_added_to_the_observation():
    ep = arena_episode()
    obs, legal = ep.observe("A"), tuple(ep.legal_actions("A"))
    poisoned = copy.deepcopy(obs)
    for k in FORBIDDEN_KEYS:
        poisoned[k] = 12345
    assert enc.Encoder().encode(poisoned, legal) == enc.Encoder().encode(obs, legal)


def test_features_do_not_depend_on_the_engine_seed():
    feats = []
    for seed in (0, 7):
        ep = arena_episode(seed)
        feats.append(enc.Encoder().encode(ep.observe("A"), tuple(ep.legal_actions("A"))))
    assert feats[0] == feats[1]            # the arena start is the same; only the seed differs
