# INT-I rollback plan (scripted; Gate 2 note E7)

Task INT-I, tech-lead, 2026-12-05. A plan for Saad, not a decision. Nothing here is run by the
build. Order, from the smallest change to the largest. **ppo-run-1 is not a rollback target**: it is
encoder-invalid on the scrolling line (`load_net` warns and sets `encoder_valid = False`;
`run_h7` refuses it) and has no measured behaviour there (`docs/final/RL_POLICY.md`, decisions
#155, #156, #179). `SHIPPED_*` stays in the tree only for history rows and the legacy tests.

Placeholders: `$WEIGHTS_SHA` = `254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab`.

## Step 0. Know what you are rolling back

```sh
git log --oneline --grep '^INT-I:' task/INT-I          # the INT-I commits, newest first
shasum -a 256 agents/rl/weights/ppo-scroll-run-3.json   # must print $WEIGHTS_SHA
uv run python -c "from agents import modes; print(modes.verify_rival())"   # prints $WEIGHTS_SHA or raises
```

## Step 1. Scripted baseline as the AI rival (no code change, any time)

The scripted rival is a tested mode (T22). It is labelled "Baseline (scripted)" everywhere and is
never presented as the PPO policy. Decision #3 makes the PPO policy the AI rival, so a G4 build that
uses this step must say, in its README and on the page, that the rival is the scripted baseline.

```sh
uv run --extra play python play.py --mode baseline            # pygame
uv run --extra online python -m server --rival baseline --port 8123   # online (default room is the baseline; room creators can still pick any mode on the page)
# hosted build: open  index.html?play=baseline   (the chooser's "Baseline (scripted)" button)
```

The three front ends have no persistent default mode (the menu, the page chooser and the room
picker offer all three), so there is no constant to flip. Taking "AI Model (trained)" out of the
menus would be a code change to `agents/modes.py` (`MODES`) plus tests that pin the three-mode list
(`tests/test_t22_modes.py`); it needs Saad's approval and is not scripted here.

## Step 2. Undo the INT-I code (`git revert`), only to remove a defect in it

This removes the TR-2 pin and returns the tree to the PR #46 head `d046f33`, where the AI mode
loads ppo-run-1 with a warning. Use it only if the INT-I change itself is the cause (for example a
loader or build fault), then re-pin or use Step 1.

```sh
# on the branch that carries INT-I (task/INT-I, or experiment/scroll after a merge):
git revert --no-edit $(git log --format=%h --grep '^INT-I:' d046f33..HEAD)   # one revert per INT-I commit
# after a merge commit M instead:  git revert -m 1 M
uv run --extra train --extra online --extra play pytest -q tests/test_int_i_pin.py   # fails by design after a revert
```

The revert also reverts the existing-test edits commit if it was applied; the legacy tests then
pass again. After this step run Step 1 for the playable rival, not ppo-run-1.

## Step 3. Last resort: the official build as a whole

Loses the scroll line, the side-scrolling levels and everything since. The official repository is
`columbia-university-ai-games/final-saadsatter`; its `main` is 939a445 (course PR #6 merged
2026-12-05) and the G2/G3 submission was 1e24720. There is no local clone. Read-only checks:

```sh
gh api repos/columbia-university-ai-games/final-saadsatter/commits/main --jq .sha      # expect 939a445...
gh repo clone columbia-university-ai-games/final-saadsatter /tmp/official-final && git -C /tmp/official-final checkout 939a445
# the G2/G3 build, if the later course commits must be excluded:  git -C /tmp/official-final checkout 1e24720
```

Pushing to the official repository is Saad's act (#195); this plan never pushes.

## What each step costs

| Step | Keeps | Loses | Needs |
| --- | --- | --- | --- |
| 1 | everything, the TR-2 file stays in the tree | the PPO rival is not what the player faces | nothing; a README sentence |
| 2 | the scroll line, the scripted rival | the TR-2 pin (AI mode would load ppo-run-1 with a warning until re-pinned) | a revert and Saad's approval |
| 3 | a complete graded build | the scroll line, the TR-2 rival, later work | Saad pushes or submits |
