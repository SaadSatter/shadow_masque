# Shadow Masque — After-Action Review

**Author:** Saad Satter  
**Milestone:** G5 — Final Game  
**Date:** December 17, 2026  
**Roles:** Executive Producer and Creative Director

Shadow Masque is a competitive cinematic platformer in which two rivals navigate a guarded palace, using sword combat, disguises, traps and movement to defeat one another. My goal was to build a complete human-versus-human and human-versus-AI experience while investigating whether a learned opponent could provide a more interesting duel than a scripted opponent. This review covers the project from its initial reconstruction through Gold and the subsequent G5 improvements.

## 1. Process

### What went right

I established a production process in which implementation, independent QA, evaluation and release decisions were separated. Tasks had defined scopes, acceptance criteria and evidence requirements. Instead of accepting an agent's claim that a feature worked, I increasingly required a reproducible test, a specific commit and an independent verdict. This made it possible to continue developing the game without losing track of previously validated behavior.

The disguise-specialist baseline illustrates this process. The Tech Lead implemented the opponent, QA identified that its module was missing from the browser archive, the Bug Fix agent repaired the packaging defect, and QA independently verified the repair. I retained the decisions about routing the defect, limiting the repair scope and accepting the closure. The process caught a defect that would otherwise have made a working local feature unavailable to players.

### What went wrong

The early process was less effective at defining completion across every delivery environment. An implementation could pass local tests while still failing to reach the hosted game. Some tasks also required repeated clarification because gameplay intent was not translated into sufficiently precise acceptance criteria. As the project grew, maintaining decision logs, reports and handoffs also consumed time that could have gone toward gameplay and playtesting.

The underlying problem was not simply agent accuracy: I had sometimes defined completion around implementation rather than the player-facing outcome. The disguise-baseline packaging defect exposed that distinction.

### What I learned

I would establish release-level acceptance criteria at the beginning of a future project, including an actual browser or packaged-build test where relevant. I would keep the production records proportional to the risk of each task and reserve additional review gates for changes that affect gameplay, evaluation validity or release integrity.

**Evidence:** [Three-role handoff and QA revision](https://github.com/columbia-university-ai-games/final-saadsatter/blob/291978a61bd107db7342d9583c2a615971845137/agent-team/COVERAGE-MAP-EXTENDED.md#L31-L48); [production tracker](https://github.com/SaadSatter/shadow_masque/blob/4d06f01c7346a7e5e9bc4614e699b66c5a24bf05/tracker/README.md).

## 2. Production

### What went right

The project progressed from reconstructing individual platforming mechanics to delivering a complete competitive game. I prioritized a playable duel with meaningful interactions between movement, combat, guards, disguises and environmental hazards. The final experience supports human-versus-human play, scripted rivals and trained AI opponents.

After Gold, I focused on accessibility and replayability. The cold-start experience motivated a tutorial and improved end-of-game navigation. Additional scripted opponents and trained policies gave players more ways to experience the same mechanics. The browser lobby improvements reduced the friction of accessing those modes without requiring a local development setup.

### What went wrong

Some mechanics required more iteration than anticipated. Sword throws, dive kicks, spike interactions and knockdowns exposed edge cases involving animation, collision and state transitions. These interactions were difficult to validate in isolation because a change that appeared correct for a human player could also alter the behavior of a scripted or learned opponent.

The post-Gold additions also expanded the release surface: each new opponent and interface needed to be packaged, selectable and tested in the delivered environment. The cause was the interaction between a growing feature set and the need to preserve the integrity of an already evaluated game.

### What I learned

I would separate foundational mechanics from optional content earlier and freeze the mechanics before final policy training. Once a complete experience exists, I would prioritize changes according to their effect on players rather than the number of features added. I would also maintain a strict distinction between an approved release and subsequent corrective builds, with separate tags, patches and verification.

**Evidence:** [Controls panel](https://github.com/SaadSatter/shadow_masque/pull/87), [end-of-game improvements](https://github.com/SaadSatter/shadow_masque/pull/99), [tutorial](https://github.com/SaadSatter/shadow_masque/pull/103), [scripted opponents](https://github.com/SaadSatter/shadow_masque/pull/104), [spike correction](https://github.com/SaadSatter/shadow_masque/pull/105), [AI selection](https://github.com/SaadSatter/shadow_masque/pull/106), [browser lobby](https://github.com/SaadSatter/shadow_masque/pull/107).

## 3. Team & Communication

### What went right

I treated the agents as specialized contributors rather than interchangeable coding assistants. Separating implementation, review, repair and evaluation helped establish accountability. The independent QA and Bug Fix handoff was particularly useful because the implementing agent did not control the entire process of declaring its own work complete.

### What went wrong

Agent specialization did not automatically guarantee reliable communication. QA once committed screenshots despite a repository restriction on image artifacts. I revised the QA instructions to require screenshots to remain outside Git and to record identifying metadata instead. A pre-commit and CI check provided an additional deterministic enforcement mechanism. The cause was a workflow boundary that had not been enforced adequately by instructions alone.

Repeated repair cycles also motivated a dedicated Bug Fix role so that narrowly scoped defects would not continually interrupt feature development. The lesson was that adding a role should solve an observed production problem, not merely make the team appear more sophisticated.

### Whole-team accountability

The following inventory distinguishes production roles from supporting review and analysis roles. Claude Code, Codex and other session interfaces are tools used to execute work, not necessarily additional independent team members.

| Role | Responsibility and contribution | Decision or evidence |
|---|---|---|
| Production Orchestrator (configured agent `orchestrator`; counted as a supporting agent in the course coverage map) | Coordinated task routing, gate records and release preparation | [Decision and review records](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/REVIEW_LOG.md) |
| Tech Lead (configured production agent `tech-lead`) | Implemented mechanics, scripted opponents and delivery integration | [Disguise-baseline handoff](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/reports/T43-tech-lead.md) |
| QA Agent (configured production agent `qa`) | Independently checked implementations, reported defects and verified repairs | [T43 QA report](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/reports/T43-qa.md) and [QA revision (R-C)](https://github.com/columbia-university-ai-games/final-saadsatter/blob/291978a61bd107db7342d9583c2a615971845137/agent-team/COVERAGE-MAP-EXTENDED.md#L42-L48) |
| Bug Fix Agent (configured production agent `bug-fix`) | Repaired bounded defects and added regression tests | [Three-role handoff](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/reports/T43-c1-bug-fix.md) |
| ML Agent (configured production agent `ml-agent`) | Developed PPO policies and integrated trained opponents | [AI selection PR](https://github.com/SaadSatter/shadow_masque/pull/106) |
| Evaluation Specialist (configured agent `evaluation-specialist`; counted as a supporting agent, decision #218) | Evaluated opponents and checked behavioral regressions | [TR-3 evaluation report](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/reports/TR3-EVAL.md) |
| Requirements Auditor (supporting reviewer role `requirements-auditor`) | Reviewed deliverables and identified evidence gaps | [G5 evidence audit](https://github.com/SaadSatter/shadow_masque/blob/4d06f01c7346a7e5e9bc4614e699b66c5a24bf05/docs/final/orchestration/g5/A-release-audit.md) |
| Telemetry Analyst (supporting reviewer role `telemetry-analyst`) | The Telemetry Analyst extracted and quantified observable gameplay events, providing evidence that I used to interpret player behavior and make production decisions. | [P02 telemetry report](https://github.com/SaadSatter/shadow_masque/blob/f8b9543671c17d433b18c8340170f3ea595057d9/docs/final/orchestration/reports/G5-P02-telemetry.md) and [final external playtest telemetry report](https://github.com/SaadSatter/shadow_masque/blob/6e5e882d21642e81922e993e32ae3316b390747a/docs/final/orchestration/reports/G5-FPT-telemetry.md) |
| Rules Reviewer (supporting reviewer role: Claude `rules-reviewer`; the Codex `pop-rule-reviewer` is defined but has no run record) | Supported independent checks of gameplay rule consistency | [Rules-reviewer report](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/reports/PT-6R-RR-rules-reviewer.md) |

### Decisions I retained

As Executive Producer, I retained authority over task scope, agent assignments, training authorization, acceptance and rejection of deliverables, and release decisions. As Creative Director, I retained authority over the intended player experience, mechanics, opponent behavior and the prioritization of player-facing improvements.

| Role I held | Specific decision | Evidence |
|---|---|---|
| Executive Producer | Added specialized ML and Bug Fix roles in response to production needs | Decision #187 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L104)); [ML and Bug Fix agent origin rows](https://github.com/columbia-university-ai-games/final-saadsatter/blob/291978a61bd107db7342d9583c2a615971845137/agent-team/COVERAGE-MAP-EXTENDED.md#L26-L27) |
| Executive Producer | Routed the disguise-baseline defect to Bug Fix and accepted the independently verified repair | Decisions #194 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L111)) and #202 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L119)); [handoff chain](https://github.com/columbia-university-ai-games/final-saadsatter/blob/291978a61bd107db7342d9583c2a615971845137/agent-team/COVERAGE-MAP-EXTENDED.md#L31-L40) |
| Executive Producer | Revised QA artifact handling after the screenshot defect | Decision #201 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L118)); [QA revision](https://github.com/columbia-university-ai-games/final-saadsatter/blob/291978a61bd107db7342d9583c2a615971845137/agent-team/COVERAGE-MAP-EXTENDED.md#L42-L48) |
| Executive Producer | Authorized TR-3 to ship despite its failed evaluation criteria, preserving the rejection verdict | Decision #300 ([row, 2026-12-10](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L218)); [TR-3 evaluation report](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/reports/TR3-EVAL.md) |
| Creative Director | Expanded human visibility without granting the AI the same information | Decision #241 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L158)) |
| Creative Director | Established spike-crossing and dive-kick behavior to preserve readable, consistent mechanics | Decision #259 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L176)) for spike crossing; decisions #252 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L169)) and #253 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L170)) for dive-kick input |
| Creative Director | Prioritized onboarding and opponent variety after playtesting | [Tutorial PR](https://github.com/SaadSatter/shadow_masque/pull/103), [baseline selection](https://github.com/SaadSatter/shadow_masque/pull/104), [AI selection](https://github.com/SaadSatter/shadow_masque/pull/106) |

### What I learned

I would continue using specialized agents, but I would define their boundaries, evidence obligations and handoff formats before assigning work. Agents can propose solutions and verify results; they should not silently decide what constitutes an acceptable player experience or authorize their own release.

## 4. Tech & Tools

### What went right

A deterministic game engine, replayable traces and automated regression tests made it possible to evaluate gameplay changes and opponent behavior systematically. Using locally deployed PPO policies rather than remote LLM calls allowed the AI opponents to participate without per-match API costs or dependence on an external inference service. Legal-action masking and engine validation constrained the agents to permitted gameplay actions.

I also retained a deterministic WAIT fallback for inference failures and decision-budget overruns. This was important even though the models run locally: a local model can still fail. The G5 archive verification reported five passing fallback tests. Development CI for the delivered browser-lobby build reported 4,942 passing tests, and the official course CI passed as well.

### What went wrong

Improving model performance did not necessarily improve the player experience. TR-3 reduced greedy-evaluation spike deaths from 128 to zero and increased wins from 343 to 457 across 704 games, but time-limit draws increased from 36 to 186. It failed two of nine acceptance criteria: in-mix wins and time-limit draws. I chose to ship it through a documented exception rather than misrepresent the evaluation as a pass.

The cause was a mismatch between the properties rewarded or selected during training and the complete experience I wanted from an opponent. Avoiding hazards and surviving are useful, but excessive avoidance can undermine the pacing of a duel. The evaluation also had limitations, including a single training seed and no held-out evaluation for the final TR-3 selection. The later opponent variants provide choices, but do not by themselves prove superior generalization.

### What I learned

I would define evaluation criteria around player-facing behavior earlier, including engagement, pacing, tactical variety and match completion, alongside wins and survival. I would reserve opponents or situations from tuning and use multiple training seeds where resources permit. I would also preserve evaluation identities when changing engine mechanics, distinguishing regression checks from a fresh policy evaluation.

**Evidence:** [G5 AI selection](https://github.com/SaadSatter/shadow_masque/pull/106); [development CI](https://github.com/SaadSatter/shadow_masque/actions/runs/49958823017); [official CI](https://github.com/columbia-university-ai-games/final-saadsatter/actions/runs/49961055622); [archive and replay instructions](https://github.com/SaadSatter/shadow_masque/blob/4d06f01c7346a7e5e9bc4614e699b66c5a24bf05/docs/final/G5_REPLAY_AND_INSTALL.md); decision #300 ([row](https://github.com/SaadSatter/shadow_masque/blob/851241a60ed4f6a1af862d3fec2298d1116ca3f2/docs/final/orchestration/DECISIONS-2026-11-28.md#L218)).

## 5. Playtesting & QA

### What went right

External playtesting revealed issues that automated tests could not adequately measure. In P02, a player struggled initially, learned how to navigate hazards and eventually reported defeating the AI. A later player used the on-screen controls in P03 without reported difficulty. This supported retaining accessible instructions, although the sessions involved different players and do not establish a controlled causal comparison.

In P04, a participant won both matches against the spike-aware scripted opponent and one of three against TR-3. The participant described the trained opponent as more challenging and interesting and noted that it sometimes approached and sometimes retreated. Since both opponents had spike avoidance, I interpreted the feedback as evidence that tactical responsiveness mattered beyond hazard avoidance alone. The sample was small, and the recorded build was based on gold-controls-panel (c19f500) with one local modification ([P04 correction note](https://github.com/SaadSatter/shadow_masque/blob/b5b39147c6e817015759faadc8190ab2170e6816/docs/final/playtest/LOG.md#L355)). Although the spike-aware opponent incorporated spike-avoidance logic, subsequent testing revealed that it could still die on spikes if pushed onto them while fighting a guard ([SPK-DEATH, PR #105](https://github.com/SaadSatter/shadow_masque/pull/105)). This limits the extent to which the participant's preference can be attributed solely to TR-3's tactical behavior. I therefore treat the reported preference as qualitative evidence, not a controlled demonstration of learned-agent superiority.

Cold-start testing exposed onboarding friction and informed the tutorial and navigation improvements. P05 subsequently recorded ten completed duels across human-versus-human, scripted and trained-opponent modes, with recorded traces reproducing their state hashes. This demonstrated completion and replay integrity across those tested sessions, not universal usability or balance.

### What went wrong

I initially spent more effort validating mechanics and AI behavior than observing how a completely unfamiliar player would learn the game. A feature could be technically correct while remaining difficult to discover or execute. Dive-kick timing, controls and navigation were examples of this distinction.

Some historical playtest sessions also lacked complete build or configuration metadata. This limited the strength of comparisons across versions. Showcase feedback identified remaining opportunities around control-panel visibility, camera transitions and tutorial wording. I would retain those findings as future recommendations rather than claim they were fixed without verification.

### What I learned

I would conduct cold-start playtests much earlier, without explaining controls unless the participant requests help. I would record consent, hypotheses, build identity, opponent configuration, observable actions and outcomes before interpreting them. Each change would link to the finding that motivated it, and verification would distinguish a regression test from a new human playtest. Automated QA and human playtesting answer different questions; both are necessary.

**Evidence:** [Final Playtest Log](https://github.com/SaadSatter/shadow_masque/blob/4d06f01c7346a7e5e9bc4614e699b66c5a24bf05/docs/final/playtest/FINAL_PLAYTEST_LOG.md), [P04 comparative playtest](https://github.com/columbia-university-ai-games/final-saadsatter/blob/291978a61bd107db7342d9583c2a615971845137/game/docs/final/orchestration/PLAYTEST-P04-COMPARATIVE.md), [tutorial](https://github.com/SaadSatter/shadow_masque/pull/103), [controls panel](https://github.com/SaadSatter/shadow_masque/pull/87). The Final Playtest Log separately records the three classmates' Gold builds and showcase feedback.

## 6. Top Three Lessons

### 1. Optimize the AI for the experience, not just the metric.

TR-3's improvement in survival and wins came with substantially more time-limit draws. P04 nevertheless suggested that its tactical variability could make a duel more interesting. These findings taught me that opponent strength, engagement and enjoyment are related but distinct objectives. In future projects I would define behavioral and player-experience criteria before training and use human observations alongside quantitative evaluation.

### 2. Agent autonomy requires independent verification and human ownership.

The missing browser module and the QA screenshot defect showed that neither implementation success nor written instructions guarantee a complete deliverable. Independent review, bounded repair tasks and deterministic enforcement made the workflow more reliable. I would preserve human ownership of scope, creative direction and release exceptions while delegating implementation and evidence collection.

### 3. A working game is not necessarily a learnable game.

The cold-start playtest and earlier control difficulties showed that technical correctness does not guarantee accessibility. Tutorials, readable instructions and rematch navigation were meaningful improvements because they helped players engage with mechanics that already existed. Next time I would test onboarding before feature completion and treat discoverability as an acceptance criterion rather than a final polish task.

## Closing reflection

Shadow Masque taught me that building a game with AI involves two separate challenges: designing an in-game agent that contributes to the player experience, and directing production agents that help deliver a reliable game. The most useful outcomes came when I combined deterministic engineering evidence with human playtesting and retained responsibility for the trade-offs between them. The final game is a substantial playable experience, but its evaluation and usability limitations remain opportunities for future work rather than claims of completed improvements.
