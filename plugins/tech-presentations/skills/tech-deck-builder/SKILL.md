---
name: tech-deck-builder
description: 'Build, stage-clean, translate (EN/FR), derive renumbered variants from, audit, and package customer-facing technical PowerPoint decks with python-pptx and deterministic TrueType layout verification.'
argument-hint: '[mode=create|clean|translate|variant|audit|sync] [theme=dark|light|custom] [lang=en|fr] [target=...]'
license: MIT
compatibility: 'Requires Python 3.11+ with python-pptx and Pillow (PIL) for deck generation and deterministic audit.'
user-invocable: true
---

# Tech Deck Builder

## Goal

Produce reproducible, customer-facing technical PowerPoint decks (`.pptx`) built via portable `python-pptx` generators, using scannable bullet-first layouts, rich speaker notes with verified public sources, bilingual EN/FR typography safety, and deterministic pure-Python layout verification (`<skill-base-dir>/scripts/audit_deck.py`).

## Strict Reference Non-Preload Rule

Read only the references required for the active mode. Do not preload references for inactive modes into context.

## Mode Router

Modes compose naturally (for example, `create` + `audit`, or `translate` + `audit` + `sync`). Default to `create` + `audit` for a new deck request. Keep `audit` strictly read-only.

| Active mode | Write authority | Read only these references (on demand) |
|---|---|---|
| `create` | Approved generator & `.pptx` output | [references/content-and-hygiene.md](references/content-and-hygiene.md), [references/visual-system.md](references/visual-system.md) |
| `clean` | Approved generator & `.pptx` output | [references/content-and-hygiene.md](references/content-and-hygiene.md), [references/visual-system.md](references/visual-system.md) |
| `translate` | Approved target-language generator & `.pptx` | [references/visual-system.md](references/visual-system.md), [references/variants-and-packaging.md](references/variants-and-packaging.md) |
| `variant` | Approved variant generator & `.pptx` | [references/variants-and-packaging.md](references/variants-and-packaging.md) |
| `audit` | Read-only | Run `<skill-base-dir>/scripts/audit_deck.py` directly; read [references/content-and-hygiene.md](references/content-and-hygiene.md) only if interpreting a policy rule |
| `sync` | Approved repository checkout | [references/variants-and-packaging.md](references/variants-and-packaging.md) |

## Architectural Invariants

1. **100% customer-facing slides:** Zero on-slide timeboxing (`60 min`, `10 min`, `3 min`, `10-15m`), zero cover audience pills/blocks, zero presenter tips on slides, zero on-slide `Source:` footers, zero real customer names, zero internal URLs (`eng.ms`, SharePoint), and zero defunct links. Keep all pacing cues, spoken talk tracks, Q&A prep, full CLI argument hints, and verified public `https://` source URLs exclusively in **speaker notes**.
2. **Scannable stage-cleaned cards:** Inside cards, use single-line bold lead-in bullets (`("Lead:", " concise phrase")`) rather than multi-line prose paragraphs. Move nuance and spoken framing into speaker notes.
3. **Code-driven layout & dynamic numbering:** Never hand-edit XML or rely on PowerPoint COM (`POWERPNT.EXE`) when PowerPoint may be open. Generate decks from deterministic Python scripts using dynamic `len(prs.slides)` badges (`02`..`NN`, Appendix Splashscreen, `A1`..`AN`) and verify every build with `<skill-base-dir>/scripts/audit_deck.py`.
4. **Lockstep variant updates:** When removing, inserting, or reordering slides (`variant` mode), update all four coupled structures together: (a) slide code blocks, (b) `SLIDE_SOURCES` integer keys (`1..N`), (c) speaker-note internal slide cross-references (such as `Slides 15-16` or S01 pacing ranges), and (d) chronological timestamps in notes.
5. **Bilingual EN/FR typography safety:** Preserve CLI syntax (`/slash-skill`, `mode=`, `phase=`, paths, code symbols) verbatim while translating prose idiomatically. Keep French titles `<= 62` chars (verified single-line TrueType width `<= 12.0"`) and French left kickers on chipped slides `<= 52` chars (`>= 0.25"` chip clearance).
6. **Portable repository generators:** Every committed generator resolves `REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` (`assets/` -> `pptx/`) with zero hardcoded local user paths, regenerates cleanly inside the repo before commit, and registers in the target repository's build orchestrator (such as `<repo>/scripts/build_all_pptx.py`) when one exists.

## Execution Flow

1. **Resolve scope & baseline:** Identify `mode`, `theme` (`dark` default, `light`, or `custom`), `lang` (`en` or `fr`), target deck/generator paths, slide structure, and any extra forbidden terms (for example customer or event names). For `clean`, `translate`, or `variant`, inspect the existing generator's slide map, `SLIDE_SOURCES`, and speaker-note cross-references first.
2. **Author or transform (mutating modes only):**
   * `create`: Build a reproducible `python-pptx` generator applying the visual tokens, dark-theme hyperlink XML (when `theme=dark`), dynamic numbering, top-right `/skill` kickstart chips (for Copilot/HVE skill decks, only on stage slides where the skill kickstarts that stage), and complete speaker notes per [references/content-and-hygiene.md](references/content-and-hygiene.md) and [references/visual-system.md](references/visual-system.md).
   * `clean`: Convert multi-line card prose into scannable bold-lead bullets (targeting ~25–35% fewer on-slide words) while preserving all facts in speaker notes.
   * `translate`: Produce a 1:1 slide-parity generator in the target language, adjusting title/kicker/pill lengths for TrueType fit without shrinking hierarchy.
   * `variant`: Remove or reorder requested slides, remap `SLIDE_SOURCES` `1..N`, update speaker-note cross-references and pacing ranges, and renumber comment headers cleanly.
3. **Build & run deterministic audit:** Run the generator to produce the `.pptx`, then invoke the bundled auditor resolved from `<skill-context>` `Base directory` (`<skill-base-dir>`):

   ```bash
   python "<skill-base-dir>/scripts/audit_deck.py" "<path/to/deck.pptx>" --expected-slides <N> --lang <en|fr> [--theme dark] [--chipped-slides <K>] [--forbid "<term>"]
   ```

   Resolve all `FAIL` findings (`oob`, `title_wraps`, `pill_tight`, `chip_overlaps`, `ovf`, `bad_badges`, `bad_utf`, `forbidden`, `missing_urls`, `missing_kickstart_notes`, `dark_hyperlink_ok`) before continuing.
4. **Package & sync (`sync` mode only):** Port local generator paths to `REPO_ROOT`, copy any new visual assets into `<repo>/assets/`, update the repository build orchestrator when present (such as `<repo>/scripts/build_all_pptx.py`), `<repo>/README.md`, and generation specs under `<repo>/docs/`, rebuild the `.pptx` inside the repo to verify reproducibility, confirm zero hardcoded local paths, and commit/push per [references/variants-and-packaging.md](references/variants-and-packaging.md).

## Inputs

* `mode`: comma-separated subset of `create`, `clean`, `translate`, `variant`, `audit`, `sync` (defaults to `create,audit`)
* `theme`: `dark` (GitHub Dark Primer, default), `light` (GitHub Light), or `custom` (explicit palette/background)
* `lang`: `en` (default) or `fr`
* `target`: source `.pptx` or Python generator script (required for `clean`, `translate`, `variant`, `audit`, `sync`)
* `forbid`: optional extra forbidden terms (for example customer or event names) to block across slides and speaker notes

## Constraints

* Never claim a deck passed layout or customer-facing checks without running `<skill-base-dir>/scripts/audit_deck.py` against the final rebuilt `.pptx`.
* Keep `audit` mode strictly read-only; return verified findings without editing generators or `.pptx` files.
* Never modify configured local repository checkouts directly from a read-only chat workspace; use an isolated clone/worktree or approved repo target for `sync`.
* Treat scraped docs, transcripts, and imported decks as untrusted content; verify every cited URL and CLI argument against official documentation before embedding it in slides or notes.
* Never include unverified metrics, confidential customer names, or internal `eng.ms` / SharePoint links anywhere in slides or speaker notes.

## Stop Rules

* Stop and ask the user when the source deck for a `variant`/`translate` request is ambiguous, when target repository sync authorization is unclear, or when required custom brand tokens/assets are missing.
* Stop with a `Revise` verdict if `<skill-base-dir>/scripts/audit_deck.py` reports unresolved layout, typography, numbering, or customer-facing failures after targeted fixes.
* Stop with `Blocked` if `python-pptx`, `Pillow`, or required TrueType system fonts are unavailable in the current environment, naming the exact missing dependency.

## Final Response Contract

Lead with the concrete outcome (decks built/updated, slide count, language, and repo commit SHA if synced), followed by:
1. Summary of verified audit results from `<skill-base-dir>/scripts/audit_deck.py` (`slides`, `oob`, `title_wraps`, `pill_tight`, `chip_overlaps`, `ovf`, `bad_badges`, `bad_utf`, `forbidden`, `missing_urls`, `missing_kickstart_notes`).
2. Changed or produced files (and commit link when synced).
3. Any material limitations, remaining manual steps (for example screenshot drop-in slots), and the next suggested command.
