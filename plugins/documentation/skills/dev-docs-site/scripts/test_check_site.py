import tempfile
import unittest
from pathlib import Path

import check_site

INDEX = """---
title: Site
description: Site.
---

::::{grid} 1
:::{grid-item-card} Install
:link: installation/index
:link-type: doc
:::
:::{grid-item-card} Contributing
:link: contributing
:link-type: doc
:::
::::

::::{grid} 1
:::{grid-item-card} Feature
:::
::::

```{toctree}
:hidden:

installation/index
contributing
```
"""


def page(body="Text."):
    return f"---\ntitle: T\ndescription: D.\n---\n\n{body}\n"


def section(*entries):
    return page("Intro.\n\n:::{toctree}\n:hidden:\n\n" + "\n".join(entries) + "\n:::")


NESTED = {
    "index.md": INDEX,
    "contributing.md": page(),
    "installation/index.md": section("quickstart", "Configuration <configuration/index>"),
    "installation/quickstart.md": page(),
    "installation/configuration/index.md": section("options", "/installation/configuration/secrets"),
    "installation/configuration/options.md": page(),
    "installation/configuration/secrets.md": page(),
}


class CheckPagesTest(unittest.TestCase):
    def check(self, files):
        check_site.errors.clear()
        check_site.warnings.clear()
        with tempfile.TemporaryDirectory() as folder:
            for name, text in files.items():
                path = Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            check_site.check_pages(Path(folder))
        return "\n".join(check_site.errors), "\n".join(check_site.warnings)

    def test_nested_navigation_is_valid(self):
        self.assertEqual(self.check(NESTED), ("", ""))

    def test_broken_tree_is_reported(self):
        errors, _ = self.check(
            NESTED
            | {
                "installation/index.md": section("quickstart", "missing"),
                "installation/quickstart.md": page("## Only a heading"),
            }
        )
        self.assertIn("toctree entry 'installation/missing' has no page", errors)
        self.assertIn("installation/quickstart.md: page has no content", errors)
        self.assertIn("installation/configuration/index.md: not reachable", errors)

    def test_depth_and_single_article_sections_warn(self):
        errors, warnings = self.check(
            NESTED
            | {
                "installation/configuration/options.md": section("more/index"),
                "installation/configuration/more/index.md": page(),
            }
        )
        self.assertEqual(errors, "")
        self.assertIn("options.md: a section with one article", warnings)
        self.assertIn("more/index.md: deeper than", warnings)

    def test_myst_syntax_is_not_misread(self):
        example = "## Setup\n\nText.\n\n````markdown\n```{toctree}\nghost\n```\n````"
        yaml_options = "::::{note}\n```{toctree}\n---\nhidden:\n---\nquickstart\nconfiguration/index\n```\n::::"
        errors, _ = self.check(
            NESTED
            | {
                "contributing.md": page(example),
                "installation/index.md": page("Intro.\n\n" + yaml_options),
            }
        )
        self.assertEqual(errors, "")

    def test_contributing_is_required(self):
        files = {k: v for k, v in NESTED.items() if k != "contributing.md"}
        errors, _ = self.check(files | {"index.md": INDEX.replace("\ncontributing\n```", "\n```")})
        self.assertIn("no 'contributing' page", errors)


class CheckLanguagesTest(unittest.TestCase):
    SETTINGS = {
        "language": "en",
        "exclude_patterns": ["_build", "_i18n"],
        "templates_path": ["_templates"],
        "html_context": {"languages": [("en", "English"), ("fr", "Français")]},
        "html_theme_options": {"announcement": "language-switcher"},
    }

    def check(self, translation, settings=SETTINGS, required=("en", "fr")):
        check_site.errors.clear()
        check_site.warnings.clear()
        with tempfile.TemporaryDirectory() as folder:
            files = NESTED | {"_templates/page.html": "<a hreflang>"}
            files |= {f"_i18n/fr/{name}": text for name, text in translation.items()}
            for name, text in files.items():
                path = Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            check_site.check_languages(Path(folder), settings, list(required))
        return "\n".join(check_site.errors)

    def test_mirrored_translation_is_valid(self):
        french = {name: text.replace("Text.", "Texte.") for name, text in NESTED.items()}
        self.assertEqual(self.check(french), "")

    def test_missing_counterpart_fails_in_both_directions(self):
        french = {k: v for k, v in NESTED.items() if k != "installation/quickstart.md"}
        errors = self.check(french | {"extra.md": page()})
        self.assertIn("_i18n/fr/installation/quickstart.md is missing", errors)
        self.assertIn("extra.md is missing: _i18n/fr/extra.md has no counterpart", errors)

    def test_single_language_site_fails_only_when_both_are_required(self):
        single = {"language": "en"}
        check_site.errors.clear()
        with tempfile.TemporaryDirectory() as folder:
            check_site.check_languages(Path(folder), single, [])
            self.assertEqual(check_site.errors, [])
            check_site.check_languages(Path(folder), single, ["en", "fr"])
        self.assertIn("must include fr", check_site.errors[0])

    def test_workflow_builds_every_language_and_compares_them(self):
        command = "sphinx-build -W --keep-going -b html"
        workflow = (
            f"run: {command} docs docs/_build/html\n"
            f"run: {command} -c docs -D language=fr docs/_i18n/fr docs/_build/html/fr\n"
            "  diff <(find .) <(cd fr && find .)\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve()
            path = repo / ".github" / "workflows" / "pages.yml"
            path.parent.mkdir(parents=True)
            for text, expected in ((workflow, []), (workflow.split("  diff")[0], ["comparing the pages"])):
                check_site.errors.clear()
                path.write_text(text, encoding="utf-8")
                check_site.check_build_inputs(repo / "docs", repo, ["en", "fr"])
                workflow_errors = [e for e in check_site.errors if e.startswith("pages.yml")]
                self.assertEqual(len(workflow_errors), len(expected), workflow_errors)
                for message, fragment in zip(workflow_errors, expected):
                    self.assertIn(fragment, message)


if __name__ == "__main__":
    unittest.main()
