# DOCS-PT9-r2 — follow-ups (Tech Lead)
Base: task/DOCS-PT9 @ 00312f8 (consume reports/DOCS-PT9-tech-lead.md there).
1. Help-panel pending note: PT-6 and PT-7 are approved and merged (#274, #279, #284), so tests/test_pt9_help_panel.py::test_rules_sections_are_marked_pending_pt6_pt7 now contradicts approved rules. Under #264.6: change only that test to assert the sections are NOT pending and the PENDING note is absent (rename accordingly), set the three flags false, delete PENDING. Document the changed assertion (old → new, reason) in the report; history stays in git.
2. OQ-5 in GDD is a Saad decision row: revert your appended note in that row; put the amendment as a separate line below it ("Amended by decisions #278/#282, see VERSUS_SPEC …") outside his words.
3. monitors.py: leave as is; record in TECH_DEBT.md as TD-2 (one-heart guard hits not observable without private state; evaluation counts knockdowns only).
Targeted tests + one full suite. Commit on task/DOCS-PT9, update report with consumed line; push.
