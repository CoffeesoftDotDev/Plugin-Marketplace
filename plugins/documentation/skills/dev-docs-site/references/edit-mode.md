# Edit Mode

Template and script paths are relative to the skill folder. Resolve them to absolute paths before running anything from the target repository.

## 1. Inspect

* Apply the shared [repository rules](../SKILL.md#repository-rules) before planning any changes.
* Find an existing site: a `conf.py`, `mkdocs.yml`, `docusaurus.config.*` or Pages workflow. A site on this model is updated in place. A site on another tool is not replaced without the user's approval.
* Read, in this order: README and CONTRIBUTING (leads), manifests and lock files, entry points, the source tree and its modules, configuration loading, tests, CI and release workflows, container, infrastructure and deployment files, decision records and requirements, security policy, logo and license.
* Run only harmless commands to confirm behavior (`--help`, `--version`, listing tests). Nothing that writes user data, calls external services or needs secrets. These commands execute project code: skip them in a repository the user does not trust, and run its test suite only with the user's approval.

## 2. Plan

Draft the navigation tree from the [information architecture](site-model.md#information-architecture), then check it against the [quality criteria](site-model.md#quality-criteria): each applicable criterion has a page or passage that will meet it. Before writing, note for each page the files that prove its content, and which outline sections are omitted and why. Keep this map out of the site.

The site is written in English and French ([Languages](site-model.md#languages)), even for a small update: a site that lacks one gets it completely in the same edit.

Restructuring a site that is already published changes its URLs: propose the new tree with the moved pages and get the user's approval first. Adding the required languages keeps the paths and needs no approval.

## 3. Scaffold

Copy the templates into the layout of [site-model.md](site-model.md) and replace every `{{PLACEHOLDER}}`:

| Placeholder | Value |
|---|---|
| `{{PROJECT_NAME}}`, `{{AUTHOR}}`, `{{DESCRIPTION}}` | From the manifest, license or repository; author falls back to the repository owner |
| `{{REPO_URL}}`, `{{DEFAULT_BRANCH}}` | From `git remote` and the default branch; `REPO_URL` is the `https://` web URL ending with `/` |
| `{{SOURCE_DIR}}` | Site source folder, without trailing slash |

Any other placeholder in a template is content you write from the page map.

Delete the optional blocks named in the template comments (logo, edit links, then the comments themselves). In `pages.yml`, keep the lines of the chosen dependency variant and delete those marked for the other. Match `paths:` to the files that really affect the build. With `publish=none`, create no workflow. If a Pages workflow already publishes something else, do not overwrite it; report the conflict.

For every new site, copy `templates/page.html` to `<source>/_templates/page.html` and use the switcher styles in `templates/custom.css`. Do not use a top announcement for language selection. Do not retrofit an existing site's switcher unless requested. When migrating it, replace only the switcher styles and template block; remove the legacy language `announcement` or sidebar registration and its obsolete partial, preserving unrelated theme options and template overrides.

With `publish=pages`, also copy `scripts/check_translated_assets.py` unchanged to `<source>/_checks/`: the workflow runs it with `--warn-only` to report missing or untranslated French diagrams without blocking the deployment ([Publishing workflow](site-model.md#publishing-workflow)). Update an existing workflow from this model to the template.

Append `_build/` to `.gitignore` only when nothing there already ignores it.

## 4. Write

Write the English pages from the map so that they meet the quality criteria, then each section `index.md` (from `templates/section.md`) with its toctree, then the root `index.md` cards and toctrees.

Verify the English tree, then write the French pages and assets with the same paths under `<source>/_i18n/fr/`, following [Languages](site-model.md#languages). Copy every file of `assets/` there and translate those with visible or descriptive text, diagrams first. A screenshot that cannot be retaken in French is reported, not silently copied. Every later change goes to both languages in the same edit.

When updating, compare the existing pages with the current code (and the commits since the pages last changed), edit only what drifted or was requested, and preserve human-written passages that are still true.

## 5. Verify

From the repository root, build strictly into a temporary folder outside the repository:

```powershell
uv run --no-project --with-requirements <source>/requirements.txt sphinx-build -E -a -W --keep-going -b html <source> <temp-dir>
```

With a `docs` dependency group, replace the runner of every `sphinx-build` command with `uv run --frozen --no-default-groups --group docs`. Without `uv`, install the requirements in a temporary virtual environment.

Then build French inside the same output folder, before checking links:

```powershell
uv run --no-project --with-requirements <source>/requirements.txt sphinx-build -E -a -W --keep-going -c <source> -D language=fr -D html_theme_options.source_directory=<source>/_i18n/fr/ -d <temp-dir>-doctrees-fr -b html <source>/_i18n/fr <temp-dir>/fr
```

Then check the source and the complete build once:

```powershell
python <skill-dir>/scripts/check_site.py <source> --repo .
python <skill-dir>/scripts/check_links.py <temp-dir> --base-url <publication-url> --external
```

Both scripts require English and French: `check_site.py` checks the two source trees and their assets, `check_links.py` the built page pairs, `<html lang>` and the switch links both ways. Omit `--base-url` for a site that is not published. Follow the shared rules for external checks and link counts. Render any new or changed diagrams in both languages and check each arrow against the implementation.

Fix build warnings and applicable check errors at their source, without changing accepted deviations. Never drop `-W` from these local builds or add warning suppressions to pass; the deployment workflow's tolerance does not lower this bar. If the build cannot run (no network, no Python), report it as not verified. Likewise, report project tests or commands you could not run (missing dependencies) as unverified; do not install the project to run them without approval.

Then dispatch a fresh read-only subagent, when available, to follow [review-mode.md](review-mode.md) with `issue=none`; give it the absolute paths of the skill folder and target, the shared rules and the target's rules and accepted deviations, including module placement. Otherwise follow it yourself and say the review was not independent. Verify the findings, fix the confirmed ones once, and rebuild.

## 6. Hand over

Give the local preview command (`python -m http.server --bind 127.0.0.1 --directory <temp-dir>`) and, for `publish=pages`, the manual step: repository Settings > Pages > Source: GitHub Actions. Remove temporary folders you no longer need. Commit only if asked.
