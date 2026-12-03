#!/usr/bin/env python3
"""H7-INC2 containment count (read-only, aggregate output only).

Authorised by Saad, decision #203, for this audit purpose only.

Loads the sealed H7 start identifiers into memory from the seal commit
(git objects only; nothing is written to disk, nothing is run) and counts
matches in the target files. It prints ONLY: target paths, counts by kind and
class, and totals. It never prints an identifier, a matched line, a context
snippet, or an exception message. It does not execute games or run_h7 and does
not touch H7, its manifest, the ledger or the seal.

Kinds (what was loaded):
  seed    integer values under any key whose path contains "seed"
  cell    ordered tuples of >=2 integers inside one JSON object (or an
          all-integer list), e.g. coordinates of a start
  pair    tuples of >=2 non-hex strings (len>=3) inside one JSON object
  digest  hex runs of >=16 chars in H7.manifest.json / H7.json (12-char prefix)

Classes (rule, applied per text line of the target):
  MEANINGFUL  a full identifier in an identifier context:
    seed   : whole-token integer >=100 on a line that contains the word "seed",
             or >=3 distinct H7 seed values as whole tokens on one line
    cell   : the full ordered tuple (consecutive integer tokens separated by
             <=6 non-alphanumeric characters) on a line with a context word
             (cell|start|coord|pos|room|tile|h7|x=|y=)
    pair   : every string of the tuple on one line AND the same record's cell
             tuple or seed also matching on that line (a full start)
    digest : the 12-char prefix of an H7 digest anywhere (never coincidental)
  INCIDENTAL  everything else that matches the pattern: a seed token without
    the context or below 100, a cell tuple with no context word, a pair of
    strings with no accompanying cell/seed (common words and role names).
Single small integers are not counted as cell matches at all.
  CONTROL (v2): the tree at 58b6115 (the frozen commit, the parent of the seal
    aa2c0dd) cannot contain H7, because H7 was first committed in aa2c0dd. Every
    seed value or cell tuple that also matches somewhere in that tree is a
    demonstrated coincidence; a match on such an identifier is class CONTROL
    and is never MEANINGFUL, whatever the context. (run 1 of this script,
    149c2ff, did not have this class; its output is kept in the report.)
Also printed: shape census of what was loaded (type counts, tuple-length
histogram), never values.
"""
import json
import re
import subprocess
import sys
import collections

SEAL = "aa2c0dd"
BASE_SCROLL = "origin/experiment/scroll"
ORCH = "docs/final/orchestration/"
EXCLUDE_SCROLL = {"evaluation/heldout/H7.json", "evaluation/heldout/H7.manifest.json",
                  "evaluation/heldout/H7.frozen_commit", "evaluation/heldout/ledger.jsonl"}


def git(*a, check=True):
    r = subprocess.run(["git", *a], capture_output=True)
    if r.returncode and check:
        raise RuntimeError("git failed")
    return r.stdout


class Blobs:
    def __init__(self):
        self.p = subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE)

    def get(self, spec):
        self.p.stdin.write(spec.encode() + b"\n")
        self.p.stdin.flush()
        h = self.p.stdout.readline().split()
        if len(h) < 3:
            return None, None
        data = self.p.stdout.read(int(h[2]) + 1)[:-1]
        if h[1] != b"blob":
            return None, None
        return h[0].decode(), data


# ---------------------------------------------------------------- load H7
HEX = re.compile(r"[0-9a-fA-F]{16,}")
seeds, cells, pairs, digests = set(), set(), set(), set()
records = []          # (cell_tuple|None, seed_set, pair_tuple|None)


def isint(v):
    return isinstance(v, int) and not isinstance(v, bool)


def walk(o, seedctx=False):
    if isinstance(o, dict):
        ints, strs, sds = [], [], set()
        for k, v in o.items():
            sc = seedctx or ("seed" in str(k).lower())
            if isinstance(v, bool):
                continue
            if isint(v):
                if sc:
                    seeds.add(v)
                    sds.add(v)
                else:
                    ints.append(v)
            elif isinstance(v, str):
                hx = HEX.findall(v)
                for h in hx:
                    digests.add(h[:12].lower())
                if not hx and len(v) >= 3:
                    strs.append(v.lower())
            elif isinstance(v, list):
                if v and all(isint(x) for x in v):
                    if sc:
                        seeds.update(v)
                        sds.update(v)
                    elif len(v) >= 2:
                        cells.add(tuple(v))
                        ints.extend(v)
                else:
                    walk(v, sc)
            elif isinstance(v, dict):
                walk(v, sc)
        c = tuple(ints) if len(ints) >= 2 else None
        p = tuple(strs) if len(strs) >= 2 else None
        if c:
            cells.add(c)
        if p:
            pairs.add(p)
        if c or p or sds:
            records.append((c, sds, p))
    elif isinstance(o, list):
        for x in o:
            walk(x, seedctx)
    elif isinstance(o, str):
        for h in HEX.findall(o):
            digests.add(h[:12].lower())


b = Blobs()
for name in ("H7.json", "H7.manifest.json"):
    sha, data = b.get(f"{SEAL}:evaluation/heldout/{name}")
    if data is None:
        print("could not load H7 identifiers; stopping")
        sys.exit(2)
    before = len(digests)
    walk(json.loads(data.decode("utf-8")))
    print("digests contributed by %s: %d" % (name.split(".")[1], len(digests) - before))

print("identifiers loaded (counts only): seeds=%d cells=%d pairs=%d digests=%d records=%d"
      % (len(seeds), len(cells), len(pairs), len(digests), len(records)))

# shape census (counts only)
def census(o, d, acc):
    acc["maxdepth"] = max(acc["maxdepth"], d)
    if isinstance(o, dict):
        acc["dict"] += 1
        for v in o.values():
            census(v, d + 1, acc)
    elif isinstance(o, list):
        acc["list"] += 1
        for v in o:
            census(v, d + 1, acc)
    else:
        acc[type(o).__name__] += 1


for name in ("H7.json", "H7.manifest.json"):
    acc = collections.Counter()
    census(json.loads(b.get(f"{SEAL}:evaluation/heldout/{name}")[1].decode("utf-8")), 0, acc)
    print("shape %s: %s" % (name.split(".")[1], dict(acc)))
print("loaded cell-tuple length histogram: %s"
      % dict(sorted(collections.Counter(len(c) for c in cells).items())))

# ---------------------------------------------------------------- match
INT = re.compile(r"(?<!\d)\d+(?!\d)")
CTX_CELL = re.compile(r"cell|start|coord|pos|room|tile|h7|x\s*=|y\s*=", re.I)
dig_re = (re.compile(r"(?<![0-9a-f])(" + "|".join(sorted(digests)) + r")", re.I)
          if digests else None)
cellset = set(cells)
cell_len = sorted({len(c) for c in cells}, reverse=True)
pair_by_rec = [(c, s, p) for (c, s, p) in records if p]


def cell_hits(line):
    toks = [(m.start(), m.end(), int(m.group())) for m in INT.finditer(line)]
    found = set()
    for i in range(len(toks)):
        for L in cell_len:
            j = i + L
            if j > len(toks):
                continue
            seg = toks[i:j]
            ok = True
            for a, c_ in zip(seg, seg[1:]):
                gap = line[a[1]:c_[0]]
                if len(gap) > 6 or any(ch.isalnum() for ch in gap):
                    ok = False
                    break
            if ok and tuple(t[2] for t in seg) in cellset:
                found.add(tuple(t[2] for t in seg))
    return found


def scan(text, ctrl=None):
    """Return (Counter, set of matched keys). ctrl: control key set or None."""
    cnt = collections.Counter()
    keys = set()
    for line in text.splitlines():
        low = line.lower()
        if dig_re and dig_re.search(line):
            cnt["digest/meaningful"] += len(dig_re.findall(line))
        ints = [int(m.group()) for m in INT.finditer(line)]
        sh = {v for v in ints if v in seeds}
        for v in sh:
            keys.add(("s", v))
        if ctrl is not None:
            shc = {v for v in sh if ("s", v) in ctrl}
            sh_live = sh - shc
            if shc:
                cnt["seed/control"] += 1
        else:
            sh_live = sh
        if sh_live:
            if len(sh_live) >= 3 or ("seed" in low and any(v >= 100 for v in sh_live)):
                cnt["seed/meaningful"] += 1
            else:
                cnt["seed/incidental"] += 1
        ch = cell_hits(line) if len(ints) >= 2 else set()
        for c in ch:
            keys.add(("c", c))
        if ctrl is not None:
            chc = {c for c in ch if ("c", c) in ctrl}
            ch_live = ch - chc
            if chc:
                cnt["cell/control"] += 1
        else:
            ch_live = ch
        if ch_live:
            cnt["cell/meaningful" if CTX_CELL.search(line) else "cell/incidental"] += 1
            for c in ch_live:
                lens["len%d" % len(c)] += 1
        for c, s_, p in pair_by_rec:
            if all(x in low for x in p):
                full = (c is not None and c in ch_live) or bool(s_ and (s_ & sh_live))
                cnt["pair/meaningful" if full else "pair/incidental"] += 1
    return cnt, keys


lens = collections.Counter()
cache = {}
CONTROL = set()


def scan_blob(spec, ctrl=True):
    sha, data = b.get(spec)
    if sha is None:
        return None, None
    if sha in cache:
        return sha, cache[sha]
    if b"\0" in data[:8000]:
        cache[sha] = None
        return sha, None
    cache[sha] = scan(data.decode("utf-8", "replace"), CONTROL if ctrl else None)[0]
    return sha, cache[sha]


KINDS = ("seed", "cell", "pair", "digest")
CTRL_TREE = "58b6115"


def fmt(c):
    return " ".join("%s=%d/%d/%d" % (k, c.get(k + "/meaningful", 0), c.get(k + "/incidental", 0),
                                      c.get(k + "/control", 0)) for k in KINDS)


groups = collections.OrderedDict()
hits = []


def record(group, label, c):
    g = groups.setdefault(group, [0, collections.Counter(), 0])
    g[0] += 1
    if c and sum(c.values()):
        g[1].update(c)
        g[2] += 1
        hits.append((group, label, c))


def run_files(group, ref, paths):
    groups.setdefault(group, [0, collections.Counter(), 0])
    for p in paths:
        sha, c = scan_blob(f"{ref}:{p}")
        if sha is None:
            continue
        record(group, f"{ref}:{p}", c)


def ls(ref, prefix=None):
    out = git("ls-tree", "-r", "--name-only", ref, *([prefix] if prefix else []))
    return [x for x in out.decode().splitlines() if x]



# control pass: tree at the frozen commit (parent of the seal) cannot contain H7
ctrl_files = 0
for p_ in ls(CTRL_TREE):
    sha_, data_ = b.get(f"{CTRL_TREE}:{p_}")
    if data_ is None or b"\0" in data_[:8000]:
        continue
    ctrl_files += 1
    CONTROL.update(scan(data_.decode("utf-8", "replace"), None)[1])
print("control tree %s: text files=%d, identifiers that also occur there: seeds=%d cells=%d"
      % (CTRL_TREE, ctrl_files, sum(1 for k in CONTROL if k[0] == "s"),
         sum(1 for k in CONTROL if k[0] == "c")))
cache.clear()
lens.clear()

run_files("1 E1-P files @f05a7ab", "f05a7ab",
          [ORCH + "proposals/E1-revised.md", ORCH + "reports/E1-P-eval.md"])
run_files("2 tasks/ on main", "main", ls("main", ORCH + "tasks"))
for sub, g in (("reports", "3a reports/ on main"), ("proposals", "3b proposals/ on main"),
               ("backlog", "3c backlog/ on main")):
    run_files(g, "main", ls("main", ORCH + sub))
run_files("4 experiment/scroll (tree)", BASE_SCROLL,
          [p for p in ls(BASE_SCROLL) if p not in EXCLUDE_SCROLL])

run_files("6 docs/final/** on main (superset: seal and status records)", "main",
          ls("main", "docs/final"))

pat = re.compile(r"(E1-I|M3-F|M4-T|D1-cP|M[1-4](?![0-9])|E1-P)")
refs = git("for-each-ref", "--format=%(refname:short) %(objectname)",
           "refs/heads", "refs/remotes/origin").decode().splitlines()
seen_tip = set()
nbranch = 0
for line in refs:
    name, oid = line.split()
    short = name[7:] if name.startswith("origin/") else name
    if not pat.search(short) or oid in seen_tip:
        continue
    if short.startswith("worktree-agent") or short.startswith("audit/"):
        continue
    seen_tip.add(oid)
    mb = git("merge-base", name, BASE_SCROLL, check=False).decode().strip()
    if not mb:
        mb = git("merge-base", name, "main", check=False).decode().strip()
    if not mb:
        continue
    changed = git("diff", "--name-only", "--diff-filter=AMR", mb, name).decode().splitlines()
    changed = [p for p in changed if p not in EXCLUDE_SCROLL]
    nbranch += 1
    run_files("5 branches (changed files vs merge-base)", name, changed)

print("branch tips scanned (distinct): %d" % nbranch)
print("\nformat: kind=meaningful/incidental/control")
print("\nGROUP TOTALS (files scanned, files with any match, counts)")
tot = collections.Counter()
for g, (n, c, nh) in groups.items():
    print(f"  {g}: files={n} with_matches={nh} {fmt(c)}")
    tot.update(c)
print(f"  ALL: {fmt(tot)}")
print("\nFILES WITH ANY MATCH")
if not hits:
    print("  none")
for g, label, c in hits:
    print(f"  [{g[:2]}] {label} {fmt(c)}")
mt = sum(v for k, v in tot.items() if k.endswith("/meaningful"))
print("meaningful cell hits by tuple length: %s" % dict(sorted(lens.items())))
print("\nTOTAL MEANINGFUL MATCHES: %d" % mt)
