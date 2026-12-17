---
description: 'Visual themes (GitHub Dark Primer, Light, Custom), 16:9 chrome coordinates, dark-theme hyperlink XML, kickstart chips, image framing, and French typography rules.'
---

# Visual System, Chrome & Typography

Read this reference during `create`, `clean`, or `translate`.

## 1. Canvas & Theme Tokens (WCAG AA+)

* **Slide dimensions:** Widescreen 16:9 — `13.333"` × `7.500"`.
* **Margins & bands:**
  * Left/Right margin: `0.58"` (`12.17"` usable width; cover uses `0.62"`).
  * Top accent stripe: `y=0"`, `h=0.055"` (`0.08"` on splashscreens).
  * Kicker row: `y=0.20"`, `h=0.24"`, `Cascadia Code` `9.6pt` bold uppercase.
  * Title row: `y=0.46"`, `h=0.46"`, `Segoe UI Semibold` `22.0-22.4pt` bold, **strictly single-line**.
  * Subtitle row: `y=0.96"`, `h=0.34"`, `Segoe UI` `11.3-11.4pt` muted.
  * Content body zone: `y=1.42"` to `y=6.92"` (splash/demo/closing divider at `y=6.72"`, footer pill at `y=6.82"`).
  * Standard chrome footer divider: `y=7.04"`, `h=0.012"`; footer text `y=7.10"`; slide number pill at `x=12.22"`, `y=7.09"`, `w=0.53"`, `h=0.25"`.

### Default Theme — GitHub Dark Primer (`theme=dark`)

| Token | Hex | Role |
|---|---|---|
| `C_BG` | `#0D1117` | Slide canvas background |
| `C_SUBTLE` | `#161B22` | Primary cards & panels |
| `C_INSET` | `#0B0F14` | Nested items & code blocks |
| `C_HDR` | `#21262D` | Table & code-card headers |
| `C_BORDER` | `#30363D` | Card strokes & hairline dividers |
| `C_INK` / `C_INK2` / `C_MUTED` | `#F0F6FC` / `#C9D1D9` / `#8B949E` | Primary / secondary / muted copy |
| `C_BLUE` (`BG` / `BD`) | `#58A6FF` (`#0D2542` / `#1F6FEB`) | Foundations, primary accent, hyperlinks |
| `C_TEAL` (`BG` / `BD`) | `#39C5CF` (`#0B2D33` / `#1B7C83`) | Discovery, governance, context |
| `C_PURPLE` (`BG` / `BD`) | `#BC8CFF` (`#23173B` / `#8957E5`) | Execution engine, canvases, subagents |
| `C_GREEN` (`BG` / `BD`) | `#3FB950` (`#0E2B18` / `#238636`) | Delivery, appendices, verified states |
| `C_AMBER` (`BG` / `BD`) | `#E3B341` (`#2D220B` / `#9E6A03`) | Extensibility, modularity, caution |
| `C_ORANGE` (`BG` / `BD`) | `#F0883E` (`#321A0A` / `#BD561D`) | Live demo, production ops, SRE |
| `C_RED` (`BG` / `BD`) | `#F85149` (`#361316` / `#DA3633`) | Security risks, anti-patterns |

### Alternative Themes (`theme=light` / `theme=custom`)

* **GitHub Light (`theme=light`):** Canvas `#FFFFFF`, subtle cards `#F6F8FA`, inset `#EAEEF2`, border `#D0D7DE`, inks `#1F2328` / `#424A53` / `#656D76`, accents `#0969DA` (blue), `#1A7F37` (green), `#8250DF` (purple), `#9A6700` (amber), `#CF222E` (red).
* **Custom Brand (`theme=custom`):** Accept caller-provided background PNG or color tokens while preserving the exact same `13.333" x 7.5"` chrome grid, contrast ratios (`>= 4.5:1` body text, `>= 3:1` large headings/UI borders), and audit gates.

## 2. Dark-Theme Hyperlink XML Override (Required on Dark Canvas)

PowerPoint's default `a:hlink` theme color is dark blue (`#0563C1`), which becomes unreadable on `#0D1117` and `#161B22`. Because `python-pptx` exposes no high-level `.theme` API, patch `a:hlink` and `a:folHlink` on the slide master's theme part via `lxml` immediately after creating `Presentation()`:

```python
def _set_dark_hyperlink_theme(presentation):
    from lxml import etree
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    for rel in presentation.slide_master.part.rels.values():
        if "theme" in rel.reltype:
            theme_part = rel.target_part
            root = etree.fromstring(theme_part.blob)
            for tag, hex_val in (("hlink", "58A6FF"), ("folHlink", "79C0FF")):
                el = root.find(f".//{{{a_ns}}}{tag}/{{{a_ns}}}srgbClr")
                if el is not None:
                    el.set("val", hex_val)
            theme_part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            break
```

## 3. Top-Right `/skill` Kickstart Chips

* **Placement & eligibility:** Add `kickstart=[...]` only on slides representing actionable stages that a user actually kickstarts with those slash skills. Never put setup/installer skills (such as `/hve-setup`) on framework-overview or architecture-primitives slides.
* **Right-aligned layout math:** Render chips right-to-left starting at `cur_right = 12.75"`, `y = 0.14"`, `h = 0.28"`, gap `0.08"`. Use `chip_size = 7.8pt` (`char_w = 0.068"`) when `len(chips) >= 3`, else `8.1pt` (`char_w = 0.073"`), with `cw = round(max(1.12, 0.36 + len(lbl_chip) * char_w), 2)` and `word_wrap = False`.
* **Guaranteed kicker clearance:** Compute `kicker_w = max(3.6, round(cur_right - 0.72, 2))` and keep left kicker copy short enough that rendered TrueType clearance between the kicker's right edge and the leftmost chip is `>= 0.25"`.

## 4. Dynamic Numbering & Image Framing

* **Dynamic badges:** In `add_chrome`, compute `lbl = str(slide_label) if appendix else f"{len(prs.slides):02d}"`. Cover slides omit a footer number pill; Appendix Splashscreen displays `APPENDICES A1–AN` (EN) or `ANNEXES A1–AN` (FR); Appendix slides display `A1`..`AN`.
* **Image framing (`fit_image`):** Always scale images proportionally inside `(w - 2*pad, h - 2*pad)`. When placing a light-background screenshot (or QR code) on a dark slide, wrap it in `frame=True, frame_fill=C_WHITE, frame_bd=C_BORDER` with `0.03-0.06"` padding.
* **UI screenshot legibility floor:** Full-window (`16:9` / `16:10`) UI screenshots become unreadable in boxes shorter than `~1.8"`. Either use dedicated showcase layouts (`h >= 2.1"–3.8"`) or crop tightly at `125-150%` browser zoom so text remains legible from the back of the room.

## 5. French Typography & Expansion Rules (`lang=fr`)

French copy typically expands `15-25%` over English:

* Use `22.0pt` `Segoe UI Semibold` for French slide titles (vs `22.4pt` EN) and keep every French title `<= 62` characters so TrueType rendered width (`seguisb.ttf`) stays `<= 12.0"` (zero 2-line title wraps).
* Keep French left kickers on chipped slides `<= 52` characters so kicker-to-chip clearance stays `>= 0.25"`.
* Keep French typography authentic (`« ... »` guillemets, spaces before `:`/`?`/`!`, decimal comma `1,5 %`, `40,5 h`) while keeping technical CLI syntax (`/rpi phase=plan`, `applyTo`, `SKILL.md`, `git push`) verbatim in English.
* Check every pill and button width with TrueType glyph measurement (`<skill-base-dir>/scripts/audit_deck.py`) to catch horizontal clipping before delivery.
