# LURK-SPK1 — spike-aware lurk bot for TR-3 training (ML Agent)
Decisions #268, #280, #281. Base: origin/experiment/scroll @ 8babd41. Branch ml/LURK-SPK1.
- Build `baseline-lurk-spk1`: the historical lurk opponent used in TR-2 training plus only the spike-aware planner correction (Option C pattern: new file, explicit name+version, identity in artifacts; historical lurk bot byte-identical). No other strategy change.
- Failing tests first; register via make_scripted; locked files and agents/rl/** untouched.
- Do NOT wire it into training or run training. Independent validation follows (QA, then Evaluation Specialist).
Commit reports/LURK-SPK1-ml-agent.md with consumed line; push.
