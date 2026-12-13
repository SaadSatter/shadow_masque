# T28-eval scripts (Gate 2: no training, no held-out data, no paid calls)

Run from the project root with `PYTHONPATH=.`.

- `pre_*.json`, `post_*.json`: `evaluation/t19_compare.py mirror|base_rand 10 vary` on the pre-scroll tree (43784bb)
  and on 5215a8a. Tuning starts only, 32 combos x 10 seeds = 320 duels each.
- `guard5.py`: counts frames where a guard sees a rival that cannot see the guard (guard sight 5, figure sight 4).
- `qa1.py`: traces the QA-1 two-jumper case (the settle search is never called).
- `throw.py`: a thrown sword from an unseen rival, as the other seat observes it.
- `replay.py`: runner path vs game hook path, scripted baseline on both seats, 8 seeds, 3600 frames.
- `parity.py`: numpy vs pure-Python forward pass on the 186 observations the skipped test records.
