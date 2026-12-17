---
description: 'Engine selection matrix, Microsoft PowerPoint Agent operational rules, Brand Kit/Work IQ grounding, and local-to-OneDrive canvas bridge for tech-deck-builder.'
---

# Native Microsoft PowerPoint Agent Routing & Hybrid Bridge

Read this reference when `engine=powerpoint-agent`, when `engine=auto` evaluates whether to use the native Office plugin (`create`, `edit`), or when running `mode=bridge`. Do not load this file for Python-only modes (`clean`, `translate`, `variant`, `audit`, `sync`).

## 1. Engine Selection Matrix (`engine=auto`)

Choose one engine per invocation before authoring any slides:

| Need or signal | Preferred engine | Reason |
|---|---|---|
| Official **organization templates / Brand Kits**, or **`L100-200` (`bdm`/`tpm`)** executive pitches needing org branding / Work IQ speed without Git reproducibility | `powerpoint-agent` | Native template picker dialog, Brand Kit strict adherence, and speaker-notes template steering without coding shapes |
| Grounding from **Microsoft 365 Work IQ** (emails, meetings, Teams chats, SharePoint) + live OneDrive/SharePoint sharing | `powerpoint-agent` | Native tenant-scoped grounding respecting sensitivity labels and instant collaboration link |
| Live **WYSIWYG side-by-side editing** inside Copilot App | `powerpoint-agent` | `open_powerpoint_canvas` (`powerpoint-canvas`) embeds the editable PowerPoint Web editor (`view` compact / `edit` full ribbon) |
| **Git-versioned reproducible decks**, multi-variant suites (`34 -> 32` renumbering), or synchronized EN/FR parity | `python` | Diffable portable `python-pptx` generators (`REPO_ROOT`, lockstep `SLIDE_SOURCES`, `build_all_pptx.py`) |
| **`L300-400` (`arch`/`dev`)** pixel-exact architecture diagrams, monospace code cards, `/skill` kickstart chips, dark-theme hyperlink XML, or **deterministic CI hygiene gates** | `python` | Full coordinate control + 11 automated TrueType/EMU/customer-facing gates via `scripts/audit_deck.py` |
| **Offline / local-only** environment or tenant without a paid M365 Copilot license + Anthropic models enabled | `python` | Runs strictly locally with Python 3.11+, `python-pptx`, and `Pillow` with zero cloud upload |

When signals conflict (for example, a user asks for both an organization template and a Git-reproducible script), ask one concise clarifying question rather than silently guessing.

## 2. Native PowerPoint Agent Workflow (`engine=powerpoint-agent`)

When routing to the host's native PowerPoint plugin (`create-presentation` / `edit-presentation`):

1. **Verify live readiness first:** Call `powerpoint_account_status` before document operations. Confirm the account is `connected`; if disconnected or sign-in is required, follow the host sign-in flow without collecting credentials or guessing accounts. On an explicit `engine=powerpoint-agent` request, if `powerpoint-agent` remains unavailable or the user declines sign-in, stop with `Blocked` (do not silently pivot to Python). Only during `engine=auto` pre-routing (before entering an Office call), or after explicit user confirmation to switch locally, select `engine=python` when local output satisfies the request.
2. **Preserve prompt intent verbatim (create & edit):**
   * For new decks, call `generate_powerpoint_presentation` once with the user's complete request and still-applicable constraints (forwarding explicit `level` and `audience` caller constraints—for example `L100-200 for BDM/TPM` or `L300-400 for Architects/Developers`—plus customer-facing cover hygiene: no `Audience:` label or timeboxing on slide 1, without pre-authoring a rigid slide-by-slide outline, exact copy, or layout script ahead of the call).
   * For existing SharePoint/OneDrive URLs, call `edit_powerpoint_presentation` once with `artifactUrl` and the user's edit constraints (including what must remain unchanged).
3. **Never mix mutation engines mid-call:** On the `powerpoint-agent` route, do not run local `python-pptx` scripts, OOXML hacks, or shell uploads as a fallback. Let native Office dialogs handle clarifying questions and organization template selection; never answer dialogs on the user's behalf, and never automatically retry an interrupted or uncertain Office mutation.
4. **Open in `powerpoint-canvas` & honor completion contract:**
   * Confirm `structuredContent.powerpointWorkflow.status == "completed"` before reporting success.
   * Open/focus the returned `artifactUrl` with `open_powerpoint_canvas` (both `view` and `edit` modes open the editable PowerPoint Web editor; omit `mode` unless explicitly requested).
   * Return the presentation title linked to `artifactUrl`, report any recorded user choices, and preserve any returned `Sources:` Markdown block verbatim.

## 3. Prerequisites & Operational Boundaries

* **Licensing & tenant requirements:** Microsoft 365 Word, Excel, and PowerPoint Agents require a paid **Microsoft 365 Copilot license** and tenant-enabled Anthropic reasoning models (operating as a Microsoft subprocessor under Microsoft Product Terms and DPA).
* **Storage & compliance boundary:** Generated and uploaded decks are stored in the signed-in user's tenant OneDrive/SharePoint (respecting tenant sensitivity labels and compliance policies). Do not route files prohibited from cloud upload to `powerpoint-agent`.
* **Complementary M365 grounding:** Use Work IQ (`workiq-ask`) or Microsoft Learn MCP when gathering facts before a Python build; when using `powerpoint-agent`, Office incorporates Work IQ enterprise graph and web context natively inside the trusted M365 boundary.

## 4. Hybrid Bridge Workflow (`mode=bridge`)

Use `mode=bridge` when a user already has an audited local `.pptx` built with `python-pptx` (or another local `.pptx`) and wants to refine it visually in `powerpoint-canvas`, apply interactive edits via `edit_powerpoint_presentation`, or share an online OneDrive copy:

1. Run `powerpoint_account_status` to confirm the Microsoft 365 account is connected.
2. Call `upload_powerpoint_presentation` once with the absolute local `.pptx` path (ZIP-based `.pptx`, subject to Office's size limit — 100 MiB default; Office authorizes uploads above 12 MiB). The host prompts the user to confirm every upload; if declined, stop and report that the local file is unchanged.
3. Open the returned `webUrl` with `open_powerpoint_canvas` (and optionally run `edit_powerpoint_presentation` against that `webUrl` when edits were requested).
4. **State the copy boundary explicitly:** Always inform the user that online edits apply to a **separate OneDrive copy** (linking its `webUrl`) and do **not** update the local `.pptx` or Git working tree. Reuse that `webUrl` for subsequent edits in the same session rather than re-uploading.
