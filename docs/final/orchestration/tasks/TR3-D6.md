# TR3-D6 — TR-3 run proposal for final approval (ML Agent)
Inputs: ml/TR3-RUNSPEC @ c08d8d9 (and its report), gate/LURK-SPK1-eval @ 566b18d, experiment/scroll @ 25f7f06 (guard combat + spk4 merged). Decisions #280, #283, #284 (read the row).
Deliver reports/TR3-D6-ml-agent.md on ml/TR3-D6 containing, exactly and copy-pasteable:
1. D6: training command, config file contents, seed(s), budget (steps/updates, est. wall time on this machine: 24 GB RAM, Apple silicon), snapshot schedule, first-valid-snapshot rule, checkpoint selection method (dev starts only; never V7/H7 starts or designated test opponents), acceptance criteria incl. #283 guard-sweep-loop check vs TR-2, and TR-2 as immutable fallback.
2. Mix per #284 (20/15/20/20/25) and the proportional redistribution before the first valid snapshot (show resulting %), documented as a departure from the TR-2 recipe.
3. Trainer change: why needed, exact files and a diff (implement it on ml/TR3-D6 as a draft, plus failing-then-passing tests; include LURK-SPK1 by merge from 566b18d), confirmation that PPO hyperparameters, rewards, architecture, observation/action contracts are byte-unchanged (show diffs empty), and the independent QA + Eval checks required before launch.
4. D8 timeline: 12-09 train, 12-10 select, 12-11 internal G4, 12-14 official, with playtest windows.
Do NOT start training, any smoke beyond unit tests (no PPO update loop beyond existing test fixtures), H7, heldout, or --live. Commit report with consumed line; push.
