#!/usr/bin/env python3
"""Read-only structural check of a documentation site against the site model.

Usage: check_site.py <source-dir> [--repo <repo-root>] [--warn-only]
English at the source root and a complete French tree in _i18n/fr/ are always required.
Exit code 1 when an error is found, 0 with --warn-only. Standard library only; conf.py is parsed,
never executed.
"""

import argparse
import ast
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from check_translated_assets import asset_problems

MAX_DEPTH = 3
ROOT_LANGUAGE = "en"
REQUIRED_LANGUAGES = (ROOT_LANGUAGE, "fr")
IMAGE_REFERENCE = re.compile(
    r"^[ \t]*(?::{3,}|`{3,})\{(?:figure|image)\}[ \t]*(\S+)|!\[[^\]]*\]\(\s*<?([^)\s>]+)|<img\b[^>]*?\bsrc=[\"']([^\"']+)",
    re.M,
)
REQUIRED_EXTENSIONS = {"myst_parser", "sphinx_copybutton", "sphinx_design"}
THEME_OPTIONS = ("navigation_with_keys", "light_css_variables", "dark_css_variables")
# Furo supports these only for some hosts, so they are all present or all absent.
SOURCE_OPTIONS = ("source_repository", "source_branch", "source_directory")
TEMPLATES = Path(__file__).resolve().parent.parent / "templates"
ASSET_CHECK = Path(__file__).resolve().with_name("check_translated_assets.py")
FENCED = re.compile(r"^[ \t]*(`{3,}|~{3,})(?!\{).*?^[ \t]*\1[ \t]*$", re.M | re.S)
TOCTREE = re.compile(r"^(:{3,}|`{3,})\{toctree\}[ \t]*\n(.*?)^\1[ \t]*$", re.M | re.S)

errors: list[str] = []
warnings: list[str] = []


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def site_files(root: Path, pattern: str) -> list[Path]:
    """Files of one language tree: build output and translation trees are left out."""
    return [p for p in root.rglob(pattern) if not {"_build", "_i18n"} & set(p.relative_to(root).parts)]


def placeholders() -> set[str]:
    """Placeholder names of the templates, so that documented {{LITERALS}} are not flagged."""
    return {
        match
        for template in TEMPLATES.iterdir()
        if template.is_file()
        for match in re.findall(r"(?<!\$)\{\{[A-Z][A-Z0-9_]*\}\}", read(template))
    }


def check_conf(source: Path) -> dict:
    path = source / "conf.py"
    if not path.is_file():
        errors.append("conf.py is missing")
        return {}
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
        return {}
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
    return settings


def toctree_blocks(text: str) -> list[tuple[list[str], list[str]]]:
    """Return (option names, entries) of every toctree that is not a literal example."""
    blocks, body, fence = [], [], ""
    for line in text.splitlines():
        stripped = line.strip()
        marker = re.match(r"(:{3,}|`{3,}|~{3,})\s*(.*)", stripped)
        closes = marker and marker.group(1).startswith(fence) and not marker.group(2)
        if body and closes:
            options, entries, yaml = [], [], False
            for item in body:
                if item == "---" and not entries:
                    yaml = not yaml
                elif yaml:
                    options.append(item.split(":")[0])
                elif item.startswith(":"):
                    options.append(item.split(":")[1])
                elif item:
                    entries.append(item)
            blocks.append((options, entries))
            body, fence = [], ""
        elif body:
            body.append(stripped)
        elif fence:
            if closes:
                fence = ""
        elif marker:
            info = marker.group(2)
            if info == "{toctree}":
                fence, body = marker.group(1), [""]
            # Code and literal blocks hide their content; other directives may hold a toctree.
            elif marker.group(1)[0] != ":" and (not info.startswith("{") or info.startswith("{code")):
                fence = marker.group(1)
    return blocks


def toctrees(docname: str, text: str) -> list[str]:
    """Return the documents listed by the toctrees of one page, as source-relative names."""
    children = []
    for options, entries in toctree_blocks(text):
        if docname == "index" and "hidden" not in options:
            errors.append("index.md: toctree must be :hidden:")
        if "glob" in options:
            errors.append(f"{docname}.md: list toctree pages explicitly, without :glob:")
            continue
        for line in entries:
            entry = re.sub(r"^.*<(.+)>$", r"\1", line)
            if entry == "self" or "://" in entry:
                continue
            entry = entry.removesuffix(".md")
            # Sphinx resolves entries from the page's folder, or from the source root with "/".
            folder = "" if entry.startswith("/") else posixpath.dirname(docname)
            children.append(posixpath.normpath(posixpath.join(folder, entry.lstrip("/"))))
    return children


def navigation(pages: dict[str, str]) -> dict[str, int]:
    """Walk the toctrees from index and return the depth of every reachable page."""
    depths, queue = {"index": 0}, ["index"]
    while queue:
        name = queue.pop(0)
        children = toctrees(name, pages[name])
        for child in children:
            if child not in pages:
                errors.append(f"{name}.md: toctree entry '{child}' has no page")
            elif child not in depths:
                depths[child] = depths[name] + 1
                queue.append(child)
        if name != "index" and len(children) == 1:
            warnings.append(f"{name}.md: a section with one article should be a single page")
    return depths


def page_texts(root: Path) -> dict[str, str]:
    return {p.relative_to(root).with_suffix("").as_posix(): read(p) for p in site_files(root, "*.md")}


def check_pages(source: Path) -> None:
    pages = page_texts(source)
    if "index" not in pages:
        errors.append("index.md is missing")
        return
    text = pages["index"]
    depths = navigation(pages)
    cards = {c.removeprefix("/").removesuffix(".md") for c in re.findall(r"^:link:\s*(\S+)", text, re.M)}
    if "{grid}" not in text or ":link-type: doc" not in text:
        errors.append("index.md: navigation card grid with ':link-type: doc' is missing")
    if len(re.findall(r"^(?::{3,}|`{3,})\{grid\}", text, re.M)) < 2:
        errors.append("index.md: a second grid describing the features is expected")

    # A section is named by its folder: "installation/index" counts as "installation".
    segments = {part for name in depths for part in name.split("/")}
    if "contributing" not in segments:
        errors.append("navigation: no 'contributing' page or section")
    if not segments & {"quickstart", "getting-started"}:
        warnings.append("navigation: no quickstart page (expected when the project can be run)")

    for name, body in sorted(pages.items()):
        if re.search(r"^# ", FENCED.sub("", body), re.M):
            warnings.append(f"{name}.md: prefer frontmatter title with headings starting at ##")
        front = re.match(r"---\n(.*?)\n---\n", body, re.S)
        missing = [k for k in ("title", "description") if not front or not re.search(rf"^{k}:\s*\S", front.group(1), re.M)]
        if missing:
            errors.append(f"{name}.md: frontmatter lacks {', '.join(missing)}")
        prose = TOCTREE.sub("", body[front.end() :] if front else body)
        if not re.sub(r"<!--(?s:.*?)-->|^#+ .*$", "", prose, flags=re.M).strip():
            errors.append(f"{name}.md: page has no content")
        if name not in depths:
            errors.append(f"{name}.md: not reachable from the index.md toctrees")
        elif depths[name] > MAX_DEPTH:
            warnings.append(f"{name}.md: deeper than section > article > sub-article")
    for name, depth in depths.items():
        if depth == 1 and name not in cards:
            warnings.append(f"index.md: no navigation card for '{name}'")


def check_diagrams(root: Path) -> None:
    markdown = "\n".join(read(p) for p in site_files(root, "*.md"))
    # Logos may be SVG too, so only diagrams carry the accessibility contract.
    for svg in sorted((root / "assets").glob("*-workflow.svg")):
        label = f"assets/{svg.name}"
        try:
            tree = ET.parse(svg).getroot()
        except ET.ParseError as exc:
            errors.append(f"{label}: invalid XML ({exc})")
            continue
        tags = {child.tag.rsplit("}", 1)[-1] for child in tree}
        if tree.get("role") != "img" or not {"title", "desc"} <= tags:
            errors.append(f"{label}: needs role=\"img\", <title> and <desc>")
        if svg.name not in markdown:
            warnings.append(f"{label}: not used by any page")

    for figure in re.finditer(r"^(:{3,})\{(figure|image)\}\s*(\S+)\n(.*?)^\1", markdown, re.M | re.S):
        if ":alt:" not in figure.group(4):
            errors.append(f"{figure.group(2)} {figure.group(3)}: missing :alt:")


def check_assets(source: Path) -> None:
    css = source / "_static" / "custom.css"
    if not css.is_file() or ".sd-card" not in read(css):
        errors.append("_static/custom.css is missing or lacks the card rules")

    check_diagrams(source)

    known = placeholders()
    for path in source.rglob("*"):
        if path.is_file() and "_build" not in path.relative_to(source).parts:
            if path.suffix in {".md", ".py", ".svg", ".txt", ".css", ".html"}:
                found = sorted(known.intersection(re.findall(r"\{\{[A-Z][A-Z0-9_]*\}\}", read(path))))
                if found:
                    errors.append(f"{path.relative_to(source).as_posix()}: unreplaced {', '.join(found)}")


def declared_languages(settings: dict) -> list[str]:
    context = settings.get("html_context")
    languages = context.get("languages", []) if isinstance(context, dict) else []
    return [code for code, _ in languages]


def site_languages(settings: dict) -> list[str]:
    """Languages the site must build: English, French, then any other declared one."""
    extra = [code for code in declared_languages(settings) if code not in REQUIRED_LANGUAGES]
    return [*REQUIRED_LANGUAGES, *extra]


def check_languages(source: Path, settings: dict) -> None:
    declared = declared_languages(settings)
    if settings.get("language") != ROOT_LANGUAGE or declared[:1] != [ROOT_LANGUAGE]:
        errors.append("conf.py: English is the root language (`language = \"en\"`, first of html_context['languages'])")
    if missing := sorted(set(REQUIRED_LANGUAGES) - set(declared)):
        errors.append(f"conf.py: html_context['languages'] must include {', '.join(missing)}")
    translations = source / "_i18n"
    if "_i18n" not in settings.get("exclude_patterns", []):
        errors.append("conf.py: exclude_patterns must include '_i18n'")
    if "_templates" not in settings.get("templates_path", []):
        errors.append("conf.py: templates_path must include '_templates'")
    if any("language-switcher.html" in items for items in settings.get("html_sidebars", {}).values()):
        errors.append("conf.py: remove the legacy sidebar language switcher")
    if settings.get("html_theme_options", {}).get("announcement") == "language-switcher":
        errors.append("conf.py: remove the legacy language-switcher announcement")
    template = source / "_templates" / "page.html"
    if not template.is_file() or not all(
        marker in read(template) for marker in ("hreflang", "content-icon-container")
    ):
        errors.append("_templates/page.html: language switcher is missing from the page toolbar")

    primary = page_texts(source)
    for code in site_languages(settings)[1:]:
        tree, label = translations / code, f"_i18n/{code}"
        if not tree.is_dir():
            errors.append(f"{label}/ is missing")
            continue
        pages = page_texts(tree)
        for name in sorted(primary.keys() - pages.keys()):
            errors.append(f"{label}/{name}.md is missing: the switch link would be dead")
        for name in sorted(pages.keys() - primary.keys()):
            errors.append(f"{name}.md is missing: {label}/{name}.md has no counterpart")
        errors.extend(asset_problems(source, tree))
        first_error, first_warning = len(errors), len(warnings)
        for name in sorted(primary.keys() & pages.keys()):
            if toctree_blocks(primary[name]) and toctrees(name, primary[name]) != toctrees(name, pages[name]):
                errors.append(f"{name}.md: navigation differs from the English page")
            if primary[name] == pages[name]:
                errors.append(f"{name}.md: identical to the English page, not translated")
            english, translated = (
                sorted("".join(m) for m in IMAGE_REFERENCE.findall(text)) for text in (primary[name], pages[name])
            )
            if english != translated:
                errors.append(f"{name}.md: images or diagrams differ from the English page "
                              f"({', '.join(english) or 'none'} expected)")
        check_pages(tree)
        check_diagrams(tree)
        errors[first_error:] = [f"{label}: {message}" for message in errors[first_error:]]
        warnings[first_warning:] = [f"{label}: {message}" for message in warnings[first_warning:]]


def check_build_inputs(source: Path, repo: Path, codes: list[str]) -> None:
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
    if len(builds) != len(codes):
        errors.append(f"pages.yml: expected {len(codes)} sphinx-build command(s), found {len(builds)}")
        return
    if any("-W" in line.split() for line in builds):
        warnings.append("pages.yml: with -W, any Sphinx warning blocks the deployment")
    if any("-w" not in line.split() for line in builds):
        errors.append("pages.yml: every build must record its warnings with -w to report them")
    if not {relative, f"{relative}/"} & set(builds[0].split()):
        errors.append(f"pages.yml: the build does not use '{relative}'")
    for code, line in zip(codes[1:], builds[1:]):
        expected = [f"{relative}/_i18n/{code}", f"language={code}", f"{relative}/_build/html/{code}"]
        if not set(expected) <= set(line.split()):
            errors.append(f"pages.yml: the '{code}' build needs {', '.join(expected)}")
    # The switcher relies on identical page paths; only a page-list comparison proves it in CI.
    if not re.search(r"^\s*diff <\(", text, re.M):
        errors.append("pages.yml: the step comparing the pages of each language is missing")
    copy = source / "_checks" / ASSET_CHECK.name
    calls = [line for line in text.splitlines() if f"{relative}/_checks/{ASSET_CHECK.name}" in line]
    if not calls:
        errors.append(f"pages.yml: the step running _checks/{ASSET_CHECK.name} is missing")
    elif any("--warn-only" not in line.split() for line in calls):
        warnings.append(f"pages.yml: without --warn-only, {ASSET_CHECK.name} blocks the deployment")
    if not copy.is_file() or read(copy) != read(ASSET_CHECK):
        errors.append(f"_checks/{ASSET_CHECK.name} is missing or differs from the skill's script")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path)
    parser.add_argument("--repo", type=Path, help="repository root; also checks dependencies and workflow")
    parser.add_argument("--warn-only", action="store_true", help="report problems as warnings and exit 0")
    args = parser.parse_args()
    source = args.source.resolve()
    if not source.is_dir():
        parser.error(f"{source} is not a folder")

    settings = check_conf(source)
    check_pages(source)
    check_assets(source)
    check_languages(source, settings)
    if args.repo:
        check_build_inputs(source, args.repo.resolve(), site_languages(settings))

    if args.warn_only:
        warnings[:0] = errors
        errors.clear()
    for message in errors:
        print(f"ERROR   {message}")
    for message in warnings:
        print(f"WARNING {message}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
