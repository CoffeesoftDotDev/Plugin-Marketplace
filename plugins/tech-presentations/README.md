# tech-presentations

Provides the **`tech-deck-builder`** skill for building, editing, stage-cleaning, translating (EN/FR), deriving renumbered variants from, auditing, bridging to PowerPoint Web canvas, and packaging customer-facing technical PowerPoint decks (`.pptx`) calibrated by technical depth (`level`) and target `audience` — routing cleanly between Microsoft's native PowerPoint Agent (`powerpoint-agent`) and reproducible `python-pptx` generators with deterministic TrueType layout verification.

## Skills

| Skill | Purpose |
|---|---|
| `tech-deck-builder` | Create, edit, stage-clean, translate (EN/FR), derive variants from, audit, bridge to `powerpoint-canvas`, and package technical `.pptx` decks calibrated by `level` (`L100-200` / `L300-400`) and `audience` (`bdm`, `tpm`, `arch`, `dev`, `cross-role`) using either Microsoft's native PowerPoint Agent or portable `python-pptx` generators with a bundled pure-Python auditor (`scripts/audit_deck.py`) |

## Prerequisites

- **Native PowerPoint Agent route (`engine=powerpoint-agent` / `mode=bridge`):** GitHub Copilot App `powerpoint-agent` plugin and a paid Microsoft 365 Copilot license (with tenant-enabled Anthropic models).
- **Python route (`engine=python` and deterministic audits):** Python 3.11+ with `python-pptx` and `Pillow`:

```shell
pip install python-pptx Pillow
```

## Install

After adding the marketplace, install the plugin:

```shell
copilot plugin install tech-presentations@coffeesoft
```

## Usage

In an interactive Copilot CLI or Copilot App session, invoke `/tech-deck-builder` or ask Copilot to work on a technical PowerPoint deck:

```text
/tech-deck-builder mode=create engine=auto level=L100-200 audience=bdm,tpm lang=en
/tech-deck-builder mode=create engine=python level=L300-400 audience=arch,dev theme=dark lang=en
/tech-deck-builder mode=audit target=path/to/deck.pptx
/tech-deck-builder mode=bridge target=path/to/deck.pptx
/tech-deck-builder mode=translate lang=fr target=path/to/build_deck.py
```

Supported arguments:

- `mode`: comma-separated subset of `create`, `edit`, `clean`, `translate`, `variant`, `audit`, `bridge`, `sync` (defaults to `create`)
- `engine`: `auto` (default), `powerpoint-agent` (native Microsoft Office plugin + `powerpoint-canvas`), or `python` (`python-pptx` + `audit_deck.py`)
- `level`: `L100-200` (strategic/overview depth) or `L300-400` (deep architecture & implementation depth)
- `audience`: `bdm`, `tpm`, `arch`, `dev`, `cross-role`, or comma-separated combinations (for example `bdm,tpm` or `arch,dev`)
- `theme`: `dark` (default), `light`, or `custom` (Python route)
- `lang`: `en` (default) or `fr`
- `target`: SharePoint/OneDrive URL, local `.pptx`, or Python generator script
- `forbid`: optional extra forbidden terms to block across slides and speaker notes

The skill is sourced from [Justrebl/HVE-Presentations](https://github.com/Justrebl/HVE-Presentations/tree/515192c/.github/skills/tech-deck-builder).
