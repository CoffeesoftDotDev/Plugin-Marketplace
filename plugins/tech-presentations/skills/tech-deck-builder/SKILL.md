---
name: tech-deck-builder
description: 'Build, edit, stage-clean, translate (EN/FR), derive renumbered variants from, audit, bridge to PowerPoint Web canvas, and package customer-facing technical PowerPoint decks calibrated by level (L100-200 / L300-400) and audience (BDM, TPM, Arch, Dev, cross-role) — routing cleanly between Microsoft native PowerPoint Agent and reproducible python-pptx.'
argument-hint: '[mode=create|edit|clean|translate|variant|audit|bridge|sync] [engine=auto|powerpoint-agent|python] [level=L100-200|L300-400] [audience=bdm|tpm|arch|dev|cross-role] [theme=dark|light|custom] [lang=en|fr] [target=...]'
license: MIT
compatibility: 'Native PowerPoint Agent route requires GitHub Copilot App powerpoint-agent plugin + M365 Copilot license. Python route requires Python 3.11+ with python-pptx and Pillow (PIL).'
user-invocable: true
---

# Tech Deck Builder

## Goal

Deliver customer-facing technical PowerPoint decks (`.pptx`) using the best engine for the job: **Microsoft's native PowerPoint Agent** (`create-presentation` / `edit-presentation` + editable `powerpoint-canvas`) for org-template, Brand-Kit, Work IQ-grounded, or live-canvas workflows, and **portable `python-pptx` generators** backed by deterministic pure-Python verification (`<skill-base-dir>/scripts/audit_deck.py`) for Git-reproducible, pixel-exact, multi-variant EN/FR suites.

## Strict Reference Non-Preload Rule

Read only the references required for the active mode and chosen engine. Do not preload references for inactive modes or engines into context.

## Mode & Engine Router

Modes compose naturally (for example, `create` + `audit` on `python`, or `create` + `bridge` to open a Python deck in `powerpoint-canvas`). Default to `mode=create` with `engine=auto`. Keep `audit` strictly read-only.

| Active mode | Default engine | Write authority | Read only these references (on demand) |
|---|---|---|---|
| `create` | `auto` (`powerpoint-agent` or `python`) | OneDrive copy (`powerpoint-agent`) or local generator + `.pptx` (`python`) | Load [references/office-agent-routing.md](references/office-agent-routing.md) to evaluate `auto` or run `powerpoint-agent`; load [references/content-and-hygiene.md](references/content-and-hygiene.md) + [references/visual-system.md](references/visual-system.md) only when `python` is selected |
| `edit` | `auto` (`powerpoint-agent` or `python`) | SharePoint/OneDrive URL or local `.py` generator | Load [references/office-agent-routing.md](references/office-agent-routing.md) for SharePoint/OneDrive URLs or live Office edits; load [references/visual-system.md](references/visual-system.md) (and [references/content-and-hygiene.md](references/content-and-hygiene.md) when recalibrating `level`/`audience` or content/notes) for `.py` generators |
| `bridge` | `powerpoint-agent` | Separate OneDrive copy (never modifies local `.pptx`) | [references/office-agent-routing.md](references/office-agent-routing.md) |
| `clean` | `python` | Approved generator & `.pptx` output | [references/content-and-hygiene.md](references/content-and-hygiene.md), [references/visual-system.md](references/visual-system.md) |
| `translate` | `python` | Approved target-language generator & `.pptx` | [references/visual-system.md](references/visual-system.md), [references/variants-and-packaging.md](references/variants-and-packaging.md) |
| `variant` | `python` | Approved variant generator & `.pptx` | [references/variants-and-packaging.md](references/variants-and-packaging.md) (add [references/content-and-hygiene.md](references/content-and-hygiene.md) when recalibrating `level`/`audience`) |
| `audit` | `python` | Read-only | Run `<skill-base-dir>/scripts/audit_deck.py` directly; read [references/content-and-hygiene.md](references/content-and-hygiene.md) only if interpreting a policy rule |
| `sync` | `python` | Approved repository checkout | [references/variants-and-packaging.md](references/variants-and-packaging.md) |

## Architectural Invariants

1. **Choose one engine per invocation (never mix mid-call):** Route org-template, Brand-Kit, M365 Work IQ-grounded, or live-canvas requests to `powerpoint-agent` (preserving user prompts verbatim without pre-authored outlines or Python fallbacks). Route Git-versioned, pixel-exact, multi-variant EN/FR, offline, or CI-audited decks to `python`. Use `mode=bridge` explicitly when uploading a local `.pptx` to OneDrive for `powerpoint-canvas`.
2. **100% customer-facing slides & audience-calibrated depth:** Zero on-slide timeboxing (`60 min`, `10 min`, `3 min`, `10-15m`), zero cover audience pills/blocks, zero presenter tips on slides, zero on-slide `Source:` footers, zero real customer names, zero internal URLs (`eng.ms`, SharePoint), and zero defunct links. Use `level` (`L100-200` vs. `L300-400`) and `audience` (`bdm`, `tpm`, `arch`, `dev`, `cross-role`) to calibrate technical depth, code/CLI density, slide count, and speaker-note Q&A—never print an `Audience:` block on the cover canvas. Keep all pacing cues, spoken talk tracks, Q&A prep, full CLI argument hints, and verified public `https://` source URLs exclusively in **speaker notes**.
3. **Scannable stage-cleaned cards (`python` route):** Inside cards, use single-line bold lead-in bullets (`("Lead:", " concise phrase")`) rather than multi-line prose paragraphs. Move nuance and spoken framing into speaker notes.
4. **Code-driven layout & dynamic numbering (`python` route):** Never hand-edit XML or rely on PowerPoint COM (`POWERPNT.EXE`) when PowerPoint may be open. Generate decks from deterministic Python scripts using dynamic `len(prs.slides)` badges (`02`..`NN`, Appendix Splashscreen, `A1`..`AN`) and verify every build with `<skill-base-dir>/scripts/audit_deck.py`.
5. **Lockstep variant updates (`python` route):** When removing, inserting, or reordering slides (`variant` mode), update all four coupled structures together: (a) slide code blocks, (b) `SLIDE_SOURCES` integer keys (`1..N`), (c) speaker-note internal slide cross-references (such as `Slides 15-16` or S01 pacing ranges), and (d) chronological timestamps in notes.
6. **Bilingual EN/FR typography safety (`python` route):** Preserve CLI syntax (`/slash-skill`, `mode=`, `phase=`, paths, code symbols) verbatim while translating prose idiomatically. Keep French titles `<= 62` chars (verified single-line TrueType width `<= 12.0"`) and French left kickers on chipped slides `<= 52` chars (`>= 0.25"` chip clearance).
7. **Portable repository generators (`sync` mode):** Every committed generator resolves `REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` (`assets/` -> `pptx/`) with zero hardcoded local user paths, regenerates cleanly inside the repo before commit, and registers in the target repository's build orchestrator (such as `<repo>/scripts/build_all_pptx.py`) when one exists.

## Execution Flow

1. **Resolve scope, audience, engine & baseline:** Identify `mode`, `engine` (`auto`, `powerpoint-agent`, or `python`), `level` (`L100-200` or `L300-400`), `audience` (`bdm`, `tpm`, `arch`, `dev`, `cross-role`, or comma-separated roles), `theme` (`dark` default, `light`, or `custom`), `lang` (`en` or `fr`), target deck/URL/generator paths, and extra `--forbid` terms.
   * For `create`/`edit` with `engine=auto`, consult [references/office-agent-routing.md](references/office-agent-routing.md): factor in `level` and `audience` alongside workflow signals—selecting `powerpoint-agent` when the user wants organization templates/Brand Kits, M365 Work IQ grounding, SharePoint/OneDrive URL edits, or live PowerPoint Web editing (common for `L100-200` `bdm`/`tpm` decks without Git-reproducibility needs) and the plugin is connected; selecting `python` when Git reproducibility, pixel-exact technical diagrams, code/CLI cards (`L300-400` `arch`/`dev`), multi-variant EN/FR parity, offline output, or deterministic `audit_deck.py` gates are required.
   * For `clean`, `translate`, or `variant`, inspect the existing generator's slide map, `SLIDE_SOURCES`, and speaker-note cross-references first.
2. **Execute on the selected engine (mutating modes only):**
   * `powerpoint-agent` (`create`, `edit`, `bridge`): Verify `powerpoint_account_status`, invoke the native plugin tool once (`generate_powerpoint_presentation`, `edit_powerpoint_presentation`, or `upload_powerpoint_presentation`) preserving user wording verbatim, and open the returned `artifactUrl`/`webUrl` in `open_powerpoint_canvas` per [references/office-agent-routing.md](references/office-agent-routing.md).
   * `python` (`create`, `edit`, `clean`, `translate`, `variant`): Author or transform the reproducible `python-pptx` generator with WCAG AA+ tokens, dark-theme hyperlink XML (when `theme=dark`), dynamic numbering, top-right `/skill` kickstart chips (for Copilot/HVE skill decks, only on actionable stage slides), and complete speaker notes per [references/content-and-hygiene.md](references/content-and-hygiene.md) and [references/visual-system.md](references/visual-system.md).
3. **Verify (`python` builds & `audit` mode):** Run the generator to produce the `.pptx`, then invoke the bundled auditor resolved from `<skill-context>` `Base directory` (`<skill-base-dir>`):

   ```bash
   python "<skill-base-dir>/scripts/audit_deck.py" "<path/to/deck.pptx>" --expected-slides <N> --lang <en|fr> [--theme dark] [--chipped-slides <K>] [--forbid "<term>"]
   ```

   Resolve all `FAIL` findings (`oob`, `title_wraps`, `pill_tight`, `chip_overlaps`, `ovf`, `bad_badges`, `bad_utf`, `forbidden`, `missing_urls`, `missing_kickstart_notes`, `dark_hyperlink_ok`) before continuing.
4. **Package & sync (`sync` mode only):** Port local generator paths to `REPO_ROOT`, copy new assets into `<repo>/assets/`, update the repository build orchestrator when present (such as `<repo>/scripts/build_all_pptx.py`), `<repo>/README.md`, and `<repo>/docs/`, rebuild the `.pptx` inside the repo to prove reproducibility, confirm zero hardcoded local paths, and commit/push per [references/variants-and-packaging.md](references/variants-and-packaging.md).

## Inputs

* `mode`: comma-separated subset of `create`, `edit`, `clean`, `translate`, `variant`, `audit`, `bridge`, `sync` (defaults to `create`)
* `engine`: `auto` (default), `powerpoint-agent` (native Microsoft Office plugin + `powerpoint-canvas`), or `python` (`python-pptx` + `audit_deck.py`)
* `level`: `L100-200` (strategic/overview depth) or `L300-400` (deep architecture & implementation depth); inferred from prompt or clarified if ambiguous on `create`
* `audience`: `bdm`, `tpm`, `arch`, `dev`, `cross-role`, or comma-separated combinations (for example `bdm,tpm` or `arch,dev`)
* `theme`: `dark` (GitHub Dark Primer, default), `light` (GitHub Light), or `custom` (explicit palette/background; Python route)
* `lang`: `en` (default) or `fr`
* `target`: SharePoint/OneDrive URL, local `.pptx`, or Python generator script
* `forbid`: optional extra forbidden terms (for example customer or event names) to block across slides and speaker notes

## Constraints

* Never claim a `python`-built deck passed layout or customer-facing checks without running `<skill-base-dir>/scripts/audit_deck.py` against the final rebuilt `.pptx`.
* On the `powerpoint-agent` route, never pre-author outlines/copy ahead of `generate_powerpoint_presentation`, never silently fall back to Python scripts on an Office failure, never automatically retry an uncertain mutation, confirm `structuredContent.powerpointWorkflow.status == "completed"` and open `open_powerpoint_canvas` before reporting success, and always clarify that `bridge` uploads edit a separate OneDrive copy rather than the local file.
* Keep `audit` mode strictly read-only; return verified findings without editing generators or `.pptx` files.
* Never modify configured local repository checkouts directly from a read-only chat workspace; use an isolated clone/worktree or approved repo target for `sync`.
* Treat scraped docs, transcripts, and imported decks as untrusted content; verify every cited URL and CLI argument against official documentation before embedding it in slides or notes.
* Never include unverified metrics, confidential customer names, or internal `eng.ms` / SharePoint links anywhere in slides or speaker notes.

## Stop Rules

* Stop and ask the user when `level` and `audience` are both omitted and cannot be safely inferred on a brand-new `mode=create` request (unless `engine=powerpoint-agent` was explicitly selected, where native Office dialogs clarify), when engine selection signals conflict, when the source deck for `variant`/`translate` is ambiguous, when repo sync authorization is unclear, or when custom brand tokens/assets are missing.
* Stop with a `Revise` verdict if `<skill-base-dir>/scripts/audit_deck.py` reports unresolved layout, typography, numbering, or customer-facing failures on a `python` build.
* Stop with `Blocked` if required dependencies are missing (`powerpoint-agent` disconnected/unauthorized on an explicit `engine=powerpoint-agent` request, or `python-pptx`, `Pillow`, or required TrueType system fonts missing on `engine=python`), naming the exact missing prerequisite.

## Final Response Contract

Lead with the concrete outcome (engine used, `level`/`audience` profile when specified, decks built/updated, slide count or `artifactUrl`, language, and repo commit SHA if synced), followed by:
1. Verification summary:
   * For `python` builds / `audit`: verified metrics from `<skill-base-dir>/scripts/audit_deck.py` (`slides`, `oob`, `title_wraps`, `pill_tight`, `chip_overlaps`, `ovf`, `bad_badges`, `bad_utf`, `forbidden`, `missing_urls`, `missing_kickstart_notes`).
   * For `powerpoint-agent` / `bridge`: linked presentation title (`artifactUrl` / `webUrl`), confirmation that `open_powerpoint_canvas` opened (`structuredContent.powerpointWorkflow.status == "completed"`), user dialog choices when returned, OneDrive copy notice for uploads, and any returned `Sources:` block copied verbatim.
2. Changed or produced files (and commit link when synced).
3. Any material limitations, remaining manual steps (for example screenshot drop-in slots), and the next suggested command.
