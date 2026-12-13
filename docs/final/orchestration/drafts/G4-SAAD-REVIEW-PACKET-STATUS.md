# Status addendum to G4-SAAD-REVIEW-PACKET.md (orchestrator, 2026-12-12)

The packet is copied unchanged from `fix/G4-DRAFTS-c1` 500e9d0 (G4-DRAFTS-c1 QA ACCEPT; Gate 3 PASS 44f1999). Its text is the drafter's; these notes record what changed since it was written. Nothing here is a decision.

- Item 11 (TR-3 exception) condition (a) "not before TR3-DEFAULT passes": TR3-DEFAULT passed Gates 1–3 with notes (#319). Condition (b) stands: strike "TR-2 passed its criteria earlier" unless sourced.
- Item 14: still held; the integrated RC (G4-RC) is in progress (#319, #321).
- Item 15 (dive-kick art): settled by #313 (PR #82 merged; new art is release art).
- Fallback reporting: one failed TR-3 decision is counted once (`failed_decisions`), FB-COUNT-c1 closed (#320, #321). Any draft text about fallback counts should use `failed_decisions`.
