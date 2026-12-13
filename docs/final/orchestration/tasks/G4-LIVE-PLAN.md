# Task G4-LIVE-PLAN: fuller live evaluation plan, no execution (evaluation-specialist)

Decision #311. Plan only; NO `--live` call, no training, no H7. Branch `eval/G4-LIVE-PLAN` from main.
Write `reports/G4-LIVE-PLAN.md`: what "fuller live suite" can mean for this release (TR-3 is a local policy; the only provider
path is the legacy LLM runner, `agents/providers.py`, default `claude-haiku-4-5`, cap $1 decision #8; #146 defined the fuller
suite as local deterministic + PPO suite). Propose options: (A) local repeated suite on the integrated RC (trials, scenarios,
seeds, duration measured from recorded runs); (B) paid LLM smoke within $1 (trials, tokens per call from recorded traces
`traces/live/…`, price per token from the repo's own cost records only — if no price is recorded say so, do not guess), timeout,
retries, failure/unavailable accounting; (C) H7 held-out once (needs separate approval). For each: config, trial count, expected
duration, estimated cost with its source, what it proves for G4, risks. Recommend one. Commit report, push.
