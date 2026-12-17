# tech-presentations

Provides the **`tech-deck-builder`** skill for building, stage-cleaning, translating (EN/FR), deriving renumbered variants from, auditing, and packaging customer-facing technical PowerPoint decks (`.pptx`) with `python-pptx` and deterministic TrueType layout verification.

## Skills

| Skill | Purpose |
|---|---|
| `tech-deck-builder` | Create, stage-clean, translate (EN/FR), derive variants from, audit, and package technical `.pptx` decks using portable `python-pptx` generators and a bundled pure-Python auditor (`scripts/audit_deck.py`) |

## Prerequisites

- Python 3.11+
- `python-pptx` and `Pillow`:

```shell
pip install python-pptx Pillow
```

## Install

After adding the marketplace, install the plugin:

```shell
copilot plugin install tech-presentations@coffeesoft
```

## Usage

In an interactive Copilot CLI session, invoke `/tech-deck-builder` or ask Copilot to work on a technical PowerPoint deck:

```text
/tech-deck-builder mode=create theme=dark lang=en
/tech-deck-builder mode=audit target=path/to/deck.pptx
/tech-deck-builder mode=translate lang=fr target=path/to/build_deck.py
```

Supported arguments:

- `mode`: comma-separated subset of `create`, `clean`, `translate`, `variant`, `audit`, `sync` (defaults to `create,audit`)
- `theme`: `dark` (default), `light`, or `custom`
- `lang`: `en` (default) or `fr`
- `target`: source `.pptx` or Python generator script (required for `clean`, `translate`, `variant`, `audit`, `sync`)

The skill is sourced from [Justrebl/HVE-Presentations](https://github.com/Justrebl/HVE-Presentations/tree/5200f2c/.github/skills/tech-deck-builder).
