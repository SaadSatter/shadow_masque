# Task G4-KIT-qa: Gate 1 on the G4 kit (qa)

Verify `release/G4-kit` @ 8858436 (handoff `reports/G4-KIT-tech-lead.md`, read first; base f9fc812). Docs only; run doc tests,
not the full suite. Check: (1) every key binding in the protocol and script matches `play.py` VERSUS_KEYS and `web/keys.js`;
(2) every fix commit/test cited in VERIFICATION_PROTOCOL_G4.md exists and covers that mechanic; (3) every shell command in the
recording script runs (or is marked not runnable until the RC) — run the fallback command; (4) no fabricated link, result or
playtest; official-repo URLs resolve via gh read-only; TR-3 never called passing; (5) the script fits 3–5 min; (6) README links
resolve or are marked [after merge]; (7) whether the protocol's added consent sentence changes the frozen PROTOCOL.md (#126).
Commit only `reports/G4-KIT-qa.md` on `gate/G4-KIT-qa`, push. Verdict ACCEPT / ACCEPT WITH NOTES / REJECT.
