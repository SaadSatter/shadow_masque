# M4-FA-c1 Gate 1 re-check (qa)

Consume `reports/M4-FA-c1-bug-fix.md@ac53813` (branch `fix/M4-FA-c1`) and `reports/M4-FA-qa.md@242ad54`. Branch `gate/M4-FA-c1-qa` from ac53813. Verify QA-M4FA-1 is fixed (non-finite allowed logits → labelled per-seat WAIT fallback; masked-out NaN and a lone -inf tolerated); remove your strict xfail marker; confirm greedy golden unchanged and only `agents/rl/sampling.py` plus tests/report changed. No training, no H7. Targeted tests only. Report `reports/M4-FA-c1-qa.md` (v2 header).
