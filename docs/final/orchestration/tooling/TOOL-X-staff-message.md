# TOOL-X: draft message to course staff (Saad sends, or does not)

Subject: Final project (Shadow Masque): can the team tool record agents beyond the eight role ids?

Hello,

Our team uses more specialised agents than the eight role ids in `python -m team` can record. Two of them, an ML Agent and a Bug Fix Agent, each have their own agent definition in the repository. We have not yet written their origin notes or chain handoffs in the official repository (our fixture has placeholders only), and `validate` only counts an agent filed under one of `producer`, `design`, `tech`, `art`, `narrative`, `qa`, `bi`, `release`, and it rejects a handoff that names any other id. We do not want to file them under a role they do not fill (the Bug Fix Agent does not own release; the ML Agent is not a BI analyst).

We wrote a small, backward-compatible extension against the current official tool (final-saadsatter `main` 939a445, including the G4 dates fix):

- Optional `agent-team/production-agents/<id>.md` registers an agent with an id, name, definition path, status (active or retired) and the role ids it covers.
- Each active agent counts once, needs its own origin note with two links, and can be named in handoffs. The eight roles stay mandatory coverage; the floor, strict dates and every existing check are unchanged. Duplicate ids and duplicate definition files are errors.
- A repository with no such folder behaves byte-for-byte as before. All 113 original team tests pass; the patch adds 38 tests, and our QA adds 37 more in separate patches. With a registry, `team.json` gains `production_agents`, the board gains a "Production agents" block and the coverage map gains a "Production agents" section; the eight-row table is unchanged.

Limits we know of, so you can judge it:

- A production agent's revision after a handoff is not tracked by the tool (`revised` exists only for role files); we would record that by hand.
- The registry has no permissions, outputs or approval-boundary fields; those columns read `n/a` for production agents and live in the agent's own definition.
- Neither tool checks Student decisions, the three-role chain or the dates of origin evidence. A definition may name any file in the repository (the original `agent <path>` line is weaker still: a missing file only warns), so the count does not prove an agent exists.
- README versus validator: `agent <path>` lets an agent built outside the tool count, but the validator rejects any handoff `from` or `to` that is not a role or person, so such an agent cannot appear in a chain. This is the gap the extension closes.

We have not changed our graded repository, its `main`, or its CI. The patch and a design note (enforcement-point inventory, before and after, compatibility) are ready. Questions:

1. Is an extension like this acceptable for the final, or should we keep these agents outside the tool and document the limitation?
2. If acceptable, should we send the patch to you, or may we carry it in our repository?

Thank you,
Saad Satter
