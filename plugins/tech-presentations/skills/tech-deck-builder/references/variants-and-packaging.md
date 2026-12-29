---
description: 'Bilingual translation parity, slide variant renumbering, zero-COM auditing, and portable repository sync workflow for tech-deck-builder.'
---

# Variants, Translation Parity & Portable Repo Sync

Read this reference during `translate`, `variant`, or `sync`.

## 1. Bilingual EN / FR Parity (`translate`)

* **1:1 structural parity:** Preserve exact slide count, visual hierarchy, coordinates, accents, image assets, and kickstart chip placements between EN and FR decks unless a layout adjustment is explicitly requested.
* **Verbatim technical surface:** Keep CLI commands, skill names, official `mode=`/`phase=` flags, file paths, YAML keys, and repository identifiers unchanged in English.
* **Full speaker-note localization:** Translate timing labels, talk tracks, Q&A prep, `Lancement des Skills :` / `Kickstart Skills:` headers, and `Sources & Références :` / `Sources & References:` labels completely into the target language while preserving verified public URLs verbatim.
* **UTF-8 safety:** Write generator files in UTF-8 (`encoding="utf-8", newline="\n"`). When running Python verification on Windows PowerShell, set `sys.stdout.reconfigure(encoding="utf-8")` so accented characters and arrows (`→`, `↔`, `≠`) never trigger `cp1252` errors.

## 2. Slide Removal, Insertion & Reordering (`variant`)

Whenever slides are removed, inserted, or swapped to create a streamlined variant or updated order, update **all four coupled layers in one atomic transformation**:

1. **Slide construction blocks:** Remove or reorder the exact slide blocks and renumber `# SLIDE XX — ...` comment headers sequentially for maintainability.
2. **`SLIDE_SOURCES` dictionary:** Rebuild integer keys `1..N` sequentially matching the new slide order (dropping keys for removed slides, swapping keys for swapped slides). Verify `len(SLIDE_SOURCES) == expected_slide_count`.
3. **Dynamic badges:** Confirm every non-cover, non-appendix slide renders `f"{len(prs.slides):02d}"` (including custom splash/demo/closing slides that do not call `add_chrome`).
4. **Speaker-note cross-references & pacing:** Scan all speaker notes for hardcoded slide references (`Slides 15–16`, `Slide 21`, `S1..S27` pacing lines on Cover) and update every reference and `[MM:SS–MM:SS]` timestamp to match the new slide order.

## 3. Zero-COM Deterministic Verification Policy

Do **not** depend on Microsoft PowerPoint COM (`Office16\POWERPNT.EXE`) for routine build gates — on Windows desktops where the user already has PowerPoint open, COM `Presentations.Open` frequently blocks or conflicts with open windows.

Instead, run `<skill-base-dir>/scripts/audit_deck.py` after every build. It verifies deterministically in `< 3` seconds using `python-pptx` + `Pillow` TrueType fonts:

* Exact slide count and sequential badge continuity (`02`..`NN`, Appendix Splashscreen, `A1`..`AN`, flagging missing badges)
* Zero out-of-bounds shapes (`left/top >= -0.02"`, `right <= 13.353"`, `bottom <= 7.52"`)
* Exact TrueType single-line title fit (`seguisb.ttf` width `<= box_width - 0.15"`, plus FR `<= 62`-char budget when `--lang fr`)
* Exact TrueType single-line pill width fit (`tw <= box_width - 0.04"`)
* Top-right `/skill` kickstart chip count, kicker-to-chip clearance (`>= 0.25"`, plus FR `<= 52`-char kicker budget when `--lang fr`), and language-matched speaker-note kickstart entries listing every chip skill
* Vertical text-box overflow estimate (`total_h <= box_h + 0.16"`)
* Zero UTF-8 replacement characters (`\ufffd`) in slides or notes
* Zero customer-facing violations across slides (`Source:` footers, `Presenter tip:`/`Fallback:`, cover `Audience:`, timeboxing) and across both slides & notes (`eng.ms`, SharePoint, defunct `industry/playbook` links, and caller-supplied `--forbid` terms)
* Dark-theme hyperlink override verification when `--theme dark` is passed
* Every slide contains at least one verified `https://` URL in speaker notes

## 4. Portable Repository Packaging & Git Sync (`sync`)

When packaging generators and `.pptx` decks into a Git repository:

1. **Portable path block:** Replace any local scratch/session paths with repo-relative resolution:

   ```python
   REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
   ASSETS_DIR = os.path.join(REPO_ROOT, "assets")
   OUT_PPTX_DIR = os.path.join(REPO_ROOT, "pptx")
   ```

   Verify `0` occurrences of hardcoded user paths (`C:\Users\` or `C:/Users/`) across the entire repository.
2. **Self-contained assets:** Store all referenced PNGs, icons, backgrounds, and QR codes under `<repo>/assets/` and document new folders/files in `<repo>/assets/README.md` when present.
3. **Orchestrator & docs sync:**
   * When the target repository maintains a multi-deck build orchestrator (such as `<repo>/scripts/build_all_pptx.py`), register new/renamed scripts and update its total deck count.
   * Update `<repo>/README.md` (catalog table, slide counts, repo tree) and matching generation spec files under `<repo>/docs/` when present.
4. **In-repo reproducibility proof:** Run each modified or added portable generator **inside the repository checkout** so the committed `.pptx` binaries are provably reproduced from the committed `scripts/` and `assets/`.
5. **Clean commit & cleanup:** Re-run `<skill-base-dir>/scripts/audit_deck.py` on the in-repo `.pptx` outputs, commit with a clear conventional commit message (and `Co-authored-by` trailer when configured), push, and delete any temporary clone directory before finishing.
