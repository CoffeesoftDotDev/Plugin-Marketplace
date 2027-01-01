#!/usr/bin/env python3
"""Check that every asset has a translation and that translated diagrams keep the English flow.

Usage: check_translated_assets.py [--warn-only] <source-dir>
Edit mode copies this file to <source-dir>/_checks/ so that the Pages workflow applies the same
rule as check_site.py. Exit code 1 when a problem is found; with --warn-only (the workflow),
problems are printed as warnings and the exit code is 0. Standard library only.
"""

import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

FIGURE = re.compile(r"^[ \t]*(?::{3,}|`{3,})\{figure\}[ \t]*(\S+\.svg)", re.M)


def shapes(tree: ET.Element) -> Counter:
    """Count the boxes, lines and arrowheads of a diagram; positions and sizes may differ."""
    tag = tree.tag.rsplit("}", 1)[-1]
    if tag in {"defs", "marker"}:
        return Counter()
    found = Counter()
    if tag in {"path", "line", "polyline", "rect", "polygon", "circle", "ellipse"}:
        found[tag, tree.get("class"), tree.get("marker-start"), tree.get("marker-end")] += 1
    for child in tree:
        found += shapes(child)
    return found


def texts(tree: ET.Element, tag: str) -> list[str]:
    return [" ".join("".join(e.itertext()).split()) for e in tree.iter() if e.tag.rsplit("}", 1)[-1] == tag]


def diagrams(source: Path) -> set[str]:
    """SVG files that explain a flow: named *-workflow.svg or shown in a figure. Logos are not."""
    found = {p.relative_to(source).as_posix() for p in (source / "assets").rglob("*-workflow.svg")}
    for page in source.rglob("*.md"):
        name = page.relative_to(source)
        if {"_build", "_i18n"} & set(name.parts):
            continue
        for target in FIGURE.findall(page.read_text(encoding="utf-8-sig", errors="replace")):
            folder = "" if target.startswith("/") else posixpath.dirname(name.as_posix())
            found.add(posixpath.normpath(posixpath.join(folder, target.lstrip("/"))))
    return found


def asset_problems(source: Path, tree: Path) -> list[str]:
    """Problems of one translation tree (<source>/_i18n/<code>) compared with the English assets."""
    problems = []
    translatable = diagrams(source)
    for original in sorted((source / "assets").rglob("*")):
        if not original.is_file():
            continue
        name = original.relative_to(source).as_posix()
        label = f"_i18n/{tree.name}/{name}"
        translated = tree / name
        if not translated.is_file():
            problems.append(f"{label} is missing")
            continue
        if name not in translatable:
            continue
        try:
            english, other = ET.parse(original).getroot(), ET.parse(translated).getroot()
        except ET.ParseError as exc:
            problems.append(f"{label}: invalid XML in it or in the English file ({exc})")
            continue
        # Single labels may be code or product names, so only a wholly unchanged set counts.
        if any(texts(english, tag) and texts(english, tag) == texts(other, tag) for tag in ("desc", "text")):
            problems.append(f"{label}: diagram text or description is not translated")
        if shapes(english) != shapes(other):
            problems.append(f"{label}: boxes, lines or arrows differ from the English diagram")
    return problems


def main(argv: list[str]) -> int:
    warn_only = "--warn-only" in argv
    argv = [a for a in argv if a != "--warn-only"]
    if len(argv) != 1 or not Path(argv[0]).is_dir():
        print("usage: check_translated_assets.py [--warn-only] <source-dir>", file=sys.stderr)
        return 2
    source = Path(argv[0]).resolve()
    translations = source / "_i18n"
    trees = {translations / "fr"} | {p for p in translations.glob("*") if p.is_dir()}
    problems = [problem for tree in sorted(trees) for problem in asset_problems(source, tree)]
    if not (translations / "fr").is_dir():
        problems.insert(0, "_i18n/fr/ is missing")
    for problem in problems:
        print(f"{'WARNING' if warn_only else 'ERROR  '} {problem}")
    if warn_only:
        return 0
    print(f"{len(problems)} error(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
