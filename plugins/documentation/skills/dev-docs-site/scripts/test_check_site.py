import subprocess
import sys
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
    }

    FRENCH = {
        name: text.replace("description: D.", "description: F.").replace("description: Site.", "description: Le site.")
        for name, text in NESTED.items()
    }
    FIGURE = page(":::{figure} ../assets/run-workflow.svg\n:alt: A\n:::")

    def check(self, translation, settings=SETTINGS, english=None, assets=None):
        check_site.errors.clear()
        check_site.warnings.clear()
        with tempfile.TemporaryDirectory() as folder:
            template = (check_site.TEMPLATES / "page.html").read_text(encoding="utf-8")
            files = NESTED | {"_templates/page.html": template} | (english or {}) | (assets or {})
            files |= {f"_i18n/fr/{name}": text for name, text in translation.items()}
            for name, text in files.items():
                path = Path(folder) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            check_site.check_languages(Path(folder), settings)
        return "\n".join(check_site.errors)

    def test_mirrored_translation_is_valid(self):
        self.assertEqual(self.check(self.FRENCH), "")

    def test_switcher_must_use_the_toolbar_not_the_sidebar_or_banner(self):
        settings = self.SETTINGS | {
            "html_sidebars": {"**": ["sidebar/brand.html", "language-switcher.html"]},
            "html_theme_options": {"announcement": "language-switcher"},
        }
        errors = self.check(self.FRENCH, settings, assets={"_templates/page.html": "<a hreflang>"})
        self.assertIn("language switcher is missing from the page toolbar", errors)
        self.assertIn("remove the legacy sidebar language switcher", errors)
        self.assertIn("remove the legacy language-switcher announcement", errors)

    def test_missing_page_fails_in_both_languages(self):
        french = {k: v for k, v in self.FRENCH.items() if k != "installation/quickstart.md"}
        errors = self.check(french | {"extra.md": page()})
        self.assertIn("_i18n/fr/installation/quickstart.md is missing", errors)
        self.assertIn("extra.md is missing: _i18n/fr/extra.md has no counterpart", errors)
        self.assertIn("_i18n/fr/ is missing", self.check({}))

    def test_untranslated_page_fails(self):
        errors = self.check(self.FRENCH | {"contributing.md": NESTED["contributing.md"]})
        self.assertIn("contributing.md: identical to the English page", errors)

    def test_english_root_and_french_cannot_be_chosen_away(self):
        french_root = self.SETTINGS | {
            "language": "fr",
            "html_context": {"languages": [("fr", "Français"), ("en", "English")]},
        }
        self.assertIn("English is the root language", self.check(self.FRENCH, french_root))
        errors = self.check({}, {"language": "en"})
        self.assertIn("must include en, fr", errors)
        self.assertIn("_i18n/fr/ is missing", errors)

    def test_french_diagrams_are_required_translated_and_identical_in_flow(self):
        def svg(text, arrows=1):
            return (f'<svg xmlns="http://www.w3.org/2000/svg" role="img"><title>T</title><desc>{text}</desc>'
                    f'<text>{text}</text>{"<path d=\'M0 0V9\'/>" * arrows}</svg>')

        name = "assets/run-workflow.svg"
        english = {"contributing.md": self.FIGURE.replace("../", "")}
        french = self.FRENCH | {"contributing.md": english["contributing.md"].replace(":alt: A", ":alt: B")}
        original = {name: svg("Run")}

        def check(translated, pages=french):
            assets = original | ({f"_i18n/fr/{name}": translated} if translated else {})
            return self.check(pages, english=english, assets=assets)

        self.assertEqual(check(svg("Lancer")), "")
        self.assertIn(f"_i18n/fr/{name} is missing", check(None))
        self.assertIn("not translated", check(svg("Run")))
        self.assertIn("boxes, lines or arrows differ", check(svg("Lancer", arrows=2)))
        self.assertIn("boxes, lines or arrows differ", check(svg("Lancer").replace("<text>", "<rect/><text>")))
        self.assertIn("not translated", check(svg("Lancer").replace("<text>Lancer", "<text>Run")))
        self.assertIn("images or diagrams differ", check(svg("Lancer"), pages=self.FRENCH))
        # A logo keeps its wordmark in both languages.
        logo = {"assets/logo.svg": svg("Contoso"), "_i18n/fr/assets/logo.svg": svg("Contoso")}
        original |= logo
        self.assertEqual(check(svg("Lancer")), "")

    def test_workflow_script_fails_on_an_untranslated_diagram(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)
            english = source / "assets" / "run-workflow.svg"
            french = source / "_i18n" / "fr" / "assets" / "run-workflow.svg"
            english.parent.mkdir(parents=True)
            french.parent.mkdir(parents=True)
            english.write_text("<svg><text>Run</text></svg>", encoding="utf-8")

            def run():
                return subprocess.run([sys.executable, str(check_site.ASSET_CHECK), folder],
                                      capture_output=True).returncode

            self.assertEqual(run(), 1)
            french.write_text("<svg><text>Run</text></svg>", encoding="utf-8")
            self.assertEqual(run(), 1)
            french.write_text("<svg><text>Lancer</text></svg>", encoding="utf-8")
            self.assertEqual(run(), 0)

    def test_warn_only_reports_without_failing(self):
        with tempfile.TemporaryDirectory() as folder:
            for script in (check_site.ASSET_CHECK, check_site.ASSET_CHECK.with_name("check_site.py")):
                run = subprocess.run([sys.executable, str(script), "--warn-only", folder],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn("WARNING", run.stdout)
                self.assertNotIn("ERROR", run.stdout)
                strict = subprocess.run([sys.executable, str(script), folder], capture_output=True)
                self.assertEqual(strict.returncode, 1)

    def test_workflow_builds_every_language_and_compares_them(self):
        command = 'sphinx-build -w "$LOG" -b html'
        workflow = (
            "run: python3 docs/_checks/check_translated_assets.py --warn-only docs\n"
            f"run: {command} docs docs/_build/html\n"
            f"run: {command} -c docs -D language=fr docs/_i18n/fr docs/_build/html/fr\n"
            "  diff <(find .) <(cd fr && find .)\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder).resolve()
            path = repo / ".github" / "workflows" / "pages.yml"
            path.parent.mkdir(parents=True)
            copy = repo / "docs" / "_checks" / check_site.ASSET_CHECK.name
            copy.parent.mkdir(parents=True)
            copy.write_bytes(check_site.ASSET_CHECK.read_bytes())
            for text, expected in (
                (workflow, []),
                (workflow.split("  diff")[0], ["comparing the pages"]),
                (workflow.split("\n", 1)[1], ["_checks/check_translated_assets.py is missing"]),
            ):
                check_site.errors.clear()
                path.write_text(text, encoding="utf-8")
                check_site.check_build_inputs(repo / "docs", repo, ["en", "fr"])
                workflow_errors = [e for e in check_site.errors if e.startswith("pages.yml")]
                self.assertEqual(len(workflow_errors), len(expected), workflow_errors)
                for message, fragment in zip(workflow_errors, expected):
                    self.assertIn(fragment, message)
            path.write_text(workflow.replace("--warn-only ", "").replace('-w "$LOG"', "-W"), encoding="utf-8")
            check_site.errors.clear()
            check_site.warnings.clear()
            check_site.check_build_inputs(repo / "docs", repo, ["en", "fr"])
            self.assertIn("record its warnings", "\n".join(check_site.errors))
            self.assertEqual(sum("blocks the deployment" in w for w in check_site.warnings), 2)
            copy.unlink()
            check_site.errors.clear()
            check_site.check_build_inputs(repo / "docs", repo, ["en", "fr"])
            self.assertIn("missing or differs", "\n".join(check_site.errors))


if __name__ == "__main__":
    unittest.main()
