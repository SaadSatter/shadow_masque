# G5-FPT: final external playtest, 2026-12-17 (telemetry-analyst, read-only)

Requested by Saad, 2026-12-17: "Yes commit them and give them to the analyst".

## Input (host-only, git-ignored, not committed)
`traces/playtest/final-2026-12-17/` in Saad's main checkout
(`/Users/saadsatter/Classes/AI_Pract_Building_Games/princeofpersia_reconstruction`):
14 duel input traces `duel-<ROOM>-<NNN>-seed0.json` (rooms KLKJ, NMTZ, NHEL,
PJNW, VSVY x3, RNRH x3, GKTY x4), `server.log`, `retry.log`,
`local-manifest.json`, `verify.py`, `SHA256SUMS`. Copied unchanged by the
orchestrator from Saad's run at `/private/tmp/shadow-masque-course-291978a.Wl5qTUkj/`
(course commit 291978a, build 0378fa32). The server ran WITHOUT `--playtest`:
no per-seat telemetry exists. Verify SHA256SUMS first.

## Saad's statements (verbatim, 2026-12-17)
- "I completed the final playtest on cloudflare, I got it to work."
- "They never quit cause each duel reached the end"
- He also relayed these findings (source not stated):
  "What each player did and which mechanics they used can be reconstructed frame by frame from accepted inputs and the moves the engine actually started."
  "Where they stalled can be approximated from gaps in accepted inputs and time spent in one room. The traces can't show whether a player was stuck, waiting deliberately, or trying an input the game rejected."
  "When they quit can't be reconstructed exactly. All 10 duels reached a game outcome with no recorded forfeit. The traces don't capture disconnect times or whether a player left after a match."
  Note: the relayed text says 10 duels; the folder holds 14 files. Reconcile.

## Task
Count facts only, with file and field locators and confidence:
1. Per duel: room, seat modes (human/AI/baseline and which rival, if recorded), outcome, winner seat, end cause, length in frames/seconds, build/commit.
2. Per seat: accepted-input counts and which mechanics were started (moves, disguise, traps, attacks, throws, etc.), from the engine replay where possible.
3. Idle gaps (longest gaps in accepted inputs) and time per room, labelled as approximations.
4. Whether any forfeit, disconnect or timeout is recorded; state what the traces cannot show.
5. Reconcile 14 files vs "10 duels".
Do not interpret player intent, do not identify the participant, do not
infer consent. Do not edit the input folder.

## Output
Your report at `docs/final/orchestration/reports/G5-FPT-telemetry.md` on
branch `gate/G5-FPT-telemetry` from this commit, committed and pushed.
