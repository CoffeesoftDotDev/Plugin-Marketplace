#!/usr/bin/env python3
"""Read-only structural check of a documentation site against the site model.

Usage: check_site.py <source-dir> [--repo <repo-root>]
Exit code 1 when an error is found. Standard library only; conf.py is parsed, never executed.
"""

import argparse
import ast
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REQUIRED_PAGES = ("getting-started", "troubleshooting", "contributing")
REQUIRED_EXTENSIONS = {"myst_parser", "sphinx_copybutton", "sphinx_design"}
THEME_OPTIONS = ("navigation_with_keys", "light_css_variables", "dark_css_variables")
# Furo supports these only for some hosts, so they are all present or all absent.
SOURCE_OPTIONS = ("source_repository", "source_branch", "source_directory")
TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
FENCED = re.compile(r"^[ \t]*(`{3,}|~{3,})(?!\{).*?^[ \t]*\1[ \t]*$", re.M | re.S)
TOCTREE = re.compile(r"^(:{3,}|`{3,})\{toctree\}[ \t]*\n(.*?)^\1[ \t]*$", re.M | re.S)

errors: list[str] = []
warnings: list[str] = []


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def site_files(source: Path, pattern: str) -> list[Path]:
    return [p for p in source.rglob(pattern) if "_build" not in p.relative_to(source).parts]


def placeholders() -> set[str]:
    """Placeholder names of the templates, so that documented {{LITERALS}} are not flagged."""
    return {
        match
        for template in TEMPLATES.iterdir()
        if template.is_file()
        for match in re.findall(r"(?<!\$)\{\{[A-Z][A-Z0-9_]*\}\}", read(template))
    }


def check_conf(source: Path) -> None:
    path = source / "conf.py"
    if not path.is_file():
        errors.append("conf.py is missing")
        return
    settings = {}
    try:
        for node in ast.parse(read(path)).body:
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                try:
                    settings[node.targets[0].id] = ast.literal_eval(node.value)
                except ValueError:
                    pass
    except SyntaxError as exc:
        errors.append(f"conf.py does not parse: {exc}")
        return
    missing = REQUIRED_EXTENSIONS - set(settings.get("extensions", []))
    if missing:
        errors.append(f"conf.py: missing extensions {sorted(missing)}")
    if settings.get("html_theme") != "furo":
        errors.append("conf.py: html_theme must be 'furo'")
    if "colon_fence" not in settings.get("myst_enable_extensions", []):
        errors.append("conf.py: myst_enable_extensions must include 'colon_fence'")
    if settings.get("myst_heading_anchors") != 3:
        errors.append("conf.py: myst_heading_anchors must be 3")
    if "custom.css" not in settings.get("html_css_files", []):
        errors.append("conf.py: html_css_files must include 'custom.css'")
    options = settings.get("html_theme_options", {})
    for name in THEME_OPTIONS:
        if name not in options:
            errors.append(f"conf.py: html_theme_options is missing '{name}'")
    present = [name for name in SOURCE_OPTIONS if name in options]
    if not present:
        warnings.append("conf.py: no source_* options, pages have no edit link")
    elif len(present) != len(SOURCE_OPTIONS):
        errors.append(f"conf.py: set all of {', '.join(SOURCE_OPTIONS)} or none")
    for name in ("copybutton_prompt_text", "copybutton_prompt_is_regexp"):
        if name not in settings:
            errors.append(f"conf.py: {name} is missing")
    for name in ("html_logo", "html_favicon"):
        if name in settings and not (source / settings[name]).is_file():
            errors.append(f"conf.py: {name} points to a missing file")


def toctree_entries(text: str) -> tuple[list[str], list[str]]:
    """Return (navigation pages, pages of captioned toctrees)."""
    main, captioned = [], []
    for match in TOCTREE.finditer(text):
        lines = [line.strip() for line in match.group(2).splitlines()]
        entries = [line for line in lines if line and not line.startswith(":")]
        entries = [re.sub(r"^.*<(.+)>$", r"\1", e).removesuffix(".md") for e in entries]
        is_captioned = any(line.startswith(":caption:") for line in lines)
        (captioned if is_captioned else main).extend(entries)
        if ":hidden:" not in lines:
            errors.append("index.md: toctree must be :hidden:")
    return main, captioned


def check_pages(source: Path) -> None:
    index = source / "index.md"
    if not index.is_file():
        errors.append("index.md is missing")
        return
    text = read(index)
    main, captioned = toctree_entries(text)
    cards = set(re.findall(r"^:link:\s*(\S+)", text, re.M))
    if "{grid}" not in text or ":link-type: doc" not in text:
        errors.append("index.md: navigation card grid with ':link-type: doc' is missing")
    if len(re.findall(r"^(?::{3,}|`{3,})\{grid\}", text, re.M)) < 2:
        errors.append("index.md: a second grid describing the features is expected")

    for name in REQUIRED_PAGES:
        if name not in main:
            errors.append(f"index.md: toctree is missing the required page '{name}'")

    pages = {p.relative_to(source).with_suffix("").as_posix(): p for p in site_files(source, "*.md")}
    for name, path in sorted(pages.items()):
        body = read(path)
        if re.search(r"^# ", FENCED.sub("", body), re.M):
            warnings.append(f"{name}.md: prefer frontmatter title with headings starting at ##")
        front = re.match(r"---\n(.*?)\n---\n", body, re.S)
        missing = [k for k in ("title", "description") if not front or not re.search(rf"^{k}:\s*\S", front.group(1), re.M)]
        if missing:
            (warnings if name in captioned else errors).append(f"{name}.md: frontmatter lacks {', '.join(missing)}")
        if name != "index" and name not in main + captioned:
            errors.append(f"{name}.md: not listed in an index.md toctree")
    for name in main:
        if name not in pages:
            errors.append(f"index.md: toctree entry '{name}' has no page")
        elif name not in cards:
            warnings.append(f"index.md: no navigation card for '{name}'")


def check_assets(source: Path) -> None:
    css = source / "_static" / "custom.css"
    if not css.is_file() or ".sd-card" not in read(css):
        errors.append("_static/custom.css is missing or lacks the card rules")

    markdown = "\n".join(read(p) for p in site_files(source, "*.md"))
    # Logos may be SVG too, so only diagrams carry the accessibility contract.
    for svg in sorted((source / "assets").glob("*-workflow.svg")):
        label = f"assets/{svg.name}"
        try:
            root = ET.parse(svg).getroot()
        except ET.ParseError as exc:
            errors.append(f"{label}: invalid XML ({exc})")
            continue
        tags = {child.tag.rsplit("}", 1)[-1] for child in root}
        if root.get("role") != "img" or not {"title", "desc"} <= tags:
            errors.append(f"{label}: needs role=\"img\", <title> and <desc>")
        if svg.name not in markdown:
            warnings.append(f"{label}: not used by any page")

    for figure in re.finditer(r"^(:{3,})\{(figure|image)\}\s*(\S+)\n(.*?)^\1", markdown, re.M | re.S):
        if ":alt:" not in figure.group(4):
            errors.append(f"{figure.group(2)} {figure.group(3)}: missing :alt:")

    known = placeholders()
    for path in site_files(source, "*"):
        if path.suffix in {".md", ".py", ".svg", ".txt", ".css"}:
            found = sorted(known.intersection(re.findall(r"\{\{[A-Z][A-Z0-9_]*\}\}", read(path))))
            if found:
                errors.append(f"{path.relative_to(source).as_posix()}: unreplaced {', '.join(found)}")


def check_build_inputs(source: Path, repo: Path) -> None:
    project = repo / "pyproject.toml"
    if not (source / "requirements.txt").is_file() and not (project.is_file() and "sphinx" in read(project)):
        errors.append("no requirements.txt in the source folder and no Sphinx dependency in pyproject.toml")
    ignore = repo / ".gitignore"
    if not ignore.is_file() or "_build" not in read(ignore):
        warnings.append(".gitignore does not ignore _build/")

    path = repo / ".github" / "workflows" / "pages.yml"
    text = read(path) if path.is_file() else ""
    # Join shell continuations so a multi-line build command is read as one.
    builds = [line for line in re.sub(r"\\\n\s*", " ", text).splitlines() if "sphinx-build" in line]
    if not builds:
        warnings.append("no Pages workflow builds the site (expected unless publish=none)")
        return
    if known := placeholders().intersection(re.findall(r"\{\{[A-Z][A-Z0-9_]*\}\}", text)):
        errors.append(f"pages.yml: unreplaced {', '.join(sorted(known))}")
    relative = source.relative_to(repo).as_posix() if source.is_relative_to(repo) else source.name
    if len(builds) != 1:
        errors.append(f"pages.yml: expected one sphinx-build step, found {len(builds)}")
    elif "-W" not in builds[0].split() or "--keep-going" not in builds[0].split():
        errors.append("pages.yml: the build must use -W --keep-going")
    elif not {relative, f"{relative}/"} & set(builds[0].split()):
        errors.append(f"pages.yml: the build does not use '{relative}'")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("--repo", type=Path, help="repository root; also checks dependencies and workflow")
    args = parser.parse_args()
    source = args.source.resolve()
    if not source.is_dir():
        parser.error(f"{source} is not a folder")

    check_conf(source)
    check_pages(source)
    check_assets(source)
    if args.repo:
        check_build_inputs(source, args.repo.resolve())

    for message in errors:
        print(f"ERROR   {message}")
    for message in warnings:
        print(f"WARNING {message}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
