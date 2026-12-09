# TR3-KICKBOT: scripted kicking opponent for TR-3 training (tech-lead; decision #291)

Branch `task/TR3-KICKBOT` from `d312a56`. A new, separately named and versioned scripted bot (e.g.
`baseline-kick-v1`, agents/) that flip-jumps and dive-kicks at early/mid/late presses when a rival is in reach
under R-V10 (#290-RC4), otherwise plays like the existing baseline; may also throw when holding a sword.
Uses only its own seat observation and legal list (no engine access). Selectable by name (EXTRA_RIVALS), not a
menu mode. Legacy bots and TR-2 untouched. Failing tests first; tests that it actually kicks (counts) against
TR-2 and spk4 across seeds, no crashes/fallbacks, determinism. Full suite. Report `reports/TR3-KICKBOT-tech-lead.md`
(to QA; Gate 2 applies).
