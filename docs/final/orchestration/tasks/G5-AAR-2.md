# G5-AAR-2: apply Saad's five AAR corrections

Owner: tech-lead (docs only), then QA. Base: g5/closure at this commit.
Source: DECISIONS-2026-12-17.md "AAR corrections (G5-AAR-2)" — Saad's own
wording and approval for exactly these edits to docs/final/AAR.md.

1. Line ~87: keep label "TR-3 evaluation report"; add a direct link to
   decision #300 (DECISIONS-2026-11-28.md row, dated 2026-12-10), labelled
   with that date.
2. Line ~75 Telemetry Analyst contribution: replace with Saad's sentence
   exactly: "The Telemetry Analyst extracted and quantified observable
   gameplay events, providing evidence that I used to interpret player
   behavior and make production decisions."
3. Line ~122: P04 build = "based on gold-controls-panel (c19f500) with one
   local modification" (cite the log/record locator).
4. Line ~122: add the spike-aware caveat per Saad's item 4, in his terms:
   spike-avoidance logic, later testing showed it could still die on spikes
   beside a guard (cite SPK-DEATH task/PR #105); limits attribution of P04's
   preference solely to TR-3; preference kept as qualitative evidence, not a
   controlled demonstration. Keep it short; use Saad's phrasing.
5. Lines ~88-89: for the visibility and dive-kick claims find directly
   relevant evidence (decision rows, PRs, reports that name the visibility
   change or the dive-kick change). Replace the weak #243/#259/#267-268
   links; if nothing stronger exists, remove them.
Change nothing else: structure, reflections, Top Three Lessons untouched.
Report: before->after for each item, link verification for every changed
link, and the full `git diff` of AAR.md vs this commit.
Branch `task/G5-AAR-2`; report `reports/G5-AAR-2-tech-lead.md`; push, never force.
