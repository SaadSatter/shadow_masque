# Session 34 — GitHub Pages online rooms

| Field | Value |
| --- | --- |
| Tool and role | Codex, implementation under AGENTS.md |
| Session | `01a28592-5ecf-7013-976f-fe35c2594471` |
| Date | 2026-12-17 |
| Branch and base | `fix/pages-online-rooms`, `851241a6` |
| Review | Builder's own checks |
| Session URL | None. Local session with no shareable URL. |

Saad asked for the hosted Human vs Human button to support creating and joining rooms across devices and networks.

- The Pages build now reads an HTTPS game-server origin from the Actions variable and sends the multiplayer button to the server's room lobby.
- The online page can open directly to Create room and Join room. The room protocol and game rules are unchanged.
- The previous Quick Tunnel hostname did not resolve when checked. A live Pages deployment requires a reachable game server origin.
- The configured static build and JS syntax checks succeeded. Both new menu regressions passed. The bare `uv run pytest -q` stopped during collection because NumPy was absent.
- Applied `session-evidence`. The redacting extractor wrote its output outside the repository.
