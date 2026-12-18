"""Regenerate the `tracker/` export from the repository's own production records.

Documentation tooling only: it reads Markdown tables and `gh` JSON and writes CSV.
It never imports the engine, never touches the network unless `--refresh-gh` is
given, and has no randomness or clock dependence (outputs are sorted and stable).

    python3 tools/tracker/export.py                 # rebuild CSVs from committed sources
    python3 tools/tracker/export.py --refresh-gh    # also re-fetch PR/issue JSON with `gh`

Sources (all relative to the repository root):
  docs/final/orchestration/REVIEW_LOG.md        -> tracker/review_log.csv
  docs/final/TRACKER.md (+ POST_GOLD_ROWS below) -> tracker/tasks.csv, tracker/milestone_checks.csv
  docs/final/orchestration/DECISIONS-*.md       -> tracker/decisions.csv
  gh pr list / gh issue list (both repos)       -> tracker/raw/*.json -> tracker/prs.csv, tracker/issues.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
from pathlib import Path

DEV_REPO = "SaadSatter/shadow_masque"
OFFICIAL_REPO = "columbia-university-ai-games/final-saadsatter"

# Data hygiene (G5-ANON): the cold-start participant is identified only by a code.
# PR/issue titles are redacted on every path (refresh and export), so `--refresh-gh`
# cannot reintroduce the first name. GitHub itself is not edited.
REDACT_NAMES = ("No" + "ah",)
REDACTION = "[participant]"


def redact_title(title: str) -> str:
    for name in REDACT_NAMES:
        title = re.sub(re.escape(name), REDACTION, title, flags=re.IGNORECASE)
    return title


def redact_records(records: list[dict]) -> list[dict]:
    return [{**r, "title": redact_title(r["title"])} if "title" in r else r for r in records]


ROOT = Path(__file__).resolve().parents[2]
ORCH = ROOT / "docs/final/orchestration"
OUT = ROOT / "tracker"
RAW = OUT / "raw"

# Rows added from REVIEW_LOG.md and the task briefs for work after the 2026-12-12/14 tracker
# refresh (decision #355: "the full production lifecycle, including post-Gold work and G5 closure").
# Every value is copied or summarised from the cited REVIEW_LOG row or brief; nothing here is a
# new claim. State words are the repository's. G5 rows from the 2026-12-17 briefs carry the state
# "brief committed" because that is all the records show at base e2b5098.
POST_GOLD_ROWS = [
    ("TUT-1", "Web tutorial mode (guided practice room)", "Gate 3 ACCEPT WITH NOTES, 2026-12-15; Saad browser play-through: \"Tutorial looks good!\"; merged as dev PR #103 (ff4bd4a) 2026-12-15",
     "QA c735322; Eval ad6f628", "Saad 2026-12-15 (approval statement recorded as #347)", "REVIEW_LOG rows 2026-12-15 (TUT-1); reports/TUT-1-*.md; PR #103"),
    ("TUT-1-c1", "Skip/Back buttons and tutorial seat_view wording", "Gate 3 ACCEPT, closed 2026-12-15 (4790 passed, 72 skipped, 49 xfailed)",
     "QA 0d59365; Eval d05440b", "Saad 2026-12-15: Skip/Back allowed, no climb lesson, bug fix approved", "REVIEW_LOG row TUT-1-c1; tasks/TUT-1-c1.md; reports/TUT-1-c1-*.md"),
    ("BL3", "Three selectable baseline rivals: Hunter, Skirmisher, Disarmer", "Gate 3 ACCEPT WITH NOTES, closed 2026-12-15; merged as dev PR #104 (6b3f840) 2026-12-16; online server only; no browser run recorded",
     "QA a3753e3, e9b02d3; Eval e5ef082, c65a3a7", "Saad 2026-12-15 request; 2026-12-16 \"Okay the three baselines are good, and the default\" (recorded #347)", "REVIEW_LOG row BL3; tasks/BL3.md; reports/BL3-*.md"),
    ("BL3-EVAL-1", "Repair of the BL3 evaluation finding (opened by Eval e5ef082)", "closed inside the BL3 Gate 3 row (Bug Fix 823b131; QA e9b02d3; Eval r2 c65a3a7)",
     "QA e9b02d3; Eval c65a3a7", "none separate", "REVIEW_LOG row BL3 (+BL3-EVAL-1 c1); reports/BL3-EVAL-1-*.md"),
    ("SPK-DEATH", "Default (scripted) baseline died to spikes beside the guard: guard-wary field view", "Closed with Saad's Gate 2 waiver; REVIEW_LOG row written 2026-12-17, not backdated (#349); merged as dev PR #105 (f5b339b) 2026-12-16",
     "QA 903c27f (gate/SPK-DEATH-qa; preserved on g5/closure); Eval waived by Saad", "Saad 2026-12-15 defect report; #349 preserves the Evaluation waiver", "REVIEW_LOG row 2026-12-17 SPK-DEATH; reports/SPK-DEATH-*.md; tasks/SPK-DEATH.md"),
    ("SPK-DEATH-c1", "Name the playable baseline \"Default\"; lobby keeps \"Baseline (scripted)\"", "closed with SPK-DEATH; suite after c1: 4818 passed",
     "rename QA skipped by Saad (historical waiver)", "Saad 2026-12-15: \"It can just be the called Default\"; \"Keep \\\"Baseline\\\"\"", "tasks/SPK-DEATH-c1.md; reports/SPK-DEATH-c1-tech-lead.md"),
    ("AI3", "Three selectable AI rivals: Aggressive (TR-4 Pressure), Average (TR-4 Tactics), Easy", "Gate 3 ACCEPT WITH NOTES, closed 2026-12-16; merged as dev PR #106 (24a0452) 2026-12-16; TR-3 stays the default; TR-4 not evaluated on the held-out test set (#359)",
     "QA cf6e4d5; Eval 3bbb102", "Saad 2026-12-16: \"I played all three and its good, aggressive isn't necessarily the hardest, but different which is what I was going for.\"", "REVIEW_LOG row AI3; tasks/AI3.md; reports/AI3-*.md"),
    ("WEB-PARITY", "GitHub Pages page matches the online lobby (baseline and AI pickers)", "Gate 3 ACCEPT WITH NOTES, closed 2026-12-16; merged as dev PR #107 (851241a) 2026-12-17 = the delivered game-code commit (#360)",
     "QA f5288ec; Eval 393da2d", "Saad 2026-12-16: \"Okay this is fine then, you can merge it, it is running normal now\"; test edits approved", "REVIEW_LOG row WEB-PARITY; tasks/WEB-PARITY.md; reports/WEB-PARITY-*.md"),
    ("G5 closure (records)", "Gate-branch evidence for TUT-1, TUT-1-c1, BL3, BL3-EVAL-1, SPK-DEATH, AI3 merged into g5/closure; readiness report and three audits", "recorded 2026-12-17 (REVIEW_LOG row G5 closure)",
     "n/a (records)", "#346 to #362", "REVIEW_LOG last row; orchestration/g5/*.md"),
    ("G5-REL", "Release notes, replay instructions, docs drift, release archive, issue #1 draft", "Gate 3 ACCEPT WITH NOTES, closed 2026-12-17 (Tech Lead 2c824c5, report fb1837e; suite 5075 passed, 72 skipped, 55 xfailed, 16 xpassed)",
     "QA fbefc3a", "#346 to #362", "REVIEW_LOG row G5-REL; tasks/G5-REL.md"),
    ("G5-TRK", "Tracker export (this directory), PT issue closure drafts, Final Playtest Log structure", "Gate 3 ACCEPT WITH NOTES, closed 2026-12-17 (Tech Lead 36d79fa; suite 5075 passed, 72 skipped, 55 xfailed, 16 xpassed)",
     "QA f182ded", "#351, #352, #355, #356", "REVIEW_LOG row G5-TRK; tasks/G5-TRK.md; reports/G5-TRK-tech-lead.md"),
    ("G5-QA-UI", "Verification evidence for the controls panel (#87) and end screen (#99)", "Gate 1 ACCEPT WITH NOTES, 2026-12-17 (report fdbbf35)",
     "QA", "#357", "REVIEW_LOG row G5-QA-UI; tasks/G5-QA-UI.md"),
    ("G5-P02", "P02 discrepancy, P03 and cold-start consent gaps (telemetry analysis)", "Telemetry report f8b9543, questions for Saad; P02 stays pending Saad (#352)",
     "n/a", "#352", "REVIEW_LOG row G5-P02; tasks/G5-P02.md"),
    ("G5-FPT / G5-FPT-LOG", "Final playtest telemetry analysis and Final Playtest Log build", "Gate 3 closed 2026-12-17 (telemetry-analyst 6e5e882; Tech Lead 0bcc25a; suite 5078 passed, 72 skipped, 55 xfailed, 16 xpassed)",
     "QA 1639748 ACCEPT WITH NOTES; Gate 2 n/a (docs only)", "#346 to #362", "REVIEW_LOG row G5-FPT / G5-FPT-LOG; tasks/G5-FPT.md; tasks/G5-FPT-LOG.md"),
    ("G5-PEER", "Peer-feedback section of the Final Playtest Log and G5 readiness", "Gate 3 closed 2026-12-17 (Tech Lead 57f1198)",
     "QA d37a19f ACCEPT WITH NOTES; Gate 2 n/a", "#346 to #362", "REVIEW_LOG row G5-PEER; tasks/G5-PEER.md"),
    ("G5-PEER-2", "Corrections to the peer-feedback section", "Gate 3 closed 2026-12-17 (Tech Lead 5b193b0, corrective 9d74e90)",
     "QA 6ea897b ACCEPT WITH NOTES; Gate 2 n/a", "#346 to #362", "REVIEW_LOG row G5-PEER-2; tasks/G5-PEER-2.md"),
    ("G5-SHOW", "Showcase section of the Final Playtest Log", "Gate 3 closed 2026-12-17 (Tech Lead 61b6d78, corrective 53b10d3)",
     "QA 486e1c6 ACCEPT WITH NOTES; Gate 2 n/a", "#346 to #362", "REVIEW_LOG row G5-SHOW; tasks/G5-SHOW.md"),
    ("G5-PLG", "Final Playtest Log v0.3", "Gate 3 closed 2026-12-17 (Tech Lead 4622957)",
     "QA d3768a7 ACCEPT WITH NOTES", "#346 to #362", "REVIEW_LOG row G5-PLG; tasks/G5-PLG.md"),
    ("G5-ANON", "Redact the cold-start participant's first name", "Gate 3 closed 2026-12-17 (Tech Lead d924d5c; QA suite 5082 passed, 72 skipped, 55 xfailed, 16 xpassed)",
     "QA 501c552 ACCEPT WITH NOTES; Gate 2 n/a", "#346 to #362", "REVIEW_LOG row G5-ANON; tasks/G5-ANON.md"),
    ("G5-ANON-2", "Second pass of the first-name redaction", "Gate 3 closed 2026-12-17 (Tech Lead c962bb1/e66d4e6)",
     "QA 1f9cf4e ACCEPT", "#346 to #362", "REVIEW_LOG row G5-ANON-2; tasks/G5-ANON-2.md"),
    ("G5-AAR", "After-action review: Saad's text committed unchanged, links pinned", "Gate 3 closed 2026-12-17 (Tech Lead 1ee22a3)",
     "QA b332286 ACCEPT WITH NOTES", "#346 to #362", "REVIEW_LOG row G5-AAR; tasks/G5-AAR.md"),
    ("G5-AAR-2", "Saad's five AAR corrections", "Gate 3 closed 2026-12-17 (Tech Lead 66b0330/5f8c1a7)",
     "QA e33a58c ACCEPT WITH NOTES", "#346 to #362", "REVIEW_LOG row G5-AAR-2; tasks/G5-AAR-2.md"),
    ("G5-FINAL-PLG", "Final Playtest Log v1.0 from Saad's G5-FINAL clarifications", "Gate 3 PASS 2026-12-17; merged into g5/closure",
     "QA 2953aea1 PASS WITH NOTES", "G5-FINAL (DECISIONS-2026-12-17.md)", "REVIEW_LOG row G5-FINAL-PLG; tasks/G5-FINAL-PLG.md"),
    ("G5-FINAL-TRK", "Regenerate the production tracker (this export)", "this regeneration is the work; Gate 3 not yet recorded",
     "QA per brief", "G5-FINAL section 13", "tasks/G5-FINAL-TRK.md; reports/G5-FINAL-TRK-tech-lead.md"),
]


def split_row(line: str) -> list[str]:
    """Split a Markdown table row on unescaped pipes (backslash-pipe is a literal pipe)."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    cells = re.split(r"(?<!\\)\|", body)
    return [c.replace("\\|", "|").strip() for c in cells]


def is_separator(cells: list[str]) -> bool:
    return all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c) and any(cells)


def tables(path: Path):
    """Yield (nearest_heading, header_cells, [row_cells]) for every pipe table in a file."""
    heading = ""
    header = None
    rows: list[list[str]] = []
    in_table = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            if in_table and header:
                yield heading, header, rows
            in_table, header, rows = False, None, []
            heading = line.lstrip("#").strip()
            continue
        if line.lstrip().startswith("|"):
            cells = split_row(line)
            if not in_table:
                in_table, header, rows = True, cells, []
            elif is_separator(cells):
                continue
            else:
                rows.append(cells)
        elif in_table:
            if header:
                yield heading, header, rows
            in_table, header, rows = False, None, []
    if in_table and header:
        yield heading, header, rows


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def export_review_log() -> int:
    """REVIEW_LOG rows. The log has a full 8-column form and many short rows; both are kept
    verbatim: `raw_row` holds the whole row, and the named columns are filled only when the row
    has the full eight cells (`form` = full) so no cell is guessed into the wrong column."""
    fields = ["line", "form", "date", "task", "gate", "reviewer", "commit", "verdict", "evidence",
              "follow_up", "detail_after_gate", "raw_row"]
    out = []
    for n, line in enumerate((ORCH / "REVIEW_LOG.md").read_text(encoding="utf-8").splitlines(), 1):
        if not re.match(r"\|\s*\d{4}-\d{2}-\d{2}\s*\|", line):
            continue
        c = split_row(line)
        row = {"line": n, "date": c[0], "raw_row": line.strip()}
        if len(c) == 8:
            row.update(form="full", task=c[1], gate=c[2], reviewer=c[3], commit=c[4], verdict=c[5],
                       evidence=c[6], follow_up=c[7])
        else:
            row.update(form=f"short({len(c)} cells)", task=c[1] if len(c) > 1 else "",
                       gate=c[2] if len(c) > 2 else "", detail_after_gate=" | ".join(c[3:]))
        out.append(row)
    write_csv(OUT / "review_log.csv", fields, out)
    return len(out)


def export_tasks() -> tuple[int, int]:
    fields = ["task", "what", "state", "gates", "decisions", "evidence", "section", "origin"]
    rows, checks = [], []
    for heading, header, body in tables(ROOT / "docs/final/TRACKER.md"):
        h = [x.lower() for x in header]
        if h[:2] == ["task", "what"] and len(h) >= 6:
            for c in body:
                if len(c) >= 6:
                    rows.append(dict(zip(fields[:6], c[:6]), section=heading, origin="docs/final/TRACKER.md"))
        elif h and h[0] == "id" and len(h) >= 6:
            for c in body:
                checks.append({"id": c[0], "acceptance_check": c[1], "owner": c[2], "due": c[3],
                               "depends_on": c[4], "links_and_state_2026_11_28": c[5], "milestone": heading,
                               "origin": "docs/final/TRACKER.md"})
    for task, what, state, gates, dec, ev in ((r[0], r[1], r[2], r[3], r[4], r[5]) for r in POST_GOLD_ROWS):
        rows.append(dict(task=task, what=what, state=state, gates=gates, decisions=dec, evidence=ev,
                         section="Post-Gold and G5 (added from REVIEW_LOG and briefs)",
                         origin="tools/tracker/export.py POST_GOLD_ROWS"))
    write_csv(OUT / "tasks.csv", fields, rows)
    write_csv(OUT / "milestone_checks.csv",
              ["id", "acceptance_check", "owner", "due", "depends_on", "links_and_state_2026_11_28", "milestone", "origin"], checks)
    return len(rows), len(checks)


def export_decisions() -> int:
    fields = ["number", "topic", "saad_words_or_key_quote", "reading_and_effect", "source_file", "line"]
    out = []
    for path in sorted(ORCH.glob("DECISIONS-*.md")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = re.match(r"\|\s*(\d+[A-Za-z-]*)\s*\|", line)
            if not m:
                continue
            c = split_row(line)
            if len(c) < 3:
                continue
            out.append({"number": c[0], "topic": c[1], "saad_words_or_key_quote": c[2],
                        "reading_and_effect": c[3] if len(c) > 3 else "", "source_file": path.name, "line": n})
    def key(r):
        m = re.match(r"(\d+)(.*)", r["number"])
        return (int(m.group(1)), m.group(2), r["source_file"], r["line"])
    out.sort(key=key)
    write_csv(OUT / "decisions.csv", fields, out)
    return len(out)


def gh_json(args: list[str]) -> list:
    r = subprocess.run(["gh", *args], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def refresh_gh() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    pr_fields = "number,title,state,author,createdAt,mergedAt,closedAt,mergeCommit,baseRefName,headRefName,url"
    is_fields = "number,title,state,author,createdAt,closedAt,labels,url"
    for repo, tag in ((DEV_REPO, "dev"), (OFFICIAL_REPO, "official")):
        prs = gh_json(["pr", "list", "-R", repo, "--state", "all", "--limit", "1000", "--json", pr_fields])
        iss = gh_json(["issue", "list", "-R", repo, "--state", "all", "--limit", "1000", "--json", is_fields])
        for name, data in ((f"{tag}_prs.json", prs), (f"{tag}_issues.json", iss)):
            (RAW / name).write_text(json.dumps(sorted(redact_records(data), key=lambda x: x["number"]), indent=1, sort_keys=True) + "\n", encoding="utf-8")


def export_gh() -> tuple[int, int]:
    npr = nis = 0
    for tag, repo in (("dev", DEV_REPO), ("official", OFFICIAL_REPO)):
        pr_rows, is_rows = [], []
        for p in json.loads((RAW / f"{tag}_prs.json").read_text(encoding="utf-8")):
            pr_rows.append({"repo": repo, "number": p["number"], "title": redact_title(p["title"]), "state": p["state"],
                            "author": (p.get("author") or {}).get("login", ""), "created": p["createdAt"],
                            "merged": p.get("mergedAt") or "", "closed": p.get("closedAt") or "",
                            "merge_commit": (p.get("mergeCommit") or {}).get("oid", ""),
                            "base": p["baseRefName"], "head": p["headRefName"], "url": p["url"]})
        for i in json.loads((RAW / f"{tag}_issues.json").read_text(encoding="utf-8")):
            is_rows.append({"repo": repo, "number": i["number"], "title": redact_title(i["title"]), "state": i["state"],
                            "author": (i.get("author") or {}).get("login", ""), "created": i["createdAt"],
                            "closed": i.get("closedAt") or "", "labels": ";".join(l["name"] for l in i.get("labels", [])),
                            "url": i["url"]})
        write_csv(OUT / f"{tag}_prs.csv", ["repo", "number", "title", "state", "author", "created", "merged", "closed",
                                           "merge_commit", "base", "head", "url"], pr_rows)
        write_csv(OUT / f"{tag}_issues.csv", ["repo", "number", "title", "state", "author", "created", "closed", "labels", "url"], is_rows)
        npr += len(pr_rows)
        nis += len(is_rows)
    return npr, nis


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--refresh-gh", action="store_true", help="re-fetch PR/issue JSON with the gh CLI (needs gh auth)")
    a = ap.parse_args()
    if a.refresh_gh:
        refresh_gh()
    print("review_log rows:", export_review_log())
    t, c = export_tasks()
    print("task rows:", t, "milestone checks:", c)
    print("decision rows:", export_decisions())
    p, i = export_gh()
    print("PRs:", p, "issues:", i)


if __name__ == "__main__":
    main()
