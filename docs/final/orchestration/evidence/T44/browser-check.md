# T44 browser check (image kept outside git)

- File: `browser-baseline-weapon.png`
- SHA-256: `ac219e199bfb613ce9e78b5a98ca947c84db70aa283a3809fb8c825973e2be12`
- Size: 39494 bytes
- Added by QA at d984ab2 (report: `reports/T44-qa.md`, browser section), removed here.

What the screenshot showed (from the QA report): `/?play=baseline-weapon` in
headless Chromium (Playwright 1.49.1, Chromium headless shell 1255). Status
`ready`, no console or page errors, the page showed the label "Baseline, weapon
specialist (scripted)", and the frame counter advanced 1 to 38 with D held. The
game ran against the weapon rival inside Pyodide, so `agents/weapon_baseline.py`
was imported from `game.zip`.

Image kept outside git (image rule, decision #201).
