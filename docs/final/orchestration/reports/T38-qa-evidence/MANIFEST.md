# T38 QA evidence screenshots: manifest (T40, decision #177)

The five PNGs that `reports/T38-qa.md` cites were removed from the tracked tree
because the repository tracks only the art bundle as images
(`tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing`).
`reports/T38-qa.md` is QA's committed report and is not edited; this manifest
resolves its references. The two JSON files in this folder stay tracked.

- Added in: `3436466` (branch `gate/T38-qa`)
- Removed in: `cea742900a73587636f8193e2e662117022f0fc2` (branch `task/T40`)
- Outside copy: `../shadow_masque_evidence/T38-qa-evidence/`, a sibling of the
  repository root (`/Users/saadsatter/Classes/AI_Pract_Building_Games/shadow_masque_evidence/T38-qa-evidence/`).
  Byte-for-byte copies, SHA-256 checked equal to the committed blobs.
- Recover from git: `git show 3436466:docs/final/orchestration/reports/T38-qa-evidence/<name> > <name>`

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `local-2p.png` | 48022 | `13fa70bb5087cb7d0a5e907d308b63ae80f23917a4b49fdeaa0cde2af42995fe` |
| `local-vsai-limit.png` | 42761 | `03874ea5cb64ff7b5d03ddd986f785c5e1c0b2d6a6b80f4de6f0f3f4a34e4a46` |
| `online-A-limit.png` | 40995 | `d5ff5e2f39847946d4c2bc37084aa9a09e4e15630731183eeb4f0c16c0514ba0` |
| `online-A.png` | 40396 | `3707956a3760156b4679730cdee7721e5bd11db3ba6c1de48abd25af26a146b8` |
| `online-B.png` | 40100 | `6d618e57efdadab294673e9a4f70882601b0e3ad9e51e6a4d2885fcade08b4e5` |
