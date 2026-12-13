# Task G4-KIT: verification protocol, recording script, discussion post, README links (tech-lead)

Decision #311. Branch `release/G4-kit` from `origin/release/G4-docs` f9fc812. Docs only; run doc tests only (no full suite:
other gates are timing tests on this machine). Never fabricate links: use `<LINK: …, unverified>` placeholders.
1. `docs/final/playtest/VERIFICATION_PROTOCOL_G4.md`: short external session (≤20 min) re-checking fixed mechanics: dive-kick
   input (keys/WASD+F, PT-DK, RC4-DK), lethal spikes (PT-6/#258), sword throw incl. killing-throw animation timing (RC4-THROW,
   #288/#289); plus guards and one TR-3 duel. For each: setup, steps, expected result citing the fix commit/test, observation
   fields (observations before interpretation), consent line, build-identity check (commit, weights SHA). Template only.
2. `docs/final/G4_RECORDING_SCRIPT.md`: 3–5 min script + shot list per #305 §5 (gameplay start→end vs TR-3; forced fallback
   using the taxonomy row-3 command from G4-DOCS; P02 from Saad's record; three-role chain T43 + R-C; CI + evaluation incl. TR-3
   C1/C5 REJECT and exception; accepted defects; Gold request and Hold criteria). Name each window, command, file to show, timings.
3. `docs/final/G4_DISCUSSION_POST.md`: course post with the eight required links (check the GDF reader's Gate 4 list via gh,
   read-only) as placeholders where unverified.
4. README "G4 deliverables" link section pointing to every required artifact (relative links; mark ones that exist only after merge).
Commit + `reports/G4-KIT-tech-lead.md`, push.
