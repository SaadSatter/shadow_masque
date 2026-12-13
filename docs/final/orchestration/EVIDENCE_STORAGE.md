# Evidence storage policy (orchestrator, 2026-12-03; replaces the "no images" reading of #201 per #202)

Screenshots and other binary evidence are welcome; they are not tracked in git, because `tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing` permits only manifest-listed images in the repository.

1. **Where.** Store the file outside the repository in `../shadow_masque_evidence_images/<TASK-ID>/` (local, durable), and, when it should be visible to reviewers, attach it to the task's GitHub issue or PR comment (GitHub attachment URL).
2. **Reference.** The committed report names the file, its SHA-256 (`shasum -a 256`), its pixel size, what it shows, the commit and URL it was taken at, and the attachment URL if one exists.
3. **Index.** Append one line per file to `docs/final/orchestration/evidence-artifacts.tsv`: `task  file  sha256  commit  attachment_url_or_-  description`.
4. **Never** commit PNG/JPG/GIF evidence, and never let an image show H7 content, keys or another seat's hidden information.
5. **Existing evidence preserved:** `T43-browser-baseline-disguise.png` (SHA-256 1f9d1d1f…2ecb) and `T44-browser-baseline-weapon.png` (ac219e19…be12) stay in `../shadow_masque_evidence_images/`, unchanged.
6. **Enforcement (added 2026-12-12, #322 item 4).** `tools/check_staged_images.py --staged` rejects a staged image (`.png .jpg .jpeg .gif .bmp .pal .dat`) before it is committed; enable it once per clone with `git config core.hooksPath tools/hooks`. `--tracked` runs in development CI and also covers `.jpg`/`.jpeg`, which the older test above does not. Both allow only images listed in `assets/generated/MANIFEST.tsv` or `assets/original/MANIFEST.tsv`.
