#!/usr/bin/env python3
"""Deterministic layout, typography, numbering, and customer-facing audit for .pptx decks.

Runs pure-Python checks (python-pptx + Pillow TrueType metrics) without PowerPoint COM.
Exit code: 0 on PASS, 1 on FAIL, 2 on usage/runtime/missing-font error.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any

try:
    from lxml import etree
    from PIL import ImageFont
    from pptx import Presentation
except ImportError as exc:
    print(f"ERROR: Missing required dependency ({exc}). Install python-pptx and Pillow.", file=sys.stderr)
    sys.exit(2)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

FONT_CANDIDATES = {
    "mono": [
        r"C:\Windows\Fonts\CascadiaCode.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
    ],
    "semi": [
        r"C:\Windows\Fonts\seguisb.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ],
    "reg": [
        r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/SFNS.ttf",
    ],
}

ALL_TEXT_FORBIDDEN = [
    (r"\beng\.ms\b", "internal eng.ms URL"),
    (r"sharepoint\.com", "internal SharePoint URL"),
    (r"industry/playbook", "defunct Microsoft Learn accelerator URL"),
]

SLIDE_ONLY_FORBIDDEN = [
    (r"(?m)^\s*Sources?\s*:", "on-slide Source: footer"),
    (r"\b(?:presenter\s+tip|fallback)\s*:", "on-slide presenter tip"),
    (
        r"\b\d{1,2}\s*[-–]\s*\d{1,2}\s*m(?:in)?\b|"
        r"\b\d{1,2}/\d{1,2}/\d{1,2}\s*min\b|"
        r"\(\s*\d{1,2}\s*m(?:in)?\s*\)|"
        r"\b\d{1,3}\s*[- ]?min\b(?!\s+(?:after|après|timeout|ttl|retention|window|interval|polling|cache))",
        "on-slide timeboxing",
    ),
]

COVER_ONLY_FORBIDDEN = [
    (r"\baudience\s*:", "cover audience block"),
]

_FONT_CACHE: dict[tuple[str, float], Any] = {}
_RESOLVED_PATHS: dict[str, str | None] = {}


def _resolve_font_path(kind: str) -> str | None:
    if kind not in _RESOLVED_PATHS:
        _RESOLVED_PATHS[kind] = next((p for p in FONT_CANDIDATES[kind] if os.path.exists(p)), None)
    return _RESOLVED_PATHS[kind]


def get_font(font_name: str | None, size_pt: float, bold: bool = False):
    n = (font_name or "Segoe UI").lower()
    if any(k in n for k in ("cascadia", "consolas", "mono", "menlo", "courier")):
        kind = "mono"
    elif "semibold" in n or "bold" in n or bold:
        kind = "semi"
    else:
        kind = "reg"
    key = (kind, round(size_pt, 1))
    if key not in _FONT_CACHE:
        fp = _resolve_font_path(kind)
        px = max(7, int(round(size_pt * 96.0 / 72.0)))
        _FONT_CACHE[key] = ImageFont.truetype(fp, px) if fp else ImageFont.load_default()
    return _FONT_CACHE[key]


def text_width_in(text: str, font_name: str | None, size_pt: float, bold: bool = False) -> float:
    fnt = get_font(font_name, size_pt, bold)
    if hasattr(fnt, "getlength"):
        return fnt.getlength(text) / 96.0
    bbox = fnt.getbbox(text)
    return (bbox[2] - bbox[0]) / 96.0


def check_dark_hyperlink_theme(prs: Presentation) -> bool:
    a_ns = "http://schemas.openxmlformats.org/drawingml/2006/main"
    for rel in prs.slide_master.part.rels.values():
        if "theme" in rel.reltype:
            root = etree.fromstring(rel.target_part.blob)
            el = root.find(f".//{{{a_ns}}}hlink/{{{a_ns}}}srgbClr")
            if el is None:
                return False
            val = (el.get("val") or "").upper()
            return val not in ("", "0563C1", "0000FF")
    return False


def audit_deck(
    pptx_path: str,
    expected_slides: int | None = None,
    chipped_slides: int | None = None,
    lang: str = "en",
    theme: str | None = None,
    extra_forbid: list[str] | None = None,
    skip_notes_urls: bool = False,
    allow_fallback_fonts: bool = False,
) -> dict[str, Any]:
    fonts_resolved = {k: bool(_resolve_font_path(k)) for k in ("mono", "semi", "reg")}
    missing_fonts = [k for k, ok in fonts_resolved.items() if not ok]
    if missing_fonts and not allow_fallback_fonts:
        raise RuntimeError(
            f"Missing TrueType system fonts for kinds: {', '.join(missing_fonts)}. "
            "Install Segoe UI/Cascadia Code or DejaVu fonts, or pass --allow-fallback-fonts."
        )

    prs = Presentation(pptx_path)
    slide_w = prs.slide_width / 914400.0
    slide_h = prs.slide_height / 914400.0

    all_text_rules = list(ALL_TEXT_FORBIDDEN)
    for term in extra_forbid or []:
        t = term.strip()
        if t:
            pat = re.escape(t)
            if t[0].isalnum():
                pat = r"\b" + pat
            if t[-1].isalnum():
                pat = pat + r"\b"
            all_text_rules.append((pat, f"forbidden term '{t}'"))

    oob: list[dict[str, Any]] = []
    title_wraps: list[dict[str, Any]] = []
    pill_tight: list[dict[str, Any]] = []
    chip_overlaps: list[dict[str, Any]] = []
    ovf: list[dict[str, Any]] = []
    bad_utf: list[dict[str, Any]] = []
    forbidden_hits: list[dict[str, Any]] = []
    missing_urls: list[int] = []
    missing_kickstart_notes: list[dict[str, Any]] = []
    bad_badges: list[dict[str, Any]] = []
    found_chipped: list[int] = []

    appendix_started = False
    appendix_idx = 0

    for si, slide in enumerate(prs.slides, 1):
        notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
        if "\ufffd" in notes:
            bad_utf.append({"slide": si, "where": "notes"})
        if not skip_notes_urls and "https://" not in notes:
            missing_urls.append(si)
        for pat, reason in all_text_rules:
            if re.search(pat, notes, re.IGNORECASE):
                forbidden_hits.append({"slide": si, "where": "notes", "reason": reason})

        kicker_boxes: list[tuple[float, float, str]] = []
        chip_boxes: list[tuple[float, float, str]] = []
        badge_candidates: list[tuple[float, float, str]] = []

        for sh in slide.shapes:
            l = sh.left / 914400.0
            t = sh.top / 914400.0
            w = sh.width / 914400.0
            h = sh.height / 914400.0

            if l < -0.02 or t < -0.02 or (l + w) > slide_w + 0.02 or (t + h) > slide_h + 0.02:
                snippet = sh.text_frame.text.strip()[:40] if sh.has_text_frame else f"shape:{sh.shape_type}"
                oob.append({"slide": si, "bounds": [round(l, 2), round(t, 2), round(w, 2), round(h, 2)], "text": snippet})

            if not sh.has_text_frame:
                continue
            txt = sh.text_frame.text.strip()
            if not txt:
                continue

            if "\ufffd" in txt:
                bad_utf.append({"slide": si, "where": "slide", "text": txt[:45]})

            slide_rules = all_text_rules + SLIDE_ONLY_FORBIDDEN + (COVER_ONLY_FORBIDDEN if si == 1 else [])
            for pat, reason in slide_rules:
                if re.search(pat, txt, re.IGNORECASE):
                    forbidden_hits.append({"slide": si, "where": "slide", "reason": reason, "text": txt[:65].replace("\n", " ")})

            # Footer slide badge detection (bottom-right small pill, below splash divider y=6.72")
            if t >= 6.78 and h <= 0.34 and l >= 9.5:
                clean_badge = txt.replace("\n", " ").strip()
                if re.match(r"^(\d{2}|A\d+|(?:APPENDI|ANNEXE).*)$", clean_badge, re.IGNORECASE):
                    badge_candidates.append((t, l, clean_badge))

            # Top kicker and right-aligned /skill chips
            if 0.12 <= t <= 0.34 and h <= 0.34:
                if l < 2.0 and not txt.startswith("/"):
                    kw = text_width_in(txt.upper(), "Cascadia Code", 9.6, bold=True)
                    kicker_boxes.append((l, l + kw, txt))
                elif l > 3.0 and txt.startswith("/"):
                    chip_boxes.append((l, l + w, txt))

            # Single-line title width check (standard chrome title row)
            if 0.40 <= t <= 0.56 and w > 10.0 and len(sh.text_frame.paragraphs) == 1:
                p0 = sh.text_frame.paragraphs[0]
                sz = p0.runs[0].font.size.pt if p0.runs and p0.runs[0].font.size else 22.0
                fn = p0.runs[0].font.name if p0.runs and p0.runs[0].font.name else "Segoe UI Semibold"
                if sz >= 20.0:
                    tw = text_width_in(txt, fn, sz, bold=True)
                    fr_over = lang == "fr" and len(txt) > 62
                    if tw > w - 0.15 or fr_over:
                        title_wraps.append({
                            "slide": si,
                            "text_w": round(tw, 2),
                            "box_w": round(w, 2),
                            "chars": len(txt),
                            "text": txt,
                        })

            # Single-line pill horizontal fit check
            if h <= 0.36 and "\n" not in txt and len(sh.text_frame.paragraphs) == 1:
                p0 = sh.text_frame.paragraphs[0]
                if p0.runs:
                    r0 = p0.runs[0]
                    sz = r0.font.size.pt if r0.font.size else 9.0
                    fn = r0.font.name or "Segoe UI"
                    tw = text_width_in(txt, fn, sz, bold=bool(r0.font.bold))
                    if tw > w - 0.04:
                        pill_tight.append({"slide": si, "text_w": round(tw, 2), "box_w": round(w, 2), "text": txt})

            # Vertical text overflow estimation
            if h >= 0.35 and w >= 1.0:
                total_h = 0.0
                usable_w = max(0.25, w - 0.14)
                for p in sh.text_frame.paragraphs:
                    ptxt = p.text
                    if not ptxt:
                        total_h += 0.10
                        continue
                    sz, fn, bld = 10.0, "Segoe UI", False
                    for r in p.runs:
                        if r.font.size:
                            sz = r.font.size.pt
                        if r.font.name:
                            fn = r.font.name
                        if r.font.bold:
                            bld = True
                        break
                    words = ptxt.split()
                    lines_n = 1
                    cur = ""
                    for wd in words:
                        cand = (cur + " " + wd).strip()
                        if text_width_in(cand, fn, sz, bld) <= usable_w:
                            cur = cand
                        else:
                            lines_n += 1
                            cur = wd
                    ls = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.15
                    sa = p.space_after.pt if p.space_after else 0.0
                    total_h += (lines_n * sz * ls + sa) / 72.0
                if total_h > h + 0.16:
                    ovf.append({
                        "slide": si,
                        "est_h": round(total_h, 2),
                        "box_h": round(h, 2),
                        "top": round(t, 2),
                        "text": txt[:55].replace("\n", " | "),
                    })

        # Sequential badge verification (all non-cover slides must have a valid badge)
        footer_badge = max(badge_candidates, key=lambda x: (x[0], x[1]))[2] if badge_candidates else ""
        if si > 1:
            if not footer_badge:
                expected_badge = f"A{appendix_idx + 1}" if appendix_started else f"{si:02d}"
                bad_badges.append({"slide": si, "actual": "<missing>", "expected": expected_badge})
                if appendix_started:
                    appendix_idx += 1
            elif re.match(r"^(APPENDI|ANNEXE)", footer_badge, re.IGNORECASE):
                appendix_started = True
                appendix_idx = 0
            elif appendix_started:
                appendix_idx += 1
                expected_badge = f"A{appendix_idx}"
                if footer_badge != expected_badge:
                    bad_badges.append({"slide": si, "actual": footer_badge, "expected": expected_badge})
            else:
                expected_badge = f"{si:02d}"
                if footer_badge != expected_badge:
                    bad_badges.append({"slide": si, "actual": footer_badge, "expected": expected_badge})

        if chip_boxes:
            found_chipped.append(si)
            min_cl = min(cb[0] for cb in chip_boxes)
            for _, kr, kt in kicker_boxes:
                gap = min_cl - kr
                fr_kicker_over = lang == "fr" and len(kt) > 52
                if gap < 0.25 or fr_kicker_over:
                    chip_overlaps.append({
                        "slide": si,
                        "gap_in": round(gap, 2),
                        "kicker_chars": len(kt),
                        "kicker": kt,
                        "chips": [cb[2] for cb in chip_boxes],
                    })
            expected_hdr = "Lancement des Skills" if lang == "fr" else "Kickstart Skills"
            missing_skills = [cb[2].split()[0] for cb in chip_boxes if cb[2].split()[0] not in notes]
            if expected_hdr not in notes or missing_skills:
                missing_kickstart_notes.append({
                    "slide": si,
                    "missing_header": expected_hdr not in notes,
                    "missing_skills": missing_skills,
                })

    dark_hyperlink_ok = True if theme != "dark" else check_dark_hyperlink_theme(prs)
    slide_count_ok = expected_slides is None or len(prs.slides) == expected_slides
    chipped_count_ok = chipped_slides is None or len(found_chipped) == chipped_slides

    passed = all([
        slide_count_ok,
        chipped_count_ok,
        dark_hyperlink_ok,
        not oob,
        not title_wraps,
        not pill_tight,
        not chip_overlaps,
        not ovf,
        not bad_utf,
        not forbidden_hits,
        not missing_urls,
        not missing_kickstart_notes,
        not bad_badges,
    ])

    return {
        "file": os.path.basename(pptx_path),
        "bytes": os.path.getsize(pptx_path),
        "lang": lang,
        "theme": theme,
        "verdict": "PASS" if passed else "FAIL",
        "slides": len(prs.slides),
        "expected_slides": expected_slides,
        "chipped_slides": len(found_chipped),
        "chipped_indices": found_chipped,
        "expected_chipped_slides": chipped_slides,
        "fonts_resolved": fonts_resolved,
        "dark_hyperlink_ok": dark_hyperlink_ok,
        "counts": {
            "oob": len(oob),
            "title_wraps": len(title_wraps),
            "pill_tight": len(pill_tight),
            "chip_overlaps": len(chip_overlaps),
            "ovf": len(ovf),
            "bad_utf": len(bad_utf),
            "forbidden": len(forbidden_hits),
            "missing_urls": len(missing_urls),
            "missing_kickstart_notes": len(missing_kickstart_notes),
            "bad_badges": len(bad_badges),
        },
        "details": {
            "oob": oob,
            "title_wraps": title_wraps,
            "pill_tight": pill_tight,
            "chip_overlaps": chip_overlaps,
            "ovf": ovf,
            "bad_utf": bad_utf,
            "forbidden": forbidden_hits,
            "missing_urls": missing_urls,
            "missing_kickstart_notes": missing_kickstart_notes,
            "bad_badges": bad_badges,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic audit for customer-facing .pptx presentations.")
    parser.add_argument("pptx", help="Path to the .pptx file to audit")
    parser.add_argument("--expected-slides", type=int, default=None, help="Expected total slide count")
    parser.add_argument("--chipped-slides", type=int, default=None, help="Expected number of slides with top-right /skill chips")
    parser.add_argument("--lang", choices=("en", "fr"), default="en", help="Deck language (en or fr)")
    parser.add_argument("--theme", choices=("dark", "light", "custom"), default=None, help="Theme check (dark verifies hyperlink XML override)")
    parser.add_argument("--forbid", action="append", default=[], help="Extra forbidden term across slides and notes (repeatable)")
    parser.add_argument("--skip-notes-urls", action="store_true", help="Skip checking for https:// URLs in speaker notes")
    parser.add_argument("--allow-fallback-fonts", action="store_true", help="Permit fallback bitmap font if TrueType fonts are absent")
    parser.add_argument("--json", action="store_true", help="Output full JSON report")
    args = parser.parse_args()

    if not os.path.isfile(args.pptx):
        print(f"ERROR: File not found: {args.pptx}", file=sys.stderr)
        return 2

    try:
        res = audit_deck(
            args.pptx,
            expected_slides=args.expected_slides,
            chipped_slides=args.chipped_slides,
            lang=args.lang,
            theme=args.theme,
            extra_forbid=args.forbid,
            skip_notes_urls=args.skip_notes_urls,
            allow_fallback_fonts=args.allow_fallback_fonts,
        )
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        c = res["counts"]
        print(
            f"[{res['verdict']}] {res['file']} | slides={res['slides']} ({res['bytes']:,} bytes) | "
            f"chipped={res['chipped_slides']} {res['chipped_indices']} | dark_hlink={res['dark_hyperlink_ok']}"
        )
        if not all(res["fonts_resolved"].values()):
            print(f"  WARN fonts_resolved={res['fonts_resolved']}")
        print(
            f"  oob={c['oob']} | title_wraps={c['title_wraps']} | pill_tight={c['pill_tight']} | "
            f"chip_overlaps={c['chip_overlaps']} | ovf={c['ovf']} | bad_badges={c['bad_badges']} | "
            f"bad_utf={c['bad_utf']} | forbidden={c['forbidden']} | missing_urls={c['missing_urls']} | "
            f"missing_kickstart_notes={c['missing_kickstart_notes']}"
        )
        for key, items in res["details"].items():
            if items:
                print(f"  FAIL {key}: {items[:5]}")

    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
